#!/usr/bin/env python3
"""
Airspy USB receivers for SDRMe Spectrum: Airspy HF+ / HF+ Discovery (libairspyhf) and Airspy R2 / Mini (libairspy).

Changelog (UTC):
- 2026-12-22T21:30:00Z: Created. ctypes drivers with the interface of rtlsdr_driver.NativeRtlSdrDriver (open, update_config,
  get_status_fields, close), feeding int16 I/Q into WidebandDspProcessor.
  * The bandwidth list comes from the radio: sample rates differ by model and firmware. R2 / Mini also get narrower
    spans (exact divisions of the slowest rate, decimated in the bridge). The app reads it from "span_options".
  * HF+: HF AGC and its threshold, attenuator, preamp. R2 / Mini: linearity or sensitivity gain 0..21, Bias-T.
  * SpyVerter: the app adds its 120 MHz (Upconverter offset) before the frequency gets here; the R2 / Mini Bias-T powers it.
  Libraries: bridge/airspy/ (see README.md there for the licences and the pinned commits).
"""
import ctypes
import os
import sys
import threading

HF = "airspyhf"
R2 = "airspy"
MODEL_NAMES = {HF: "Airspy HF+", R2: "Airspy R2 / Mini"}
SAMPLE_INT16_IQ = 2  # enum airspy_sample_type
R2_GAIN_MAX = 21
MHZ = 1_000_000

_libs = {}


class _HfTransfer(ctypes.Structure):
    _fields_ = [
        ("device", ctypes.c_void_p),
        ("ctx", ctypes.c_void_p),
        ("samples", ctypes.POINTER(ctypes.c_float)),
        ("sample_count", ctypes.c_int),
        ("dropped_samples", ctypes.c_uint64),
    ]


class _R2Transfer(ctypes.Structure):
    _fields_ = [
        ("device", ctypes.c_void_p),
        ("ctx", ctypes.c_void_p),
        ("samples", ctypes.POINTER(ctypes.c_int16)),
        ("sample_count", ctypes.c_int),
        ("dropped_samples", ctypes.c_uint64),
        ("sample_type", ctypes.c_int),
    ]


_CALLBACKS = {
    HF: ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(_HfTransfer)),
    R2: ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(_R2Transfer)),
}


class _Version(ctypes.Structure):
    _fields_ = [("major", ctypes.c_uint32), ("minor", ctypes.c_uint32), ("revision", ctypes.c_uint32)]


def _candidates(kind):
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.platform == "win32":
        plat, name = "win64", f"{kind}.dll"
    elif sys.platform == "darwin":
        plat, name = "macos", f"lib{kind}.dylib"
    else:
        plat, name = "linux64", f"lib{kind}.so"
    env = os.environ.get(f"SDRME_{kind.upper()}_LIB")
    if env:
        yield env
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle:
        yield os.path.join(bundle, "airspy", name)
    yield os.path.join(here, "airspy", plat, name)
    if sys.platform == "darwin":
        yield from (f"/opt/homebrew/lib/{name}", f"/usr/local/lib/{name}")
    elif sys.platform != "win32":
        yield f"{name}.0"  # a library installed with apt


def _bind(kind, lib):
    c = ctypes
    dev, u8, u32, u32p = c.c_void_p, c.c_uint8, c.c_uint32, c.POINTER(c.c_uint32)
    sigs = {
        "list_devices": [c.POINTER(c.c_uint64), c.c_int],
        "open": [c.POINTER(dev)],
        "open_sn": [c.POINTER(dev), c.c_uint64],
        "close": [dev],
        "get_samplerates": [dev, u32p, u32],
        "set_samplerate": [dev, u32],
        "set_freq": [dev, u32],
        "is_streaming": [dev],
        "version_string_read": [dev, c.c_char_p, u8],
    }
    if kind == HF:
        sigs.update({
            "start": [dev, _CALLBACKS[HF], c.c_void_p],
            "stop": [dev],
            "set_hf_agc": [dev, u8],
            "set_hf_agc_threshold": [dev, u8],
            "set_hf_att": [dev, u8],
            "set_hf_lna": [dev, u8],
        })
    else:
        sigs.update({
            "start_rx": [dev, _CALLBACKS[R2], c.c_void_p],
            "stop_rx": [dev],
            "set_sample_type": [dev, c.c_int],
            "set_linearity_gain": [dev, u8],
            "set_sensitivity_gain": [dev, u8],
            "set_rf_bias": [dev, u8],
        })
    for name, args in sigs.items():
        fn = getattr(lib, f"{kind}_{name}")
        fn.argtypes, fn.restype = args, c.c_int
    # Newer libairspyhf only: a library from the Linux distribution may not have them
    for name, args in (("get_att_steps", [dev, c.c_void_p, u32]), ("set_bias_tee", [dev, c.c_int8]),
                       ("get_bias_tee_count", [dev, c.POINTER(c.c_int32)])):
        fn = getattr(lib, f"{kind}_{name}", None)
        if fn is not None:
            fn.argtypes, fn.restype = args, c.c_int
    version = getattr(lib, f"{kind}_lib_version")
    version.argtypes, version.restype = [c.POINTER(_Version)], None
    return lib


def find_library(kind):
    """Returns (lib, path, error); lib and path are None when it cannot be loaded."""
    if kind not in _libs:
        tried = []
        for path in _candidates(kind):
            if os.path.isabs(path) and not os.path.isfile(path):
                tried.append(f"{path} not found")
                continue
            try:
                _libs[kind] = (_bind(kind, ctypes.CDLL(path)), path, None)
                break
            except (OSError, AttributeError) as exc:
                tried.append(f"{path}: {exc}")
        else:
            return None, None, "; ".join(tried)
    return _libs[kind]


def library_status(kind):
    lib, path, error = find_library(kind)
    version = None
    if lib is not None:
        v = _Version()
        getattr(lib, f"{kind}_lib_version")(ctypes.byref(v))
        version = f"{v.major}.{v.minor}.{v.revision}"
    return {"available": lib is not None, "version": version, "path": path, "error": error}


def _list_serials(kind, lib):
    buf = (ctypes.c_uint64 * 16)()
    count = int(getattr(lib, f"{kind}_list_devices")(buf, 16))
    return [int(buf[i]) for i in range(max(0, min(16, count)))]


def probe_airspy():
    """Attached Airspy radios, without starting them."""
    devices, errors = [], []
    found = False
    for kind in (HF, R2):
        lib, _path, error = find_library(kind)
        if lib is None:
            errors.append(error)
            continue
        found = True
        for i, serial in enumerate(_list_serials(kind, lib)):
            devices.append({
                "id": f"{kind}:{i}",
                "driver": kind,
                "index": i,
                "serial": f"{serial:016X}",
                "hwVer": 0,
                "model": MODEL_NAMES[kind],
                "available": True,
            })
    return {"libraryFound": found, "devices": devices, "error": "; ".join(errors) or None}


def build_span_options(kind, rates):
    """[(span_hz, hardware_rate, decimation)], narrowest first. HF+ rates are used as they are (192 kHz and up)."""
    rates = sorted(set(int(r) for r in rates if r > 0))
    options = {r: (r, 1) for r in rates}
    if kind == R2 and rates:
        # Slowest rate only: least USB traffic. 250 kHz steps keep the receiver's I/Q stream at exactly 250 kSPS.
        base = rates[0]
        for decim in (12, 10, 6, 5, 3, 2):
            if base % decim == 0 and (base // decim) % 250_000 == 0:
                options.setdefault(base // decim, (base, decim))
    return [(span, hw, decim) for span, (hw, decim) in sorted(options.items())]


def pick_span(options, requested_hz):
    return min(options, key=lambda o: (abs(o[0] - int(requested_hz)), o[0]))


class NativeAirspyDriver:
    hw_family = "airspy"

    def __init__(self, kind, dsp_cls, target_ws_rate=250000, device_index=0, serial=None):
        self.kind = kind
        self.lib, self.lib_path, error = find_library(kind)
        if self.lib is None:
            raise RuntimeError(
                f"AIRSPY_LIBRARY_MISSING: {error}. On Linux run once: bash bridge/airspy/build_airspy.sh --native"
            )
        self._dsp_cls = dsp_cls
        self.target_ws_rate = int(target_ws_rate)
        self.requested_index = int(device_index or 0)
        self.requested_serial = (serial or "").strip() or None

        self.dev = ctypes.c_void_p(None)
        self.device_name = MODEL_NAMES[kind]
        self.serial = ""
        self.firmware = ""
        self.span_options = []
        self.att_steps_db = [6 * i for i in range(9)]
        self.bias_tee_count = 1 if kind == R2 else 0
        self.warning = None

        self.span_rate = self.hw_sample_rate = 768000 if kind == HF else 2_500_000
        self.span_decim = 1
        # Start-up tuning; the app sends its own frequency as soon as it connects
        self.center_freq = self.vfo_freq = 7_150_000 if kind == HF else 101_100_000
        self.bias_t = False
        self.gain_mode = "linearity"
        self.gain = 10
        self.hf_agc = True
        self.hf_agc_high = False
        self.hf_att_db = 0
        self.hf_lna = False
        self.dropped_samples = 0

        # Fields every native driver has for Rsp1aController's status
        self.if_mode = "zero_if"
        self.if_type = 0
        self.lo_mode = "auto"
        self.hw_overload = False
        self.live_ifgr_db = 0
        self.live_lna_gr_db = 0
        self.lna_state = 0
        self.stream_restarts = 0

        self.dsp = None
        self._lock = threading.Lock()
        self._streaming = False
        self._cb_ref = _CALLBACKS[kind](self._on_samples)

    # ------------------------------------------------------------------ library calls
    def _call(self, name, *args):
        return int(getattr(self.lib, f"{self.kind}_{name}")(self.dev, *args))

    def _set(self, what, name, *args):
        """A setting the radio refuses is shown to the user, not fatal."""
        rc = self._call(name, *args)
        if rc < 0:
            self.warning = f"The radio did not accept the {what} setting (code {rc})."
            print(f"[Airspy Bridge] {self.warning}", file=sys.stderr, flush=True)
        return rc >= 0

    def _read_rates(self):
        count = ctypes.c_uint32(0)
        self._call("get_samplerates", ctypes.byref(count), 0)
        n = min(int(count.value), 100)
        if n == 0:
            raise RuntimeError(f"{self.device_name}: the radio reported no sample rates.")
        buf = (ctypes.c_uint32 * n)()
        if self._call("get_samplerates", buf, n) < 0:
            raise RuntimeError(f"{self.device_name}: could not read the sample rates.")
        return list(buf)

    def _read_hf_features(self):
        if getattr(self.lib, "airspyhf_get_att_steps", None) is not None:
            count = ctypes.c_uint32(0)
            if self._call("get_att_steps", ctypes.byref(count), 0) >= 0 and 0 < count.value <= 64:
                buf = (ctypes.c_float * count.value)()
                if self._call("get_att_steps", buf, count.value) >= 0:
                    self.att_steps_db = [round(float(v), 1) for v in buf]
        if getattr(self.lib, "airspyhf_get_bias_tee_count", None) is not None:
            tees = ctypes.c_int32(0)
            if self._call("get_bias_tee_count", ctypes.byref(tees)) >= 0:
                self.bias_tee_count = max(0, int(tees.value))

    # ------------------------------------------------------------------ settings (self._lock held)
    def _out_of_range(self, hz):
        if self.kind == HF:
            return hz > 260 * MHZ or 31 * MHZ < hz < 60 * MHZ
        return hz < 24 * MHZ or hz > 1750 * MHZ

    def _apply_frequency(self):
        ok = self._call("set_freq", int(self.center_freq)) >= 0
        if self._out_of_range(self.center_freq) or not ok:
            self.warning = (
                "The Airspy HF+ receives up to 31 MHz and from 60 to 260 MHz."
                if self.kind == HF
                else "The Airspy R2 / Mini receives from 24 to 1750 MHz. For HF use a SpyVerter: switch on Upconverter "
                     "offset (SpyVerter) and Bias-T."
            )
        else:
            self.warning = None

    def _apply_gain(self):
        if self.kind == HF:
            self._set("HF AGC", "set_hf_agc", 1 if self.hf_agc else 0)
            if self.hf_agc:
                self._set("AGC threshold", "set_hf_agc_threshold", 1 if self.hf_agc_high else 0)
            else:
                idx = min(range(len(self.att_steps_db)), key=lambda i: abs(self.att_steps_db[i] - self.hf_att_db))
                self.hf_att_db = self.att_steps_db[idx]
                self._set("attenuator", "set_hf_att", idx)
            self._set("preamp", "set_hf_lna", 1 if self.hf_lna else 0)
        else:
            self._set("gain", f"set_{self.gain_mode}_gain", self.gain)

    def _apply_bias(self, on):
        if self.bias_tee_count > 0:
            self._set("Bias-T", "set_rf_bias" if self.kind == R2 else "set_bias_tee", 1 if on else 0)

    def _start(self):
        """Sample rate first: the radio forgets the frequency when the rate changes."""
        if self._call("set_samplerate", int(self.hw_sample_rate)) < 0:
            raise RuntimeError(f"{self.device_name}: the radio refused {self.hw_sample_rate} samples/s.")
        self._apply_gain()
        self._apply_bias(self.bias_t)
        self._apply_frequency()
        self._streaming = True
        if self._call("start" if self.kind == HF else "start_rx", self._cb_ref, None) < 0:
            self._streaming = False
            raise RuntimeError(f"{self.device_name}: the radio did not start streaming.")

    def _stop(self):
        # Joins the library's threads. _on_samples takes no lock, so this cannot deadlock.
        self._streaming = False
        self._call("stop" if self.kind == HF else "stop_rx")

    # ------------------------------------------------------------------ samples (library thread)
    def _on_samples(self, transfer_ptr):
        try:
            import numpy as np

            t = transfer_ptr.contents
            n = int(t.sample_count)
            if not self._streaming or self.dsp is None or n <= 0:
                return 0
            self.dropped_samples += int(t.dropped_samples)
            raw = np.ctypeslib.as_array(t.samples, shape=(n * 2,))
            if self.kind == HF:
                raw = np.clip(raw * 32767.0, -32768, 32767).astype(np.int16)
            self.dsp.push_raw_iq(raw[0::2], raw[1::2])
        except Exception as exc:
            print(f"[Airspy Bridge] sample callback: {exc}", file=sys.stderr, flush=True)
        return 0

    # ------------------------------------------------------------------ driver interface
    def open(self, on_iq_bytes, on_telemetry=None):
        serials = _list_serials(self.kind, self.lib)
        if not serials:
            raise RuntimeError(f"AIRSPY_NOT_FOUND: no {self.device_name} found on USB.")
        wanted = [s for s in serials if f"{s:016X}" == (self.requested_serial or "").upper()]
        serial = wanted[0] if wanted else serials[self.requested_index if self.requested_index < len(serials) else 0]

        dev = ctypes.c_void_p(None)
        rc = int(getattr(self.lib, f"{self.kind}_open_sn")(ctypes.byref(dev), serial))
        if rc < 0 or not dev.value:
            raise RuntimeError(f"AIRSPY_OPEN_FAILED: {self.device_name} {serial:016X} (code {rc}).")
        self.dev = dev
        self.serial = f"{serial:016X}"
        try:
            text = ctypes.create_string_buffer(128)
            if self._call("version_string_read", text, 127) >= 0:
                self.firmware = text.value.decode("utf-8", errors="ignore").strip()
            if self.kind == R2:
                self._call("set_sample_type", SAMPLE_INT16_IQ)
                # The firmware text starts with the model ("AirSpy MINI ...", "AirSpy NOS ..." for the R2)
                if self.firmware:
                    self.device_name = "Airspy Mini" if "mini" in self.firmware.lower() else "Airspy R2"
            else:
                self._read_hf_features()
            self.span_options = build_span_options(self.kind, self._read_rates())
            self.span_rate, self.hw_sample_rate, self.span_decim = pick_span(self.span_options, 2_000_000)

            self.dsp = self._dsp_cls(on_frame=on_iq_bytes, target_iq_rate=self.target_ws_rate, on_telemetry=on_telemetry)
            self._configure_dsp()
            self.dsp.start()
            with self._lock:
                self._start()
        except Exception:
            self.close()
            raise
        print(
            f"[Airspy Bridge] Streaming {self.device_name} (S/N {self.serial}, {self.firmware or 'firmware n/a'}) "
            f"@ {self.span_rate / 1e6:.3f} MHz (lib: {self.lib_path})",
            flush=True,
        )
        return self.device_name, self.serial

    def _configure_dsp(self):
        # iq_cancel off: libairspyhf balances I/Q itself, and the R2 / Mini make I/Q digitally (no mirror to cancel)
        self.dsp.configure(
            center_freq=self.center_freq,
            vfo_freq=self.vfo_freq,
            span_rate=self.span_rate,
            hw_sample_rate=self.hw_sample_rate,
            span_decim=self.span_decim,
            iq_cancel=False,
            if_type=0,
        )

    def update_config(self, data):
        with self._lock:
            if "vfo_freq" in data:
                self.vfo_freq = int(data["vfo_freq"])
            retune = False
            if "freq" in data:
                freq = max(0, min(0xFFFFFFFF, int(data["freq"])))
                retune = freq != self.center_freq
                self.center_freq = freq

            restart = False
            if "sample_rate" in data:
                span, hw, decim = pick_span(self.span_options, data["sample_rate"])
                restart = hw != self.hw_sample_rate
                self.span_rate, self.hw_sample_rate, self.span_decim = span, hw, decim

            before = self._gain_state()
            if data.get("airspy_gain_mode") in ("linearity", "sensitivity"):
                self.gain_mode = data["airspy_gain_mode"]
            if "airspy_gain" in data:
                self.gain = max(0, min(R2_GAIN_MAX, int(round(float(data["airspy_gain"])))))
            if "airspy_hf_agc" in data:
                self.hf_agc = bool(data["airspy_hf_agc"])
            if "airspy_hf_agc_high" in data:
                self.hf_agc_high = bool(data["airspy_hf_agc_high"])
            if "airspy_hf_att_db" in data:
                self.hf_att_db = float(data["airspy_hf_att_db"])
            if "airspy_hf_lna" in data:
                self.hf_lna = bool(data["airspy_hf_lna"])
            regain = self._gain_state() != before

            rebias = "bias_t" in data and bool(data["bias_t"]) != self.bias_t
            if rebias:
                self.bias_t = bool(data["bias_t"])

            if restart:
                self._stop()
            if self.dsp:
                if "fft_size" in data:
                    self.dsp.configure(fft_size=int(data["fft_size"]))
                if "start_norm" in data or "span_norm" in data:
                    self.dsp.configure(view_start_norm=data.get("start_norm"), view_span_norm=data.get("span_norm"))
                self._configure_dsp()
            if restart:
                self._start()
                return
            if regain:
                self._apply_gain()
            if rebias:
                self._apply_bias(self.bias_t)
            if retune:
                self._apply_frequency()

    def _gain_state(self):
        if self.kind == HF:
            return self.hf_agc, self.hf_agc_high, self.hf_att_db, self.hf_lna
        return self.gain_mode, self.gain

    def get_status_fields(self):
        hf = self.kind == HF
        fields = {
            "hw_family": self.hw_family,
            "airspy_model": "hf" if hf else "r2",
            "airspy_firmware": self.firmware,
            "airspy_warning": self.warning,
            "span_options": [o[0] for o in self.span_options],
            "has_bias_tee": self.bias_tee_count > 0,
            "bias_t": bool(self.bias_t),
            "adc_bits": 16 if hf else 12,
            "freq_min_hz": 1000 if hf else 24 * MHZ,
            "freq_max_hz": 260 * MHZ if hf else 1750 * MHZ,
        }
        if hf:
            fields["airspy_att_steps_db"] = list(self.att_steps_db)
        return fields

    def close(self):
        with self._lock:
            if self.dev:
                if self._streaming:
                    self._stop()
                if self.bias_t:
                    self._apply_bias(False)  # never leave power on the antenna socket
                self._call("close")
                self.dev = ctypes.c_void_p(None)
        if self.dsp:
            self.dsp.stop()
            self.dsp = None
