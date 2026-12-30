#!/usr/bin/env python3
"""
Hermes Lite 2 and other openHPSDR Protocol 1 radios on the network, receive only (pure Python + NumPy, no library).

Changelog (UTC):
- 2026-12-30T05:10:00Z: Created. Driver with the interface of airspy_driver.NativeAirspyDriver (open, update_config,
  get_status_fields, close), feeding int16 I/Q into WidebandDspProcessor.
  * Finds the radio with the discovery broadcast, or asks the address that was typed. UDP port 1024.
  * One receiver at 192 or 384 kHz.
  * RECEIVE ONLY: these radios can transmit. The transmit bit (MOX) is never set, the drive level is 0, the power
    amplifier stays off and every transmit sample is 0.
  * The radio is stopped when the last app window leaves, so other programs can use it.
Written from the published protocol description; no code of another program is in this file.
"""
import errno
import os
import socket
import struct
import sys
import threading
import time

DEFAULT_PORT = 1024
SPANS_HZ = (192_000, 384_000)
SPEED_BITS = {192_000: 2, 384_000: 3}
FRAME = 512
PACKET = 1032
SAMPLES_PER_PACKET = 126  # one receiver: 2 frames x 63 samples of 8 bytes

HERMES_LITE = 6
BOARDS = {
    0: "Metis", 1: "Hermes", 2: "Hermes (ANAN-10E / 100B)", 4: "Angelia (ANAN-100D)", 5: "Orion (ANAN-200D)",
    HERMES_LITE: "Hermes Lite", 10: "Orion 2 (ANAN-7000 / 8000)",
}
# Metis is a network card for separate receiver boards (Atlas bus) that need settings of their own
UNSUPPORTED_BOARDS = (0,)

HL2_GAIN_DB = (-12, 48)
ATTENUATOR_DB = (0, 31)

KEEPALIVE_S = 0.02   # settings are repeated all the time; the Hermes Lite 2 stops by itself when they stay away
SILENCE_S = 1.5      # no samples for this long: start the radio again


class HpsdrRadio:
    """One answer to a discovery packet."""

    def __init__(self, address, reply):
        self.address = address
        self.busy = reply[2] == 3
        self.version = reply[9]
        self.board = reply[10]
        self.is_hl2 = self.board == HERMES_LITE and self.version >= 40
        if self.is_hl2:
            self.name = "Hermes Lite 2"
            self.firmware = f"{self.version}.{reply[21]}" if len(reply) > 21 else str(self.version)
        else:
            self.name = BOARDS.get(self.board, f"openHPSDR radio (type {self.board})")
            self.firmware = f"{self.version // 10}.{self.version % 10}"
        # ADC clock / 2: above this the radio would receive a mirror of a lower frequency
        self.max_hz = 38_400_000 if self.board == HERMES_LITE else 61_440_000


def local_addresses():
    """IPv4 addresses of this PC: a broadcast only leaves through the network card it is sent from."""
    found = []
    try:
        found += [info[4][0] for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)]
    except OSError:
        pass
    if os.name != "nt":
        try:
            import fcntl

            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                for _, name in socket.if_nameindex():
                    try:
                        raw = fcntl.ioctl(s.fileno(), 0x8915, struct.pack("256s", name.encode()[:15]))  # SIOCGIFADDR
                        found.append(socket.inet_ntoa(raw[20:24]))
                    except OSError:
                        continue
        except (ImportError, OSError):
            pass
    out = [a for a in dict.fromkeys(found) if not a.startswith("127.")]
    return out + [""]  # "" = let the system choose


def discover(host=None, port=DEFAULT_PORT, tries=3, wait_s=0.5):
    """
    Returns (radios, protocol2_addresses). host: ask only this address. Stops early once an answer is in, except that a
    broadcast listens to the end of its round, so a free radio is not missed behind a busy one.
    """
    p1 = b"\xef\xfe\x02" + bytes(60)
    p2 = bytes(4) + b"\x02" + bytes(55)  # radios that only speak Protocol 2 answer this one
    socks = []
    for addr in ([""] if host else local_addresses()):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            s.bind((addr, 0))
            s.setblocking(False)
            socks.append(s)
        except OSError:
            s.close()
    radios, newer = {}, []
    target = (host or "255.255.255.255", port)
    try:
        for _ in range(tries):
            for s in socks:
                for packet in (p1, p2):
                    try:
                        s.sendto(packet, target)
                    except OSError:
                        pass  # a network card without a connection
            end = time.monotonic() + wait_s
            while time.monotonic() < end:
                for s in socks:
                    try:
                        data, addr = s.recvfrom(2048)
                    except OSError:  # nothing there, or Windows reporting that a port is closed
                        continue
                    if len(data) >= 11 and data[:2] == b"\xef\xfe" and data[2] in (2, 3):
                        radios.setdefault(addr[0], HpsdrRadio(addr, data))
                    elif 24 <= len(data) <= 128 and data[:4] == bytes(4) and data[4] in (2, 3) and addr[0] not in newer:
                        newer.append(addr[0])
                if host and radios:
                    break
                time.sleep(0.005)
            if radios:
                break
    finally:
        for s in socks:
            s.close()
    return list(radios.values()), [a for a in newer if a not in radios]


def find_radio(host=None, port=DEFAULT_PORT, busy_wait_s=5.0):
    """A radio left streaming by a bridge that was just stopped is busy for a moment, so "in use" is asked again."""
    where = f"at {host}" if host else "on this network"
    if host:
        try:
            host = socket.getaddrinfo(host.strip("[]"), None, socket.AF_INET, socket.SOCK_DGRAM)[0][4][0]
        except OSError:
            raise RuntimeError(f"HPSDR_NOT_FOUND: the address {host} is not known") from None
    end = time.monotonic() + busy_wait_s
    while True:
        radios, newer = discover(host, port)
        usable = [r for r in radios if r.board not in UNSUPPORTED_BOARDS]
        free = [r for r in usable if not r.busy]
        if free or not usable or time.monotonic() > end:
            break
        time.sleep(0.5)
    if free:
        return sorted(free, key=lambda r: not r.is_hl2)[0]
    if usable:
        raise RuntimeError(f"HPSDR_BUSY: {usable[0].name} at {usable[0].address[0]} is in use by another program")
    if newer:
        raise RuntimeError(f"HPSDR_PROTOCOL2: the radio at {newer[0]} uses openHPSDR Protocol 2")
    if radios:
        raise RuntimeError(f"HPSDR_UNSUPPORTED: {radios[0].name} at {radios[0].address[0]}")
    raise RuntimeError(f"HPSDR_NOT_FOUND: no radio answered {where}")


def filter_board_bits(hz):
    """
    Relays of the N2ADR filter board for a centre frequency: bit 6 is the high-pass filter that keeps medium wave stations
    out (3 MHz), bits 0..5 the low-pass filters 160, 80, 60/40, 30/20, 17/15 and 12/10 m. 0 = no filter.
    """
    for top_mhz, bits in ((1.6, 0), (2.2, 0x01), (3.0, 0x02), (4.2, 0x42), (7.5, 0x44), (14.6, 0x48), (21.8, 0x50), (30.0, 0x60)):
        if hz < top_mhz * 1e6:
            return bits
    return 0x40


def decode_packet(data):
    """(sequence number, [status 5 bytes, status 5 bytes], sample bytes) of an I/Q packet, or None."""
    if len(data) != PACKET or data[:4] != b"\xef\xfe\x01\x06":
        return None
    a, b = data[8:8 + FRAME], data[8 + FRAME:]
    if a[:3] != b"\x7f\x7f\x7f" or b[:3] != b"\x7f\x7f\x7f":
        return None
    return struct.unpack(">I", data[4:8])[0], (a[3:8], b[3:8]), a[8:] + b[8:]


def samples_to_int16(raw):
    """
    24-bit big-endian pairs -> int16 I and Q, rounded. The radio sends its Q first (seen from this program): taken the
    other way round, the spectrum would be mirrored and USB would be LSB.
    """
    import numpy as np

    b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 8)

    def part(at):
        v = (b[:, at].astype(np.int32) << 16) | (b[:, at + 1].astype(np.int32) << 8) | b[:, at + 2]
        v = v - ((v & 0x800000) << 1)
        return np.minimum((v + 128) >> 8, 32767).astype(np.int16)

    return part(3), part(0)


class NativeHpsdrDriver:
    hw_family = "hpsdr"

    def __init__(self, dsp_cls, target_ws_rate=250000, host=None, port=DEFAULT_PORT):
        self._dsp_cls = dsp_cls
        self.target_ws_rate = int(target_ws_rate)
        self.host, self.port = (host or None), int(port)
        self.radio = None
        self.device_name, self.serial = "Hermes Lite 2", ""

        self.span_rate = self.hw_sample_rate = 384_000
        self.span_decim = 1
        self.center_freq = self.vfo_freq = 7_100_000  # until the app sends its own
        self.gain_db = 20
        self.att_db = 0
        self.filter_board = True
        self.dropped_samples = 0
        self.link_lost = False
        self.stream_restarts = 0

        # Fields every native driver has for Rsp1aController's status
        self.if_mode, self.if_type, self.lo_mode = "zero_if", 0, "auto"
        self.live_ifgr_db = self.live_lna_gr_db = self.lna_state = 0
        self._overload_at = -10.0

        self.dsp = None
        self._sock = None
        self._lock = threading.Lock()       # settings
        self._send_lock = threading.Lock()  # packets to the radio and their numbers
        self._seq = 0
        self._turn = 0
        self._closing = False
        self._streaming = False
        self._ignore_until = 0.0
        self._threads = []

    # ------------------------------------------------------------------ to the radio
    @property
    def hw_overload(self):
        return time.monotonic() - self._overload_at < 1.5

    def _in_range(self):
        return 0 <= self.center_freq <= self.radio.max_hz

    def _registers(self):
        """
        Every setting as (address, 32-bit value). The transmit bit is bit 0 of the byte made from the address in
        _packet(), where it is always 0.
        """
        hz = max(0, min(self.radio.max_hz, int(self.center_freq)))
        relays = filter_board_bits(hz) if self.radio.is_hl2 and self.filter_board else 0
        general = (SPEED_BITS[self.hw_sample_rate] << 24) | (relays << 17) | (1 << 2)  # 1 receiver, own receive frequency
        if self.radio.is_hl2:
            gain = 0x40 | (self.gain_db - HL2_GAIN_DB[0])  # bit 6: the whole range, -12 to +48 dB
        else:
            gain = 0x20 | self.att_db                      # bit 5: attenuator on
        return [
            (0x00, general),
            (0x02, hz),    # receiver 1
            (0x0A, gain),
            (0x01, hz),    # transmitter: only so that filters inside the radio follow the receiver
            (0x09, 0),     # drive level 0, power amplifier off, antenna tuner off
        ]

    def _packet(self, first, second):
        out = bytearray(b"\xef\xfe\x01\x02" + struct.pack(">I", self._seq))
        self._seq = (self._seq + 1) & 0xFFFFFFFF
        for address, value in (first, second):
            out += b"\x7f\x7f\x7f" + bytes([(address << 1) & 0xFE]) + struct.pack(">I", value) + bytes(504)
        return bytes(out)

    def _send(self, data):
        try:
            self._sock.send(data)
        except OSError:
            pass  # cable out or radio off: the watchdog keeps trying

    def _send_settings(self, everything=False):
        with self._send_lock:
            regs = self._registers()
            if everything:
                for reg in regs[1:]:
                    self._send(self._packet(regs[0], reg))
            else:
                self._turn = self._turn % (len(regs) - 1) + 1
                self._send(self._packet(regs[0], regs[self._turn]))

    def _start(self):
        self._send_settings(everything=True)
        self._ignore_until = time.monotonic() + 0.05  # samples of the old bandwidth can still be on their way
        self._last_packet = time.monotonic()
        self._streaming = True
        self._send(b"\xef\xfe\x04\x01" + bytes(60))

    def _stop(self):
        self._streaming = False
        for _ in range(2):  # UDP: one of them may get lost
            self._send(b"\xef\xfe\x04\x00" + bytes(60))

    def _keepalive(self):
        while not self._closing:
            with self._lock:
                if self._streaming:
                    self._send_settings()
                    if time.monotonic() - self._last_packet > SILENCE_S:
                        if not self.link_lost:
                            print("[HPSDR Bridge] No samples from the radio: starting it again", file=sys.stderr, flush=True)
                        self.link_lost = True
                        self.stream_restarts += 1
                        self._start()
            time.sleep(KEEPALIVE_S)

    # ------------------------------------------------------------------ from the radio
    def _receive(self):
        expected, chunks = None, []
        while not self._closing:
            try:
                data = self._sock.recv(2048)
            except socket.timeout:
                continue
            except OSError as exc:
                if self._closing or exc.errno == errno.EBADF:
                    return
                time.sleep(0.05)  # Windows: "connection reset" when the radio's port is closed
                continue
            packet = decode_packet(data)
            now = time.monotonic()
            if packet is None or not self._streaming or now < self._ignore_until:
                expected, chunks = None, []
                continue
            seq, status, raw = packet
            self._last_packet = now
            self.link_lost = False
            if expected is not None and seq != expected:
                gap = (seq - expected) & 0xFFFFFFFF
                if gap < 1 << 20:  # otherwise an old packet that came late, or a radio that began again at 0
                    self.dropped_samples += gap * SAMPLES_PER_PACKET
            expected = (seq + 1) & 0xFFFFFFFF
            for c in status:
                # General status only (address 0); bit 7 marks the answer to a request of the Hermes Lite 2
                if c[0] & 0xF8 == 0 and c[1] & 0x01:
                    self._overload_at = now
            chunks.append(raw)
            if len(chunks) * SAMPLES_PER_PACKET >= self.hw_sample_rate // 100:  # 10 ms
                self._deliver(b"".join(chunks))
                chunks = []

    def _deliver(self, raw):
        try:
            i, q = samples_to_int16(raw)
            if not self._in_range():
                i, q = i * 0, q * 0  # silence, not a mirror of another band
            self.dsp.push_raw_iq(i, q)
        except Exception as exc:
            print(f"[HPSDR Bridge] samples: {exc}", file=sys.stderr, flush=True)

    # ------------------------------------------------------------------ driver interface
    def open(self, on_iq_bytes, on_telemetry=None):
        self.radio = find_radio(self.host, self.port)
        self.device_name = self.radio.name  # no serial number: the only one is the network (MAC) address, which stays private
        try:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 << 20)
            self._sock.settimeout(0.25)
            self._sock.connect(self.radio.address)
            self.dsp = self._dsp_cls(on_frame=on_iq_bytes, target_iq_rate=self.target_ws_rate, on_telemetry=on_telemetry)
            self._configure_dsp()
            self.dsp.start()
            self._start()
            for target in (self._receive, self._keepalive):
                t = threading.Thread(target=target, name=f"hpsdr{target.__name__}", daemon=True)
                t.start()
                self._threads.append(t)
        except Exception:
            self.close()
            raise
        # The address stays out of the name, which is in every screenshot
        print(f"[HPSDR Bridge] Receiving from {self.device_name} (firmware {self.radio.firmware}) @ {self.span_rate / 1e3:.0f} kHz",
              flush=True)
        return self.device_name, self.serial

    def _configure_dsp(self):
        # iq_cancel off: the radio makes I/Q digitally, there is no mirror to cancel
        self.dsp.configure(center_freq=self.center_freq, vfo_freq=self.vfo_freq, span_rate=self.span_rate,
                           hw_sample_rate=self.hw_sample_rate, span_decim=1, iq_cancel=False, if_type=0)

    def resume(self):
        """An app window is back."""
        with self._lock:
            if not self._streaming and not self._closing:
                self._start()

    def pause(self):
        """The last app window left: the radio is free for other programs."""
        with self._lock:
            if self._streaming:
                self._stop()

    def update_config(self, data):
        with self._lock:
            before = self._registers()
            if "vfo_freq" in data:
                self.vfo_freq = int(data["vfo_freq"])
            if "freq" in data:
                self.center_freq = int(data["freq"])
            if "hpsdr_gain_db" in data:
                self.gain_db = max(HL2_GAIN_DB[0], min(HL2_GAIN_DB[1], int(round(float(data["hpsdr_gain_db"])))))
            if "hpsdr_att_db" in data:
                self.att_db = max(ATTENUATOR_DB[0], min(ATTENUATOR_DB[1], int(round(float(data["hpsdr_att_db"])))))
            if "hpsdr_filter_board" in data:
                self.filter_board = bool(data["hpsdr_filter_board"])
            restart = False
            if "sample_rate" in data:
                rate = min(SPANS_HZ, key=lambda hz: abs(hz - int(data["sample_rate"])))
                restart = rate != self.hw_sample_rate and self._streaming
                if restart:
                    self._stop()
                self.span_rate = self.hw_sample_rate = rate
            if "fft_size" in data:
                self.dsp.configure(fft_size=int(data["fft_size"]))
            if "start_norm" in data or "span_norm" in data:
                self.dsp.configure(view_start_norm=data.get("start_norm"), view_span_norm=data.get("span_norm"))
            self._configure_dsp()
            if restart:
                self._start()
            elif self._streaming and self._registers() != before:
                self._send_settings(everything=True)

    def _warning(self):
        if self.link_lost:
            return "The radio does not answer. Check its power and the network cable; reception goes on by itself."
        if not self._in_range():
            return f"This radio receives up to {self.radio.max_hz / 1e6:.1f} MHz."
        return None

    def get_status_fields(self):
        hl2 = self.radio.is_hl2
        return {
            "hw_family": self.hw_family,
            "hpsdr_model": "hl2" if hl2 else "other",
            "hpsdr_firmware": self.radio.firmware,
            "hpsdr_warning": self._warning(),
            "hpsdr_lost_ms": round(1000 * self.dropped_samples / self.hw_sample_rate),
            "span_options": list(SPANS_HZ),
            "has_bias_tee": False,
            "adc_bits": 12 if hl2 else None,
            "freq_min_hz": 1000,
            "freq_max_hz": self.radio.max_hz,
        }

    def close(self):
        with self._lock:
            if self._sock is not None and self._streaming:
                self._stop()
            self._closing = True
        for t in self._threads:
            t.join(timeout=1.0)
        self._threads = []
        if self._sock is not None:
            self._sock.close()
        if self.dsp:
            self.dsp.stop()
            self.dsp = None
