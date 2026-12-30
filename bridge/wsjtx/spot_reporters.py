#!/usr/bin/env python3
"""
Spot reporters for SDRME_SDR WSJT-X digital modes (receive only):
  1. PSK Reporter (report.pskreporter.info:4739, IPFIX over UDP, RFC 5101 / PEN 30351)
     Reports FT8, FT4, JT65, JT9, JT4, Q65, FST4, FST4W and WSPR receptions in ~5 min batches.
  2. WSPRnet (https://wsprnet.org/post, HTTP GET query parameters, WSJT-X WSPRNet.cpp format)
     Reports live WSPR and FST4W beacon decodes.

Both reporters are opt-in (disabled by default), require a valid receiver callsign and 4- or 6-character
Maidenhead locator, and strictly ignore off-air I/Q WAV playback and manual re-decodes.

Changelog (UTC):
- 2026-12-29T19:20:00Z: ARRL RTTY Roundup messages that start with "TU;".
- 2026-12-18T19:30:00Z: Created (v0.2.86-alpha, PSK Reporter & WSPRnet spot reporting).
"""
from __future__ import annotations

import datetime as _dt
import random
import re
import socket
import struct
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Callable

import wsjtx_engines as engines

# ---------- PSK Reporter IPFIX constants (Philip Gladstone PEN 30351 / RFC 5101) ----------
PSK_HOST = "report.pskreporter.info"
PSK_PORT = 4739
PSK_PEN = 30351  # 0x0000768F
IPFIX_VERSION = 0x000A

SET_TEMPLATE = 0x0002
SET_OPTIONS_TEMPLATE = 0x0003

RX_TPL_NO_ANT = 0x9992    # receiverCallsign, receiverLocator, decodingSoftware
RX_TPL_WITH_ANT = 0x9995  # + receiverAntennaInformation
TX_TPL_NO_GRID = 0x9993   # senderCallsign, frequency, sNR, mode, informationSource, flowStartSeconds
TX_TPL_WITH_GRID = 0x9994  # + senderLocator

# Enterprise Information Elements (Enterprise bit 0x8000 set, PEN 30351)
IE_SENDER_CALL = 0x8001
IE_RECEIVER_CALL = 0x8002
IE_SENDER_GRID = 0x8003
IE_RECEIVER_GRID = 0x8004
IE_FREQUENCY = 0x8005
IE_SNR = 0x8006
IE_SOFTWARE = 0x8008
IE_ANTENNA = 0x8009
IE_MODE = 0x800A
IE_INFO_SOURCE = 0x800B
IE_FLOW_START_S = 0x0096  # Standard IANA IE 150 (flowStartSeconds), no PEN

INFO_SOURCE_AUTO = 1
MAX_UDP_BYTES = 1340
TEMPLATE_REFRESH_S = 3600.0
DEDUP_WINDOW_S = 300.0
FIRST_FLUSH_RANGE_S = (18.0, 28.0)
BATCH_FLUSH_RANGE_S = (270.0, 330.0)
MAX_BATCH_SPOTS = 60

# ---------- WSPRnet constants ----------
WSPRNET_URL = "https://wsprnet.org/post"
WSPRNET_TIMEOUT_S = 12.0
WSPRNET_FST4W_MODE_CODES = {
    120: 3,
    300: 5,
    900: 16,
    1800: 30,
}

# ---------- Callsign & Maidenhead locator validation ----------
_GRID_RE = re.compile(r"^[A-R]{2}[0-9]{2}(?:[A-X]{2})?$")
_CALL_RE = re.compile(r"^[A-Z0-9]+(?:/[A-Z0-9]+)*$")
_NON_CALL_TOKENS = frozenset({
    "CQ", "DE", "QRZ", "DX", "TEST", "RR73", "RRR", "73", "TU", "TNX", "PSE", "K",
    "POTA", "SOTA", "WWFF", "BOTA", "IOTA", "NA", "SA", "EU", "AF", "AS", "OC", "AN",
    "JA", "VK", "ZL", "USA", "US", "UK", "DL", "FD", "ARRL", "VHF", "UHF", "SSB", "CW",
    "FT8", "FT4", "WSPR", "JT65", "JT9", "JT4", "Q65", "FST4", "FST4W",
})
_REPORT_RE = re.compile(r"^R?[+-]\d{2}$")


def clean_callsign(raw: str) -> str:
    return re.sub(r"[^A-Z0-9/]", "", (raw or "").strip().upper())[:16]


def clean_grid(raw: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", (raw or "").strip().upper())[:6]


def is_valid_grid(s: str) -> bool:
    g = (s or "").strip().upper()
    if g == "RR73":  # 'R' is in A-R and '73' is 00-99, so explicitly exclude WSJT-X sign-off RR73
        return False
    return bool(_GRID_RE.match(g))


def is_valid_callsign(s: str) -> bool:
    c = (s or "").strip().upper()
    if len(c) < 3 or len(c) > 16 or c in _NON_CALL_TOKENS:
        return False
    if not _CALL_RE.match(c):
        return False
    if _REPORT_RE.match(c) or is_valid_grid(c):
        return False
    has_alpha = any("A" <= ch <= "Z" for ch in c)
    has_digit = any("0" <= ch <= "9" for ch in c)
    if not (has_alpha and has_digit):
        return False
    # Reject pure prefix/suffix fragments without a proper call base (at least 1 segment len >= 3 with alpha+digit)
    return any(
        len(seg) >= 3 and any("A" <= ch <= "Z" for ch in seg) and any("0" <= ch <= "9" for ch in seg)
        for seg in c.split("/")
    )


def _unwrap_token(tok: str) -> str | None:
    t = tok.strip().upper()
    if not t or t == "<...>":
        return None
    if t.startswith("<") and t.endswith(">"):
        inner = t[1:-1]
        return inner if inner and "..." not in inner else None
    return t


def _extract_optional_grid(tokens: list[str], start_idx: int) -> str:
    for tok in reversed(tokens[start_idx:]):
        t = tok.strip().upper()
        if is_valid_grid(t):
            return t
    return ""


def extract_call_and_grid(mode: str, message: str) -> tuple[str, str] | None:
    """Extract (sender_callsign, sender_grid) from a decoded WSJT-X / WSPR message, or None if not reportable."""
    m = (mode or "").upper()
    msg = (message or "").strip()
    if not msg:
        return None

    if m in ("WSPR", "FST4W"):
        parts = engines.split_wspr_message(msg)
        if not parts:
            return None
        call = parts[0].strip().upper()
        grid = parts[1].strip().upper()
        if not is_valid_callsign(call):
            return None
        return call, grid if is_valid_grid(grid) else ""

    raw_tokens = msg.split()
    if raw_tokens[0].upper() == "TU;":  # "TU; W9XYZ K1ABC 579 MA": thanks to the last station, then the next one
        raw_tokens = raw_tokens[1:]
    if len(raw_tokens) < 2:
        return None

    first = raw_tokens[0].upper()
    # 1. CQ / QRZ / DE messages:
    #    "CQ K1ABC FN42", "CQ DX K1ABC FN42", "CQ POTA K1ABC", "DE K1ABC FN42"
    if first in ("CQ", "QRZ", "DE"):
        idx = 1
        # Directed CQ token (e.g. DX, NA, EU, POTA, TEST, 001..999) before the callsign
        if first == "CQ" and len(raw_tokens) >= 3:
            t1 = _unwrap_token(raw_tokens[1])
            t2 = _unwrap_token(raw_tokens[2])
            if (t1 is None or not is_valid_callsign(t1)) and t2 and is_valid_callsign(t2):
                idx = 2
        call = _unwrap_token(raw_tokens[idx])
        if not call or not is_valid_callsign(call):
            return None
        grid = _extract_optional_grid(raw_tokens, idx + 1)
        return call, grid

    # 2. Standard two-callsign QSO messages:
    #    "W9XYZ K1ABC FN42", "W9XYZ K1ABC -11", "<W9XYZ> K1ABC RR73", "<...> K1ABC FN42"
    to_tok = raw_tokens[0].upper()
    to_is_call = to_tok == "<...>" or (bool(_unwrap_token(to_tok)) and is_valid_callsign(_unwrap_token(to_tok) or ""))
    from_call = _unwrap_token(raw_tokens[1])
    if to_is_call and from_call and is_valid_callsign(from_call):
        grid = _extract_optional_grid(raw_tokens, 2)
        return from_call, grid

    return None


def station_ready_reason(de_call: str, de_grid: str) -> str | None:
    call_ok = is_valid_callsign(de_call)
    grid_ok = is_valid_grid(de_grid)
    if call_ok and grid_ok:
        return None
    if not call_ok and not grid_ok:
        return "Set My call and valid Grid (4 or 6 chars)"
    if not call_ok:
        return "Set valid My call"
    return "Set valid Grid (4 or 6 chars)"


def wsprnet_mode_code(mode: str, tr_period: float) -> int | None:
    m = (mode or "").upper()
    if m == "WSPR":
        return 2
    if m == "FST4W":
        return WSPRNET_FST4W_MODE_CODES.get(int(round(tr_period)))
    return None


# ---------- IPFIX binary helpers ----------
def _pad4(data: bytes) -> bytes:
    rem = len(data) & 3
    return data if rem == 0 else data + b"\x00" * (4 - rem)


def _ipfix_str(text: str, max_len: int = 128) -> bytes:
    raw = (text or "").encode("utf-8", errors="ignore")[: min(max_len, 254)]
    return bytes([len(raw)]) + raw


def _build_set(set_id: int, body: bytes) -> bytes:
    padded = _pad4(body)
    return struct.pack(">HH", set_id, 4 + len(padded)) + padded


def _rx_template_set(with_antenna: bool) -> bytes:
    tpl_id = RX_TPL_WITH_ANT if with_antenna else RX_TPL_NO_ANT
    fields = [IE_RECEIVER_CALL, IE_RECEIVER_GRID, IE_SOFTWARE]
    if with_antenna:
        fields.append(IE_ANTENNA)
    # Options Template Header: template_id (2), field_count (2), scope_field_count (2)
    body = bytearray(struct.pack(">HHH", tpl_id, len(fields), 1))
    for ie in fields:
        body += struct.pack(">HHI", ie, 0xFFFF, PSK_PEN)
    return _build_set(SET_OPTIONS_TEMPLATE, bytes(body))


def _tx_template_record(with_grid: bool) -> bytes:
    tpl_id = TX_TPL_WITH_GRID if with_grid else TX_TPL_NO_GRID
    ent_fields = [
        (IE_SENDER_CALL, 0xFFFF),
        (IE_FREQUENCY, 4),
        (IE_SNR, 1),
        (IE_MODE, 0xFFFF),
        (IE_INFO_SOURCE, 1),
    ]
    if with_grid:
        ent_fields.append((IE_SENDER_GRID, 0xFFFF))
    # Total fields = enterprise fields + standard flowStartSeconds (IE 150, 4 bytes)
    body = bytearray(struct.pack(">HH", tpl_id, len(ent_fields) + 1))
    for ie, length in ent_fields:
        body += struct.pack(">HHI", ie, length, PSK_PEN)
    body += struct.pack(">HH", IE_FLOW_START_S, 4)
    return bytes(body)


def _tx_template_set(include_no_grid: bool, include_with_grid: bool) -> bytes:
    body = bytearray()
    if include_no_grid:
        body += _tx_template_record(False)
    if include_with_grid:
        body += _tx_template_record(True)
    return _build_set(SET_TEMPLATE, bytes(body))


@dataclass(frozen=True)
class PskSpot:
    call: str
    grid: str
    freq_hz: int
    snr: int
    mode: str
    flow_start_s: int


def _encode_rx_data_set(rx_call: str, rx_grid: str, software: str, antenna: str) -> bytes:
    with_ant = bool(antenna)
    body = bytearray()
    body += _ipfix_str(rx_call, 32)
    body += _ipfix_str(rx_grid, 16)
    body += _ipfix_str(software, 64)
    if with_ant:
        body += _ipfix_str(antenna, 64)
    return _build_set(RX_TPL_WITH_ANT if with_ant else RX_TPL_NO_ANT, bytes(body))


def _encode_spot_record(spot: PskSpot, with_grid: bool) -> bytes:
    snr = max(-128, min(127, int(round(spot.snr))))
    freq = max(0, min(0xFFFFFFFF, int(spot.freq_hz)))
    ts = max(0, min(0xFFFFFFFF, int(spot.flow_start_s)))
    rec = bytearray()
    rec += _ipfix_str(spot.call, 32)
    rec += struct.pack(">I", freq)
    rec += struct.pack(">b", snr)
    rec += _ipfix_str(spot.mode, 16)
    rec += struct.pack(">B", INFO_SOURCE_AUTO)
    if with_grid:
        rec += _ipfix_str(spot.grid, 16)
    rec += struct.pack(">I", ts)
    return bytes(rec)


def build_pskreporter_packets(
    spots: list[PskSpot],
    rx_call: str,
    rx_grid: str,
    software: str,
    antenna: str,
    export_time_s: int,
    seq_start: int,
    obs_domain_id: int,
    send_templates: bool,
    max_bytes: int = MAX_UDP_BYTES,
) -> tuple[list[bytes], int]:
    """Pack one or more PSK Reporter spots into MTU-safe RFC 5101 IPFIX UDP datagrams."""
    if not spots:
        return [], seq_start

    with_ant = bool(antenna)
    rx_data_set = _encode_rx_data_set(rx_call, rx_grid, software, antenna)
    rx_tpl = _rx_template_set(with_ant) if send_templates else b""

    packets: list[bytes] = []
    seq = int(seq_start) & 0xFFFFFFFF
    idx = 0
    n = len(spots)

    while idx < n:
        # Include templates in every packet of this burst if requested (first 3 packets / hourly refresh)
        need_tpl = send_templates
        base_overhead = 16 + len(rx_data_set) + (len(rx_tpl) if need_tpl else 0)
        # Reserve space for both sender templates and both set headers when estimating room
        tpl_reserve = (4 + 48 + 56) if need_tpl else 0

        no_grid_recs: list[bytes] = []
        with_grid_recs: list[bytes] = []
        no_grid_len = 0
        with_grid_len = 0

        while idx < n:
            s = spots[idx]
            has_g = bool(s.grid)
            rec = _encode_spot_record(s, has_g)
            cand_ng = no_grid_len + (0 if has_g else len(rec))
            cand_wg = with_grid_len + (len(rec) if has_g else 0)
            sets_len = (
                ((4 + ((cand_ng + 3) & ~3)) if cand_ng else 0)
                + ((4 + ((cand_wg + 3) & ~3)) if cand_wg else 0)
            )
            if (no_grid_recs or with_grid_recs) and base_overhead + tpl_reserve + sets_len > max_bytes:
                break
            if has_g:
                with_grid_recs.append(rec)
                with_grid_len = cand_wg
            else:
                no_grid_recs.append(rec)
                no_grid_len = cand_ng
            idx += 1

        body = bytearray()
        if need_tpl:
            body += rx_tpl
            body += _tx_template_set(bool(no_grid_recs), bool(with_grid_recs))
        body += rx_data_set
        if no_grid_recs:
            body += _build_set(TX_TPL_NO_GRID, b"".join(no_grid_recs))
        if with_grid_recs:
            body += _build_set(TX_TPL_WITH_GRID, b"".join(with_grid_recs))

        total_len = 16 + len(body)
        header = struct.pack(
            ">HHIII",
            IPFIX_VERSION,
            total_len,
            int(export_time_s) & 0xFFFFFFFF,
            seq,
            int(obs_domain_id) & 0xFFFFFFFF,
        )
        packets.append(header + bytes(body))
        seq = (seq + 1) & 0xFFFFFFFF

    return packets, seq


class PskReporterClient:
    """Batched IPFIX UDP spot reporter for report.pskreporter.info:4739."""

    def __init__(
        self,
        software: str = "SDRME_SDR",
        host: str = PSK_HOST,
        port: int = PSK_PORT,
        send_fn: Callable[[bytes, str, int], None] | None = None,
    ):
        self.software = software
        self.host = host
        self.port = port
        self._send_fn = send_fn

        self.enabled = False
        self.de_call = ""
        self.de_grid = ""
        self.antenna = ""
        self.ready_reason: str | None = station_ready_reason("", "")

        self._lock = threading.Lock()
        self._obs_domain_id = random.randint(1, 0xFFFFFFFF)
        self._seq = 0
        self._templates_left = 3
        self._last_template_at = 0.0
        self._sock: socket.socket | None = None
        self._addr: tuple[str, int] | None = None
        self._addr_resolved_at = 0.0

        self._queue: list[PskSpot] = []
        self._dedup: dict[tuple[str, int, str], tuple[float, bool]] = {}
        self._next_flush_at: float | None = None
        self._sending = False

        self.spots_sent = 0
        self.packets_sent = 0
        self.errors = 0
        self.last_sent_at: float | None = None
        self.last_error: str | None = None

    def configure(
        self,
        enabled: bool,
        de_call: str,
        de_grid: str,
        antenna: str = "",
        software: str | None = None,
    ) -> None:
        call = clean_callsign(de_call)
        grid = clean_grid(de_grid)
        ant = (antenna or "").strip()[:64]
        with self._lock:
            changed_rx = (call != self.de_call) or (grid != self.de_grid) or (ant != self.antenna)
            self.enabled = bool(enabled)
            self.de_call = call
            self.de_grid = grid
            self.antenna = ant
            if software:
                self.software = software
            self.ready_reason = station_ready_reason(call, grid)
            if changed_rx:
                self._templates_left = 3
            if not self.enabled:
                self._queue.clear()
                self._next_flush_at = None

    def add_decode_result(self, result: dict, now: float | None = None) -> int:
        """Queue reportable spots from one decoded period. Returns count of spots queued."""
        t_now = time.time() if now is None else float(now)
        if result.get("offAir") or result.get("manual"):
            return 0
        mode = str(result.get("mode") or "").upper()
        if not mode:
            return 0
        dial_hz = int(result.get("dialHz") or 0)
        period_start = int(round(float(result.get("periodStart") or t_now)))
        decodes = result.get("decodes") or []
        if not decodes:
            return 0

        queued_now = 0
        with self._lock:
            if not self.enabled or self.ready_reason is not None:
                return 0
            # Prune expired dedup entries
            cutoff = t_now - DEDUP_WINDOW_S
            self._dedup = {k: v for k, v in self._dedup.items() if v[0] >= cutoff}

            for d in decodes:
                extracted = extract_call_and_grid(mode, str(d.get("message") or ""))
                if not extracted:
                    continue
                call, grid = extracted
                if call == self.de_call:
                    continue
                freq_hz = int(d.get("freqHz") or (dial_hz + int(round(float(d.get("freq") or 0)))))
                if freq_hz <= 0 or freq_hz > 0xFFFFFFFF:
                    continue
                key = (call, freq_hz // 100_000, mode)
                prev = self._dedup.get(key)
                if prev is not None:
                    # Allow upgrading a previously grid-less spot if we now decoded the sender's locator
                    if prev[1] or not grid:
                        continue
                self._dedup[key] = (t_now, bool(grid))
                spot = PskSpot(
                    call=call,
                    grid=grid,
                    freq_hz=freq_hz,
                    snr=int(round(float(d.get("snr") or 0))),
                    mode=mode,
                    flow_start_s=period_start,
                )
                self._queue.append(spot)
                queued_now += 1

            if queued_now > 0 and self._next_flush_at is None:
                delay = (
                    random.uniform(*FIRST_FLUSH_RANGE_S)
                    if self.packets_sent == 0
                    else random.uniform(*BATCH_FLUSH_RANGE_S)
                )
                self._next_flush_at = t_now + delay

        return queued_now

    def tick(self, now: float | None = None) -> bool:
        """Trigger a flush when the batch timer expires or the queue is full."""
        t_now = time.time() if now is None else float(now)
        with self._lock:
            if not self.enabled or self.ready_reason is not None or not self._queue or self._sending:
                return False
            due = (
                len(self._queue) >= MAX_BATCH_SPOTS
                or (self._next_flush_at is not None and t_now >= self._next_flush_at)
            )
            if not due:
                return False
        self.flush(now=t_now, blocking=self._send_fn is not None)
        return True

    def flush(self, now: float | None = None, blocking: bool = False) -> None:
        t_now = time.time() if now is None else float(now)
        with self._lock:
            if not self.enabled or self.ready_reason is not None or not self._queue or self._sending:
                return
            spots = list(self._queue)
            self._queue.clear()
            self._next_flush_at = None
            self._sending = True
            rx_call, rx_grid, antenna, software = self.de_call, self.de_grid, self.antenna, self.software
            need_tpl = self._templates_left > 0 or (t_now - self._last_template_at >= TEMPLATE_REFRESH_S)
            seq_start = self._seq
            obs_id = self._obs_domain_id

        def _work() -> None:
            try:
                packets, next_seq = build_pskreporter_packets(
                    spots=spots,
                    rx_call=rx_call,
                    rx_grid=rx_grid,
                    software=software,
                    antenna=antenna,
                    export_time_s=int(t_now),
                    seq_start=seq_start,
                    obs_domain_id=obs_id,
                    send_templates=need_tpl,
                )
                for pkt in packets:
                    self._send_udp(pkt, t_now)
                with self._lock:
                    self._seq = next_seq
                    self.spots_sent += len(spots)
                    self.packets_sent += len(packets)
                    self.last_sent_at = t_now
                    self.last_error = None
                    if need_tpl:
                        self._templates_left = max(0, self._templates_left - len(packets))
                        self._last_template_at = t_now
            except Exception as e:  # noqa: BLE001
                with self._lock:
                    self.errors += 1
                    self.last_error = str(e)
            finally:
                with self._lock:
                    self._sending = False

        if blocking:
            _work()
        else:
            threading.Thread(target=_work, daemon=True, name="pskreporter").start()

    def _send_udp(self, data: bytes, now: float) -> None:
        if self._send_fn is not None:
            self._send_fn(data, self.host, self.port)
            return
        # Re-resolve DNS at most every 30 minutes
        if self._addr is None or (now - self._addr_resolved_at) > 1800.0:
            infos = socket.getaddrinfo(self.host, self.port, socket.AF_INET, socket.SOCK_DGRAM)
            if not infos:
                raise OSError(f"cannot resolve {self.host}")
            self._addr = (infos[0][4][0], self.port)
            self._addr_resolved_at = now
        if self._sock is None:
            self._sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sock.sendto(data, self._addr)

    def close(self) -> None:
        self.flush(blocking=True)
        with self._lock:
            if self._sock is not None:
                try:
                    self._sock.close()
                except OSError:
                    pass
                self._sock = None

    def status(self) -> dict:
        with self._lock:
            return {
                "enabled": self.enabled,
                "ready": bool(self.enabled and self.ready_reason is None),
                "readyReason": self.ready_reason if self.enabled else None,
                "queued": len(self._queue),
                "sent": self.spots_sent,
                "packets": self.packets_sent,
                "errors": self.errors,
                "lastSentAt": self.last_sent_at,
                "lastError": self.last_error,
            }


# ---------- WSPRnet HTTP reporter ----------
@dataclass(frozen=True)
class WsprSpot:
    period_start_s: int
    dial_hz: int
    freq_hz: int
    snr: int
    dt: float
    drift: int
    call: str
    grid: str
    dbm: int
    mode_code: int


def build_wsprnet_params(spot: WsprSpot, rx_call: str, rx_grid: str, software: str) -> dict[str, str]:
    utc = _dt.datetime.fromtimestamp(spot.period_start_s, tz=_dt.timezone.utc)
    return {
        "function": "wspr",
        "rcall": rx_call,
        "rgrid": rx_grid,
        "rqrg": f"{spot.dial_hz / 1e6:.6f}",
        "date": utc.strftime("%y%m%d"),
        "time": utc.strftime("%H%M"),
        "sig": str(int(round(spot.snr))),
        "dt": f"{spot.dt:.1f}",
        "drift": str(int(round(spot.drift))),
        "tqrg": f"{spot.freq_hz / 1e6:.6f}",
        "tcall": spot.call,
        "tgrid": spot.grid,
        "dbm": str(int(spot.dbm)),
        "version": software,
        "mode": str(int(spot.mode_code)),
    }


def build_wsprnet_url(spot: WsprSpot, rx_call: str, rx_grid: str, software: str, base_url: str = WSPRNET_URL) -> str:
    params = build_wsprnet_params(spot, rx_call, rx_grid, software)
    return f"{base_url}?{urllib.parse.urlencode(params)}"


class WsprnetClient:
    """Asynchronous HTTP reporter for WSPR and FST4W decodes to wsprnet.org/post."""

    def __init__(
        self,
        software: str = "SDRME_SDR",
        base_url: str = WSPRNET_URL,
        http_get_fn: Callable[[str], None] | None = None,
    ):
        self.software = software
        self.base_url = base_url
        self._http_get_fn = http_get_fn

        self.enabled = False
        self.de_call = ""
        self.de_grid = ""
        self.ready_reason: str | None = station_ready_reason("", "")

        self._lock = threading.Lock()
        self._queue: list[WsprSpot] = []
        self._seen: dict[tuple[int, str, int], float] = {}
        self._sending = False

        self.spots_sent = 0
        self.errors = 0
        self.last_sent_at: float | None = None
        self.last_error: str | None = None

    def configure(self, enabled: bool, de_call: str, de_grid: str, software: str | None = None) -> None:
        call = clean_callsign(de_call)
        grid = clean_grid(de_grid)
        with self._lock:
            self.enabled = bool(enabled)
            self.de_call = call
            self.de_grid = grid
            if software:
                self.software = software
            self.ready_reason = station_ready_reason(call, grid)
            if not self.enabled:
                self._queue.clear()

    def add_decode_result(self, result: dict, now: float | None = None) -> int:
        """Queue live WSPR or FST4W decodes for upload. Returns count queued."""
        t_now = time.time() if now is None else float(now)
        if result.get("offAir") or result.get("manual"):
            return 0
        mode = str(result.get("mode") or "").upper()
        tr_period = float(result.get("trPeriod") or 120.0)
        mode_code = wsprnet_mode_code(mode, tr_period)
        if mode_code is None:
            return 0
        dial_hz = int(result.get("dialHz") or 0)
        period_start = int(round(float(result.get("periodStart") or t_now)))
        decodes = result.get("decodes") or []
        if not decodes or dial_hz <= 0:
            return 0

        queued_now = 0
        with self._lock:
            if not self.enabled or self.ready_reason is not None:
                return 0
            # Prune dedup entries older than 1 hour
            cutoff = t_now - 3600.0
            self._seen = {k: v for k, v in self._seen.items() if v >= cutoff}
            period_min = period_start // 60

            for d in decodes:
                parts = engines.split_wspr_message(str(d.get("message") or ""))
                if not parts:
                    continue
                call, grid, dbm = parts[0].strip().upper(), parts[1].strip().upper(), parts[2]
                if not is_valid_callsign(call) or call == self.de_call:
                    continue
                valid_grid = grid if is_valid_grid(grid) else ""
                freq_hz = int(d.get("freqHz") or (dial_hz + int(round(float(d.get("freq") or 0)))))
                if freq_hz <= 0:
                    continue
                key = (period_min, call, freq_hz // 100)
                if key in self._seen:
                    continue
                self._seen[key] = t_now
                self._queue.append(
                    WsprSpot(
                        period_start_s=period_start,
                        dial_hz=dial_hz,
                        freq_hz=freq_hz,
                        snr=int(round(float(d.get("snr") or 0))),
                        dt=float(d.get("dt") or 0.0),
                        drift=int(round(float(d.get("drift") or 0))),
                        call=call,
                        grid=valid_grid,
                        dbm=int(dbm),
                        mode_code=mode_code,
                    )
                )
                queued_now += 1

        if queued_now > 0:
            self.flush(blocking=self._http_get_fn is not None)
        return queued_now

    def flush(self, blocking: bool = False) -> None:
        with self._lock:
            if not self.enabled or self.ready_reason is not None or not self._queue or self._sending:
                return
            self._sending = True

        def _work() -> None:
            try:
                while True:
                    with self._lock:
                        if not self.enabled or self.ready_reason is not None or not self._queue:
                            break
                        spot = self._queue.pop(0)
                        rx_call, rx_grid, software = self.de_call, self.de_grid, self.software
                    url = build_wsprnet_url(spot, rx_call, rx_grid, software, self.base_url)
                    try:
                        self._http_get(url)
                        with self._lock:
                            self.spots_sent += 1
                            self.last_sent_at = time.time()
                            self.last_error = None
                    except Exception as e:  # noqa: BLE001
                        with self._lock:
                            self.errors += 1
                            self.last_error = str(e)
            finally:
                with self._lock:
                    self._sending = False

        if blocking:
            _work()
        else:
            threading.Thread(target=_work, daemon=True, name="wsprnet").start()

    def _http_get(self, url: str) -> None:
        if self._http_get_fn is not None:
            self._http_get_fn(url)
            return
        req = urllib.request.Request(
            url,
            method="GET",
            headers={"User-Agent": self.software.replace(" ", "/")},
        )
        with urllib.request.urlopen(req, timeout=WSPRNET_TIMEOUT_S) as resp:
            if resp.status >= 400:
                raise OSError(f"HTTP {resp.status}")
            resp.read(256)

    def status(self) -> dict:
        with self._lock:
            return {
                "enabled": self.enabled,
                "ready": bool(self.enabled and self.ready_reason is None),
                "readyReason": self.ready_reason if self.enabled else None,
                "queued": len(self._queue),
                "sent": self.spots_sent,
                "errors": self.errors,
                "lastSentAt": self.last_sent_at,
                "lastError": self.last_error,
            }
