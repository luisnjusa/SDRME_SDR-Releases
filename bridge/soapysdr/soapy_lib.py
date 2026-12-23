#!/usr/bin/env python3
"""
SoapyRemote client for SDRMe Spectrum: a small ctypes wrapper around the SoapySDR C API.

Changelog (UTC):
- 2026-12-22T03:00:00Z: Created. Loads libsoapyremote (SoapySDR 0.8.1 + SoapyRemote 0.5.4 in one file, see README.md)
  from this folder's win64/ or linux64/, or from the frozen bridge's _internal/soapysdr/. No SoapySDR install and no
  SoapySDR Python module is needed. SoapyRemoteDevice keeps the method names of the SoapySDR Python module, so the
  bridge can use either one.
"""
import collections
import ctypes
import os
import sys

RX = 1
CS16 = "CS16"
TIMEOUT = -1  # SOAPY_SDR_TIMEOUT

_LIB_NAMES = {"win64": "libsoapyremote.dll", "macos": "libsoapyremote.dylib", "linux64": "libsoapyremote.so"}
_lib = None
_lib_path = None
_lib_error = None


class _Kwargs(ctypes.Structure):
    _fields_ = [
        ("size", ctypes.c_size_t),
        ("keys", ctypes.POINTER(ctypes.c_char_p)),
        ("vals", ctypes.POINTER(ctypes.c_char_p)),
    ]


class _Range(ctypes.Structure):
    _fields_ = [("minimum", ctypes.c_double), ("maximum", ctypes.c_double), ("step", ctypes.c_double)]


StreamResult = collections.namedtuple("StreamResult", "ret flags timeNs")


def _candidates():
    plat = "win64" if os.name == "nt" else ("macos" if sys.platform == "darwin" else "linux64")
    name = _LIB_NAMES[plat]
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle:
        yield os.path.join(bundle, "soapysdr", name)
    yield os.path.join(os.path.dirname(os.path.abspath(__file__)), plat, name)


def _bind(lib):
    c, p = ctypes, ctypes.POINTER
    dev, stream, kw = c.c_void_p, c.c_void_p, p(_Kwargs)
    i, size, dbl, s = c.c_int, c.c_size_t, c.c_double, c.c_char_p
    sigs = {
        "SoapySDR_getLibVersion": (s, []),
        "SoapySDR_free": (None, [c.c_void_p]),
        "SoapySDRDevice_lastError": (s, []),
        "SoapySDRKwargs_set": (i, [kw, s, s]),
        "SoapySDRKwargs_clear": (None, [kw]),
        "SoapySDRDevice_make": (dev, [kw]),
        "SoapySDRDevice_unmake": (i, [dev]),
        "SoapySDRDevice_getDriverKey": (c.c_void_p, [dev]),
        "SoapySDRDevice_getHardwareKey": (c.c_void_p, [dev]),
        "SoapySDRDevice_setSampleRate": (i, [dev, i, size, dbl]),
        "SoapySDRDevice_getSampleRate": (dbl, [dev, i, size]),
        "SoapySDRDevice_getSampleRateRange": (p(_Range), [dev, i, size, p(size)]),
        "SoapySDRDevice_setFrequency": (i, [dev, i, size, dbl, kw]),
        "SoapySDRDevice_setFrequencyCorrection": (i, [dev, i, size, dbl]),
        "SoapySDRDevice_setGainMode": (i, [dev, i, size, c.c_bool]),
        "SoapySDRDevice_setGain": (i, [dev, i, size, dbl]),
        "SoapySDRDevice_setGainElement": (i, [dev, i, size, s, dbl]),
        "SoapySDRDevice_writeSetting": (i, [dev, s, s]),
        "SoapySDRDevice_setupStream": (stream, [dev, i, s, p(size), size, kw]),
        "SoapySDRDevice_closeStream": (i, [dev, stream]),
        "SoapySDRDevice_activateStream": (i, [dev, stream, i, c.c_longlong, size]),
        "SoapySDRDevice_deactivateStream": (i, [dev, stream, i, c.c_longlong]),
        "SoapySDRDevice_readStream": (
            i, [dev, stream, p(c.c_void_p), size, p(i), p(c.c_longlong), c.c_long]),
    }
    for name, (res, args) in sigs.items():
        fn = getattr(lib, name)
        fn.restype = res
        fn.argtypes = args
    return lib


def load_library():
    """Returns (lib or None, path or None, error text or None)."""
    global _lib, _lib_path, _lib_error
    if _lib is None:
        tried = []
        for path in _candidates():
            if not os.path.isfile(path):
                tried.append(f"{path} not found")
                continue
            try:
                _lib = _bind(ctypes.CDLL(path))
                _lib_path, _lib_error = path, None
                break
            except (OSError, AttributeError) as exc:
                tried.append(f"{path}: {exc}")
        else:
            _lib_error = "; ".join(tried)
    return _lib, _lib_path, _lib_error


def library_status():
    lib, path, error = load_library()
    version = lib.SoapySDR_getLibVersion().decode() if lib else None
    return {"available": lib is not None, "version": version, "path": path, "error": error}


class SoapyRemoteDevice:
    """One radio served by SoapySDRServer. Failures raise RuntimeError with SoapySDR's own message."""

    def __init__(self, host, port, timeout_us=3_000_000):
        lib, _, error = load_library()
        if lib is None:
            raise RuntimeError(f"SoapyRemote library not available ({error})")
        self._l = lib
        self._dev = None
        url_host = f"[{host}]" if ":" in host else host
        args = self._kwargs({
            "driver": "remote",
            "remote": f"tcp://{url_host}:{int(port)}",
            "remote:timeout": str(int(timeout_us)),
        })
        try:
            self._dev = lib.SoapySDRDevice_make(ctypes.byref(args))
        finally:
            lib.SoapySDRKwargs_clear(ctypes.byref(args))
        if not self._dev:
            raise RuntimeError(self._last_error() or "SoapySDRServer has no radio to offer")

    def _last_error(self):
        return (self._l.SoapySDRDevice_lastError() or b"").decode(errors="replace")

    def _kwargs(self, items):
        kw = _Kwargs()
        for k, v in items.items():
            self._l.SoapySDRKwargs_set(ctypes.byref(kw), k.encode(), v.encode())
        return kw

    def _check(self, ret, what):
        if ret != 0:
            raise RuntimeError(f"{what}: {self._last_error() or f'error {ret}'}")

    def _string(self, ptr):
        if not ptr:
            return ""
        try:
            return ctypes.string_at(ptr).decode(errors="replace")
        finally:
            self._l.SoapySDR_free(ptr)

    def getDriverKey(self):
        return self._string(self._l.SoapySDRDevice_getDriverKey(self._dev))

    def getHardwareKey(self):
        return self._string(self._l.SoapySDRDevice_getHardwareKey(self._dev))

    def setSampleRate(self, direction, channel, rate):
        self._check(self._l.SoapySDRDevice_setSampleRate(self._dev, direction, channel, float(rate)), "setSampleRate")

    def getSampleRate(self, direction, channel):
        return float(self._l.SoapySDRDevice_getSampleRate(self._dev, direction, channel))

    def getSampleRateRange(self, direction, channel):
        """List of (minimum, maximum) in Hz; a fixed rate has minimum == maximum."""
        n = ctypes.c_size_t(0)
        ptr = self._l.SoapySDRDevice_getSampleRateRange(self._dev, direction, channel, ctypes.byref(n))
        if not ptr:
            return []
        try:
            return [(ptr[k].minimum, ptr[k].maximum) for k in range(n.value)]
        finally:
            self._l.SoapySDR_free(ctypes.cast(ptr, ctypes.c_void_p))

    def setFrequency(self, direction, channel, freq):
        self._check(self._l.SoapySDRDevice_setFrequency(self._dev, direction, channel, float(freq), None), "setFrequency")

    def setFrequencyCorrection(self, direction, channel, ppm):
        self._check(
            self._l.SoapySDRDevice_setFrequencyCorrection(self._dev, direction, channel, float(ppm)),
            "setFrequencyCorrection")

    def setGainMode(self, direction, channel, automatic):
        self._check(self._l.SoapySDRDevice_setGainMode(self._dev, direction, channel, bool(automatic)), "setGainMode")

    def setGain(self, direction, channel, *args):
        """setGain(dir, ch, dB) for the overall gain, setGain(dir, ch, name, dB) for one gain stage."""
        if len(args) == 2:
            ret = self._l.SoapySDRDevice_setGainElement(self._dev, direction, channel, str(args[0]).encode(), float(args[1]))
        else:
            ret = self._l.SoapySDRDevice_setGain(self._dev, direction, channel, float(args[0]))
        self._check(ret, "setGain")

    def writeSetting(self, key, value):
        self._check(self._l.SoapySDRDevice_writeSetting(self._dev, key.encode(), value.encode()), f"writeSetting {key}")

    def setupStream(self, direction, fmt, channels=(0,), args=None):
        chans = (ctypes.c_size_t * len(channels))(*channels)
        kw = self._kwargs(args or {})
        try:
            stream = self._l.SoapySDRDevice_setupStream(
                self._dev, direction, fmt.encode(), chans, len(channels), ctypes.byref(kw))
        finally:
            self._l.SoapySDRKwargs_clear(ctypes.byref(kw))
        if not stream:
            raise RuntimeError(f"setupStream: {self._last_error()}")
        return stream

    def activateStream(self, stream):
        self._check(self._l.SoapySDRDevice_activateStream(self._dev, stream, 0, 0, 0), "activateStream")

    def deactivateStream(self, stream):
        self._l.SoapySDRDevice_deactivateStream(self._dev, stream, 0, 0)

    def closeStream(self, stream):
        self._l.SoapySDRDevice_closeStream(self._dev, stream)

    def readStream(self, stream, buffs, num_elems, timeoutUs=100000):
        """buffs: NumPy arrays, one per channel. ret > 0 is the number of I/Q pairs, < 0 a SoapySDR error code."""
        ptrs = (ctypes.c_void_p * len(buffs))(*[b.ctypes.data for b in buffs])
        flags, time_ns = ctypes.c_int(0), ctypes.c_longlong(0)
        ret = self._l.SoapySDRDevice_readStream(
            self._dev, stream, ptrs, num_elems, ctypes.byref(flags), ctypes.byref(time_ns), int(timeoutUs))
        return StreamResult(ret, flags.value, time_ns.value)

    def close(self):
        if self._dev:
            self._l.SoapySDRDevice_unmake(self._dev)
            self._dev = None


if __name__ == "__main__":
    import json

    print(json.dumps(library_status(), indent=2))
