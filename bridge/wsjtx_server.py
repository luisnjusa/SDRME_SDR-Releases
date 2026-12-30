#!/usr/bin/env python3
"""
SDRME_SDR WSJT-X digital modes decoder (v0.2.81-alpha), receive only: FT8, FT4, JT65, JT9, JT4, Q65, FST4, FST4W and
WSPR, plus the WSJT-X UDP link for GridTracker 2 (and JTAlert, etc.).

Changelog (UTC):
- 2026-12-17T01:45:00Z: Created. Runs in its own low-priority process, next to the RSP1A bridge but never inside it
  (like freedv_server.py), so a decode never takes a core from the bridge's DSP thread and the receiver audio stays
  glitch-free. The web app demodulates USB on the WSJT-X dial frequency as usual, resamples the audio to 12 kHz and
  streams it here with the UTC time of each block; this process cuts the audio into the mode's T/R periods (on the
  UTC clock, like WSJT-X), decodes each period after it ends (built-in ft8_lib for FT8 / FT4; WSJT-X's own jt9 /
  wsprd programs when a WSJT-X installation is found) and sends the decodes back to the web app and, as WSJT-X UDP
  messages, to GridTracker 2 on 127.0.0.1:2237 (host, port, multicast configurable).
- 2026-12-18T19:35:00Z: v0.2.86-alpha: added opt-in spot reporting to PSK Reporter (IPFIX/UDP) and WSPRnet (HTTP GET
  for WSPR & FST4W) via bridge/wsjtx/spot_reporters.py; live decodes only (off-air I/Q WAV playback is never uploaded).

Run by the local server (server.ts: POST /api/wsjtx/start) as:
    python bridge/wsjtx_server.py --host 127.0.0.1 --port 8768
(the desktop app runs `sdrme-bridge.exe wsjtx-server --port 8768`). Other commands (PowerShell, repo folder):
    python bridge/wsjtx_server.py --check                   # engines found (built-in FT8/FT4, WSJT-X jt9 / wsprd)
    python bridge/wsjtx_server.py --file 261217_001500.wav --mode FT8 [--engine ftx|jt9]   # decode one period WAV
    python bridge/wsjtx_server.py --udp-test [--udp-host 127.0.0.1 --udp-port 2237]
                                                           # send a heartbeat, status and two decodes to GridTracker

WebSocket protocol (ws://127.0.0.1:8768, one receiver per connection):
    client -> server  text   {"type":"config", mode, trPeriod, submode, depth, engine, wsjtxPath, rxDf, tolerance,
                              fLow, fHigh, dialHz, monitor, offAir, deCall, deGrid, udp:{enabled,host,port,multicast,
                              ttl,id}, ntpServer}   (any subset; the first one sets everything)
    client -> server  binary float64 LE UTC time (s since 1970) of the first sample + int16 LE mono 12000 Hz audio
    client -> server  text   {"type":"decodeNow"}  decode the last complete period again (WSJT-X's Decode button)
                             {"type":"erase"}      forget the decodes (and send Clear to GridTracker)
    server -> client  text   {"type":"hello", engines}, {"type":"status", ...} every 0.5 s,
                             {"type":"decodes", periodStart, utc, mode, dialHz, engine, decodes:[...]}, {"type":"error"}
"""
from __future__ import annotations

import argparse
import asyncio
import concurrent.futures
import datetime as _dt
import json
import math
import os
import socket
import struct
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "wsjtx"))

import numpy as np  # noqa: E402

import ftx_lib  # noqa: E402
import spot_reporters as reporters  # noqa: E402
import wsjtx_engines as engines  # noqa: E402
import wsjtx_udp as udp  # noqa: E402

VERSION = "0.2.89-alpha"
SAMPLE_RATE = engines.SAMPLE_RATE
STATUS_PERIOD_S = 0.5
ALLOWED_ORIGIN_HOSTS = ("localhost", "127.0.0.1", "[::1]")
NTP_SERVERS = ("pool.ntp.org", "time.windows.com", "time.google.com")
NTP_INTERVAL_S = 600.0
NTP_RETRY_S = 60.0      # after a check without a result
NTP_CONFIRM_S = 0.3     # from this offset on a second server is asked
NTP_AGREE_S = 0.25
CLOCK_STEP_S = 0.1
MIN_COVERAGE = 0.6        # a period with less audio than this (fraction) is not decoded
MAX_REPLAY = 500          # decodes kept for GridTracker's Replay request


def lower_process_priority() -> None:
    try:
        if sys.platform == "win32":
            import ctypes

            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
        else:
            os.nice(10)
    except Exception:  # noqa: BLE001
        pass


# ---------- PC clock check (SNTP) ----------
class ClockCheck:
    """Measures the PC clock offset against NTP servers every 10 minutes (FT8 needs the clock within ~1 s). It never sets
    the PC clock; the app corrects its own time with the result."""

    def __init__(self):
        self.offset_s: float | None = None
        self.server: str | None = None
        self.checked_at: float | None = None  # time.monotonic()
        self.error: str | None = None
        self.checks = 0
        self.servers = list(NTP_SERVERS)
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._pc_minus_mono: float | None = None  # when the offset was measured

    @staticmethod
    def query(server: str, timeout: float = 2.0) -> float:
        pkt = b"\x1b" + 47 * b"\0"
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(timeout)
            t0 = time.time()
            s.sendto(pkt, (server, 123))
            data, _ = s.recvfrom(512)
            t3 = time.time()
        if len(data) < 48 or data[0] & 7 != 4:
            raise OSError("not an NTP reply")
        if data[0] >> 6 == 3 or not 1 <= data[1] <= 15:
            raise OSError("the server has no valid time")

        def ts(off):
            sec, frac = struct.unpack(">II", data[off:off + 8])
            return sec - 2208988800 + frac / 2 ** 32

        t1, t2 = ts(32), ts(40)
        if t1 <= 0 or t2 <= 0:
            raise OSError("bad NTP reply")
        return ((t1 - t0) + (t2 - t3)) / 2.0

    def set_server(self, server: str | None) -> None:
        servers = [server.strip()] if server and server.strip() else []
        new = servers + [s for s in NTP_SERVERS if s not in servers]
        if new != self.servers:
            self.servers = new
            self.checked_at = None  # check again soon

    def run_once(self) -> None:
        errors = []
        results: list[tuple[float, str]] = []
        found = None
        for srv in self.servers:
            try:
                off = self.query(srv)
            except (OSError, ValueError) as e:  # ValueError: not a usable host name
                errors.append(f"{srv}: {e}")
                continue
            if abs(off) < NTP_CONFIRM_S:
                found = (off, srv)
                break
            # the PC clock looks wrong: another server must agree before the time is corrected
            if any(abs(off - o) < NTP_AGREE_S for o, _ in results):
                found = next((o, n) for o, n in results if abs(off - o) < NTP_AGREE_S)
                break
            results.append((off, srv))
        if found is None and len(results) == 1:
            found = results[0]  # the only one that answered
        with self._lock:
            self.checked_at = time.monotonic()
            self.checks += 1
            if found:
                self.offset_s, self.server = found
                self.error = None
                self._pc_minus_mono = time.time() - time.monotonic()
            elif results:
                self.offset_s = None
                self.error = "the time servers do not agree"
            else:
                self.error = "; ".join(errors) or "no NTP server answered"

    def _checking(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def check_now(self) -> None:
        if not self._checking():
            self._thread = threading.Thread(target=self.run_once, daemon=True, name="ntp")
            self._thread.start()

    def maybe_start(self) -> None:
        if self._checking():
            return
        with self._lock:
            # somebody set the PC clock (or the PC slept): the old result no longer fits
            if self.offset_s is not None and abs(time.time() - time.monotonic() - self._pc_minus_mono) > CLOCK_STEP_S:
                self.offset_s = None
                self.checked_at = None
            wait = NTP_RETRY_S if self.offset_s is None else NTP_INTERVAL_S
            due = self.checked_at is None or time.monotonic() - self.checked_at > wait
        if due:
            self.check_now()

    def status(self) -> dict:
        with self._lock:
            return {
                "offsetMs": None if self.offset_s is None else round(self.offset_s * 1000),
                "server": self.server,
                "ageS": None if self.checked_at is None else round(time.monotonic() - self.checked_at),
                "error": self.error,
                "checking": self._checking(),
                "checks": self.checks,
            }


CLOCK = ClockCheck()


# ---------- GridTracker link (one per process; shared by all receivers) ----------
class GridTrackerLink:
    def __init__(self):
        self.client_id = "SDRME_SDR"
        self.link = udp.UdpLink(on_request=self._on_request)
        self.replay_store: list[bytes] = []
        self.status_args: dict = {}
        self.last_heartbeat = 0.0
        self.last_status_key = None
        self.sessions: set = set()
        self._lock = threading.Lock()

    def configure(self, cfg: dict) -> None:
        cid = str(cfg.get("id") or "SDRME_SDR").strip()[:40] or "SDRME_SDR"
        if cid != self.client_id and self.link.enabled:
            self.link.send(udp.close(self.client_id))
        self.client_id = cid
        was = self.link.enabled
        self.link.configure(bool(cfg.get("enabled", True)), str(cfg.get("host") or "127.0.0.1"),
                            int(cfg.get("port") or 2237), bool(cfg.get("multicast", False)), int(cfg.get("ttl") or 1))
        if self.link.enabled and not was:
            self.last_heartbeat = 0.0
            self.last_status_key = None

    def _on_request(self, kind: str) -> None:
        if kind == "replay":
            with self._lock:
                items = list(self.replay_store)
            for b in items:
                self.link.send(b)
            if self.status_args:
                self.link.send(udp.status(self.client_id, **self.status_args))
        elif kind == "clear":
            with self._lock:
                self.replay_store.clear()

    def tick(self, now: float) -> None:
        if not self.link.enabled:
            return
        if now - self.last_heartbeat >= udp.HEARTBEAT_S:
            self.last_heartbeat = now
            self.link.send(udp.heartbeat(self.client_id, f"SDRME_SDR {VERSION}", "receive-only"))
            if self.status_args:  # WSJT-X repeats its status often enough for late starters; so do we
                self.link.send(udp.status(self.client_id, **self.status_args))

    def send_status(self, args: dict, force: bool = False) -> None:
        self.status_args = args
        key = json.dumps(args, sort_keys=True)
        if force or key != self.last_status_key:
            self.last_status_key = key
            self.link.send(udp.status(self.client_id, **args))

    def send_decode(self, data: bytes, replay_copy: bytes) -> None:
        self.link.send(data)
        with self._lock:
            self.replay_store.append(replay_copy)
            if len(self.replay_store) > MAX_REPLAY:
                del self.replay_store[: len(self.replay_store) - MAX_REPLAY]

    def erase(self) -> None:
        with self._lock:
            self.replay_store.clear()
        self.link.send(udp.clear(self.client_id))

    def bye(self) -> None:
        if self.link.enabled:
            self.link.send(udp.close(self.client_id))


GT = GridTrackerLink()
PSK = reporters.PskReporterClient(software=f"SDRME_SDR {VERSION}")
WSPRNET = reporters.WsprnetClient(software=f"SDRME_SDR {VERSION}")


# ---------- audio ring on the UTC time line ----------
class AudioRing:
    """12 kHz samples indexed by absolute sample number (UTC seconds * 12000). Gaps read as zeros."""

    def __init__(self, seconds: float):
        self.n = int(seconds * SAMPLE_RATE)
        self.buf = np.zeros(self.n, dtype=np.int16)
        self.have = np.zeros(self.n, dtype=bool)
        self.hi: int | None = None     # one past the newest sample written
        self.last_sq = 0.0

    def resize(self, seconds: float) -> None:
        n = int(seconds * SAMPLE_RATE)
        if n != self.n:
            self.__init__(seconds)

    def write(self, start_index: int, samples: np.ndarray) -> None:
        m = len(samples)
        if m == 0:
            return
        if self.hi is not None and (start_index + m < self.hi - self.n or start_index > self.hi + self.n):
            self.hi = None  # jumped far (file seek, clock change): forget everything
            self.have[:] = False
        if self.hi is not None and start_index < self.hi - 2 * SAMPLE_RATE:
            # moved back in time by more than 2 s (I/Q file looped or rewound): start over
            self.have[:] = False
            self.hi = None
        if self.hi is not None and start_index > self.hi:
            self._clear_range(self.hi, start_index)  # a gap: zeros
        if m > self.n:
            samples = samples[-self.n:]
            start_index += m - self.n
            m = self.n
        pos = start_index % self.n
        first = min(m, self.n - pos)
        self.buf[pos:pos + first] = samples[:first]
        self.have[pos:pos + first] = True
        if first < m:
            self.buf[: m - first] = samples[first:]
            self.have[: m - first] = True
        end = start_index + m
        self.hi = end if self.hi is None else max(self.hi, end)
        x = samples.astype(np.float64)
        self.last_sq = float(np.mean(x * x))

    def _clear_range(self, a: int, b: int) -> None:
        if b - a >= self.n:
            self.have[:] = False
            return
        for lo, hi in self._spans(a, b):
            self.have[lo:hi] = False
            self.buf[lo:hi] = 0

    def _spans(self, a: int, b: int):
        pa, pb = a % self.n, b % self.n
        if b - a <= 0:
            return []
        if pa < pb:
            return [(pa, pb)]
        return [(pa, self.n), (0, pb)]

    def read(self, a: int, b: int) -> tuple[np.ndarray, float]:
        """Samples [a, b) and the fraction that was really received."""
        out = np.zeros(b - a, dtype=np.int16)
        if self.hi is None or b - a > self.n or a < self.hi - self.n:
            return out, 0.0
        got = np.zeros(b - a, dtype=bool)
        o = 0
        for lo, hi in self._spans(a, b):
            out[o:o + hi - lo] = self.buf[lo:hi]
            got[o:o + hi - lo] = self.have[lo:hi]
            o += hi - lo
        valid_to = max(0, min(b, self.hi) - a)
        got[valid_to:] = False
        out[valid_to:] = 0
        out[~got] = 0
        return out, float(np.mean(got)) if len(got) else 0.0


def utc_label(t: float, period: float) -> str:
    d = _dt.datetime.fromtimestamp(t, tz=_dt.timezone.utc)
    return d.strftime("%H%M%S" if period < 60 else "%H%M")


def ms_since_midnight(t: float) -> int:
    return int(round((t % 86400.0) * 1000))


# ---------- one receiver ----------
DEFAULTS = {
    "mode": "FT8", "trPeriod": None, "submode": "A", "depth": 2, "engine": "auto", "wsjtxPath": "",
    "rxDf": 1500, "tolerance": 50, "fLow": 200, "fHigh": 3000, "dialHz": 14074000, "monitor": True,
    "offAir": False, "deCall": "", "deGrid": "", "ntpServer": "",
    "udp": {"enabled": True, "host": "127.0.0.1", "port": 2237, "multicast": False, "ttl": 1, "id": "SDRME_SDR"},
    "pskReporter": {"enabled": False, "antenna": ""},
    "wsprnet": {"enabled": False},
}


class Session:
    def __init__(self):
        self.cfg = json.loads(json.dumps(DEFAULTS))
        self.ring = AudioRing(30.0)
        self.runner = engines.Jt9Runner()
        self.found = engines.find_wsjtx(None)
        self.decoded_periods: dict[float, bool] = {}
        self.busy = False
        self.busy_period: float | None = None
        self.last_decode: dict | None = None
        self.last_error: str | None = None
        self.blocks = 0
        self.decode_cpu_s = 0.0
        self.last_engine: str | None = None
        self.newest_t: float | None = None
        self.period_counts: list[int] = []
        self.apply({})

    # --- configuration ---
    def apply(self, patch: dict) -> None:
        for k, v in patch.items():
            if k in ("udp", "pskReporter", "wsprnet") and isinstance(v, dict):
                self.cfg[k].update(v)
            elif k in DEFAULTS:
                self.cfg[k] = v
        info = engines.mode_info(self.cfg["mode"])
        self.cfg["mode"] = info.name
        tp = self.cfg.get("trPeriod")
        if not tp or float(tp) not in info.periods:
            self.cfg["trPeriod"] = info.periods[0]
        else:
            self.cfg["trPeriod"] = float(tp)
        if info.submodes and str(self.cfg.get("submode") or "")[:1].upper() not in info.submodes:
            self.cfg["submode"] = info.submodes[0]
        self.ring.resize(self.cfg["trPeriod"] * 2 + 20)
        if "wsjtxPath" in patch or not self.found["jt9"]:
            self.found = engines.find_wsjtx(self.cfg.get("wsjtxPath") or None)
        GT.configure(self.cfg["udp"])
        de_call = str(self.cfg.get("deCall") or "")
        de_grid = str(self.cfg.get("deGrid") or "")
        psk_cfg = self.cfg["pskReporter"]
        wspr_cfg = self.cfg["wsprnet"]
        PSK.configure(bool(psk_cfg.get("enabled", False)), de_call, de_grid, str(psk_cfg.get("antenna") or ""),
                      software=f"SDRME_SDR {VERSION}")
        WSPRNET.configure(bool(wspr_cfg.get("enabled", False)), de_call, de_grid, software=f"SDRME_SDR {VERSION}")
        CLOCK.set_server(self.cfg.get("ntpServer"))
        if {"mode", "trPeriod"} & set(patch):
            self.decoded_periods.clear()

    def engine_for(self) -> str:
        info = engines.mode_info(self.cfg["mode"])
        want = (self.cfg.get("engine") or "auto").lower()
        if info.wspr:
            return "wsprd" if self.found["wsprd"] else "none"
        if info.ftx and (want == "ftx" or (want == "auto" and not self.found["jt9"])):
            return "ftx"
        if info.jt9_flag and self.found["jt9"]:
            return "jt9"
        if info.ftx:
            return "ftx"
        return "none"

    def wsjtx_status(self) -> dict:
        return {"jt9": self.found["jt9"], "wsprd": self.found["wsprd"], "dir": self.found["dir"]}

    # --- audio ---
    def add_audio(self, t0: float, samples: np.ndarray) -> None:
        self.blocks += 1
        idx = int(round(t0 * SAMPLE_RATE))
        self.ring.write(idx, samples)
        t_end = t0 + len(samples) / SAMPLE_RATE
        if self.newest_t is not None and t_end < self.newest_t - 2.0:
            self.decoded_periods.clear()  # time went backwards (I/Q file rewound)
        self.newest_t = t_end

    def due_period(self) -> float | None:
        """Start time of a period that has ended and was not decoded yet."""
        if self.newest_t is None or not self.cfg.get("monitor", True):
            return None
        tp = self.cfg["trPeriod"]
        last_start = math.floor((self.newest_t - engines.DECODE_DELAY_S) / tp) * tp - tp
        if last_start in self.decoded_periods:
            return None
        # forget old entries
        for k in [k for k in self.decoded_periods if k < last_start - 10 * tp]:
            del self.decoded_periods[k]
        return last_start

    def last_complete_period(self) -> float | None:
        if self.newest_t is None:
            return None
        tp = self.cfg["trPeriod"]
        return math.floor((self.newest_t - engines.DECODE_DELAY_S) / tp) * tp - tp

    # --- decoding (worker thread) ---
    def decode_period(self, start: float, manual: bool = False) -> dict:
        cfg = dict(self.cfg)
        tp = cfg["trPeriod"]
        a = int(round(start * SAMPLE_RATE))
        b = a + int(round(tp * SAMPLE_RATE))
        samples, coverage = self.ring.read(a, b)
        result = {"type": "decodes", "periodStart": start, "trPeriod": tp, "utc": utc_label(start, tp),
                  "mode": cfg["mode"], "submode": cfg.get("submode"), "dialHz": int(cfg.get("dialHz") or 0),
                  "coverage": round(coverage, 2), "manual": manual, "decodes": [], "engine": None, "error": None,
                  "offAir": bool(cfg.get("offAir"))}
        if coverage < MIN_COVERAGE:
            result["error"] = f"only {coverage * 100:.0f} % of the period was received"
            return result
        engine = self.engine_for()
        result["engine"] = engine
        self.last_engine = engine
        info = engines.mode_info(cfg["mode"])
        t0 = time.perf_counter()
        x = samples.astype(np.float32)
        try:
            if engine == "ftx":
                res = engines.decode_ftx(cfg["mode"], x, depth=int(cfg["depth"]), f_low=int(cfg["fLow"]),
                                         f_high=int(cfg["fHigh"]))
            elif engine == "jt9":
                res = self.runner.decode(self.found["jt9"], cfg["mode"], x, start, tp, submode=cfg.get("submode") or "A",
                                         depth=int(cfg["depth"]), rx_df=int(cfg["rxDf"]),
                                         tolerance=int(cfg["tolerance"]), f_low=int(cfg["fLow"]),
                                         f_high=int(cfg["fHigh"]))
            elif engine == "wsprd":
                raw = self.runner.decode_wspr(self.found["wsprd"], x, start, int(cfg["dialHz"]), int(cfg["depth"]))
                res = []
                for d in raw:
                    freq_hz = int(round(d["freqMHz"] * 1e6))
                    res.append({"snr": d["snr"], "dt": d["dt"], "freq": freq_hz - int(cfg["dialHz"]), "char": "",
                                "message": d["message"], "annotation": "", "lowConfidence": False,
                                "drift": d["drift"], "freqHz": freq_hz})
            else:
                what = "WSJT-X's wsprd" if info.wspr else "WSJT-X's jt9"
                result["error"] = f"{cfg['mode']} needs {what}: install WSJT-X or set its folder in the panel's settings"
                return result
        except Exception as e:  # noqa: BLE001
            result["error"] = f"{engine}: {e}"
            self.last_error = result["error"]
            return result
        finally:
            self.decode_cpu_s = time.perf_counter() - t0
        for d in res:
            d["mode"] = cfg["mode"]
            if not d.get("char"):
                d["char"] = info.char
        result["decodes"] = res
        result["cpuS"] = round(self.decode_cpu_s, 2)
        self.last_error = None
        self.period_counts = (self.period_counts + [len(res)])[-20:]
        return result

    def udp_status_args(self, decoding: bool) -> dict:
        c = self.cfg
        info = engines.mode_info(c["mode"])
        return {
            "dial_hz": int(c.get("dialHz") or 0), "mode": c["mode"], "tx_mode": c["mode"], "decoding": decoding,
            "rx_df": int(c.get("rxDf") or 1500), "tx_df": int(c.get("rxDf") or 1500),
            "de_call": (c.get("deCall") or "").upper(), "de_grid": (c.get("deGrid") or "").upper(),
            "sub_mode": (c.get("submode") or "") if info.submodes else "",
            "freq_tolerance": int(c.get("tolerance") or 50) if c["mode"] in ("Q65", "FST4", "JT65", "JT9", "JT4") else None,
            "tr_period": int(c["trPeriod"]) if c["mode"] in ("Q65", "FST4", "FST4W") else None,
        }

    def status(self) -> dict:
        tp = self.cfg["trPeriod"]
        now = self.newest_t or time.time()
        level = 10 * math.log10(self.ring.last_sq) if self.ring.last_sq > 0 else 0.0
        return {
            "type": "status", "mode": self.cfg["mode"], "trPeriod": tp, "engine": self.engine_for(),
            "wsjtx": self.wsjtx_status(), "monitor": bool(self.cfg.get("monitor", True)),
            "busy": self.busy, "busyPeriod": self.busy_period, "streamTime": self.newest_t,
            "periodPos": None if self.newest_t is None else round(now % tp, 2),
            "levelDb": round(level, 1), "lastError": self.last_error, "decodeCpuS": round(self.decode_cpu_s, 2),
            "clock": CLOCK.status(), "udp": {**GT.link.status_dict(), "id": GT.client_id},
            "pskReporter": PSK.status(), "wsprnet": WSPRNET.status(),
        }

    def close(self) -> None:
        self.runner.cleanup()


def origin_allowed(origin: str | None) -> bool:
    if not origin:
        return True
    try:
        from urllib.parse import urlparse

        host = urlparse(origin).hostname or ""
    except Exception:  # noqa: BLE001
        return False
    return host in ALLOWED_ORIGIN_HOSTS or host == "::1"


def build_udp_decodes(session: Session, result: dict, new: bool = True) -> list[tuple[bytes, bytes]]:
    out = []
    t_ms = ms_since_midnight(result["periodStart"])
    off_air = bool(result.get("offAir"))
    for d in result["decodes"]:
        if result["mode"] in ("WSPR", "FST4W"):
            parts = engines.split_wspr_message(d["message"])
            if parts:
                call, grid, dbm = parts
                freq_hz = d.get("freqHz") or int(result["dialHz"]) + int(d["freq"])
                kw = dict(time_ms=t_ms, snr=d["snr"], dt=d["dt"], freq_hz=freq_hz, drift=int(d.get("drift", 0)),
                          callsign=call, grid=grid, power_dbm=dbm, off_air=off_air)
                out.append((udp.wspr_decode(GT.client_id, new=new, **kw), udp.wspr_decode(GT.client_id, new=False, **kw)))
                continue
        kw = dict(time_ms=t_ms, snr=d["snr"], dt=d["dt"], df_hz=int(d["freq"]), mode_char=d.get("char") or "~",
                  message=d["message"], low_confidence=bool(d.get("lowConfidence")), off_air=off_air)
        out.append((udp.decode(GT.client_id, new=new, **kw), udp.decode(GT.client_id, new=False, **kw)))
    return out


async def handle(ws) -> None:
    headers = getattr(getattr(ws, "request", None), "headers", None) or getattr(ws, "request_headers", {}) or {}
    origin = headers.get("Origin") if hasattr(headers, "get") else None
    if not origin_allowed(origin):
        await ws.close(code=1008, reason="origin not allowed")
        return
    loop = asyncio.get_running_loop()
    worker = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="wsjtx")
    session = Session()
    GT.sessions.add(session)
    closed = asyncio.Event()
    pending: list[tuple[float, bool]] = []
    CLOCK.maybe_start()

    await ws.send(json.dumps({"type": "hello", "version": VERSION, "engines": engines.engines_status(),
                              "modes": {k: {"periods": m.periods, "submodes": m.submodes, "char": m.char,
                                            "ftx": m.ftx, "jt9": bool(m.jt9_flag), "wspr": m.wspr}
                                        for k, m in engines.MODES.items()}}))

    async def run_decode(start: float, manual: bool) -> None:
        session.busy, session.busy_period = True, start
        GT.send_status(session.udp_status_args(True))
        try:
            result = await loop.run_in_executor(worker, session.decode_period, start, manual)
        finally:
            session.busy, session.busy_period = False, None
        GT.send_status(session.udp_status_args(False))
        for data, replay in build_udp_decodes(session, result):
            GT.send_decode(data, replay)
        PSK.add_decode_result(result)
        WSPRNET.add_decode_result(result)
        try:
            await ws.send(json.dumps(result))
        except Exception:  # noqa: BLE001
            pass

    async def scheduler():
        while not closed.is_set():
            await asyncio.sleep(0.1)
            now = time.time()
            GT.tick(now)
            PSK.tick(now)
            CLOCK.maybe_start()
            due = session.due_period()
            if due is not None:
                session.decoded_periods[due] = True
                pending.append((due, False))
            if pending and not session.busy:
                start, manual = pending.pop(0)
                del pending[:-2]  # never let a slow engine build a backlog
                await run_decode(start, manual)

    async def status_loop():
        while not closed.is_set():
            await asyncio.sleep(STATUS_PERIOD_S)
            try:
                await ws.send(json.dumps(session.status()))
            except Exception:  # noqa: BLE001
                return

    tasks = [asyncio.create_task(scheduler()), asyncio.create_task(status_loop())]
    try:
        async for msg in ws:
            if isinstance(msg, (bytes, bytearray)):
                if len(msg) < 10:
                    continue
                t0 = struct.unpack("<d", bytes(msg[:8]))[0]
                body = bytes(msg[8: 8 + (len(msg) - 8) // 2 * 2])
                session.add_audio(t0, np.frombuffer(body, dtype="<i2"))
                continue
            try:
                obj = json.loads(msg)
            except ValueError:
                continue
            kind = obj.get("type")
            if kind == "config":
                patch = {k: v for k, v in obj.items() if k != "type"}
                try:
                    session.apply(patch)
                    GT.send_status(session.udp_status_args(session.busy))
                    await ws.send(json.dumps(session.status()))
                except Exception as e:  # noqa: BLE001
                    await ws.send(json.dumps({"type": "error", "error": str(e)}))
            elif kind == "decodeNow":
                start = session.last_complete_period()
                if start is not None:
                    pending.append((start, True))
            elif kind == "clockCheck":
                CLOCK.check_now()
            elif kind == "erase":
                GT.erase()
            elif kind == "engines":
                await ws.send(json.dumps({"type": "engines", "engines": engines.engines_status(session.cfg.get("wsjtxPath"))}))
    except Exception:  # noqa: BLE001  (connection closed)
        pass
    finally:
        closed.set()
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        GT.sessions.discard(session)
        if not GT.sessions:
            GT.bye()
            PSK.flush()
        await loop.run_in_executor(worker, session.close)
        worker.shutdown(wait=False)


async def serve(host: str, port: int) -> None:
    import websockets

    async with websockets.serve(handle, host, port, max_size=2 ** 22):
        print(f"[wsjtx] listening on ws://{host}:{port}", flush=True)
        await asyncio.Future()


# ---------- command line helpers ----------
def read_wav_12k(path: str) -> np.ndarray:
    import wave

    with wave.open(path, "rb") as w:
        rate, ch, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width != 2:
        raise SystemExit("WAV must be 16-bit PCM")
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64)
    if ch > 1:
        x = x[::ch]
    if rate != SAMPLE_RATE:
        fc = min(0.45, 0.45 * SAMPLE_RATE / rate)
        n = np.arange(-160, 161)
        h = 2 * fc * np.sinc(2 * fc * n) * np.blackman(len(n))
        x = np.convolve(x, h / h.sum(), mode="same")
        t = np.arange(0, len(x) - 1, rate / SAMPLE_RATE)
        x = np.interp(t, np.arange(len(x)), x)
    return x.astype(np.float32)


def decode_file(path: str, mode: str, engine: str, depth: int, dial_hz: int) -> None:
    x = read_wav_12k(path)
    s = Session()
    s.apply({"mode": mode, "engine": engine, "depth": depth, "dialHz": dial_hz, "udp": {"enabled": False}})
    tp = s.cfg["trPeriod"]
    base = 1_800_000_000.0 - (1_800_000_000.0 % tp)  # any period boundary
    s.ring.resize(len(x) / SAMPLE_RATE + tp + 5)
    s.add_audio(base, np.clip(x, -32767, 32767).astype(np.int16))
    results = []
    k = 0
    while (k + 1) * tp <= len(x) / SAMPLE_RATE + 0.01:
        r = s.decode_period(base + k * tp)
        r["utc"] = f"+{k * tp:g}s"
        results.append(r)
        k += 1
    print(json.dumps({"file": path, "mode": s.cfg["mode"], "engine": s.engine_for(), "periods": results}))
    s.close()


def udp_test(host: str, port: int, multicast: bool) -> None:
    GT.configure({"enabled": True, "host": host, "port": port, "multicast": multicast})
    now = time.time()
    GT.tick(now)
    GT.send_status({"dial_hz": 14074000, "mode": "FT8", "tx_mode": "FT8", "decoding": False, "rx_df": 1500,
                    "tx_df": 1500, "de_call": "", "de_grid": "", "sub_mode": "", "freq_tolerance": None,
                    "tr_period": None}, force=True)
    start = now - (now % 15) - 15
    fake = {"periodStart": start, "mode": "FT8", "dialHz": 14074000, "offAir": True, "decodes": [
        {"snr": -12, "dt": 0.2, "freq": 1234, "char": "~", "message": "CQ K1ABC FN42"},
        {"snr": -7, "dt": 0.1, "freq": 1830, "char": "~", "message": "CQ DX PY2XYZ GG66"},
    ]}
    for data, _ in build_udp_decodes(Session.__new__(Session), fake):
        GT.link.send(data)
    print(json.dumps({"sent": GT.link.sent, "to": f"{host}:{port}", "multicast": multicast,
                      "error": GT.link.last_error}))


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="SDRME_SDR WSJT-X digital modes decoder (receive only)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8768)
    ap.add_argument("--check", action="store_true", help="print which decoder engines are found (JSON) and exit")
    ap.add_argument("--wsjtx-path", default="", help="with --check: WSJT-X bin folder (or jt9 file) to try first")
    ap.add_argument("--file", help="decode a WAV (whole T/R periods from its start) and exit (test)")
    ap.add_argument("--mode", default="FT8")
    ap.add_argument("--engine", default="auto", help="auto, ftx (built-in FT8/FT4) or jt9")
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--dial", type=int, default=14074000, help="dial frequency in Hz (WSPR frequencies)")
    ap.add_argument("--udp-test", action="store_true", help="send a heartbeat, status and two decodes and exit")
    ap.add_argument("--udp-host", default="127.0.0.1")
    ap.add_argument("--udp-port", type=int, default=2237)
    ap.add_argument("--multicast", action="store_true")
    args = ap.parse_args(argv)
    if args.check:
        st = engines.engines_status(args.wsjtx_path or None)
        print(json.dumps(st))
        sys.exit(0 if st["ftx"] else 1)
    if args.file:
        decode_file(args.file, args.mode, args.engine, args.depth, args.dial)
        return
    if args.udp_test:
        udp_test(args.udp_host, args.udp_port, args.multicast)
        return
    lower_process_priority()
    try:
        asyncio.run(serve(args.host, args.port))
    except KeyboardInterrupt:
        pass
    finally:
        GT.bye()
        PSK.close()


if __name__ == "__main__":
    main()
