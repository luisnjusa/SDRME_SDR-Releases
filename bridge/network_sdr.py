#!/usr/bin/env python3
"""
Network SDR helpers for SDRMe Spectrum (Windows & Linux, pure Python + NumPy):
- parse_host_port(): safe host:port parsing (IPv4, hostname, [IPv6]:port)
- SpyServerClient: native Airspy SpyServer TCP binary protocol client
  (supports Airspy One, Airspy HF+, and RTL-SDR servers; UINT8 / INT16 / FLOAT IQ)
"""
import socket
import struct
import numpy as np

# SpyServer protocol constants (Airspy SpyServer v2.0.1700)
SPYSERVER_PROTOCOL_VERSION = (2 << 24) | (0 << 16) | 1700

SPYSERVER_CMD_HELLO = 0
SPYSERVER_CMD_GET_SETTING = 1
SPYSERVER_CMD_SET_SETTING = 2
SPYSERVER_CMD_PING = 3

SPYSERVER_SETTING_STREAMING_MODE = 0
SPYSERVER_SETTING_STREAMING_ENABLED = 1
SPYSERVER_SETTING_GAIN = 2
SPYSERVER_SETTING_IQ_FORMAT = 100
SPYSERVER_SETTING_IQ_FREQUENCY = 101
SPYSERVER_SETTING_IQ_DECIMATION = 102

SPYSERVER_STREAM_MODE_IQ_ONLY = 1
SPYSERVER_STREAM_FORMAT_UINT8 = 1
SPYSERVER_STREAM_FORMAT_INT16 = 2
SPYSERVER_STREAM_FORMAT_FLOAT = 4

SPYSERVER_MSG_TYPE_DEVICE_INFO = 0
SPYSERVER_MSG_TYPE_CLIENT_SYNC = 1
SPYSERVER_MSG_TYPE_UINT8_IQ = 100
SPYSERVER_MSG_TYPE_INT16_IQ = 101
SPYSERVER_MSG_TYPE_FLOAT_IQ = 103

SPYSERVER_DEVICE_NAMES = {
    1: "Airspy One",
    2: "Airspy HF+",
    3: "RTL-SDR",
}


def parse_host_port(spec: str, default_port: int) -> tuple[str, int]:
    """Parse 'host:port', 'host', or '[ipv6]:port' into (host, port)."""
    s = (spec or "").strip()
    if not s:
        raise ValueError("Empty host:port specification")
    if s.startswith("["):
        end = s.find("]")
        if end < 0:
            raise ValueError(f"Invalid IPv6 host specification: {spec}")
        host = s[1:end]
        rest = s[end + 1 :].strip()
        port = int(rest[1:]) if rest.startswith(":") and rest[1:] else default_port
    elif ":" in s:
        host, port_s = s.rsplit(":", 1)
        port = int(port_s) if port_s else default_port
    else:
        host = s
        port = default_port
    if not host:
        raise ValueError(f"Missing host in {spec}")
    if port < 1 or port > 65535:
        raise ValueError(f"Port out of range (1..65535): {port}")
    return host, port


def recv_exact(sock: socket.socket, n: int) -> bytes:
    """Read exactly n bytes from a blocking TCP socket, or raise EOFError."""
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("Remote TCP server closed connection")
        buf.extend(chunk)
    return bytes(buf)


class SpyServerClient:
    """Minimal, cross-platform SpyServer IQ client (pure Python + NumPy)."""

    def __init__(self, host: str, port: int = 5555, timeout: float = 5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.sock: socket.socket | None = None
        self.device_type = 0
        self.device_name = "SpyServer SDR"
        self.hw_family = "rtlsdr"
        self.max_sample_rate = 2_000_000
        self.max_bandwidth = 2_000_000
        self.decimation_stages = 0
        self.max_gain_index = 0
        self.min_decimation = 0
        self.min_freq = 0
        self.max_freq = 2_000_000_000
        self.sample_rate = 2_000_000
        self.decimation = 0
        self._u8_lut = np.round((np.arange(256, dtype=np.float32) - 127.5) * 256.0).astype(np.int16)

    def _send_cmd(self, cmd_type: int, body: bytes) -> None:
        if not self.sock:
            return
        hdr = struct.pack("<II", cmd_type, len(body))
        self.sock.sendall(hdr + body)

    def _set_setting(self, setting: int, value: int) -> None:
        self._send_cmd(SPYSERVER_CMD_SET_SETTING, struct.pack("<II", setting, int(value) & 0xFFFFFFFF))

    def connect(self, center_freq_hz: int, desired_rate_hz: int = 2_000_000, gain: int = 10) -> str:
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        self.sock.settimeout(self.timeout)

        # 1. HELLO handshake
        client_name = b"SDRMe Spectrum"
        self._send_cmd(SPYSERVER_CMD_HELLO, struct.pack("<I", SPYSERVER_PROTOCOL_VERSION) + client_name)

        # 2. Wait for DEVICE_INFO (message_type == 0)
        got_info = False
        for _ in range(16):
            msg_type, _stream_type, _seq, body = self._read_message()
            if msg_type == SPYSERVER_MSG_TYPE_DEVICE_INFO and len(body) >= 48:
                fields = struct.unpack("<12I", body[:48])
                self.device_type = fields[0]
                self.max_sample_rate = max(64_000, fields[2])
                self.max_bandwidth = max(64_000, fields[3])
                self.decimation_stages = fields[4]
                # [2026-12-22T21:30:00Z] Original: gain_stages = fields[5] (stage count; the index range is the next field)
                self.max_gain_index = fields[6]
                # First decimation the server allows for I/Q (its maximum_bandwidth setting). Original: ignored, so the
                # app could believe in a rate it did not get and draw a wrong frequency scale.
                self.min_decimation = min(fields[10], self.decimation_stages)
                self.min_freq = fields[7]
                self.max_freq = fields[8]
                got_info = True
                break
        if not got_info:
            self.close()
            raise RuntimeError(f"SpyServer at {self.host}:{self.port} did not return DEVICE_INFO")

        base_name = SPYSERVER_DEVICE_NAMES.get(self.device_type, f"Device #{self.device_type}")
        self.device_name = f"{base_name} (via SpyServer)"
        self.hw_family = "rtlsdr"

        # 3. Pick decimation stage closest to desired_rate_hz (not exceeding max_sample_rate)
        self.set_sample_rate(desired_rate_hz)
        self._set_setting(SPYSERVER_SETTING_STREAMING_MODE, SPYSERVER_STREAM_MODE_IQ_ONLY)
        self._set_setting(SPYSERVER_SETTING_IQ_FORMAT, SPYSERVER_STREAM_FORMAT_INT16)
        self.set_frequency(center_freq_hz)
        self.set_gain(gain)
        self._set_setting(SPYSERVER_SETTING_STREAMING_ENABLED, 1)
        self.sock.settimeout(1.0)
        return self.device_name

    def _read_message(self) -> tuple[int, int, int, bytes]:
        assert self.sock is not None
        hdr = recv_exact(self.sock, 20)
        _proto_id, msg_type, stream_type, seq, body_size = struct.unpack("<5I", hdr)
        if body_size > 16 * 1024 * 1024:
            raise ValueError(f"SpyServer frame too large: {body_size} bytes")
        body = recv_exact(self.sock, body_size) if body_size > 0 else b""
        return msg_type & 0xFFFF, stream_type, seq, body

    def _decimations(self):
        """[(decimation stage, sample rate)] this server allows, widest first; 64 kSPS and up when there is a choice."""
        stages = [(d, self.max_sample_rate // (1 << d)) for d in range(self.min_decimation, self.decimation_stages + 1)]
        return [s for s in stages if s[1] >= 64_000] or stages[:1]

    def sample_rates(self) -> list[int]:
        return sorted(rate for _d, rate in self._decimations())

    def set_sample_rate(self, desired_rate_hz: int) -> int:
        self.decimation, self.sample_rate = min(self._decimations(), key=lambda s: abs(s[1] - desired_rate_hz))
        if self.sock:
            self._set_setting(SPYSERVER_SETTING_IQ_DECIMATION, self.decimation)
        return self.sample_rate

    def set_frequency(self, freq_hz: int) -> None:
        if not self.sock:
            return
        f = max(self.min_freq, min(self.max_freq, int(freq_hz))) if self.max_freq > 0 else int(freq_hz)
        self._set_setting(SPYSERVER_SETTING_IQ_FREQUENCY, f)

    def set_gain(self, gain_idx: int) -> None:
        if not self.sock or self.max_gain_index <= 0:
            return
        g = max(0, min(self.max_gain_index, int(gain_idx)))
        self._set_setting(SPYSERVER_SETTING_GAIN, g)

    def read_iq_int16(self):
        """Read next SpyServer IQ frame and return (i_int16, q_int16), or None on timeout/non-IQ msg."""
        if not self.sock:
            return None
        try:
            msg_type, _stream_type, _seq, body = self._read_message()
        except socket.timeout:
            return None
        if msg_type == SPYSERVER_MSG_TYPE_INT16_IQ and len(body) >= 4:
            usable = (len(body) // 4) * 4
            arr = np.frombuffer(body[:usable], dtype="<i2")
            return arr[0::2], arr[1::2]
        if msg_type == SPYSERVER_MSG_TYPE_UINT8_IQ and len(body) >= 2:
            usable = (len(body) // 2) * 2
            u8 = np.frombuffer(body[:usable], dtype=np.uint8)
            return self._u8_lut[u8[0::2]], self._u8_lut[u8[1::2]]
        if msg_type == SPYSERVER_MSG_TYPE_FLOAT_IQ and len(body) >= 8:
            usable = (len(body) // 8) * 8
            f32 = np.frombuffer(body[:usable], dtype="<f4")
            scaled = np.clip(np.round(f32 * 32767.0), -32768, 32767).astype(np.int16)
            return scaled[0::2], scaled[1::2]
        return None

    def close(self) -> None:
        if self.sock:
            try:
                self._set_setting(SPYSERVER_SETTING_STREAMING_ENABLED, 0)
            except Exception:
                pass
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None
