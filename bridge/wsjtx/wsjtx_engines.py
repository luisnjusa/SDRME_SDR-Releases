#!/usr/bin/env python3
"""
Decoder engines and mode table of the WSJT-X digital modes panel (receive only).

Engines:
  ftx    the built-in FT8 / FT4 decoder (libftx = ft8_lib, MIT), always bundled
  jt9    WSJT-X's own decoder program (GPL-3.0): FT8, FT4, JT65, JT9, JT4, Q65, FST4, FST4W. Not bundled: SDRME_SDR
         uses the jt9(.exe) of a WSJT-X (or WSJT-X Improved) installation when it finds one, or the path you set.
  wsprd  WSJT-X's WSPR decoder program (GPL-3.0), from the same installation.
Each period is written as a 12 kHz 16-bit WAV named yymmdd_hhmm[ss].wav in a private temp folder and the program's
stdout is parsed, exactly the way `jt9 file.wav` / `wsprd file.wav` are used from the command line.

Changelog (UTC):
- 2026-12-17T01:30:00Z: Created (v0.2.81-alpha, WSJT-X style digital modes).
"""

from __future__ import annotations

import datetime as _dt
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from dataclasses import dataclass, field

import numpy as np

import ftx_lib

SAMPLE_RATE = 12000


@dataclass(frozen=True)
class ModeInfo:
    name: str
    char: str                    # the mode character of WSJT-X's decode lines and of the UDP Decode message
    periods: tuple[float, ...]   # allowed T/R periods (s); first = default
    submodes: tuple[str, ...] = ()
    jt9_flag: str | None = None  # None: not a jt9 mode
    ftx: bool = False            # the built-in decoder can do it
    wspr: bool = False           # decoded by wsprd
    note: str = ""
    extra: dict = field(default_factory=dict)


MODES: dict[str, ModeInfo] = {
    "FT8": ModeInfo("FT8", "~", (15.0,), jt9_flag="-8", ftx=True),
    "FT4": ModeInfo("FT4", "+", (7.5,), jt9_flag="-5", ftx=True),
    "JT65": ModeInfo("JT65", "#", (60.0,), ("A", "B", "C"), jt9_flag="-6"),
    "JT9": ModeInfo("JT9", "@", (60.0,), jt9_flag="-9"),
    "JT4": ModeInfo("JT4", "$", (60.0,), ("A", "B", "C", "D", "E", "F", "G"), jt9_flag="-4"),
    "Q65": ModeInfo("Q65", ":", (60.0, 15.0, 30.0, 120.0, 300.0), ("A", "B", "C", "D", "E"), jt9_flag="-3"),
    "FST4": ModeInfo("FST4", "`", (60.0, 15.0, 30.0, 120.0, 300.0, 900.0, 1800.0), jt9_flag="-7"),
    "FST4W": ModeInfo("FST4W", "`", (120.0, 300.0, 900.0, 1800.0), jt9_flag="-W"),
    "WSPR": ModeInfo("WSPR", "", (120.0,), wspr=True),
}
# Seconds after the end of a period to wait before decoding (the last audio has to arrive first).
DECODE_DELAY_S = 0.4


def mode_info(name: str) -> ModeInfo:
    m = MODES.get((name or "").upper())
    if m is None:
        raise ValueError(f"unknown mode {name!r}")
    return m


# ---------- finding WSJT-X ----------
def _exe(name: str) -> str:
    return name + (".exe" if os.name == "nt" else "")


def candidate_bin_dirs() -> list[str]:
    dirs: list[str] = []
    if os.name == "nt":
        for root in ("C:\\WSJT", os.environ.get("ProgramFiles", "C:\\Program Files"),
                     os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)"),
                     os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
            if not root:
                continue
            for pat in ("wsjtx*\\bin", "WSJT-X*\\bin", "wsjt-x*\\bin", "WSJT\\wsjtx*\\bin"):
                dirs.extend(sorted(glob.glob(os.path.join(root, pat)), reverse=True))
    else:
        dirs += ["/usr/bin", "/usr/local/bin", "/opt/wsjtx/bin", "/Applications/wsjtx.app/Contents/MacOS"]
    which = shutil.which("jt9")
    if which:
        dirs.insert(0, os.path.dirname(which))
    seen, out = set(), []
    for d in dirs:
        k = os.path.normcase(os.path.abspath(d))
        if k not in seen:
            seen.add(k)
            out.append(d)
    return out


def find_wsjtx(custom_path: str | None = None) -> dict:
    """{'jt9': path|None, 'wsprd': path|None, 'dir': folder|None}. custom_path: a bin folder or the jt9 file."""
    tries = []
    if custom_path:
        p = custom_path.strip().strip('"')
        tries.append(os.path.dirname(p) if os.path.isfile(p) else p)
    tries += candidate_bin_dirs()
    for d in tries:
        jt9 = os.path.join(d, _exe("jt9"))
        if os.path.isfile(jt9):
            wsprd = os.path.join(d, _exe("wsprd"))
            return {"jt9": jt9, "wsprd": wsprd if os.path.isfile(wsprd) else None, "dir": d}
    return {"jt9": None, "wsprd": None, "dir": None}


# ---------- decode lines ----------
# jt9:   "001500 -15  0.3 1800 ~  W9XYZ K1ABC -11            a1"  (60 s modes: "0015 ...")
_JT9_LINE = re.compile(r"^\s*(\d{4,6})\s+(-?\d+)\s+(-?\d+\.\d)\s+(\d+)\s+(\S)(\S?)\s+(.*?)\s*$")
# wsprd: "0010 -22  0.0  14.097120  0  K1ABC FN42 33"
_WSPR_LINE = re.compile(r"^\s*(\d{4})\s+(-?\d+)\s+(-?\d+\.\d+)\s+(\d+\.\d+)\s+(-?\d+)\s+(.*?)\s*$")
_ANNOTATION = re.compile(r"^(.*?\S)\s{2,}((?:[a-z]\d|q\d|\?|\*|f|\d)(?:\s+\S{1,3})?)$")


def parse_jt9_line(line: str) -> dict | None:
    m = _JT9_LINE.match(line)
    if not m:
        return None
    text = m.group(7)
    ann = ""
    a = _ANNOTATION.match(text)
    if a:
        text, ann = a.group(1), a.group(2)
    low_conf = "?" in ann
    return {
        "snr": int(m.group(2)), "dt": float(m.group(3)), "freq": int(m.group(4)), "char": m.group(5),
        "message": " ".join(text.split()), "annotation": ann.strip(), "lowConfidence": low_conf,
    }


def parse_wsprd_line(line: str) -> dict | None:
    m = _WSPR_LINE.match(line)
    if not m:
        return None
    return {"snr": int(m.group(2)), "dt": float(m.group(3)), "freqMHz": float(m.group(4)), "drift": int(m.group(5)),
            "message": " ".join(m.group(6).split())}


def split_wspr_message(msg: str) -> tuple[str, str, int] | None:
    """'K1ABC FN42 33' -> (call, grid, dBm); '<PJ4/K1ABC> FK52UD 37' and 'PJ4/K1ABC 37' too."""
    parts = msg.split()
    try:
        if len(parts) == 3:
            return parts[0].strip("<>"), parts[1], int(parts[2])
        if len(parts) == 2:
            return parts[0].strip("<>"), "", int(parts[1])
    except ValueError:
        return None
    return None


# ---------- runners ----------
def _write_wav(path: str, samples: np.ndarray) -> None:
    x = np.asarray(samples, dtype=np.float64)
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    # jt9 measures SNR itself; a fixed headroom keeps strong signals from clipping
    scale = 0.0 if peak <= 0 else 16000.0 / peak
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(np.clip(x * scale, -32767, 32767).astype("<i2").tobytes())


def _file_stem(period_start_s: float, seconds_field: bool) -> str:
    t = _dt.datetime.fromtimestamp(period_start_s, tz=_dt.timezone.utc)
    return t.strftime("%y%m%d_%H%M%S" if seconds_field else "%y%m%d_%H%M")


def _popen_flags() -> dict:
    if os.name == "nt":
        # no console window; below-normal priority (the receiver's audio always wins)
        return {"creationflags": 0x08000000 | 0x00004000}
    return {"preexec_fn": lambda: os.nice(10)} if hasattr(os, "nice") else {}


class Jt9Runner:
    def __init__(self, workdir: str | None = None):
        self.workdir = workdir or tempfile.mkdtemp(prefix="sdrme-wsjtx-")
        os.makedirs(self.workdir, exist_ok=True)

    def decode(self, exe: str, mode: str, samples: np.ndarray, period_start_s: float, tr_period: float,
               submode: str = "A", depth: int = 2, rx_df: int = 1500, tolerance: int = 50, f_low: int = 200,
               f_high: int = 4000, timeout_s: float = 60.0) -> list[dict]:
        info = mode_info(mode)
        if not info.jt9_flag:
            raise ValueError(f"{mode} is not a jt9 mode")
        stem = _file_stem(period_start_s, tr_period < 60)
        path = os.path.join(self.workdir, stem + ".wav")
        n = int(round(tr_period * SAMPLE_RATE))
        _write_wav(path, samples[:n])
        args = [exe, info.jt9_flag, "-p", str(int(tr_period)), "-d", str(max(1, min(3, depth))),
                "-L", str(f_low), "-H", str(f_high), "-f", str(rx_df), "-F", str(tolerance),
                "-a", self.workdir, "-t", self.workdir]
        if info.submodes:
            args += ["-b", (submode or info.submodes[0])[:1].upper()]
        args.append(path)
        try:
            p = subprocess.run(args, capture_output=True, text=True, timeout=timeout_s, cwd=self.workdir,
                               **_popen_flags())
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
        if p.returncode not in (0, None) and not p.stdout:
            raise RuntimeError((p.stderr or f"jt9 exit code {p.returncode}").strip()[-400:])
        out = []
        for line in p.stdout.splitlines():
            if line.startswith("<DecodeFinished>"):
                continue
            d = parse_jt9_line(line)
            if d:
                out.append(d)
        return out

    def decode_wspr(self, exe: str, samples: np.ndarray, period_start_s: float, dial_hz: int, depth: int = 2,
                    timeout_s: float = 90.0) -> list[dict]:
        stem = _file_stem(period_start_s, False)
        path = os.path.join(self.workdir, stem + ".wav")
        _write_wav(path, samples[: 120 * SAMPLE_RATE])
        args = [exe, "-a", self.workdir, "-f", f"{dial_hz / 1e6:.6f}"]
        if depth >= 3:
            args += ["-d", "-o", "4"]
        elif depth <= 1:
            args += ["-q"]
        args.append(path)
        try:
            p = subprocess.run(args, capture_output=True, text=True, timeout=timeout_s, cwd=self.workdir,
                               **_popen_flags())
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
        out = []
        for line in p.stdout.splitlines():
            d = parse_wsprd_line(line)
            if d:
                out.append(d)
        return out

    def cleanup(self) -> None:
        shutil.rmtree(self.workdir, ignore_errors=True)


def decode_ftx(mode: str, samples: np.ndarray, depth: int = 2, f_low: int = 200, f_high: int = 3000) -> list[dict]:
    res = ftx_lib.decode(samples, mode, f_min=f_low, f_max=f_high, depth=depth)
    return [{"snr": d["snr"], "dt": d["dt"], "freq": d["freq"], "char": MODES[mode].char, "message": d["message"],
             "annotation": "", "lowConfidence": False} for d in res]


def engines_status(custom_path: str | None = None) -> dict:
    found = find_wsjtx(custom_path)
    st = ftx_lib.library_status()
    st.update({"jt9": found["jt9"], "wsprd": found["wsprd"], "wsjtxDir": found["dir"], "platform": sys.platform})
    return st
