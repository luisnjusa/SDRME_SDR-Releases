#!/usr/bin/env python3
"""
Native ctypes driver for RTL-SDR Blog V3 / V4 (and generic RTL2832U dongles) against
rtlsdr.dll / librtlsdr.so / librtlsdr.dylib. Zero third-party Python SDR packages required.

Changelog (UTC):
- 2026-12-14T21:10:00Z: Created (branch rtl-sdr-support). Native librtlsdr ctypes binding with:
  * Auto-discovery of bundled/system rtlsdr.dll (RTL-SDR Blog V4 driver recommended; backwards-compatible with V3).
  * Device probing (USB manufacturer, product, serial, tuner type) and V3 vs V4 variant detection.
  * RTL-SDR Blog V4 support: 500 kHz - 1.766 GHz native quadrature via built-in 28.8 MHz HF upconverter (R828D).
  * RTL-SDR Blog V3 support: 24 MHz - 1.766 GHz quadrature + automatic Q-branch Direct Sampling (500 kHz - 24 MHz).
  * Exact integer-multiple-of-250-kSPS bandwidth table (250 kHz .. 3 MHz) for drift-free IQDC demodulation.
  * Asynchronous USB streaming (rtlsdr_read_async) with 256-entry uint8 -> int16 LUT conversion into WidebandDspProcessor.
  * Hardware controls: exact tuner gain steps + Tuner AGC, RTL2832U Digital AGC, Direct Sampling (Auto/Off/Q/I),
    Bias-T 4.5 V (safe auto-off on close), Offset Tuning, and PPM frequency correction.
- 2026-12-15T22:00:00Z: v0.2.64-alpha (RF selectivity / sensitivity):
  * 250 kHz and 500 kHz spans sample at 2.0 MSPS (8x / 4x, was 1.0 MSPS / 4x / 2x): the 8-bit ADC's quantisation noise
    is spread over twice the bandwidth, so the decimated stream has ~3 dB more dynamic range.
  * The R820T / R828D analog IF filter follows the span on decimated spans (rtlsdr_set_tuner_bandwidth = 1.3 x span:
    325 kHz / 650 kHz) instead of always matching the sample rate, so strong signals outside the span are filtered
    before the 8-bit ADC. Spans that use the whole sample rate keep the automatic filter (0).
  * get_status_fields() reports "adc_bits": 8 and "tuner_bw_hz".
"""

import ctypes
import ctypes.util
import os
import sys
import threading
import time

# Keep Windows os.add_dll_directory handles alive for the lifetime of the process
_DLL_DIR_HANDLES = []

# librtlsdr tuner enum values (rtl-sdr.h)
RTLSDR_TUNER_UNKNOWN = 0
RTLSDR_TUNER_E4000 = 1
RTLSDR_TUNER_FC0012 = 2
RTLSDR_TUNER_FC0013 = 3
RTLSDR_TUNER_FC2580 = 4
RTLSDR_TUNER_R820T = 5
RTLSDR_TUNER_R828D = 6

TUNER_NAMES = {
    RTLSDR_TUNER_UNKNOWN: "Unknown",
    RTLSDR_TUNER_E4000: "Elonics E4000",
    RTLSDR_TUNER_FC0012: "Fitipower FC0012",
    RTLSDR_TUNER_FC0013: "Fitipower FC0013",
    RTLSDR_TUNER_FC2580: "FCI 2580",
    RTLSDR_TUNER_R820T: "Rafael Micro R820T/R820T2",
    RTLSDR_TUNER_R828D: "Rafael Micro R828D",
}

# Standard R820T / R828D fallback gain table (dB) used before opening or for rtl_tcp
DEFAULT_R82XX_GAINS_DB = [
    0.0, 0.9, 1.4, 2.7, 3.7, 7.7, 8.7, 12.5, 14.4, 15.7,
    16.6, 19.7, 20.7, 22.9, 25.4, 28.0, 29.7, 32.8, 33.8, 36.4,
    37.2, 38.6, 40.2, 42.1, 43.4, 43.9, 44.5, 48.0, 49.6,
]

# Async callback signature: void (*rtlsdr_read_async_cb_t)(unsigned char *buf, uint32_t len, void *ctx)
RTLSDR_READ_ASYNC_CB = ctypes.CFUNCTYPE(
    None,
    ctypes.POINTER(ctypes.c_ubyte),
    ctypes.c_uint32,
    ctypes.c_void_p,
)


def resolve_rtlsdr_bandwidth(requested_span_hz: int):
    """
    Map requested display span (250 kHz .. 3 MHz) to (span_hz, hw_sample_rate, span_decim).
    Every hardware sample rate is an exact integer multiple of 250,000 Hz (4x, 6x, 8x, 10x, 12x)
    and inside the RTL2832U's stable PLL / USB window (1.0 .. 3.0 MSPS).
    """
    req = int(requested_span_hz)
    # [2026-12-15T22:00:00Z] Original: 250 kHz = (250000, 1000000, 4), 500 kHz = (500000, 1000000, 2)
    if req <= 350000:
        return 250000, 2000000, 8       # 250 kHz span (2.0 MSPS / 8, ~3 dB more dynamic range than 1 MSPS)
    if req <= 750000:
        return 500000, 2000000, 4       # 500 kHz span (2.0 MSPS / 4)
    if req <= 1250000:
        return 1000000, 1000000, 1      # 1.0 MHz
    if req <= 1750000:
        return 1500000, 1500000, 1      # 1.5 MHz
    if req <= 2250000:
        return 2000000, 2000000, 1      # 2.0 MHz (default, rock-solid USB)
    if req <= 2750000:
        return 2500000, 2500000, 1      # 2.5 MHz (recommended max for zero USB drops)
    return 3000000, 3000000, 1          # 3.0 MHz (max)


def rtlsdr_tuner_bandwidth(span_hz: int, span_decim: int) -> int:
    """[2026-12-15T22:00:00Z] Analog IF filter for a span: 1.3 x span when the span is decimated, else 0 (automatic)."""
    if int(span_decim) <= 1:
        return 0
    return int(round(1.3 * int(span_hz)))


def detect_rtlsdr_variant(name: str = "", manufact: str = "", product: str = "", tuner_type: int = 0):
    """
    Classify an RTL-SDR device into ('v4' | 'v3' | 'generic', display_model_name).
    RTL-SDR Blog V4 reports Manufacturer='RTLSDRBlog', Product='Blog V4' (R828D + built-in HF upconverter).
    RTL-SDR Blog V3 reports V3 in strings or Realtek/RTL2838UHIDIR with R820T2 (uses Q-branch direct sampling on HF).
    """
    combined = f"{name} {manufact} {product}".lower()
    if "blog v4" in combined or "v4" in product.lower() or (
        tuner_type == RTLSDR_TUNER_R828D and ("rtlsdrblog" in combined or "blog" in combined)
    ):
        return "v4", "RTL-SDR Blog V4"
    if "blog v3" in combined or "v3" in product.lower() or "rtlsdrblog" in combined:
        return "v3", "RTL-SDR Blog V3"
    if tuner_type == RTLSDR_TUNER_R828D:
        return "v4", "RTL-SDR (R828D / V4)"
    label = (product or name or "RTL2832U").strip()
    if "rtl" in label.lower():
        return "v3", f"RTL-SDR V3 / {label}"
    return "generic", f"RTL-SDR ({label})"


def _rtlsdr_candidate_paths():
    """Return ordered candidate paths for rtlsdr.dll / librtlsdr.so / librtlsdr.dylib."""
    candidates = []
    env_lib = os.environ.get("SDRME_RTLSDR_LIB")
    if env_lib:
        candidates.append(env_lib)

    here = os.path.dirname(os.path.abspath(__file__))
    meipass = getattr(sys, "_MEIPASS", None)

    if sys.platform == "win32":
        arch_dir = "win64" if ctypes.sizeof(ctypes.c_void_p) == 8 else "win32"
        if meipass:
            candidates.append(os.path.join(meipass, "rtlsdr", "rtlsdr.dll"))
            candidates.append(os.path.join(meipass, "rtlsdr.dll"))
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        candidates.extend([
            os.path.join(here, "rtlsdr", arch_dir, "rtlsdr.dll"),
            os.path.join(here, "rtlsdr", "rtlsdr.dll"),
            os.path.join(exe_dir, "rtlsdr", "rtlsdr.dll"),
            os.path.join(exe_dir, "rtlsdr.dll"),
        ])
        prog = os.environ.get("ProgramFiles", r"C:\Program Files")
        local_app = os.environ.get("LOCALAPPDATA", "")
        candidates.extend([
            os.path.join(prog, "RTL-SDR", "x64", "rtlsdr.dll"),
            os.path.join(prog, "RTL-SDR", "rtlsdr.dll"),
            os.path.join(prog, "SDR-Radio.com (V3)", "rtlsdr.dll"),
            os.path.join(prog, "SDR++", "rtlsdr.dll"),
            r"C:\SDR++\rtlsdr.dll",
            r"C:\rtlsdr\x64\rtlsdr.dll",
            r"C:\rtlsdr\rtlsdr.dll",
        ])
        if local_app:
            candidates.append(os.path.join(local_app, "SDR++", "rtlsdr.dll"))
        candidates.extend(["rtlsdr.dll", "librtlsdr.dll"])
    elif sys.platform == "darwin":
        if meipass:
            candidates.append(os.path.join(meipass, "rtlsdr", "librtlsdr.dylib"))
        candidates.extend([
            os.path.join(here, "rtlsdr", "macos", "librtlsdr.dylib"),
            "/opt/homebrew/lib/librtlsdr.dylib",
            "/usr/local/lib/librtlsdr.dylib",
            "librtlsdr.dylib",
        ])
    else:
        if meipass:
            candidates.append(os.path.join(meipass, "rtlsdr", "librtlsdr.so"))
        candidates.extend([
            os.path.join(here, "rtlsdr", "linux64", "librtlsdr.so"),
            "/usr/local/lib/librtlsdr.so",
            "/usr/local/lib/librtlsdr.so.0",
            "/usr/local/lib/librtlsdr.so.2",
            "/usr/lib/x86_64-linux-gnu/librtlsdr.so.0",
            "/usr/lib/x86_64-linux-gnu/librtlsdr.so.2",
            "/usr/lib/aarch64-linux-gnu/librtlsdr.so.0",
            "/usr/lib/librtlsdr.so",
            "librtlsdr.so.0",
            "librtlsdr.so.2",
            "librtlsdr.so",
        ])

    found_sys = ctypes.util.find_library("rtlsdr")
    if found_sys and found_sys not in candidates:
        candidates.append(found_sys)

    return candidates


def _configure_lib_signatures(lib):
    """Attach ctypes argtypes / restype signatures for all librtlsdr functions used."""
    lib.rtlsdr_get_device_count.restype = ctypes.c_uint32
    lib.rtlsdr_get_device_name.argtypes = [ctypes.c_uint32]
    lib.rtlsdr_get_device_name.restype = ctypes.c_char_p
    lib.rtlsdr_get_device_usb_strings.argtypes = [
        ctypes.c_uint32,
        ctypes.c_char_p,
        ctypes.c_char_p,
        ctypes.c_char_p,
    ]
    lib.rtlsdr_get_device_usb_strings.restype = ctypes.c_int

    lib.rtlsdr_open.argtypes = [ctypes.POINTER(ctypes.c_void_p), ctypes.c_uint32]
    lib.rtlsdr_open.restype = ctypes.c_int
    lib.rtlsdr_close.argtypes = [ctypes.c_void_p]
    lib.rtlsdr_close.restype = ctypes.c_int

    lib.rtlsdr_set_center_freq.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    lib.rtlsdr_set_center_freq.restype = ctypes.c_int
    lib.rtlsdr_get_center_freq.argtypes = [ctypes.c_void_p]
    lib.rtlsdr_get_center_freq.restype = ctypes.c_uint32

    lib.rtlsdr_set_freq_correction.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.rtlsdr_set_freq_correction.restype = ctypes.c_int
    lib.rtlsdr_get_freq_correction.argtypes = [ctypes.c_void_p]
    lib.rtlsdr_get_freq_correction.restype = ctypes.c_int

    lib.rtlsdr_get_tuner_type.argtypes = [ctypes.c_void_p]
    lib.rtlsdr_get_tuner_type.restype = ctypes.c_int

    lib.rtlsdr_get_tuner_gains.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
    lib.rtlsdr_get_tuner_gains.restype = ctypes.c_int
    lib.rtlsdr_set_tuner_gain.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.rtlsdr_set_tuner_gain.restype = ctypes.c_int
    lib.rtlsdr_set_tuner_gain_mode.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.rtlsdr_set_tuner_gain_mode.restype = ctypes.c_int

    lib.rtlsdr_set_sample_rate.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    lib.rtlsdr_set_sample_rate.restype = ctypes.c_int
    lib.rtlsdr_get_sample_rate.argtypes = [ctypes.c_void_p]
    lib.rtlsdr_get_sample_rate.restype = ctypes.c_uint32

    lib.rtlsdr_set_agc_mode.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.rtlsdr_set_agc_mode.restype = ctypes.c_int
    lib.rtlsdr_set_direct_sampling.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.rtlsdr_set_direct_sampling.restype = ctypes.c_int
    lib.rtlsdr_set_offset_tuning.argtypes = [ctypes.c_void_p, ctypes.c_int]
    lib.rtlsdr_set_offset_tuning.restype = ctypes.c_int

    lib.rtlsdr_reset_buffer.argtypes = [ctypes.c_void_p]
    lib.rtlsdr_reset_buffer.restype = ctypes.c_int
    lib.rtlsdr_read_async.argtypes = [
        ctypes.c_void_p,
        RTLSDR_READ_ASYNC_CB,
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.c_uint32,
    ]
    lib.rtlsdr_read_async.restype = ctypes.c_int
    lib.rtlsdr_cancel_async.argtypes = [ctypes.c_void_p]
    lib.rtlsdr_cancel_async.restype = ctypes.c_int

    # Optional modern librtlsdr / rtl-sdr-blog exports
    if hasattr(lib, "rtlsdr_set_bias_tee"):
        lib.rtlsdr_set_bias_tee.argtypes = [ctypes.c_void_p, ctypes.c_int]
        lib.rtlsdr_set_bias_tee.restype = ctypes.c_int
    if hasattr(lib, "rtlsdr_set_tuner_bandwidth"):
        lib.rtlsdr_set_tuner_bandwidth.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        lib.rtlsdr_set_tuner_bandwidth.restype = ctypes.c_int


def find_rtlsdr_library():
    """Locate and load rtlsdr.dll / librtlsdr.so / librtlsdr.dylib via ctypes."""
    for p in _rtlsdr_candidate_paths():
        if os.path.isabs(p) and not os.path.exists(p):
            continue
        try:
            if sys.platform == "win32" and os.path.isabs(p) and hasattr(os, "add_dll_directory"):
                d = os.path.dirname(p)
                try:
                    _DLL_DIR_HANDLES.append(os.add_dll_directory(d))
                except OSError:
                    pass
            lib = ctypes.CDLL(p)
            _configure_lib_signatures(lib)
            return lib, p
        except OSError:
            continue
    return None, None


def probe_native_rtlsdr():
    """Enumerate attached RTL-SDR V3 / V4 / RTL2832U dongles without opening or locking streams."""
    lib, lib_path = find_rtlsdr_library()
    if lib is None:
        return {
            "libraryFound": False,
            "libraryPath": None,
            "devices": [],
            "error": (
                "rtlsdr.dll (RTL-SDR Blog V3/V4 driver) not found. "
                "Run: python bridge/rtlsdr/fetch_rtlsdr_dll.py"
                if sys.platform == "win32"
                else "librtlsdr not found. Install librtlsdr (for V4, use the rtl-sdr-blog fork)."
            ),
        }

    try:
        count = int(lib.rtlsdr_get_device_count())
        found = []
        for i in range(count):
            raw_name = lib.rtlsdr_get_device_name(i)
            name = raw_name.decode("utf-8", errors="ignore").strip() if raw_name else f"RTL-SDR #{i}"
            m_buf = ctypes.create_string_buffer(256)
            p_buf = ctypes.create_string_buffer(256)
            s_buf = ctypes.create_string_buffer(256)
            rc = lib.rtlsdr_get_device_usb_strings(i, m_buf, p_buf, s_buf)
            manufact = m_buf.value.decode("utf-8", errors="ignore").strip() if rc == 0 else ""
            product = p_buf.value.decode("utf-8", errors="ignore").strip() if rc == 0 else ""
            serial = s_buf.value.decode("utf-8", errors="ignore").strip() if rc == 0 else ""
            variant, model = detect_rtlsdr_variant(name, manufact, product, 0)
            found.append({
                "id": f"rtlsdr:{i}",
                "driver": "rtlsdr",
                "index": i,
                "serial": serial,
                "hwVer": 0,
                "model": model,
                "variant": variant,
                "manufacturer": manufact,
                "product": product,
                "available": True,
            })
        return {
            "libraryFound": True,
            "libraryPath": lib_path,
            "hasBiasTee": hasattr(lib, "rtlsdr_set_bias_tee"),
            "devices": found,
            "error": None,
        }
    except Exception as exc:
        return {
            "libraryFound": True,
            "libraryPath": lib_path,
            "devices": [],
            "error": f"RTL-SDR probe error: {exc}",
        }


class NativeRtlSdrDriver:
    """
    Direct ctypes driver for RTL-SDR Blog V3 / V4 and generic RTL2832U USB dongles.
    Feeds converted int16 I/Q samples into WidebandDspProcessor so all SDRME_SDR
    demodulators, multi-receivers, HD Radio, CAT, and 128k FFT waterfall work identically.
    """

    hw_family = "rtlsdr"
    V3_HF_BOUNDARY_HZ = 24000000

    def __init__(self, dsp_cls, target_ws_rate=250000, device_index=0, serial=None):
        self.lib, self.lib_path = find_rtlsdr_library()
        if self.lib is None:
            raise RuntimeError(
                "RTL-SDR driver library (rtlsdr.dll / librtlsdr) not found. "
                "Run 'python bridge/rtlsdr/fetch_rtlsdr_dll.py' on Windows or install librtlsdr."
            )

        self._dsp_cls = dsp_cls
        self.target_ws_rate = int(target_ws_rate)
        self.requested_index = int(device_index) if device_index is not None else 0
        self.requested_serial = (serial or "").strip() or None

        self.dev = ctypes.c_void_p(None)
        self.device_name = "RTL-SDR"
        self.serial = ""
        self.variant = "v3"  # 'v4' | 'v3' | 'generic'
        self.tuner_type = RTLSDR_TUNER_UNKNOWN
        self.tuner_name = "Unknown"
        self.tuner_gains_tenths = [int(round(g * 10)) for g in DEFAULT_R82XX_GAINS_DB]
        self.tuner_gains_db = list(DEFAULT_R82XX_GAINS_DB)
        self.has_bias_tee = hasattr(self.lib, "rtlsdr_set_bias_tee")
        self.v4_driver_warning = None

        self.span_rate, self.hw_sample_rate, self.span_decim = resolve_rtlsdr_bandwidth(2000000)
        self.stream_rate = self.hw_sample_rate
        self.center_freq = 101100000
        self.vfo_freq = 101100000
        self.if_mode = "zero_if"
        self.if_type = 0
        self.lo_mode = "auto"
        self.iq_cancel = False

        # RTL-SDR specific RF front-end state
        self.rtl_gain_db = 29.7
        self.rtl_tuner_agc = False
        self.rtl_agc = False
        self.rtl_direct_sampling = "auto"   # 'auto' | 'off' | 'i' | 'q'
        self.rtl_direct_sampling_active = 0  # 0=off, 1=I-branch, 2=Q-branch
        self.rtl_ppm = 0
        self.rtl_offset_tuning = False
        self.tuner_bw_hz = 0
        self.bias_t = False

        # Compatibility fields read by Rsp1aController telemetry
        self.hw_overload = False
        self.live_ifgr_db = 0
        self.live_lna_gr_db = 0
        self.lna_state = 0
        self.if_agc = False
        self.stream_restarts = 0

        self.dsp = None
        self._lock = threading.Lock()
        self._reader_thread = None
        self._streaming = False
        self._cb_ref = None
        self._last_cb_time = 0.0
        self._u8_lut = None

    def _select_device_index(self) -> int:
        count = int(self.lib.rtlsdr_get_device_count())
        if count <= 0:
            raise RuntimeError(
                "No RTL-SDR device found. Plug in your RTL-SDR V3/V4 and make sure the WinUSB driver "
                "is installed (via Zadig on Windows)."
            )
        if self.requested_serial:
            for i in range(count):
                m_buf = ctypes.create_string_buffer(256)
                p_buf = ctypes.create_string_buffer(256)
                s_buf = ctypes.create_string_buffer(256)
                if self.lib.rtlsdr_get_device_usb_strings(i, m_buf, p_buf, s_buf) == 0:
                    ser = s_buf.value.decode("utf-8", errors="ignore").strip()
                    if ser == self.requested_serial:
                        return i
        if 0 <= self.requested_index < count:
            return self.requested_index
        return 0

    def _effective_direct_sampling(self, freq_hz: int) -> int:
        mode = str(self.rtl_direct_sampling).lower()
        if mode == "i":
            return 1
        if mode == "q":
            return 2
        if mode == "off":
            return 0
        # 'auto': Blog V4 uses its built-in 28.8 MHz HF upconverter in quadrature mode (0);
        # Blog V3 / R820T2 uses Q-branch direct sampling (2) below 24 MHz.
        if self.variant == "v4":
            return 0
        return 2 if int(freq_hz) < self.V3_HF_BOUNDARY_HZ else 0

    def _nearest_gain_tenths(self, gain_db: float) -> int:
        target = int(round(float(gain_db) * 10.0))
        if not self.tuner_gains_tenths:
            return target
        return min(self.tuner_gains_tenths, key=lambda g: abs(g - target))

    def _apply_gain_locked(self):
        if not self.dev:
            return
        if self.rtl_direct_sampling_active != 0:
            # In direct sampling mode the tuner IC is bypassed; keep AGC mode clean
            return
        if self.rtl_tuner_agc:
            self.lib.rtlsdr_set_tuner_gain_mode(self.dev, 0)  # 0 = automatic tuner gain
        else:
            self.lib.rtlsdr_set_tuner_gain_mode(self.dev, 1)  # 1 = manual gain
            g_tenths = self._nearest_gain_tenths(self.rtl_gain_db)
            self.rtl_gain_db = round(g_tenths / 10.0, 1)
            self.lib.rtlsdr_set_tuner_gain(self.dev, int(g_tenths))

    def _apply_frequency_locked(self, freq_hz: int):
        if not self.dev:
            return
        min_hz = 500000
        max_hz = 1766000000
        clamped = max(min_hz, min(max_hz, int(freq_hz)))
        self.center_freq = clamped
        rc = self.lib.rtlsdr_set_center_freq(self.dev, ctypes.c_uint32(clamped))
        if rc != 0 and self.variant == "v4" and clamped < self.V3_HF_BOUNDARY_HZ:
            self.v4_driver_warning = (
                "RTL-SDR Blog V4 HF tuning (<24 MHz) failed: install the official RTL-SDR Blog V4 rtlsdr.dll "
                "(python bridge/rtlsdr/fetch_rtlsdr_dll.py)."
            )
            print(f"[RTL-SDR Bridge] WARNING: {self.v4_driver_warning}", file=sys.stderr, flush=True)
        elif rc == 0:
            self.v4_driver_warning = None

    def _apply_all_hw_locked(self):
        if not self.dev:
            return
        self.rtl_direct_sampling_active = self._effective_direct_sampling(self.center_freq)
        self.lib.rtlsdr_set_direct_sampling(self.dev, int(self.rtl_direct_sampling_active))
        self.lib.rtlsdr_set_sample_rate(self.dev, ctypes.c_uint32(self.hw_sample_rate))
        # [2026-12-15T22:00:00Z] Original: rtlsdr_set_tuner_bandwidth(dev, 0) always (filter matched to the sample rate)
        self._apply_tuner_bandwidth_locked()
        if self.rtl_ppm != 0:
            self.lib.rtlsdr_set_freq_correction(self.dev, int(self.rtl_ppm))
        self._apply_frequency_locked(self.center_freq)
        self.lib.rtlsdr_set_agc_mode(self.dev, 1 if self.rtl_agc else 0)
        self._apply_gain_locked()
        if self.rtl_direct_sampling_active == 0:
            # Offset tuning only applies in quadrature mode (and may return -1 on R82xx when unsupported)
            try:
                self.lib.rtlsdr_set_offset_tuning(self.dev, 1 if self.rtl_offset_tuning else 0)
            except Exception:
                pass
        if self.has_bias_tee:
            try:
                self.lib.rtlsdr_set_bias_tee(self.dev, 1 if self.bias_t else 0)
            except Exception:
                pass

    def _apply_tuner_bandwidth_locked(self):
        """[2026-12-15T22:00:00Z] Narrow the tuner's analog IF filter to the span (decimated spans only)."""
        if not self.dev or not hasattr(self.lib, "rtlsdr_set_tuner_bandwidth"):
            return
        bw = rtlsdr_tuner_bandwidth(self.span_rate, self.span_decim) if self.rtl_direct_sampling_active == 0 else 0
        try:
            self.lib.rtlsdr_set_tuner_bandwidth(self.dev, ctypes.c_uint32(int(bw)))
            self.tuner_bw_hz = int(bw)
        except Exception:
            pass

    def _start_reader_locked(self):
        if self._streaming or not self.dev:
            return
        self.lib.rtlsdr_reset_buffer(self.dev)
        self._streaming = True
        self._cb_ref = RTLSDR_READ_ASYNC_CB(self._on_usb_chunk)
        self._reader_thread = threading.Thread(target=self._reader_loop, name="rtlsdr-usb", daemon=True)
        self._reader_thread.start()

    def _stop_reader_locked(self):
        if not self._streaming:
            return
        self._streaming = False
        if self.dev:
            try:
                self.lib.rtlsdr_cancel_async(self.dev)
            except Exception:
                pass
        t = self._reader_thread
        self._reader_thread = None
        if t and t.is_alive() and t is not threading.current_thread():
            # Release lock briefly so reader exits cleanly
            self._lock.release()
            try:
                t.join(timeout=2.0)
            finally:
                self._lock.acquire()

    def _reader_loop(self):
        # 16 buffers x 65536 bytes (32768 complex IQ pairs = ~16.4 ms @ 2.0 MSPS)
        try:
            rc = self.lib.rtlsdr_read_async(self.dev, self._cb_ref, None, 16, 65536)
            if rc != 0 and self._streaming:
                print(f"[RTL-SDR Bridge] rtlsdr_read_async exited with code {rc}", file=sys.stderr, flush=True)
        except Exception as exc:
            if self._streaming:
                print(f"[RTL-SDR Bridge] USB reader error: {exc}", file=sys.stderr, flush=True)
        finally:
            self._streaming = False

    def _on_usb_chunk(self, buf_ptr, length, ctx):
        if not self._streaming or not self.dsp or length < 2:
            return
        try:
            import numpy as np  # local fast ref

            self._last_cb_time = time.monotonic()
            # Zero-copy uint8 view over USB buffer, converted to full-scale int16 via 256-entry LUT
            u8 = np.ctypeslib.as_array(buf_ptr, shape=(int(length),))
            n_pairs = int(length) >> 1
            if n_pairs <= 0:
                return
            lut = self._u8_lut
            i16 = lut[u8[0 : n_pairs * 2 : 2]]
            q16 = lut[u8[1 : n_pairs * 2 : 2]]
            self.dsp.push_raw_iq(i16, q16)
        except Exception:
            pass

    def open(self, on_iq_bytes, on_telemetry=None):
        import numpy as np

        # Precompute 256-entry uint8 [0..255] -> int16 [-32640..+32640] lookup table
        self._u8_lut = np.round((np.arange(256, dtype=np.float32) - 127.5) * 256.0).astype(np.int16)

        idx = self._select_device_index()
        raw_name = self.lib.rtlsdr_get_device_name(idx)
        name = raw_name.decode("utf-8", errors="ignore").strip() if raw_name else f"RTL-SDR #{idx}"
        m_buf = ctypes.create_string_buffer(256)
        p_buf = ctypes.create_string_buffer(256)
        s_buf = ctypes.create_string_buffer(256)
        rc_str = self.lib.rtlsdr_get_device_usb_strings(idx, m_buf, p_buf, s_buf)
        manufact = m_buf.value.decode("utf-8", errors="ignore").strip() if rc_str == 0 else ""
        product = p_buf.value.decode("utf-8", errors="ignore").strip() if rc_str == 0 else ""
        self.serial = s_buf.value.decode("utf-8", errors="ignore").strip() if rc_str == 0 else ""

        dev_ptr = ctypes.c_void_p(None)
        err = self.lib.rtlsdr_open(ctypes.byref(dev_ptr), ctypes.c_uint32(idx))
        if err != 0 or not dev_ptr.value:
            raise RuntimeError(
                f"rtlsdr_open(index={idx}) failed (code {err}). "
                "Ensure the dongle is not open in SDR#, SDR++, or another app, and WinUSB is installed via Zadig."
            )
        self.dev = dev_ptr

        self.tuner_type = int(self.lib.rtlsdr_get_tuner_type(self.dev))
        self.tuner_name = TUNER_NAMES.get(self.tuner_type, f"Tuner #{self.tuner_type}")
        self.variant, self.device_name = detect_rtlsdr_variant(name, manufact, product, self.tuner_type)

        # Query exact supported hardware gain steps in tenths of a dB
        ngains = int(self.lib.rtlsdr_get_tuner_gains(self.dev, None))
        if ngains > 0:
            gains_arr = (ctypes.c_int * ngains)()
            got = int(self.lib.rtlsdr_get_tuner_gains(self.dev, gains_arr))
            if got > 0:
                self.tuner_gains_tenths = [int(gains_arr[i]) for i in range(got)]
                self.tuner_gains_db = [round(g / 10.0, 1) for g in self.tuner_gains_tenths]

        # Default direct sampling: V4 uses built-in upconverter (off), V3 uses auto Q-branch on HF
        self.rtl_direct_sampling = "off" if self.variant == "v4" else "auto"

        self.dsp = self._dsp_cls(
            on_frame=on_iq_bytes,
            target_iq_rate=self.target_ws_rate,
            on_telemetry=on_telemetry,
        )
        self.dsp.configure(
            center_freq=self.center_freq,
            vfo_freq=self.vfo_freq,
            span_rate=self.span_rate,
            hw_sample_rate=self.hw_sample_rate,
            span_decim=self.span_decim,
            iq_cancel=self.iq_cancel,
            if_type=0,
        )
        self.dsp.start()

        with self._lock:
            self._apply_all_hw_locked()
            self._start_reader_locked()

        print(
            f"[RTL-SDR Bridge] Streaming {self.device_name} ({self.tuner_name}, S/N {self.serial or 'n/a'}) "
            f"@ {self.span_rate/1e6:.2f} MHz (lib: {self.lib_path})",
            flush=True,
        )
        return self.device_name, self.serial

    def update_config(self, data):
        with self._lock:
            need_restart = False
            freq_changed = False
            gain_changed = False
            rtl_agc_changed = False
            ppm_changed = False
            bias_changed = False
            offset_changed = False

            if "vfo_freq" in data:
                self.vfo_freq = max(500000, min(1766000000, int(data["vfo_freq"])))

            if "rtl_direct_sampling" in data:
                raw_ds = str(data["rtl_direct_sampling"]).lower()
                new_ds = raw_ds if raw_ds in ("auto", "off", "i", "q") else ("off" if self.variant == "v4" else "auto")
                if new_ds != self.rtl_direct_sampling:
                    self.rtl_direct_sampling = new_ds
                    eff = self._effective_direct_sampling(self.center_freq)
                    if eff != self.rtl_direct_sampling_active:
                        need_restart = True

            if "freq" in data:
                new_freq = max(500000, min(1766000000, int(data["freq"])))
                if new_freq != self.center_freq:
                    self.center_freq = new_freq
                    freq_changed = True
                    eff = self._effective_direct_sampling(new_freq)
                    if eff != self.rtl_direct_sampling_active:
                        need_restart = True

            bw_changed = False
            if "sample_rate" in data:
                span_hz, hw_hz, span_dec = resolve_rtlsdr_bandwidth(int(data["sample_rate"]))
                if hw_hz != self.hw_sample_rate:
                    self.hw_sample_rate = hw_hz
                    self.stream_rate = hw_hz
                    need_restart = True
                if span_hz != self.span_rate or span_dec != self.span_decim:
                    bw_changed = True
                self.span_rate = span_hz
                self.span_decim = span_dec

            if "rtl_tuner_agc" in data:
                new_tagc = bool(data["rtl_tuner_agc"])
                if new_tagc != self.rtl_tuner_agc:
                    self.rtl_tuner_agc = new_tagc
                    gain_changed = True

            if "rtl_gain_db" in data:
                new_g = float(data["rtl_gain_db"])
                if abs(new_g - self.rtl_gain_db) >= 0.05:
                    self.rtl_gain_db = new_g
                    if not self.rtl_tuner_agc:
                        gain_changed = True

            if "rtl_agc" in data:
                new_ragc = bool(data["rtl_agc"])
                if new_ragc != self.rtl_agc:
                    self.rtl_agc = new_ragc
                    rtl_agc_changed = True

            if "rtl_ppm" in data:
                new_ppm = max(-200, min(200, int(round(float(data["rtl_ppm"])))))
                if new_ppm != self.rtl_ppm:
                    self.rtl_ppm = new_ppm
                    ppm_changed = True

            if "rtl_offset_tuning" in data:
                new_off = bool(data["rtl_offset_tuning"])
                if new_off != self.rtl_offset_tuning:
                    self.rtl_offset_tuning = new_off
                    offset_changed = True

            if "bias_t" in data:
                new_bias = bool(data["bias_t"])
                if new_bias != self.bias_t:
                    self.bias_t = new_bias
                    bias_changed = True

            if "iq_cancel" in data:
                self.iq_cancel = bool(data["iq_cancel"])

            if self.dsp:
                if "fft_size" in data:
                    self.dsp.configure(fft_size=int(data["fft_size"]))
                if "start_norm" in data or "span_norm" in data:
                    self.dsp.configure(
                        view_start_norm=data.get("start_norm"),
                        view_span_norm=data.get("span_norm"),
                    )
                self.dsp.configure(
                    center_freq=self.center_freq,
                    vfo_freq=self.vfo_freq,
                    span_rate=self.span_rate,
                    hw_sample_rate=self.hw_sample_rate,
                    span_decim=self.span_decim,
                    iq_cancel=self.iq_cancel,
                    if_type=0,
                )

            if not self.dev:
                return

            if need_restart:
                self._stop_reader_locked()
                self._apply_all_hw_locked()
                self._start_reader_locked()
                return

            if freq_changed:
                self._apply_frequency_locked(self.center_freq)
            if bw_changed:
                self._apply_tuner_bandwidth_locked()
            if gain_changed:
                self._apply_gain_locked()
            if rtl_agc_changed:
                self.lib.rtlsdr_set_agc_mode(self.dev, 1 if self.rtl_agc else 0)
            if ppm_changed:
                # librtlsdr returns -2 when setting the same value; safe to ignore non-fatal errors
                self.lib.rtlsdr_set_freq_correction(self.dev, int(self.rtl_ppm))
            if offset_changed and self.rtl_direct_sampling_active == 0:
                try:
                    self.lib.rtlsdr_set_offset_tuning(self.dev, 1 if self.rtl_offset_tuning else 0)
                except Exception:
                    pass
            if bias_changed and self.has_bias_tee:
                try:
                    self.lib.rtlsdr_set_bias_tee(self.dev, 1 if self.bias_t else 0)
                except Exception:
                    pass

    def get_status_fields(self):
        return {
            "hw_family": "rtlsdr",
            "rtlsdr_variant": self.variant,
            "tuner_name": self.tuner_name,
            "tuner_gains_db": list(self.tuner_gains_db),
            "rtl_gain_db": round(float(self.rtl_gain_db), 1),
            "rtl_tuner_agc": bool(self.rtl_tuner_agc),
            "rtl_agc": bool(self.rtl_agc),
            "rtl_direct_sampling": self.rtl_direct_sampling,
            "rtl_direct_sampling_active": int(self.rtl_direct_sampling_active),
            "rtl_ppm": int(self.rtl_ppm),
            "rtl_offset_tuning": bool(self.rtl_offset_tuning),
            "has_bias_tee": bool(self.has_bias_tee),
            "v4_driver_warning": self.v4_driver_warning,
            # [2026-12-15T22:00:00Z] RF front-end facts for the app
            "adc_bits": 8,
            "tuner_bw_hz": int(getattr(self, "tuner_bw_hz", 0)),
            "freq_min_hz": 500000,
            "freq_max_hz": 1766000000,
        }

    def close(self):
        with self._lock:
            self._stop_reader_locked()
            if self.dev:
                # Always turn off Bias-T on disconnect for antenna safety
                if self.has_bias_tee and self.bias_t:
                    try:
                        self.lib.rtlsdr_set_bias_tee(self.dev, 0)
                    except Exception:
                        pass
                try:
                    self.lib.rtlsdr_close(self.dev)
                except Exception:
                    pass
                self.dev = ctypes.c_void_p(None)
        if self.dsp:
            self.dsp.stop()
            self.dsp = None
