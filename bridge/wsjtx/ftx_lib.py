#!/usr/bin/env python3
"""
ctypes wrapper for libftx (bridge/wsjtx/<win64|linux64>/, built by build_ftx_lib.sh from ft8_lib, MIT licence):
the built-in FT8 / FT4 decoder of the WSJT-X digital modes panel. Also an FT8 / FT4 test signal generator (GFSK,
the WSJT-X waveform), used by the tests and by scripts/make_wsjtx_test.py.

Library search order: $SDRME_FTX_LIB_DIR, <PyInstaller bundle>/wsjtx, bridge/wsjtx/<win64|linux64|macos>.

Changelog (UTC):
- 2026-12-29T19:30:00Z: make_period takes ready-made symbols.
- 2026-12-17T01:00:00Z: Created (v0.2.81-alpha, WSJT-X style digital modes).
"""

from __future__ import annotations

import ctypes
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE_RATE = 12000
# protocol: (number, symbol period s, tone spacing Hz, GFSK BT, nominal start s)
PROTOCOLS = {"FT8": (0, 0.160, 6.25, 2.0, 0.5), "FT4": (1, 0.048, 20.833333, 1.0, 0.5)}
# ft8_lib's time estimate runs late by about one symbol (FT8) / half a symbol (FT4): measured with make_period()
# signals at known DT (-1.0 .. +2.0 s), so DT reads like WSJT-X's.
DT_BIAS = {"FT8": 0.15, "FT4": 0.03}
# ft8_lib searches start times from -10 to +20 symbols after the buffer start. That is -1.6 .. +3.2 s for FT8 but
# only -0.5 .. +1.0 s for FT4, so FT4 is decoded twice: from the period start and from 0.7 s later.
PASS_OFFSETS_S = {"FT8": (0.0,), "FT4": (0.0, 0.7)}
# depth -> (max candidates, LDPC iterations, time oversampling, frequency oversampling)
DEPTHS = {1: (120, 20, 2, 2), 2: (250, 30, 2, 2), 3: (400, 50, 4, 2)}

_lib = None
_lib_path = None
_lib_err = None


def _plat():
    if os.name == "nt":
        return "win64", ".dll"
    if sys.platform == "darwin":
        return "macos", ".dylib"
    return "linux64", ".so"


def lib_dirs() -> list[str]:
    plat, _ = _plat()
    dirs = []
    if os.environ.get("SDRME_FTX_LIB_DIR"):
        dirs.append(os.environ["SDRME_FTX_LIB_DIR"])
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        dirs.append(os.path.join(meipass, "wsjtx"))
    dirs.append(os.path.join(HERE, plat))
    return dirs


def load():
    """The library (loaded once). Raises OSError when it is missing."""
    global _lib, _lib_path, _lib_err
    if _lib is not None:
        return _lib
    _, ext = _plat()
    errors = []
    for d in lib_dirs():
        p = os.path.join(d, "libftx" + ext)
        if not os.path.isfile(p):
            continue
        try:
            lib = ctypes.CDLL(p)
        except OSError as e:
            errors.append(f"{p}: {e}")
            continue
        lib.ftx_version.restype = ctypes.c_char_p
        lib.ftx_decode.restype = ctypes.c_int
        lib.ftx_decode.argtypes = [
            ctypes.POINTER(ctypes.c_float), ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_float, ctypes.c_float,
            ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_float, ctypes.c_char_p, ctypes.c_int,
        ]
        lib.ftx_encode_tones.restype = ctypes.c_int
        lib.ftx_encode_tones.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(ctypes.c_uint8)]
        lib.ftx_hash_count.restype = ctypes.c_int
        _lib, _lib_path, _lib_err = lib, p, None
        return lib
    _lib_err = f"libftx{ext} not found or not loadable in {lib_dirs()}" + (f" ({'; '.join(errors)})" if errors else "")
    raise OSError(_lib_err)


def library_status() -> dict:
    try:
        lib = load()
        return {"ftx": True, "ftxVersion": lib.ftx_version().decode(), "ftxPath": _lib_path, "ftxError": None}
    except OSError as e:
        return {"ftx": False, "ftxVersion": None, "ftxPath": None, "ftxError": str(e)}


def decode(samples: np.ndarray, mode: str = "FT8", f_min: float = 200.0, f_max: float = 3000.0, depth: int = 2) -> list[dict]:
    """Decode one T/R period of 12 kHz mono audio that starts at the period boundary.
    Returns [{snr, dt, freq, score, message}] (dt relative to the nominal 0.5 s start, like WSJT-X)."""
    lib = load()
    proto, _, _, _, t0 = PROTOCOLS[mode]
    ncand, iters, tosr, fosr = DEPTHS.get(int(depth), DEPTHS[2])
    x_all = np.ascontiguousarray(samples, dtype=np.float32)
    peak = float(np.max(np.abs(x_all))) if len(x_all) else 0.0
    if peak > 0:
        x_all = x_all / peak  # the waterfall is in dB with an 8-bit range: keep the input level fixed
    best: dict[str, dict] = {}
    for offset in PASS_OFFSETS_S[mode]:
        skip = int(round(offset * SAMPLE_RATE))
        x = np.ascontiguousarray(x_all[skip:])
        if len(x) < SAMPLE_RATE:
            continue
        out = ctypes.create_string_buffer(64 * 1024)
        n = lib.ftx_decode(
            x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), len(x), SAMPLE_RATE, proto, float(f_min), float(f_max),
            ncand, iters, tosr, fosr, t0 + DT_BIAS[mode] - offset, out, len(out),
        )
        if n <= 0:
            continue
        for line in out.value.decode("utf-8", "replace").splitlines():
            parts = line.split("\t")
            if len(parts) != 5:
                continue
            try:
                d = {
                    "snr": int(round(float(parts[0]))),
                    "dt": round(float(parts[1]), 1) + 0.0,
                    "freq": int(round(float(parts[2]))),
                    "score": int(parts[3]),
                    "message": parts[4].strip(),
                }
            except ValueError:
                continue
            key = d["message"]
            if key not in best or d["score"] > best[key]["score"]:
                best[key] = d
    return sorted(best.values(), key=lambda d: d["freq"])


def encode_tones(text: str, mode: str = "FT8") -> list[int]:
    lib = load()
    proto = PROTOCOLS[mode][0]
    buf = (ctypes.c_uint8 * 128)()
    n = lib.ftx_encode_tones(text.encode("ascii", "replace"), proto, buf)
    if n <= 0:
        raise ValueError(f"cannot encode {text!r} as {mode}")
    return list(buf[:n])


def synthesize(tones: list[int], mode: str, f0: float, rate: int = SAMPLE_RATE, complex_out: bool = False) -> np.ndarray:
    """GFSK waveform of a tone sequence (unit amplitude), the way WSJT-X generates FT8 / FT4.
    complex_out: exp(j*phase) instead of sin(phase) (for I/Q test files)."""
    _, sym_t, spacing, bt, _ = PROTOCOLS[mode]
    nsps = int(round(sym_t * rate))
    n = len(tones)
    # Gaussian frequency pulse spanning 3 symbols
    t = (np.arange(3 * nsps) - 1.5 * nsps) / nsps
    c = math.pi * math.sqrt(2.0 / math.log(2.0))
    pulse = 0.5 * (np.vectorize(math.erf)(c * bt * (t + 0.5)) - np.vectorize(math.erf)(c * bt * (t - 0.5)))
    dphi = np.zeros((n + 2) * nsps)
    h = 2 * math.pi * spacing / rate
    for j, tone in enumerate(tones):
        dphi[j * nsps:(j + 3) * nsps] += h * tone * pulse
    # extend the first and last tone across the ramps
    dphi[: 2 * nsps] += h * tones[0] * pulse[nsps:]
    dphi[n * nsps:(n + 2) * nsps] += h * tones[-1] * pulse[: 2 * nsps]
    dphi = dphi[nsps:(n + 1) * nsps] + 2 * math.pi * f0 / rate
    phase = np.cumsum(dphi)
    wave = np.exp(1j * phase) if complex_out else np.sin(phase)
    ramp = nsps // 8
    env = np.ones(len(wave))
    env[:ramp] = (1 - np.cos(np.linspace(0, math.pi, ramp))) / 2
    env[-ramp:] = env[:ramp][::-1]
    return wave * env


def make_period(signals: list[tuple[str, float, float, float]], mode: str = "FT8", seconds: float | None = None,
                seed: int = 1, tones=None) -> np.ndarray:
    """One T/R period of 12 kHz audio with signals [(message, freq Hz, snr dB in 2500 Hz, dt s)] in white noise.
    The noise has unit power in 2500 Hz, the WSJT-X SNR reference. tones(message): channel symbols, instead of encode_tones."""
    period = seconds or (15.0 if mode == "FT8" else 7.5)
    n = int(period * SAMPLE_RATE)
    rng = np.random.default_rng(seed)
    noise_sigma = math.sqrt(SAMPLE_RATE / 2 / 2500.0)  # unit power in 2500 Hz of a 6 kHz wide white noise
    x = rng.normal(0.0, noise_sigma, n)
    t0 = PROTOCOLS[mode][4]
    for msg, f0, snr, dt in signals:
        w = synthesize(tones(msg) if tones else encode_tones(msg, mode), mode, f0) * math.sqrt(2 * 10 ** (snr / 10))
        start = int(round((t0 + dt) * SAMPLE_RATE))
        end = min(n, start + len(w))
        if start < 0:
            w = w[-start:]
            start = 0
        x[start:end] += w[: end - start]
    return x.astype(np.float32)
