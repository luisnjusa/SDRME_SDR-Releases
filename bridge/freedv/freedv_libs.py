#!/usr/bin/env python3
"""
ctypes wrappers for the FreeDV decoder libraries in bridge/freedv/ (built by build_freedv_libs.sh):
  libcodec2  (LGPL-2.1)     classic FreeDV 700D / 700E / 1600 + "reliable text" callsigns
  librade    (BSD-2-Clause) RADE V1 / V2 (OFDM modem + neural decoder + FARGAN vocoder)
Both take 8 kHz real audio (USB-demodulated, the FreeDV signal between ~0.5 and 2.5 kHz) and give speech:
classic 8 kHz, RADE 16 kHz.

Library search order: $SDRME_FREEDV_LIB_DIR, <PyInstaller bundle>/freedv, bridge/freedv/<win64|linux64|macos>.

Changelog (UTC):
- 2026-12-15T23:30:00Z: Created (v0.2.65-alpha, FreeDV decoder).
- 2026-12-23T19:17:00Z: RADE V2 callsign: the streamed data symbol of every V2 frame goes to rade_text.V2TextDecoder.
- 2026-12-16T16:30:00Z: v0.2.76-alpha: Codec2Speech (codec2_create / codec2_decode / codec2_encode) for M17 voice,
  which carries plain Codec 2 3200 (or 1600) frames.
"""

import ctypes
import os
import sys

import numpy as np

import rade_text

HERE = os.path.dirname(os.path.abspath(__file__))

# codec2 freedv_api.h mode numbers
CLASSIC_MODES = {"700D": 7, "700E": 13, "1600": 0}

# rade_api.h flags
RADE_VERBOSE_0 = 0x8
RADE_MODE_V2 = 0x10


def _plat():
    if os.name == "nt":
        return "win64", ".dll"
    if sys.platform == "darwin":
        return "macos", ".dylib"
    return "linux64", ".so"


def lib_dirs():
    plat, _ = _plat()
    dirs = []
    if os.environ.get("SDRME_FREEDV_LIB_DIR"):
        dirs.append(os.environ["SDRME_FREEDV_LIB_DIR"])
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        dirs.append(os.path.join(meipass, "freedv"))
    dirs.append(os.path.join(HERE, plat))
    return dirs


def _load(base):
    _, ext = _plat()
    errors = []
    for d in lib_dirs():
        p = os.path.join(d, base + ext)
        if os.path.isfile(p):
            try:
                if os.name == "nt" and hasattr(os, "add_dll_directory"):
                    os.add_dll_directory(d)
                return ctypes.CDLL(p), p
            except OSError as e:
                errors.append(f"{p}: {e}")
    raise OSError(f"{base}{ext} not found or not loadable in {lib_dirs()}" + (f" ({'; '.join(errors)})" if errors else ""))


class RadeComp(ctypes.Structure):
    _fields_ = [("real", ctypes.c_float), ("imag", ctypes.c_float)]


_TEXT_CB = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)

_codec2 = None
_codec2_path = None
_codec2_err = None
_rade = None
_rade_path = None
_rade_err = None


def load_codec2():
    global _codec2, _codec2_path, _codec2_err
    if _codec2 is not None or _codec2_err is not None:
        return _codec2
    try:
        lib, path = _load("libcodec2")
        vp, ip, fp = ctypes.c_void_p, ctypes.c_int, ctypes.c_float
        sp = ctypes.POINTER(ctypes.c_short)
        lib.freedv_open.restype = vp
        lib.freedv_open.argtypes = [ip]
        lib.freedv_close.argtypes = [vp]
        lib.freedv_nin.restype = ip
        lib.freedv_nin.argtypes = [vp]
        lib.freedv_rx.restype = ip
        lib.freedv_rx.argtypes = [vp, sp, sp]
        lib.freedv_get_n_max_speech_samples.restype = ip
        lib.freedv_get_n_max_speech_samples.argtypes = [vp]
        lib.freedv_get_n_max_modem_samples.restype = ip
        lib.freedv_get_n_max_modem_samples.argtypes = [vp]
        lib.freedv_get_speech_sample_rate.restype = ip
        lib.freedv_get_speech_sample_rate.argtypes = [vp]
        lib.freedv_get_modem_stats.argtypes = [vp, ctypes.POINTER(ip), ctypes.POINTER(fp)]
        lib.freedv_get_sync.restype = ip
        lib.freedv_get_sync.argtypes = [vp]
        lib.freedv_set_squelch_en.argtypes = [vp, ctypes.c_bool]
        lib.freedv_get_version.restype = ip
        lib.freedv_get_total_bits.restype = ip
        lib.freedv_get_total_bits.argtypes = [vp]
        lib.freedv_get_total_bit_errors.restype = ip
        lib.freedv_get_total_bit_errors.argtypes = [vp]
        # transmit side (tests and the signal generator only)
        lib.freedv_tx.argtypes = [vp, sp, sp]
        lib.freedv_get_n_speech_samples.restype = ip
        lib.freedv_get_n_speech_samples.argtypes = [vp]
        lib.freedv_get_n_tx_modem_samples.restype = ip
        lib.freedv_get_n_tx_modem_samples.argtypes = [vp]
        lib.reliable_text_create.restype = vp
        lib.reliable_text_destroy.argtypes = [vp]
        lib.reliable_text_reset.argtypes = [vp]
        lib.reliable_text_set_string.argtypes = [vp, ctypes.c_char_p, ip]
        lib.reliable_text_use_with_freedv.argtypes = [vp, vp, _TEXT_CB, vp]
        lib.reliable_text_unlink_from_freedv.argtypes = [vp]
        # [2026-12-16T16:30:00Z] plain Codec 2 speech frames (M17 voice: 3200 and 1600 bit/s)
        lib.codec2_create.restype = vp
        lib.codec2_create.argtypes = [ip]
        lib.codec2_destroy.argtypes = [vp]
        lib.codec2_samples_per_frame.restype = ip
        lib.codec2_samples_per_frame.argtypes = [vp]
        lib.codec2_bytes_per_frame.restype = ip
        lib.codec2_bytes_per_frame.argtypes = [vp]
        lib.codec2_decode.argtypes = [vp, sp, ctypes.c_char_p]
        lib.codec2_encode.argtypes = [vp, ctypes.c_char_p, sp]
        _codec2, _codec2_path = lib, path
    except (OSError, AttributeError) as e:
        _codec2_err = str(e)
    return _codec2


def load_rade():
    global _rade, _rade_path, _rade_err
    if _rade is not None or _rade_err is not None:
        return _rade
    try:
        lib, path = _load("librade")
        vp, ip, fp = ctypes.c_void_p, ctypes.c_int, ctypes.c_float
        cp = ctypes.POINTER(RadeComp)
        flp = ctypes.POINTER(ctypes.c_float)
        lib.rade_initialize.argtypes = []
        lib.rade_open.restype = vp
        lib.rade_open.argtypes = [ctypes.c_char_p, ip]
        lib.rade_close.argtypes = [vp]
        lib.rade_version.restype = ip
        lib.rade_version_minor.restype = ip
        for name in ("rade_n_tx_out", "rade_n_tx_eoo_out", "rade_nin_max", "rade_n_features_in_out",
                     "rade_n_eoo_bits", "rade_nin", "rade_sync", "rade_mistune"):
            getattr(lib, name).restype = ip
            getattr(lib, name).argtypes = [vp]
        for name in ("rade_freq_offset", "rade_snrdB_3k_est"):
            getattr(lib, name).restype = fp
            getattr(lib, name).argtypes = [vp]
        lib.rade_rx.restype = ip
        lib.rade_rx.argtypes = [vp, flp, ctypes.POINTER(ip), flp, cp]
        lib.rade_tx.restype = ip
        lib.rade_tx.argtypes = [vp, cp, flp]
        lib.rade_tx_eoo.restype = ip
        lib.rade_tx_eoo.argtypes = [vp, cp]
        lib.rade_tx_set_eoo_bits.argtypes = [vp, flp]
        lib.rade_rx_get_data_symbol.restype = fp
        lib.rade_rx_get_data_symbol.argtypes = [vp]
        lib.rade_tx_set_data_symbol.argtypes = [vp, fp]
        lib.rade_speech_dec_open.restype = vp
        lib.rade_speech_dec_close.argtypes = [vp]
        lib.rade_speech_dec_reset.argtypes = [vp]
        lib.rade_speech_dec_frame.argtypes = [vp, flp, flp]
        lib.rade_speech_enc_open.restype = vp
        lib.rade_speech_enc_close.argtypes = [vp]
        lib.rade_speech_enc_frame.argtypes = [vp, ctypes.POINTER(ctypes.c_int16), flp]
        lib.rade_initialize()
        _rade, _rade_path = lib, path
    except (OSError, AttributeError) as e:
        _rade_err = str(e)
    return _rade


def library_status():
    c2 = load_codec2()
    rd = load_rade()
    return {
        "codec2": c2 is not None,
        "codec2Path": _codec2_path,
        "codec2Error": _codec2_err,
        "codec2Version": c2.freedv_get_version() if c2 else None,
        "rade": rd is not None,
        "radePath": _rade_path,
        "radeError": _rade_err,
        "radeApi": f"{rd.rade_version()}.{rd.rade_version_minor()}" if rd else None,
    }


def _fptr(a):
    return a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))


class ClassicDecoder:
    """One codec2 FreeDV receiver (700D, 700E or 1600)."""

    def __init__(self, mode):
        lib = load_codec2()
        if lib is None:
            raise OSError(_codec2_err or "libcodec2 not available")
        self.lib = lib
        self.mode = mode
        self.f = lib.freedv_open(CLASSIC_MODES[mode])
        if not self.f:
            raise OSError(f"freedv_open({mode}) failed")
        lib.freedv_set_squelch_en(self.f, True)
        self.speech_rate = lib.freedv_get_speech_sample_rate(self.f)
        self.speech_buf = np.zeros(lib.freedv_get_n_max_speech_samples(self.f), dtype=np.int16)
        self.pending = np.zeros(0, dtype=np.int16)
        self.callsign = None
        self.new_callsign = False
        self._cb = _TEXT_CB(self._on_text)
        self.rt = lib.reliable_text_create()
        lib.reliable_text_use_with_freedv(self.rt, self.f, self._cb, None)
        self.sync = False
        self.snr = 0.0
        self._was_sync = False

    def _on_text(self, _rt, txt, length, _state):
        try:
            s = txt[:length].decode("ascii", "replace").strip()
        except Exception:  # noqa: BLE001
            s = ""
        if s:
            self.callsign = s
            self.new_callsign = True
        # freedv-gui resets after each decode so a new station's callsign is picked up
        self.lib.reliable_text_reset(self.rt)

    def process(self, samples):
        """samples: int16 8 kHz. Returns int16 speech at self.speech_rate (empty while not in sync)."""
        lib = self.lib
        buf = np.concatenate([self.pending, samples]) if len(self.pending) else samples
        pos = 0
        out = []
        while True:
            nin = lib.freedv_nin(self.f)
            if len(buf) - pos < nin:
                break
            chunk = np.ascontiguousarray(buf[pos:pos + nin], dtype=np.int16)
            pos += nin
            n = lib.freedv_rx(self.f, self.speech_buf.ctypes.data_as(ctypes.POINTER(ctypes.c_short)),
                              chunk.ctypes.data_as(ctypes.POINTER(ctypes.c_short)))
            sync = ctypes.c_int(0)
            snr = ctypes.c_float(0)
            lib.freedv_get_modem_stats(self.f, ctypes.byref(sync), ctypes.byref(snr))
            self.sync = bool(sync.value)
            if self.sync:
                self.snr = float(snr.value)
                if n > 0:
                    out.append(self.speech_buf[:n].copy())
            elif self._was_sync:
                lib.reliable_text_reset(self.rt)
            self._was_sync = self.sync
        self.pending = buf[pos:].copy()
        return np.concatenate(out) if out else np.zeros(0, dtype=np.int16)

    def status(self):
        return {"sync": self.sync, "snr": round(self.snr, 1) if self.sync else None}

    def close(self):
        if self.f:
            self.lib.reliable_text_unlink_from_freedv(self.rt)
            self.lib.reliable_text_destroy(self.rt)
            self.lib.freedv_close(self.f)
            self.f = None


class RadeDecoder:
    """One RADE receiver (V1 by default, V2 with v2=True): OFDM demod + neural decoder + FARGAN synthesis."""

    FEAT = 36       # RADE_SPEECH_NB_FEATURES
    FRAME = 160     # RADE_SPEECH_FRAME_SAMPLES (10 ms at 16 kHz)
    V2_FRAME = 320  # samples of one V2 modem frame (40 ms at 8 kHz) = one data symbol
    TEXT_GAP = 25   # V2 text survives up to this many missing frames (1 s); after more it starts again

    def __init__(self, v2=False):
        lib = load_rade()
        if lib is None:
            raise OSError(_rade_err or "librade not available")
        self.lib = lib
        self.v2 = v2
        self.mode = "RADEV2" if v2 else "RADEV1"
        self.r = lib.rade_open(b"", RADE_VERBOSE_0 | (RADE_MODE_V2 if v2 else 0))
        if not self.r:
            raise OSError("rade_open failed")
        self.dec = lib.rade_speech_dec_open()
        self.speech_rate = 16000
        self.n_feat = lib.rade_n_features_in_out(self.r)
        self.n_eoo = lib.rade_n_eoo_bits(self.r)
        self.rx_in = (RadeComp * lib.rade_nin_max(self.r))()
        self.feat = np.zeros(self.n_feat, dtype=np.float32)
        self.eoo = np.zeros(max(1, self.n_eoo), dtype=np.float32)
        self.frame_out = np.zeros(self.FRAME, dtype=np.float32)
        self.pending = np.zeros(0, dtype=np.float32)
        self.sync = False
        self.snr = 0.0
        self.foff = 0.0
        self.mistune = 0
        self.callsign = None
        self.new_callsign = False
        self.eoo_count = 0
        self.text = rade_text.V2TextDecoder() if v2 else None
        self.n_in = 0            # samples given to rade_rx so far
        self.text_at = None      # n_in at the last V2 data symbol
        self._was_sync = False

    def _on_v2_symbol(self, sym):
        # A fade can drop sync for a moment. The missing symbols go in as 0 (unknown), so the text keeps its place.
        missing = 0 if self.text_at is None else round((self.n_in - self.text_at) / self.V2_FRAME) - 1
        self.text_at = self.n_in
        if missing > self.TEXT_GAP:
            self.text.reset()
        else:
            for _ in range(missing):
                self._on_v2_text(self.text.push(0.0))
        self._on_v2_text(self.text.push(sym))

    def _on_v2_text(self, text):
        # The text repeats all through the over, so a wrong decode now and then is likely: accept only what looks like a
        # callsign (a letter and a digit, 3 characters or more). The alphabet holds letters, digits and "/" only.
        if text and len(text) >= 3 and any(c.isdigit() for c in text) and any(c.isalpha() for c in text):
            self.callsign = text
            self.new_callsign = True

    def process(self, samples):
        lib = self.lib
        x = samples.astype(np.float32) / 32767.0
        buf = np.concatenate([self.pending, x]) if len(self.pending) else x
        pos = 0
        out = []
        has_eoo = ctypes.c_int(0)
        rx_view = np.ctypeslib.as_array(ctypes.cast(self.rx_in, ctypes.POINTER(ctypes.c_float)),
                                        shape=(2 * len(self.rx_in),))
        while True:
            nin = lib.rade_nin(self.r)
            if len(buf) - pos < nin:
                break
            rx_view[0:2 * nin:2] = buf[pos:pos + nin]
            rx_view[1:2 * nin:2] = 0.0
            pos += nin
            nout = lib.rade_rx(self.r, _fptr(self.feat), ctypes.byref(has_eoo),
                               _fptr(self.eoo) if self.n_eoo else None, self.rx_in)
            self.n_in += nin
            if self.text and nout > 0:
                self._on_v2_symbol(lib.rade_rx_get_data_symbol(self.r))
            for k in range(0, nout, self.FEAT):
                lib.rade_speech_dec_frame(self.dec, _fptr(self.feat[k:k + self.FEAT]), _fptr(self.frame_out))
                out.append(np.clip(np.round(self.frame_out * 32767.0), -32767, 32767).astype(np.int16))
            if has_eoo.value:
                self.eoo_count += 1
                if self.n_eoo:
                    cs = rade_text.decode_eoo(self.eoo[:self.n_eoo])
                    if cs:
                        self.callsign = cs
                        self.new_callsign = True
            self.sync = bool(lib.rade_sync(self.r))
            if self.sync:
                self.snr = float(lib.rade_snrdB_3k_est(self.r))
                self.foff = float(lib.rade_freq_offset(self.r))
            elif self._was_sync:
                lib.rade_speech_dec_reset(self.dec)
            if self.v2:
                self.mistune = int(lib.rade_mistune(self.r))
            self._was_sync = self.sync
        self.pending = buf[pos:].copy()
        return np.concatenate(out) if out else np.zeros(0, dtype=np.int16)

    def status(self):
        st = {"sync": self.sync, "snr": round(self.snr, 1) if self.sync else None,
              "foff": round(self.foff, 1) if self.sync else None}
        if self.v2:
            st["mistune"] = self.mistune
        return st

    def close(self):
        if self.r:
            self.lib.rade_speech_dec_close(self.dec)
            self.lib.rade_close(self.r)
            self.r = None


# codec2.h mode numbers
CODEC2_MODES = {"3200": 0, "2400": 1, "1600": 2, "1400": 3, "1300": 4, "1200": 5, "700C": 8}


class Codec2Speech:
    """[2026-12-16T16:30:00Z] Plain Codec 2 frames <-> 8 kHz speech (M17 voice: 3200, or 1600 in Voice + Data streams)."""

    def __init__(self, mode="3200"):
        lib = load_codec2()
        if lib is None:
            raise OSError(_codec2_err or "libcodec2 not available")
        if mode not in CODEC2_MODES:
            raise ValueError(f"unknown Codec 2 mode {mode!r}")
        self.lib = lib
        self.mode = mode
        self.c2 = lib.codec2_create(CODEC2_MODES[mode])
        if not self.c2:
            raise OSError(f"codec2_create({mode}) failed")
        self.samples_per_frame = lib.codec2_samples_per_frame(self.c2)
        self.bytes_per_frame = lib.codec2_bytes_per_frame(self.c2)
        self.speech_rate = 8000
        self._buf = np.zeros(self.samples_per_frame, dtype=np.int16)

    def decode(self, data):
        """data: bytes, a whole number of frames. Returns int16 8 kHz speech."""
        n = len(data) // self.bytes_per_frame
        out = np.zeros(n * self.samples_per_frame, dtype=np.int16)
        sp = ctypes.POINTER(ctypes.c_short)
        for i in range(n):
            frame = bytes(data[i * self.bytes_per_frame:(i + 1) * self.bytes_per_frame])
            self.lib.codec2_decode(self.c2, self._buf.ctypes.data_as(sp), frame)
            out[i * self.samples_per_frame:(i + 1) * self.samples_per_frame] = self._buf
        return out

    def encode(self, speech):
        """speech: int16 8 kHz (a whole number of frames). Returns the Codec 2 frames as bytes (tests, signal builder)."""
        speech = np.ascontiguousarray(speech, dtype=np.int16)
        n = len(speech) // self.samples_per_frame
        out = bytearray()
        buf = ctypes.create_string_buffer(self.bytes_per_frame)
        sp = ctypes.POINTER(ctypes.c_short)
        for i in range(n):
            chunk = np.ascontiguousarray(speech[i * self.samples_per_frame:(i + 1) * self.samples_per_frame])
            self.lib.codec2_encode(self.c2, buf, chunk.ctypes.data_as(sp))
            out += buf.raw
        return bytes(out)

    def close(self):
        if self.c2:
            self.lib.codec2_destroy(self.c2)
            self.c2 = None
