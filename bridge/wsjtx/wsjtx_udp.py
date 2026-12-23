#!/usr/bin/env python3
"""
WSJT-X UDP protocol (receive side) for GridTracker 2, JTAlert and other WSJT-X companion programs.

Encodes the messages WSJT-X itself sends (Network/NetworkMessage.hpp of WSJT-X, QDataStream big-endian, magic
0xADBCCBDA, schema 2 / 3): Heartbeat (0), Status (1), Decode (2), Clear (3), Close (6) and WSPRDecode (10). The
companion program's answers come back to the same socket: Heartbeat (its schema), Replay (7, we send the current
decodes again with New = false) and Clear (3) are handled; Reply / Halt Tx / Free Text / Location / Highlight are
ignored because SDRME_SDR only receives.

Changelog (UTC):
- 2026-12-17T01:20:00Z: Created (v0.2.81-alpha, WSJT-X style digital modes + GridTracker 2 link).
"""

from __future__ import annotations

import socket
import struct
import threading
import time
from typing import Callable

MAGIC = 0xADBCCBDA
SCHEMA = 3            # Qt_5_4 QDataStream; the same byte layout as schema 2 for every field we send
NULL_STR = 0xFFFFFFFF
U32_MAX = 0xFFFFFFFF
HEARTBEAT_S = 15.0    # NetworkMessage::pulse

T_HEARTBEAT, T_STATUS, T_DECODE, T_CLEAR, T_REPLY, T_QSO_LOGGED, T_CLOSE, T_REPLAY, T_HALT_TX, T_FREE_TEXT, \
    T_WSPR_DECODE, T_LOCATION, T_LOGGED_ADIF, T_HIGHLIGHT, T_SWITCH_CONFIG, T_CONFIGURE = range(16)


# ---------- QDataStream writers ----------
def _u8(v: int) -> bytes:
    return struct.pack(">B", v & 0xFF)


def _bool(v: bool) -> bytes:
    return b"\x01" if v else b"\x00"


def _u32(v: int) -> bytes:
    return struct.pack(">I", int(v) & 0xFFFFFFFF)


def _i32(v: int) -> bytes:
    return struct.pack(">i", max(-(2 ** 31), min(2 ** 31 - 1, int(v))))


def _u64(v: int) -> bytes:
    return struct.pack(">Q", max(0, int(v)))


def _i64(v: int) -> bytes:
    return struct.pack(">q", int(v))


def _double(v: float) -> bytes:
    return struct.pack(">d", float(v))


def _utf8(s: str | None) -> bytes:
    if s is None:
        return _u32(NULL_STR)
    b = s.encode("utf-8")
    return _u32(len(b)) + b


def _qtime(ms_since_midnight: int) -> bytes:
    return _u32(int(ms_since_midnight) % 86_400_000)


def header(msg_type: int, client_id: str, schema: int = SCHEMA) -> bytes:
    return _u32(MAGIC) + _u32(schema) + _u32(msg_type) + _utf8(client_id)


# ---------- message builders (field order exactly as in NetworkMessage.hpp) ----------
def heartbeat(client_id: str, version: str, revision: str = "", max_schema: int = SCHEMA) -> bytes:
    return header(T_HEARTBEAT, client_id) + _u32(max_schema) + _utf8(version) + _utf8(revision)


def status(client_id: str, *, dial_hz: int, mode: str, dx_call: str = "", report: str = "", tx_mode: str = "",
           tx_enabled: bool = False, transmitting: bool = False, decoding: bool = False, rx_df: int = 1500,
           tx_df: int = 1500, de_call: str = "", de_grid: str = "", dx_grid: str = "", tx_watchdog: bool = False,
           sub_mode: str = "", fast_mode: bool = False, special_op: int = 0, freq_tolerance: int | None = None,
           tr_period: int | None = None, config_name: str = "SDRME_SDR", tx_message: str = "") -> bytes:
    return (
        header(T_STATUS, client_id)
        + _u64(dial_hz) + _utf8(mode) + _utf8(dx_call) + _utf8(report) + _utf8(tx_mode or mode)
        + _bool(tx_enabled) + _bool(transmitting) + _bool(decoding) + _u32(rx_df) + _u32(tx_df)
        + _utf8(de_call) + _utf8(de_grid) + _utf8(dx_grid) + _bool(tx_watchdog) + _utf8(sub_mode) + _bool(fast_mode)
        + _u8(special_op) + _u32(U32_MAX if freq_tolerance is None else freq_tolerance)
        + _u32(U32_MAX if tr_period is None else tr_period) + _utf8(config_name) + _utf8(tx_message)
    )


def decode(client_id: str, *, new: bool, time_ms: int, snr: int, dt: float, df_hz: int, mode_char: str, message: str,
           low_confidence: bool = False, off_air: bool = False) -> bytes:
    return (
        header(T_DECODE, client_id) + _bool(new) + _qtime(time_ms) + _i32(snr) + _double(dt) + _u32(max(0, df_hz))
        + _utf8(mode_char) + _utf8(message) + _bool(low_confidence) + _bool(off_air)
    )


def wspr_decode(client_id: str, *, new: bool, time_ms: int, snr: int, dt: float, freq_hz: int, drift: int,
                callsign: str, grid: str, power_dbm: int, off_air: bool = False) -> bytes:
    return (
        header(T_WSPR_DECODE, client_id) + _bool(new) + _qtime(time_ms) + _i32(snr) + _double(dt) + _u64(freq_hz)
        + _i32(drift) + _utf8(callsign) + _utf8(grid) + _i32(power_dbm) + _bool(off_air)
    )


def clear(client_id: str) -> bytes:
    return header(T_CLEAR, client_id)


def close(client_id: str) -> bytes:
    return header(T_CLOSE, client_id)


# ---------- reader (for answers from the companion program, and for the tests) ----------
class Reader:
    def __init__(self, data: bytes):
        self.d = data
        self.p = 0

    def _take(self, n: int) -> bytes:
        if self.p + n > len(self.d):
            raise ValueError("short message")
        b = self.d[self.p:self.p + n]
        self.p += n
        return b

    def u8(self) -> int:
        return self._take(1)[0]

    def bool(self) -> bool:
        return self._take(1) != b"\x00"

    def u32(self) -> int:
        return struct.unpack(">I", self._take(4))[0]

    def i32(self) -> int:
        return struct.unpack(">i", self._take(4))[0]

    def u64(self) -> int:
        return struct.unpack(">Q", self._take(8))[0]

    def double(self) -> float:
        return struct.unpack(">d", self._take(8))[0]

    def utf8(self) -> str | None:
        n = self.u32()
        if n == NULL_STR:
            return None
        return self._take(n).decode("utf-8", "replace")

    def at_end(self) -> bool:
        return self.p >= len(self.d)


def parse(data: bytes) -> dict:
    """Header plus the fields of the message types above (the tests decode what we send with this)."""
    r = Reader(data)
    if r.u32() != MAGIC:
        raise ValueError("not a WSJT-X message")
    out: dict = {"schema": r.u32(), "type": r.u32(), "id": r.utf8()}
    t = out["type"]
    try:
        if t == T_HEARTBEAT:
            out.update(maxSchema=r.u32(), version=r.utf8(), revision=r.utf8())
        elif t == T_STATUS:
            out.update(dialHz=r.u64(), mode=r.utf8(), dxCall=r.utf8(), report=r.utf8(), txMode=r.utf8(),
                       txEnabled=r.bool(), transmitting=r.bool(), decoding=r.bool(), rxDf=r.u32(), txDf=r.u32(),
                       deCall=r.utf8(), deGrid=r.utf8(), dxGrid=r.utf8(), txWatchdog=r.bool(), subMode=r.utf8(),
                       fastMode=r.bool(), specialOp=r.u8(), freqTolerance=r.u32(), trPeriod=r.u32(),
                       configName=r.utf8(), txMessage=r.utf8())
        elif t == T_DECODE:
            out.update(new=r.bool(), timeMs=r.u32(), snr=r.i32(), dt=r.double(), dfHz=r.u32(), mode=r.utf8(),
                       message=r.utf8(), lowConfidence=r.bool(), offAir=r.bool())
        elif t == T_WSPR_DECODE:
            out.update(new=r.bool(), timeMs=r.u32(), snr=r.i32(), dt=r.double(), freqHz=r.u64(), drift=r.i32(),
                       callsign=r.utf8(), grid=r.utf8(), powerDbm=r.i32(), offAir=r.bool())
        elif t == T_CLEAR and not r.at_end():
            out.update(window=r.u8())
    except ValueError:
        out["truncated"] = True
    return out


# ---------- the UDP link ----------
class UdpLink:
    """Sends to one host:port (unicast, or a multicast group with a TTL). Thread-safe; never raises to the caller.
    on_request(kind) is called for 'replay' and 'clear' requests coming back from the companion program."""

    def __init__(self, on_request: Callable[[str], None] | None = None):
        self.lock = threading.Lock()
        self.sock: socket.socket | None = None
        self.addr: tuple[str, int] | None = None
        self.enabled = False
        self.multicast = False
        self.ttl = 1
        self.sent = 0
        self.received = 0
        self.errors = 0
        self.last_error: str | None = None
        self.peer_schema: int | None = None
        self.peer_seen_at: float | None = None
        self.on_request = on_request
        self._rx_thread: threading.Thread | None = None

    def configure(self, enabled: bool, host: str, port: int, multicast: bool = False, ttl: int = 1) -> None:
        host = (host or "127.0.0.1").strip()
        port = int(port or 2237)
        ttl = max(1, min(255, int(ttl or 1)))
        with self.lock:
            same = (self.enabled == enabled and self.addr == (host, port) and self.multicast == multicast
                    and self.ttl == ttl and self.sock is not None)
            if same:
                return
            self._close_locked()
            self.enabled, self.addr, self.multicast, self.ttl = enabled, (host, port), multicast, ttl
            if not enabled:
                return
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
                s.bind(("0.0.0.0", 0))
                if multicast:
                    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, ttl)
                    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_LOOP, 1)
                s.settimeout(0.5)
                self.sock = s
                self.last_error = None
            except OSError as e:
                self.sock = None
                self.last_error = str(e)
                return
            self._rx_thread = threading.Thread(target=self._rx_loop, args=(s,), daemon=True, name="wsjtx-udp-rx")
            self._rx_thread.start()

    def _close_locked(self) -> None:
        if self.sock is not None:
            try:
                self.sock.close()
            except OSError:
                pass
        self.sock = None

    def send(self, data: bytes) -> bool:
        with self.lock:
            if not self.enabled or self.sock is None or self.addr is None:
                return False
            try:
                self.sock.sendto(data, self.addr)
                self.sent += 1
                return True
            except OSError as e:
                # ICMP port unreachable (nobody listening) shows up here on Windows: not worth more than a count
                self.errors += 1
                self.last_error = str(e)
                return False

    def _rx_loop(self, s: socket.socket) -> None:
        while True:
            try:
                data, _ = s.recvfrom(4096)
            except socket.timeout:
                if self.sock is not s:
                    return
                continue
            except OSError:
                if self.sock is not s:
                    return
                time.sleep(0.2)
                continue
            try:
                msg = parse(data)
            except (ValueError, struct.error):
                continue
            self.received += 1
            self.peer_seen_at = time.time()
            t = msg.get("type")
            if t == T_HEARTBEAT and msg.get("maxSchema"):
                self.peer_schema = msg["maxSchema"]
            elif t == T_REPLAY and self.on_request:
                self.on_request("replay")
            elif t == T_CLEAR and self.on_request:
                self.on_request("clear")

    def status_dict(self) -> dict:
        host, port = self.addr or ("", 0)
        return {
            "enabled": self.enabled, "host": host, "port": port, "multicast": self.multicast, "ttl": self.ttl,
            "sent": self.sent, "received": self.received, "errors": self.errors, "lastError": self.last_error,
            "peerSchema": self.peer_schema,
            "peerSeenS": None if self.peer_seen_at is None else round(time.time() - self.peer_seen_at, 1),
        }

    def close(self) -> None:
        with self.lock:
            self._close_locked()
