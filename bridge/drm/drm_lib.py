#!/usr/bin/env python3
"""
ctypes wrapper for libsdrmedrm (bridge/drm/, built by build_drm_lib.sh): the DRM (Digital Radio Mondiale) receiver of
the Dream project. 48 kHz mono signal in (the tuned frequency at 10 kHz), 48 kHz stereo sound and a status out.

The sound of DRM stations is AAC or xHE-AAC. SDRME_SDR ships no AAC decoder: the user's own libfdk-aac is loaded when
there is one (bridge/aac_codec/build_aac_codec.py builds it). Without it everything but the sound works.

Library search order: $SDRME_DRM_LIB_DIR, <PyInstaller bundle>/drm, bridge/drm/<win64|linux64|macos>.
AAC search order: aac_path.txt and the library in $SDRME_AAC_CODEC_DIR or bridge/aac_codec/bin, then (Linux, macOS) the
system's libfdk-aac.
"""

import ctypes
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RATE = 48000

_lib = None
_lib_error = None
aac_path = None      # the AAC library in use
aac_error = None     # why the last one found did not load


def _plat():
    if os.name == "nt":
        return "win64", ".dll"
    if sys.platform == "darwin":
        return "macos", ".dylib"
    return "linux64", ".so"


def lib_dirs():
    dirs = [os.environ.get("SDRME_DRM_LIB_DIR")]
    if getattr(sys, "_MEIPASS", None):
        dirs.append(os.path.join(sys._MEIPASS, "drm"))
    dirs.append(os.path.join(HERE, _plat()[0]))
    return [d for d in dirs if d]


def load():
    """The library, or None (then _lib_error says why)."""
    global _lib, _lib_error
    if _lib is not None or _lib_error is not None:
        return _lib
    name = "libsdrmedrm" + _plat()[1]
    errors = []
    for d in lib_dirs():
        p = os.path.join(d, name)
        if not os.path.isfile(p):
            continue
        try:
            lib = ctypes.CDLL(p)
        except OSError as e:
            errors.append(str(e))
            continue
        shorts = np.ctypeslib.ndpointer(dtype=np.int16, flags="C_CONTIGUOUS")
        ptr = ctypes.c_void_p
        for fn, res, args in (
            ("load_aac", ctypes.c_int, [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int]),
            ("open", ptr, []),
            ("close", None, [ptr]),
            ("push", ctypes.c_int, [ptr, shorts, ctypes.c_int]),
            ("pull", ctypes.c_int, [ptr, shorts, ctypes.c_int]),
            ("status", ctypes.c_int, [ptr, ctypes.c_char_p, ctypes.c_int]),
            ("select", None, [ptr, ctypes.c_int]),
            ("restart", None, [ptr]),
        ):
            f = getattr(lib, "sdrme_drm_" + fn)
            f.restype, f.argtypes = res, args
        _lib = lib
        return _lib
    _lib_error = f"{name} not found or not loadable in {lib_dirs()}" + (f" ({'; '.join(errors)})" if errors else "")
    return None


def aac_dir():
    return os.environ.get("SDRME_AAC_CODEC_DIR") or os.path.join(os.path.dirname(HERE), "aac_codec", "bin")


def aac_candidates():
    d = aac_dir()
    found = []
    try:
        with open(os.path.join(d, "aac_path.txt"), encoding="utf-8") as f:
            found.append(f.read().strip())
    except OSError:
        pass
    names = {"nt": ("libfdk-aac.dll", "libfdk-aac-2.dll", "fdk-aac.dll")}.get(os.name) or (
        ("libfdk-aac.dylib", "libfdk-aac.2.dylib") if sys.platform == "darwin" else ("libfdk-aac.so", "libfdk-aac.so.2"))
    found += [os.path.join(d, n) for n in names]
    found = [p for p in found if p and os.path.isfile(p)]
    if os.name != "nt":
        found.append(names[1])      # the system's own copy, found by the loader
    return found


def load_aac():
    """Tries to load the user's AAC library. Can be called again: a library that was just installed is then found."""
    global aac_path, aac_error
    lib = load()
    if lib is None or aac_path:
        return aac_path
    aac_error = None
    for p in aac_candidates():
        err = ctypes.create_string_buffer(500)
        if lib.sdrme_drm_load_aac(p.encode("utf-8"), err, len(err)):
            aac_path, aac_error = p, None
            return p
        if os.path.isabs(p):
            aac_error = aac_error or f"{p}: {err.value.decode('utf-8', 'replace')}"
    return None


def library_status():
    lib = load()
    load_aac()
    return {"drm": lib is not None, "drmError": _lib_error, "aac": bool(aac_path), "aacPath": aac_path, "aacError": aac_error}


class DrmReceiver:
    """One DRM receiver. Only one can be open at a time (RuntimeError otherwise)."""

    def __init__(self):
        lib = load()
        if lib is None:
            raise RuntimeError(_lib_error)
        self.lib = lib
        self.h = lib.sdrme_drm_open()
        if not self.h:
            raise RuntimeError("busy")
        self._sound = np.zeros(2 * RATE, dtype=np.int16)
        self._text = ctypes.create_string_buffer(32768)

    def push(self, samples):
        """int16 mono 48 kHz. Returns how many samples wait to be decoded."""
        x = np.ascontiguousarray(samples, dtype=np.int16)
        return self.lib.sdrme_drm_push(self.h, x, len(x))

    def pull(self):
        """The sound decoded since the last call: int16, interleaved stereo, 48 kHz."""
        n = self.lib.sdrme_drm_pull(self.h, self._sound, len(self._sound) // 2)
        return self._sound[: 2 * n].copy()

    def status(self):
        self.lib.sdrme_drm_status(self.h, self._text, len(self._text))
        try:
            return json.loads(self._text.value.decode("utf-8", "replace"))
        except ValueError:
            return {}

    def select(self, service):
        self.lib.sdrme_drm_select(self.h, int(service))

    def restart(self):
        self.lib.sdrme_drm_restart(self.h)

    def close(self):
        if self.h:
            self.lib.sdrme_drm_close(self.h)
            self.h = None
