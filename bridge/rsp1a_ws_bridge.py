#!/usr/bin/env python3
"""
Changelog (UTC):
- 2027-01-01T20:00:00Z: Follow my radio (bridge/radio_link.py): a real radio on the same frequency and mode; cat_radio_models.
- 2026-12-30T05:10:00Z: Hermes Lite 2 and other openHPSDR Protocol 1 radios on the network, receive only (--hpsdr auto | host,
  bridge/hpsdr_driver.py): hw_family "hpsdr", settings hpsdr_gain_db, hpsdr_att_db, hpsdr_filter_board.
- 2026-12-28T21:58:00Z: a crash or a hang in a radio library writes where it happened to the log (faulthandler).
- 2026-12-30T19:40:00Z: --stop-file and SIGTERM end the bridge in order: the radio is released through its driver first. Before, the
  app ended the process by force, and the SDRplay service needed some seconds to notice that the radio was free.
- 2026-12-28T21:20:00Z: --exit-with-parent (Linux / macOS): the bridge ends when the app that started it is gone, so it does not keep
  the radio, the network server and port 8765. rtl_tcp: the greeting is read completely and checked.
- 2026-12-28T19:19:00Z: KiwiSDR web receivers (--kiwi host:port, bridge/kiwi_sdr.py): one public Kiwi as the radio, within
  the limits its owner set; the bridge ends when the Kiwi ends the reception or no app is connected.
- 2026-12-22T03:00:00Z: SoapyRemote through the bundled library (bridge/soapysdr/), no SoapySDR install needed; a network
  server that cannot be reached ends with one NETWORK_SDR_UNREACHABLE line instead of a traceback; the DSP follows the
  rate a SpyServer / SoapyRemote radio really delivers.
- 2026-12-07T20:32:00Z: Initial local WebSocket I/Q bridge for SDRplay RSP1A (SoapySDR & rsp_tcp).
- 2026-12-07T21:38:00Z: Added direct native SDRplay API v3 ctypes driver (sdrplay_api.dll on Windows /
  libsdrplay_api.so on Linux/macOS) supporting API v3.07-v3.15+ without requiring SoapySDR or rsp_tcp,
- 2026-12-07T21:44:00Z: Made numpy import lazy/guarded so --probe works with Python stdlib alone before pip install.
- 2026-12-07T22:20:00Z: Added selectable 250 kHz–10 MHz bandwidth support (250k/500k/1M/2M Zero-IF @ 2 MSPS ADC
  and 4/6/8/10 MHz ADC rates), decoupled non-blocking USB callback queue, high-res 2048–16384-pt full-span
  Blackman-Harris FFT stream (SPEC frames), and continuous-phase NCO DDC 250 kSPS demod stream (IQDC frames).
- 2026-12-07T22:36:00Z: Tuned USB queue capacity (256), sample-rate-proportional 16ms DSP batching, and
  1024-sample IQDC framing for smooth crackle-free audio across 250 kHz–10 MHz spans.
- 2026-12-07T22:52:00Z: Upgraded FFT engine to support up to 131072-pt (128k) rolling-overlap Blackman-Harris
  FFTs at ~45 FPS with zoomed-window high-definition SPC2 slicing (up to 4096 pure visible bins even at 64x zoom).
- 2026-12-07T23:55:00Z: Added RSP1A Anti-Ghost & Image Rejection suite: Low-IF 1.62 MHz hardware mode (fs=6M ->
  2 MSPS complex stream, zero DC spike & >75 dB IF image rejection), selectable HF Upconverter LO Plan
  (Auto / 120 / 144 / 168 MHz) to eliminate LO-harmonic mirrors, real-time Blind Circularity I/Q Imbalance
  Canceller in Zero-IF, and ADC front-end overload telemetry.
- 2026-12-08T00:44:00Z: Guarded Blind Circularity I/Q imbalance canceller to apply strictly in Zero-IF mode
  (if_type == 0) so Low-IF digital quadrature stays pure for wideband FM Stereo & 57 kHz RDS reception.
- 2026-12-08T01:20:00Z: VHF/FM Broadcast anti-ghost & overload upgrade: added Low-IF 2.048 MHz (8 MSPS -> 2 MSPS)
  to shift Low-IF analog images by 856 kHz and move 6 MHz clock birdies; implemented live SDRplay API v3
  EventCallback (PowerOverloadChange + OverloadMsgAck + live GainChange IFGR/LNA-GR readback); tuned AGC setpoint
  to SDRplay standard -30 dBfs; clamped LNAstate per RSP1A band; and guarded HF-only LO Plan (<60 MHz).
- 2026-12-08T01:40:00Z: Fixed two critical live RSP1A bugs: (1) broadcast live sample_rate in 0.75s status
  telemetry so non-2 MHz bandwidths never bounce back to stale 2 MHz and wipe the waterfall; (2) only dispatch
  sdrplay_api_Update for parameters that actually changed, split by hardware category (Fs/Bw/IF, Frf, Gain, AGC,
  Notches/Bias-T) without clobbering gRdB while IF AGC is active, and log any API error codes.
- 2026-12-09T03:20:00Z: Added optional ETSI TETRA speech codec pipeline (TetraCodecPipeline). When
  bridge/tetra_codec/bin/cdecoder(.exe) + sdecoder(.exe) exist (built by build_tetra_codec.py), the browser
  sends descrambled TCH/S slots ({"cmd":"tetra_tch","bits":hex}) and the bridge streams them through
  'cdecoder - - | sdecoder - -', returning 8 kHz PCM as {"type":"tetra_pcm","pcm":base64 int16 LE}.
  Codec status is announced in device_info ("tetra_codec") and in a {"type":"tetra_codec"} message.
- 2026-12-10T05:00:00Z: Replaced the 8-tap Hann block decimator (2 MSPS -> 250 kSPS IQDC stream and the 250/500 kHz/1 MHz
  span FFT) with a stateful multi-stage Kaiser polyphase FIR decimator (PolyphaseDecimator). The old kernel was only
  7.7 dB down 249 kHz from the VFO, so every signal ~250 kHz (and 500, 750 kHz) away folded onto the tuned frequency:
  40 m FT8 at 7074 kHz played inside a CW signal on 6825 kHz. Now flat to +/-100 kHz and >100 dB down beyond 150 kHz.
- 2026-12-10T05:30:00Z: CAT control (bridge/cat_control.py, v0.2.29-alpha). New commands from the web app:
  {"cmd":"cat_config", enabled, ports:[{port,baud}], rigctld, rigctld_port}, {"cmd":"cat_state", freq, mode},
  {"cmd":"cat_list_ports"}. New messages to the web app: {"type":"cat_ports", ports:[{device,description}]},
  {"type":"cat_status", ...} (every 1 s while CAT is on) and {"type":"cat_set", freq, mode, source} when a program
  (N1MM, WSJT-X, ...) changes the frequency or mode. --cat-host sets the rigctld listen address.
- 2026-12-10T06:00:00Z: cat_ports carries the bridge's Python path/version; new {"cmd":"cat_install_pyserial"} installs
  pyserial into that interpreter, loads it, re-opens the CAT ports and answers {"type":"cat_install", ok, message}
  (v0.2.30-alpha; the app had started the bridge with a different Python than the one pyserial was in).
- 2026-12-10T06:40:00Z: CAT commands run off the asyncio loop (asyncio.to_thread): opening a slow COM port froze the
  FFT and audio, because every frame is sent through this loop (v0.2.31-alpha).
- 2026-12-10T19:40:00Z: Extra receivers (v0.2.35-alpha). {"cmd":"set_aux_vfos","vfos":[{"id":2,"freq":...}, ...]} runs one
  more NCO + PolyphaseDecimator DDC per receiver (up to 5, ids 2..6) on the same block as the main IQDC stream and sends
  each as an 'IQDX' frame: "<4sdII" = b"IQDX", stream centre, rate, receiver id, then int16 I/Q. device_info reports
  "max_aux_vfos". Receivers outside the captured span get no stream, and none run above a 2 MHz span (CPU).
  The streams come from one shared overlap-save FFT channelizer (FftChannelizer), not one NCO + decimator each.
- 2026-12-10T20:30:00Z: Desktop app (v0.2.36-alpha): runs frozen by PyInstaller through bridge/desktop_entry.py;
  the "TETRA codec missing" message points to the app's Help > Install TETRA codec when frozen. No DSP change.
- 2026-12-11T05:30:00Z: Wide bandwidth performance (v0.2.41-alpha, issue #11: WFM audio stopped after a minute or two at
  10 MHz). SampleRing (preallocated int16 ring, two memmoves per stream callback) replaces deque(maxlen=256), which was
  only ~25 ms of slack at 10 MSPS; NcoTable (cached complex64 phasors) replaces a complex128 exp() per sample; the I/Q
  imbalance statistics use every 8th sample; ADC peak without np.abs copies. 10 MSPS now costs ~220 ms of CPU per second
  instead of ~500 (2 MSPS: ~110 instead of ~160). Batches grow when the DSP thread is behind, and more than 0.5 s behind
  it skips to the newest samples (counted, logged). Per-client send backlog limit (waterfall frames dropped first). A
  stream watchdog re-initialises the SDRplay stream after 2 s without samples. GIL switch interval 1 ms. Status messages
  carry dsp_load_pct, dsp_dropped_ms, stream_restarts and frames_skipped.
- 2026-12-11T06:20:00Z: After a user's first test (short gaps, DSP 74..94 %, 444 ms skipped): spectrum FFT on its own thread
  (rsp1a-fft, latest-job slot), 25 fps waterfall while the DSP thread is above 60 %; PolyphaseDecimator as block-matrix
  products (~40 % cheaper); int16 conversion + DC removal + I/Q correction fused; SampleRing 2^24, resync at 1.2 s.
- 2026-12-11T07:00:00Z: OPENBLAS_NUM_THREADS / OMP_NUM_THREADS / MKL_NUM_THREADS default to 1 (set before numpy loads).
- 2026-12-11T07:20:00Z: "dsp_profile" in status messages: DSP thread wall vs CPU time, DDC / spectrum ms per second,
  callbacks per second, process CPU, BLAS threads (diagnosing 56..99 % Bridge DSP on an 8-core PC).
- 2026-12-11T07:40:00Z: Windows: bridge process at ABOVE_NORMAL priority (starved while Windows opened a window).
- 2026-12-11T06:00:00Z: HD Radio (v0.2.42-alpha, bridge/hd_radio.py). {"cmd":"hd_config","enabled":bool,"program":0..7}
  starts the nrsc5 decoder on the ~400 kHz around the main VFO (taken from the wideband block, before the IQDC DDC).
  New messages: {"type":"hd_status", state, station, programs, id3, mer, ber, ...} and 'HDAU' binary frames
  ("<4sII" = b"HDAU", program, 44100, then int16 stereo audio). device_info carries "hd_radio" (library status).
- 2026-12-13T19:40:00Z: Issue #43 (v0.2.57-alpha). (1) LNA "stuck": with IF AGC on, the AGC loop makes its own gain
  updates, so a manual LNA change (sdrplay_api_Update Tuner_Gr) could be refused while one was in flight; the bridge only
  logged it and, having already stored the new state, treated the next identical request as "no change". Updates now
  retry (4 tries, 50..200 ms apart) and a refused one stays pending and is re-sent every 0.5 s until the API takes it.
  (2) LNA Auto: {"cmd":"configure", "lna_auto": true} lets the bridge pick the LNA state (LnaAutoGain): one step more
  attenuation on a front-end / ADC overload, one step more gain when IF AGC has run out of IF gain (weak signal), one
  step more attenuation when IF AGC is near the end of its range; hysteresis and hold times keep it from hunting, and a
  state that overloaded is not left again for 60 s. While Auto is on, "lna_state" from the app is ignored.
  Status messages carry "lna_auto", "lna_state" (the state in use) and "lna_steps_db" (gain reduction of each state).
- 2026-12-13T22:57:00Z: auto-lna-fix (v0.2.60-alpha): Made LNA Auto + IF AGC less aggressive:
  (1) Require sustained ADC clipping (>= 0.92 for 2 consecutive ticks) or real hw_overload instead of single-sample >= 0.80 spikes.
  (2) Only step LNA up on IF AGC when pegged at ceiling (>= 59 dB, or >= 58 dB with ADC peak >= 0.45) for 3 consecutive ticks (min 3 s apart) instead of >= 56 dB every 1.4 s.
  (3) Raise UP_HOLD_S to 1.5 s and pause stepping while UPDATE_TUNER_GR is pending retry so hardware/AGC settle before another step.
  (4) Step-size aware recovery (WEAK_IFGR_DB = 34 capped by 53 - step_db) and shorter 25 s overload floor so sensitivity recovers cleanly without hunting across 19 dB RSP1A cliffs.
  (5) Reset LnaAutoGain floor and apply a 1.5 s settle blanking window (plus clear stale hw_overload) on major frequency (>250 kHz), bandwidth, or IF-mode changes.
- 2026-12-14T21:15:00Z: rtl-sdr-support: Added native RTL-SDR Blog V3 / V4 support (bridge/rtlsdr_driver.py) and
  optional --rtl-tcp relay mode alongside SDRplay API v3. --probe now discovers both SDRplay and RTL-SDR devices;
  new CLI options --driver (auto|sdrplay|rtlsdr), --device-index, --device-serial, and --rtl-tcp allow choosing
  between multiple plugged-in receivers. device_info and status telemetry now include hw_family and RTL-SDR metadata.
- 2026-12-15T22:00:00Z: v0.2.64-alpha RF sensitivity / selectivity (bridge/rf_tools.py):
  (1) Wideband noise blanker on the full-rate stream before the DDC, the extra receivers, HD Radio and the spectrum.
      {"cmd":"configure", "wb_nb": bool, "wb_nb_threshold": 2.0..20 (x robust reference level, default 6)}. Works for
      SDRplay and RTL-SDR (all drivers share WidebandDspProcessor). Status carries "wb_nb" {enabled, threshold,
      blanked_pct, impulses, skipped, capped}.
  (2) Optimize gain: {"cmd":"optimize_gain"} steps the RSP1A LNA states (IF AGC frozen at the current IF gain) or the
      RTL-SDR tuner gains (tuner / RTL AGC off), measures the spectrum noise floor (median FFT bin), ADC peak and
      overload at each, and applies the least gain within 0.7 dB of the best relative SNR with >= 6 dB ADC headroom.
      Messages {"type":"gain_opt", "state": "running"|"done"|"error", "step", "steps", "rows", "chosen", "message"};
      on done, "lna_state" (SDRplay) or "rtl_gain_db" (RTL-SDR). LNA Auto is switched off (the app is told).
      While it runs, gain / AGC keys from the app are ignored.
  (3) IF AGC setpoint: {"cmd":"configure", "agc_setpoint": -50..-15 dBfs} (was fixed at -30).
  (4) Status / device_info carry "adc_bits" (RSP1A: 14 below 6.048 MSPS, 12 to 8.064, 10 to 9.216, else 8; RTL: 8),
      "agc_setpoint" and "noise_floor_db" (median spectrum bin, dBFS).
- 2026-12-16T18:30:00Z: v0.2.77-alpha: SDRplay RSPdx / RSPdx-R2. (1) The radio picked in the app is opened (--device-serial,
  else --device-index with --driver sdrplay); before, an RSP1A / RSP1B was always preferred. (2) RSPdx settings in
  rspDxParams / rspDxTunerParams applied with extension-1 update reasons: {"antenna": "A"|"B"|"C"}, bias_t (port B),
  rf_notch, dab_notch, {"hdr": true}. (3) HDR below 2 MHz: tuner on the nearest HDR frequency, hdrBw from the span,
  Zero-IF; the DSP mixes from the tuner and the spectrum is shifted back to the app's centre (display_center_freq).
  (4) RSPdx LNA tables (19..28 states, 22 in HDR) for clamping, LNA Auto, Optimize gain and the status. Status /
  device_info add sdrplay_model, sdrplay_hw_ver, antenna, antennas, hdr, hdr_active, hdr_rf_hz, hdr_bw_hz, bias_t_port.
- 2026-12-20T15:00:00Z: v0.2.92-alpha: RSP2 / RSP2pro and RSPduo antenna ports. (1) RSP2: {"rsp2_antenna": "A"|"B"|"HIZ"} sets
  rsp2TunerParams.antennaSel / amPortSel (Hi-Z = AM port 1, below 60 MHz); bias_t (port B) and rf_notch go to
  rsp2TunerParams with the Rsp2 update reasons; no DAB notch on the RSP2. (2) RSPduo: opened in single-tuner mode
  (rspDuoMode = Single_Tuner, before it was left as GetDevices reported it); {"rspduo_port": "1"|"2"|"HIZ"} picks
  Tuner 1 (50 ohm), Tuner 2 (50 ohm) or Tuner 1 Hi-Z; changing tuner uses sdrplay_api_SwapRspDuoActiveTuner (falls
  back to release + select + init), settings go to the active tuner's channel and sdrplay_api_Update gets that tuner.
  bias_t (Tuner 2 port), rf_notch (+ Tuner 1 AM notch on Hi-Z), dab_notch in rspDuoTunerParams with the RspDuo
  reasons. (3) RSP2 / RSPduo LNA tables (API spec section 5, incl. 5-state Hi-Z tables). (4) sdrplay_model now also
  "rsp2" / "rspduo"; antenna / antennas / bias_t_port filled for them. Update reasons >= 0x80000000 are passed as a
  signed int.
- 2026-12-22T21:30:00Z: Airspy HF+ / HF+ Discovery and R2 / Mini over USB (bridge/airspy_driver.py): --driver airspyhf | airspy,
  hw_family "airspy", settings airspy_gain_mode / airspy_gain (R2 / Mini) and airspy_hf_agc / airspy_hf_agc_high /
  airspy_hf_att_db / airspy_hf_lna (HF+), bias_t. "span_options" in the status is the bandwidth list of an Airspy or
  SpyServer radio. "iq_rate" is now the I/Q rate really sent (an Airspy HF+ at 768 kHz gives 256 kSPS, not 250).
  Fixed: spectrum of a decimated span lost the samples left over from each block. Bias-T (Airspy, RTL-SDR) goes off when
  the last client disconnects.
"""

import argparse
import asyncio
import base64
import queue
import signal
import subprocess
import ctypes
import faulthandler
import json
import os
import socket
import struct
import sys
import threading
import time

# [2026-12-11T07:00:00Z] One BLAS thread (issue #11): the channel filter is many small matrix products, and numpy's
# OpenBLAS otherwise starts one spinning worker thread per CPU core for each of them. On an 8-core PC that
# kept the bridge at 56..99 % and took CPU from the browser; on the test machine one thread is also ~8 % faster.
# Must be set before numpy is imported. An explicit setting in the environment still wins.
for _blas_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_blas_var, "1")

# [2026-12-07T21:44:00Z] Original: import numpy as np
# Optional imports (numpy and websockets are only required when streaming, not for --probe)
HAS_NUMPY = False
np = None
try:
    import numpy as np  # type: ignore
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

HAS_WEBSOCKETS = False
try:
    import websockets
    HAS_WEBSOCKETS = True
except ImportError:
    HAS_WEBSOCKETS = False

try:
    from network_sdr import SpyServerClient, parse_host_port
    HAS_NETWORK_SDR = True
except ImportError:
    try:
        from bridge.network_sdr import SpyServerClient, parse_host_port
        HAS_NETWORK_SDR = True
    except ImportError:
        SpyServerClient = None
        parse_host_port = None
        HAS_NETWORK_SDR = False
except ImportError:
    HAS_WEBSOCKETS = False

# [2026-12-28T19:19:00Z] KiwiSDR web receivers (bridge/kiwi_sdr.py); None only without numpy, which run_server reports
_kiwi = None
if HAS_NUMPY:
    try:
        import kiwi_sdr as _kiwi
    except ImportError:
        from bridge import kiwi_sdr as _kiwi

# [2026-12-10T05:30:00Z] CAT control (Kenwood TS-2000 on COM ports + rigctld TCP); stdlib + optional pyserial
try:
    import cat_control as _cat
    import radio_link
    from cat_control import CatManager, list_serial_ports
    HAS_CAT = True
except Exception as _cat_err:  # pragma: no cover
    _cat = None
    HAS_CAT = False
    print(f"[RSP1A Bridge] CAT control unavailable: {_cat_err}", file=sys.stderr)

# [2026-12-11T06:00:00Z] HD Radio (NRSC-5) using optional external user-supplied libnrsc5 (bridge/nrsc5/)
try:
    import hd_radio as _hd
    HAS_HD = True
except Exception as _hd_err:  # pragma: no cover
    _hd = None
    HAS_HD = False
    print(f"[RSP1A Bridge] HD Radio unavailable: {_hd_err}", file=sys.stderr)

# [2026-12-25T22:25:00Z] Built-in ADS-B 1090 MHz Mode S decoder (bridge/adsb_decoder.py)
try:
    import adsb_decoder as _adsb
    HAS_ADSB = True
except Exception as _adsb_err:  # pragma: no cover
    try:
        from bridge import adsb_decoder as _adsb  # type: ignore
        HAS_ADSB = True
    except Exception:
        _adsb = None
        HAS_ADSB = False
        print(f"[RSP1A Bridge] ADS-B unavailable: {_adsb_err}", file=sys.stderr)
# Channels of VHF ACARS and VDL Mode 2 for the app's decoder (bridge/datalink_tap.py)
try:
    import datalink_tap as _datalink
except Exception:  # pragma: no cover
    try:
        from bridge import datalink_tap as _datalink  # type: ignore
    except Exception as _datalink_err:
        _datalink = None
        print(f"[RSP1A Bridge] Aircraft data link unavailable: {_datalink_err}", file=sys.stderr)

# Optional external user-supplied AMBE+2 vocoder loader (bridge/ambe2_codec.py; ships no AMBE+2 code/binaries)
try:
    import ambe2_codec as _ambe2
    HAS_AMBE2 = True
except Exception as _ambe2_err:  # pragma: no cover
    try:
        from bridge import ambe2_codec as _ambe2  # type: ignore
        HAS_AMBE2 = True
    except Exception:
        _ambe2 = None
        HAS_AMBE2 = False
        print(f"[RSP1A Bridge] AMBE+2 loader unavailable: {_ambe2_err}", file=sys.stderr)

# [2026-12-14T21:15:00Z] rtl-sdr-support: Native ctypes RTL-SDR Blog V3 / V4 driver
HAS_RTLSDR = False
_rtlsdr = None
try:
    import rtlsdr_driver as _rtlsdr
    HAS_RTLSDR = True
except Exception as _rtl_err:  # pragma: no cover
    _rtlsdr = None
    HAS_RTLSDR = False
    print(f"[RSP1A Bridge] RTL-SDR module unavailable: {_rtl_err}", file=sys.stderr)

# [2026-12-22T21:30:00Z] Airspy HF+ / R2 / Mini over USB
try:
    import airspy_driver as _airspy
except ImportError:
    _airspy = None

# [2026-12-30T05:10:00Z] Hermes Lite 2 / openHPSDR Protocol 1 over the network
try:
    import hpsdr_driver as _hpsdr
except ImportError:
    _hpsdr = None

# [2026-12-15T22:00:00Z] v0.2.64-alpha: wideband noise blanker, gain optimizer, ADC resolution table
try:
    from rf_tools import WidebandNoiseBlanker, GainOptimizer, adc_bits_rsp1a
    HAS_RF_TOOLS = True
except Exception as _rf_err:  # pragma: no cover
    HAS_RF_TOOLS = False
    WidebandNoiseBlanker = None
    GainOptimizer = None

    def adc_bits_rsp1a(adc_rate_hz):
        return 14

    print(f"[RSP1A Bridge] RF tools unavailable: {_rf_err}", file=sys.stderr)

HAS_SOAPY = False
try:
    import SoapySDR
    from SoapySDR import SOAPY_SDR_RX, SOAPY_SDR_CS16
    HAS_SOAPY = True
except ImportError:
    HAS_SOAPY = False

# [2026-12-22T03:00:00Z] Bundled SoapyRemote client library (bridge/soapysdr/), used for --soapy-remote
try:
    _here = os.path.dirname(os.path.abspath(__file__))
    if os.path.join(_here, "soapysdr") not in sys.path:
        sys.path.append(os.path.join(_here, "soapysdr"))
    import soapy_lib as _soapy
except Exception as _soapy_err:
    _soapy = None
    print(f"[Network Bridge] soapy_lib unavailable: {_soapy_err}", file=sys.stderr)


# =============================================================================
# Direct Native SDRplay API v3 ctypes Binding (Windows sdrplay_api.dll / Linux)
# =============================================================================

SDRPLAY_MAX_SER_NO_LEN = 64
SDRPLAY_RSP1_ID = 1
SDRPLAY_RSP1A_ID = 255
SDRPLAY_RSP2_ID = 2
SDRPLAY_RSPduo_ID = 3
SDRPLAY_RSPdx_ID = 4
SDRPLAY_RSP1B_ID = 6
SDRPLAY_RSPdxR2_ID = 7

HW_NAMES = {
    SDRPLAY_RSP1_ID: "SDRplay RSP1",
    SDRPLAY_RSP1A_ID: "SDRplay RSP1A",
    SDRPLAY_RSP2_ID: "SDRplay RSP2",
    SDRPLAY_RSPduo_ID: "SDRplay RSPduo",
    SDRPLAY_RSPdx_ID: "SDRplay RSPdx",
    SDRPLAY_RSP1B_ID: "SDRplay RSP1B",
    SDRPLAY_RSPdxR2_ID: "SDRplay RSPdx-R2",
}

# sdrplay_api_ReasonForUpdateT bitmasks
UPDATE_DEV_FS = 0x00000001
UPDATE_RSP1A_BIAS_T = 0x00000010
UPDATE_RSP1A_RF_NOTCH = 0x00000020
UPDATE_RSP1A_DAB_NOTCH = 0x00000040
UPDATE_TUNER_GR = 0x00008000
UPDATE_TUNER_FRF = 0x00020000
UPDATE_TUNER_BW = 0x00040000
UPDATE_TUNER_IF_TYPE = 0x00080000
UPDATE_TUNER_LO_MODE = 0x00200000
UPDATE_CTRL_AGC = 0x01000000
UPDATE_CTRL_OVERLOAD_ACK = 0x04000000

# sdrplay_api_EventT enum values
EVENT_GAIN_CHANGE = 0
EVENT_POWER_OVERLOAD_CHANGE = 1
OVERLOAD_DETECTED = 0
OVERLOAD_CORRECTED = 1

# sdrplay_api_LoModeT enum values
LO_MODE_ENUM = {
    "auto": 1,   # sdrplay_api_LO_Auto
    "120": 2,    # sdrplay_api_LO_120MHz
    "144": 3,    # sdrplay_api_LO_144MHz
    "168": 4,    # sdrplay_api_LO_168MHz
}


# [2026-12-16T18:30:00Z] v0.2.76-alpha: RSPdx / RSPdx-R2 (SDRplay API v3.15 spec, sections 2.7-2.9, 3.17 and 5).
# The RSPdx's own settings live in devParams->rspDxParams (HDR, bias-T, antenna, notches) and
# rxChannelA->rspDxTunerParams (HDR bandwidth); they are applied with the extension-1 update reasons below.
UPDATE_EXT1_NONE = 0x00000000
UPDATE_EXT1_RSPDX_HDR_ENABLE = 0x00000001
UPDATE_EXT1_RSPDX_BIAS_T = 0x00000002
UPDATE_EXT1_RSPDX_ANTENNA = 0x00000004
UPDATE_EXT1_RSPDX_RF_NOTCH = 0x00000008
UPDATE_EXT1_RSPDX_DAB_NOTCH = 0x00000010
UPDATE_EXT1_RSPDX_HDR_BW = 0x00000020

RSPDX_HW_IDS = (SDRPLAY_RSPdx_ID, SDRPLAY_RSPdxR2_ID)
# sdrplay_api_RspDx_AntennaSelectT: A = 0, B = 1, C = 2 (A and B: SMA, 1 kHz-2 GHz; C: BNC, 1 kHz-200 MHz)
RSPDX_ANTENNAS = {"A": 0, "B": 1, "C": 2}
# HDR mode (below 2 MHz): the tuner must sit on one of these frequencies (500 kHz and 2 MHz hardware low-pass)
RSPDX_HDR_FREQS = (135000, 175000, 220000, 250000, 340000, 475000, 516000, 875000, 1125000, 1900000)
RSPDX_HDR_MAX_HZ = 2000000
# sdrplay_api_RspDx_HdrModeBwT: 0 = 0.2 MHz, 1 = 0.5 MHz, 2 = 1.2 MHz, 3 = 1.7 MHz (API default)
RSPDX_HDR_BW_HZ = (200000, 500000, 1200000, 1700000)

# LNA gain reduction (dB) of every LNA state, per band (API spec section 5, RSPdx / RSPdx-R2)
RSPDX_LNA_GR_HDR_DB = (0, 3, 6, 9, 12, 15, 18, 21, 24, 25, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60)
RSPDX_LNA_GR_DB = (
    (12000000, (0, 3, 6, 9, 12, 15, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60)),
    (50000000, (0, 3, 6, 9, 12, 15, 18, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60)),
    (60000000, (0, 3, 6, 9, 12, 20, 23, 26, 29, 32, 35, 38, 44, 47, 50, 53, 56, 59, 62, 65, 68, 71, 74, 77, 80)),
    (250000000, (0, 3, 6, 9, 12, 15, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60, 63, 66, 69, 72, 75, 78,
                 81, 84)),
    (420000000, (0, 3, 6, 9, 12, 15, 18, 24, 27, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60, 63, 66, 69, 72, 75,
                 78, 81, 84)),
    (1000000000, (0, 7, 10, 13, 16, 19, 22, 25, 31, 34, 37, 40, 43, 46, 49, 52, 55, 58, 61, 64, 67)),
    (2000000001, (0, 5, 8, 11, 14, 17, 20, 32, 35, 38, 41, 44, 47, 50, 53, 56, 59, 62, 65)),
)


def rspdx_lna_steps_db(freq_hz: int, hdr: bool = False):
    """[2026-12-16T18:30:00Z] RSPdx gain reduction in dB of every LNA state at this frequency (index = state)."""
    if hdr:
        return RSPDX_LNA_GR_HDR_DB
    for top, steps in RSPDX_LNA_GR_DB:
        if freq_hz < top:
            return steps
    return RSPDX_LNA_GR_DB[-1][1]


def rspdx_hdr_plan(center_hz: int, span_hz: int):
    """
    [2026-12-16T18:30:00Z] HDR mode: the tuner frequency (nearest allowed HDR frequency to the requested centre) and
    the HDR bandwidth enum for the span (0.2 / 0.5 / 1.2 / 1.7 MHz, the narrowest that covers it). Returns None above
    2 MHz, where HDR does not apply.
    """
    if int(center_hz) >= RSPDX_HDR_MAX_HZ:
        return None
    rf = min(RSPDX_HDR_FREQS, key=lambda f: abs(f - int(center_hz)))
    bw = 3
    for i, hz in enumerate(RSPDX_HDR_BW_HZ):
        if int(span_hz) <= hz + 50000:
            bw = i
            break
    return rf, bw


def rsp1a_max_lna_state(freq_hz: int) -> int:
    """Official RSP1A valid max LNAstate index per RF front-end band."""
    if freq_hz < 60000000:
        return 6   # 0..6 (0..61 dB RF atten on HF)
    if freq_hz < 1000000000:
        return 9   # 0..9 (0..61 dB RF atten on 60-1000 MHz VHF/FM/UHF)
    return 8       # 0..8 (1000-2000 MHz L-band)


# [2026-12-13T19:40:00Z] Issue #43: RSP1A LNA gain reduction (dB) of each LNAstate per band (SDRplay API spec, RSP1A)
RSP1A_LNA_GR_DB = (
    (60000000, (0, 6, 12, 18, 37, 42, 61)),
    (420000000, (0, 6, 12, 18, 20, 26, 32, 38, 57, 62)),
    (1000000000, (0, 7, 13, 19, 20, 27, 33, 39, 45, 64)),
    (2000000001, (0, 6, 12, 20, 26, 32, 38, 43, 62)),
)


def rsp1a_lna_steps_db(freq_hz: int):
    """Gain reduction in dB of every LNAstate at this frequency (index = state)."""
    for top, steps in RSP1A_LNA_GR_DB:
        if freq_hz < top:
            return steps
    return RSP1A_LNA_GR_DB[-1][1]


# [2026-12-20T15:00:00Z] v0.2.92-alpha: RSP2 / RSP2pro and RSPduo (SDRplay API v3.15 spec, sdrplay_api_rsp2.h / _rspDuo.h, section 5)
UPDATE_RSP2_BIAS_T = 0x00000080
UPDATE_RSP2_AM_PORT = 0x00000100
UPDATE_RSP2_ANTENNA = 0x00000200
UPDATE_RSP2_RF_NOTCH = 0x00000400
UPDATE_RSPDUO_BIAS_T = 0x08000000
UPDATE_RSPDUO_AM_PORT = 0x10000000
UPDATE_RSPDUO_AM_NOTCH = 0x20000000
UPDATE_RSPDUO_RF_NOTCH = 0x40000000
UPDATE_RSPDUO_DAB_NOTCH = 0x80000000

# sdrplay_api_Rsp2_AntennaSelectT: A = 5, B = 6; sdrplay_api_Rsp2_AmPortSelectT: AMPORT_1 (Hi-Z) = 1, AMPORT_2 = 0.
# Port -> (antennaSel, amPortSel). A and B: SMA 50 ohm; Hi-Z: the high-impedance HF input (AM port, below 60 MHz).
RSP2_ANTENNAS = {"A": (5, 0), "B": (6, 0), "HIZ": (5, 1)}
# sdrplay_api_TunerSelectT: Tuner_A = 1, Tuner_B = 2; sdrplay_api_RspDuo_AmPortSelectT: AMPORT_1 (Hi-Z) = 1.
# Port -> (tuner, tuner1AmPortSel). "1" / "2": the 50 ohm SMA of Tuner 1 / Tuner 2; "HIZ": Tuner 1's Hi-Z input.
RSPDUO_PORTS = {"1": (1, 0), "2": (2, 0), "HIZ": (1, 1)}
RSPDUO_MODE_SINGLE_TUNER = 1
# The Hi-Z / AM port is used below this frequency only (the API switches to the 50 ohm path above it)
HIZ_MAX_HZ = 60000000

# LNA gain reduction (dB) of every LNA state, per band (API spec section 5)
RSP2_LNA_GR_DB = (
    (420000000, (0, 10, 15, 21, 24, 34, 39, 45, 64)),
    (1000000000, (0, 7, 10, 17, 22, 41)),
    (2000000001, (0, 5, 21, 15, 15, 34)),
)
RSP2_LNA_GR_HIZ_DB = (0, 6, 12, 18, 37)
RSPDUO_LNA_GR_DB = (
    (60000000, (0, 6, 12, 18, 37, 42, 61)),
    (420000000, (0, 6, 12, 18, 20, 26, 32, 38, 57, 62)),
    (1000000000, (0, 7, 13, 19, 20, 27, 33, 39, 45, 64)),
    (2000000001, (0, 6, 12, 20, 26, 32, 38, 43, 62)),
)
RSPDUO_LNA_GR_HIZ_DB = (0, 6, 12, 18, 37)


def _band_steps(table, freq_hz: int):
    for top, steps in table:
        if freq_hz < top:
            return steps
    return table[-1][1]


def rsp2_lna_steps_db(freq_hz: int, hiz: bool = False):
    """[2026-12-20T15:00:00Z] RSP2 / RSP2pro gain reduction in dB of every LNA state (Hi-Z port below 60 MHz: 5 states)."""
    if hiz and int(freq_hz) < HIZ_MAX_HZ:
        return RSP2_LNA_GR_HIZ_DB
    return _band_steps(RSP2_LNA_GR_DB, int(freq_hz))


def rspduo_lna_steps_db(freq_hz: int, hiz: bool = False):
    """[2026-12-20T15:00:00Z] RSPduo gain reduction in dB of every LNA state (Tuner 1 Hi-Z below 60 MHz: 5 states)."""
    if hiz and int(freq_hz) < HIZ_MAX_HZ:
        return RSPDUO_LNA_GR_HIZ_DB
    return _band_steps(RSPDUO_LNA_GR_DB, int(freq_hz))


def _c_int(v: int) -> int:
    """[2026-12-20T15:00:00Z] Update reason bitmask as a signed 32-bit int (RspDuo_RfDabNotchControl is 0x80000000)."""
    v = int(v) & 0xFFFFFFFF
    return v - 0x100000000 if v >= 0x80000000 else v


def sdrplay_model_key(hw_ver: int) -> str:
    """[2026-12-20T15:00:00Z] Model key sent to the app as sdrplay_model."""
    hw = int(hw_ver)
    if hw in RSPDX_HW_IDS:
        return "rspdx"
    if hw == SDRPLAY_RSP2_ID:
        return "rsp2"
    if hw == SDRPLAY_RSPduo_ID:
        return "rspduo"
    if hw == SDRPLAY_RSP1B_ID:
        return "rsp1b"
    return "rsp1a"


class LnaAutoGain:
    """
    [2026-12-13T19:40:00Z] Issue #43: "Auto" LNA state. Called about every 0.75 s with the latest telemetry; returns
    the new LNA state, or None to keep the current one. Aims for the most RF gain (best sensitivity) that does not
    overload the front-end, and keeps the IF AGC inside its working range:
      - overload (hardware PowerOverload, or sustained ADC peak >= OVERLOAD_PEAK for ADC_OVERLOAD_TICKS): one state
        more attenuation, at most every UP_HOLD_S; that state becomes a floor for FLOOR_HOLD_S so Auto does not walk
        straight back into the overload.
      - IF AGC on and pegged at ceiling (ifgr_db >= STRONG_IFGR_DB, or >= STRONG_HOT_IFGR_DB with ADC peak rising)
        for STRONG_HOLD_TICKS: one state more attenuation, at most every STRONG_UP_HOLD_S.
      - IF AGC on and IF gain reduction <= min(WEAK_IFGR_DB, DOWN_MARGIN_DB - step_db): one state less attenuation,
        at most every DOWN_HOLD_S and only QUIET_S after the last overload (step-size aware so 19 dB cliffs never hunt).
      - IF AGC off: sustained ADC peak guides it (below QUIET_PEAK: more gain, above HOT_PEAK for HOT_HOLD_TICKS: less).
    [2026-12-13T22:57:00Z] auto-lna-fix: Tuned thresholds, sustained-tick debouncing, pending-update wait, and
    retune reset/settle blanking so Auto LNA never over-attenuates on normal bands or static spikes.
    """

    # [2026-12-13T22:57:00Z] Original: OVERLOAD_PEAK = 0.80
    OVERLOAD_PEAK = 0.92
    ADC_OVERLOAD_TICKS = 2
    # [2026-12-13T22:57:00Z] Original: HOT_PEAK = 0.50
    HOT_PEAK = 0.65
    HOT_HOLD_TICKS = 2
    # [2026-12-13T22:57:00Z] Original: QUIET_PEAK = 0.08
    QUIET_PEAK = 0.10
    # [2026-12-13T22:57:00Z] Original: WEAK_IFGR_DB = 25
    WEAK_IFGR_DB = 34
    DOWN_MARGIN_DB = 53
    # [2026-12-13T22:57:00Z] Original: STRONG_IFGR_DB = 56
    STRONG_IFGR_DB = 59
    STRONG_HOT_IFGR_DB = 58
    STRONG_HOT_PEAK = 0.45
    STRONG_HOLD_TICKS = 3
    # [2026-12-13T22:57:00Z] Original: UP_HOLD_S = 0.7
    UP_HOLD_S = 1.5
    STRONG_UP_HOLD_S = 3.0
    DOWN_HOLD_S = 3.0
    # [2026-12-13T22:57:00Z] Original: QUIET_S = 8.0
    QUIET_S = 6.0
    # [2026-12-13T22:57:00Z] Original: FLOOR_HOLD_S = 60.0
    FLOOR_HOLD_S = 25.0
    RETUNE_SETTLE_S = 1.5

    def __init__(self):
        self.reset()

    def reset(self):
        self.last_change = -1e9
        self.last_overload = -1e9
        self.floor = 0
        self.floor_until = -1e9
        self.settle_until = -1e9
        self._adc_overload_ticks = 0
        self._strong_ticks = 0
        self._hot_ticks = 0

    def on_retune(self, now):
        """[2026-12-13T22:57:00Z] Clear stale overload floor from previous band and wait briefly for tuner/AGC settle."""
        self.floor = 0
        self.floor_until = -1e9
        self.last_overload = -1e9
        self.settle_until = now + self.RETUNE_SETTLE_S
        self._adc_overload_ticks = 0
        self._strong_ticks = 0
        self._hot_ticks = 0

    # [2026-12-13T22:57:00Z] Original: def step(self, now, *, lna, max_lna, overload, adc_peak, agc_on, ifgr_db):
    def step(self, now, *, lna, max_lna, overload, adc_peak, agc_on, ifgr_db, steps_db=None, pending_gr=False):
        lna = int(max(0, min(max_lna, lna)))
        if now < self.settle_until or pending_gr:
            return None

        if adc_peak >= self.OVERLOAD_PEAK:
            self._adc_overload_ticks += 1
        else:
            self._adc_overload_ticks = 0

        floor = self.floor if now < self.floor_until else 0
        # [2026-12-13T22:57:00Z] Original: overloaded = bool(overload) or adc_peak >= self.OVERLOAD_PEAK
        overloaded = bool(overload) or self._adc_overload_ticks >= self.ADC_OVERLOAD_TICKS
        new = None
        if overloaded:
            self.last_overload = now
            self._strong_ticks = 0
            self._hot_ticks = 0
            if lna < max_lna and now - self.last_change >= self.UP_HOLD_S:
                new = lna + 1
                self.floor = new
                self.floor_until = now + self.FLOOR_HOLD_S
                self._adc_overload_ticks = 0
        elif agc_on:
            self._hot_ticks = 0
            pegged = (
                ifgr_db >= self.STRONG_IFGR_DB
                or (ifgr_db >= self.STRONG_HOT_IFGR_DB and adc_peak >= self.STRONG_HOT_PEAK)
            )
            if pegged:
                self._strong_ticks += 1
            else:
                self._strong_ticks = 0

            # Step-size aware recovery threshold: ensure stepping down leaves IF AGC safely below ceiling
            step_db = 6
            if steps_db and 0 < lna < len(steps_db):
                step_db = max(1, int(steps_db[lna]) - int(steps_db[lna - 1]))
            weak_thresh = min(self.WEAK_IFGR_DB, self.DOWN_MARGIN_DB - step_db)

            # [2026-12-13T22:57:00Z] Original: if ifgr_db >= self.STRONG_IFGR_DB and lna < max_lna and now - self.last_change >= self.UP_HOLD_S * 2:
            if (self._strong_ticks >= self.STRONG_HOLD_TICKS and lna < max_lna
                    and now - self.last_change >= self.STRONG_UP_HOLD_S):
                new = lna + 1
                self._strong_ticks = 0
            # [2026-12-13T22:57:00Z] Original: elif (ifgr_db <= self.WEAK_IFGR_DB and lna > floor and now - self.last_change >= self.DOWN_HOLD_S
            elif (ifgr_db <= weak_thresh and lna > floor and now - self.last_change >= self.DOWN_HOLD_S
                  and now - self.last_overload >= self.QUIET_S):
                new = lna - 1
        else:
            self._strong_ticks = 0
            if adc_peak >= self.HOT_PEAK:
                self._hot_ticks += 1
            else:
                self._hot_ticks = 0
            # [2026-12-13T22:57:00Z] Original: if adc_peak >= self.HOT_PEAK and lna < max_lna and now - self.last_change >= self.UP_HOLD_S * 2:
            if (self._hot_ticks >= self.HOT_HOLD_TICKS and lna < max_lna
                    and now - self.last_change >= self.STRONG_UP_HOLD_S):
                new = lna + 1
                self._hot_ticks = 0
            elif (adc_peak <= self.QUIET_PEAK and lna > floor and now - self.last_change >= self.DOWN_HOLD_S
                  and now - self.last_overload >= self.QUIET_S):
                new = lna - 1
        if new is not None and new != lna:
            self.last_change = now
            return new
        return None


# 2026-12-07T21:39:00Z: Support both v3.07-v3.13 and v3.14+ DeviceT layouts and auto-detect from installed sdrplay_api.h
class sdrplay_api_DeviceT_v307(ctypes.Structure):
    _fields_ = [
        ("SerNo", ctypes.c_char * SDRPLAY_MAX_SER_NO_LEN),
        ("hwVer", ctypes.c_ubyte),
        ("tuner", ctypes.c_int),
        ("rspDuoMode", ctypes.c_int),
        ("rspDuoSampleFreq", ctypes.c_double),
        ("dev", ctypes.c_void_p),
    ]


class sdrplay_api_DeviceT_v314_end(ctypes.Structure):
    _fields_ = [
        ("SerNo", ctypes.c_char * SDRPLAY_MAX_SER_NO_LEN),
        ("hwVer", ctypes.c_ubyte),
        ("tuner", ctypes.c_int),
        ("rspDuoMode", ctypes.c_int),
        ("rspDuoSampleFreq", ctypes.c_double),
        ("dev", ctypes.c_void_p),
        ("valid", ctypes.c_ubyte),
    ]


class sdrplay_api_DeviceT_v314_mid(ctypes.Structure):
    _fields_ = [
        ("SerNo", ctypes.c_char * SDRPLAY_MAX_SER_NO_LEN),
        ("hwVer", ctypes.c_ubyte),
        ("tuner", ctypes.c_int),
        ("rspDuoMode", ctypes.c_int),
        ("valid", ctypes.c_ubyte),
        ("rspDuoSampleFreq", ctypes.c_double),
        ("dev", ctypes.c_void_p),
    ]


def select_device_struct(api_ver, lib_path=None):
    """Detect exact sdrplay_api_DeviceT struct layout from installed sdrplay_api.h if available."""
    inc_candidates = []
    if lib_path and os.path.isabs(lib_path):
        inc_candidates.append(os.path.join(os.path.dirname(os.path.dirname(lib_path)), "inc", "sdrplay_api.h"))
    if sys.platform == "win32":
        prog = os.environ.get("ProgramFiles", r"C:\Program Files")
        inc_candidates.append(os.path.join(prog, "SDRplay", "API", "inc", "sdrplay_api.h"))
    else:
        inc_candidates.append("/usr/local/include/sdrplay_api.h")

    for hdr in inc_candidates:
        if os.path.exists(hdr):
            try:
                text = open(hdr, "r", encoding="utf-8", errors="ignore").read()
                idx = text.find("sdrplay_api_DeviceT;")
                if idx > 0:
                    start = text.rfind("typedef struct", 0, idx)
                    block = text[start:idx] if start >= 0 else ""
                    if "valid;" in block:
                        if block.find("valid;") < block.find("rspDuoSampleFreq"):
                            return sdrplay_api_DeviceT_v314_mid
                        return sdrplay_api_DeviceT_v314_end
                    return sdrplay_api_DeviceT_v307
            except OSError:
                pass
    return sdrplay_api_DeviceT_v314_end if api_ver >= 3.135 else sdrplay_api_DeviceT_v307


class sdrplay_api_FsFreqT(ctypes.Structure):
    _fields_ = [
        ("fsHz", ctypes.c_double),
        ("syncUpdate", ctypes.c_ubyte),
        ("reCal", ctypes.c_ubyte),
    ]


class sdrplay_api_SyncUpdateT(ctypes.Structure):
    _fields_ = [
        ("sampleNum", ctypes.c_uint),
        ("period", ctypes.c_uint),
    ]


class sdrplay_api_ResetFlagsT(ctypes.Structure):
    _fields_ = [
        ("resetGainUpdate", ctypes.c_ubyte),
        ("resetRfUpdate", ctypes.c_ubyte),
        ("resetFsUpdate", ctypes.c_ubyte),
    ]


class sdrplay_api_Rsp1aParamsT(ctypes.Structure):
    _fields_ = [
        ("rfNotchEnable", ctypes.c_ubyte),
        ("rfDabNotchEnable", ctypes.c_ubyte),
    ]


class sdrplay_api_Rsp2ParamsT(ctypes.Structure):
    _fields_ = [
        ("extRefOutputEn", ctypes.c_ubyte),
    ]


class sdrplay_api_RspDuoParamsT(ctypes.Structure):
    _fields_ = [
        ("extRefOutputEn", ctypes.c_int),
    ]


class sdrplay_api_RspDxParamsT(ctypes.Structure):
    _fields_ = [
        ("hdrEnable", ctypes.c_ubyte),
        ("biasTEnable", ctypes.c_ubyte),
        ("antennaSel", ctypes.c_int),
        ("rfNotchEnable", ctypes.c_ubyte),
        ("rfDabNotchEnable", ctypes.c_ubyte),
    ]


class sdrplay_api_DevParamsT(ctypes.Structure):
    _fields_ = [
        ("ppm", ctypes.c_double),
        ("fsFreq", sdrplay_api_FsFreqT),
        ("syncUpdate", sdrplay_api_SyncUpdateT),
        ("resetFlags", sdrplay_api_ResetFlagsT),
        ("mode", ctypes.c_int),
        ("samplesPerPkt", ctypes.c_uint),
        ("rsp1aParams", sdrplay_api_Rsp1aParamsT),
        ("rsp2Params", sdrplay_api_Rsp2ParamsT),
        ("rspDuoParams", sdrplay_api_RspDuoParamsT),
        ("rspDxParams", sdrplay_api_RspDxParamsT),
    ]


class sdrplay_api_GainValuesT(ctypes.Structure):
    _fields_ = [
        ("curr", ctypes.c_float),
        ("max", ctypes.c_float),
        ("min", ctypes.c_float),
    ]


class sdrplay_api_GainT(ctypes.Structure):
    _fields_ = [
        ("gRdB", ctypes.c_int),
        ("LNAstate", ctypes.c_ubyte),
        ("syncUpdate", ctypes.c_ubyte),
        ("minGr", ctypes.c_int),
        ("gainVals", sdrplay_api_GainValuesT),
    ]


class sdrplay_api_RfFreqT(ctypes.Structure):
    _fields_ = [
        ("rfHz", ctypes.c_double),
        ("syncUpdate", ctypes.c_ubyte),
    ]


class sdrplay_api_DcOffsetTunerT(ctypes.Structure):
    _fields_ = [
        ("dcCal", ctypes.c_ubyte),
        ("speedUp", ctypes.c_ubyte),
        ("trackTime", ctypes.c_int),
        ("refreshRateTime", ctypes.c_int),
    ]


class sdrplay_api_TunerParamsT(ctypes.Structure):
    _fields_ = [
        ("bwType", ctypes.c_int),
        ("ifType", ctypes.c_int),
        ("loMode", ctypes.c_int),
        ("gain", sdrplay_api_GainT),
        ("rfFreq", sdrplay_api_RfFreqT),
        ("dcOffsetTuner", sdrplay_api_DcOffsetTunerT),
    ]


class sdrplay_api_DcOffsetT(ctypes.Structure):
    _fields_ = [
        ("DCenable", ctypes.c_ubyte),
        ("IQenable", ctypes.c_ubyte),
    ]


class sdrplay_api_DecimationT(ctypes.Structure):
    _fields_ = [
        ("enable", ctypes.c_ubyte),
        ("decimationFactor", ctypes.c_ubyte),
        ("wideBandSignal", ctypes.c_ubyte),
    ]


class sdrplay_api_AgcT(ctypes.Structure):
    _fields_ = [
        ("enable", ctypes.c_int),
        ("setPoint_dBfs", ctypes.c_int),
        ("attack_ms", ctypes.c_ushort),
        ("decay_ms", ctypes.c_ushort),
        ("decay_delay_ms", ctypes.c_ushort),
        ("decay_threshold_dB", ctypes.c_ushort),
        ("syncUpdate", ctypes.c_int),
    ]


class sdrplay_api_ControlParamsT(ctypes.Structure):
    _fields_ = [
        ("dcOffset", sdrplay_api_DcOffsetT),
        ("decimation", sdrplay_api_DecimationT),
        ("agc", sdrplay_api_AgcT),
        ("adsbMode", ctypes.c_int),
    ]


class sdrplay_api_Rsp1aTunerParamsT(ctypes.Structure):
    _fields_ = [
        ("biasTEnable", ctypes.c_ubyte),
    ]


class sdrplay_api_Rsp2TunerParamsT(ctypes.Structure):
    _fields_ = [
        ("biasTEnable", ctypes.c_ubyte),
        ("amPortSel", ctypes.c_int),
        ("antennaSel", ctypes.c_int),
        ("rfNotchEnable", ctypes.c_ubyte),
    ]


class sdrplay_api_RspDuoTunerParamsT(ctypes.Structure):
    _fields_ = [
        ("biasTEnable", ctypes.c_ubyte),
        ("tuner1AmPortSel", ctypes.c_int),
        ("tuner1AmNotchEnable", ctypes.c_ubyte),
        ("rfNotchEnable", ctypes.c_ubyte),
        ("rfDabNotchEnable", ctypes.c_ubyte),
        ("resetSlaveFlags", ctypes.c_ubyte * 4),
    ]


class sdrplay_api_RspDxTunerParamsT(ctypes.Structure):
    _fields_ = [
        ("hdrBw", ctypes.c_int),
    ]


class sdrplay_api_RxChannelParamsT(ctypes.Structure):
    _fields_ = [
        ("tunerParams", sdrplay_api_TunerParamsT),
        ("ctrlParams", sdrplay_api_ControlParamsT),
        ("rsp1aTunerParams", sdrplay_api_Rsp1aTunerParamsT),
        ("rsp2TunerParams", sdrplay_api_Rsp2TunerParamsT),
        ("rspDuoTunerParams", sdrplay_api_RspDuoTunerParamsT),
        ("rspDxTunerParams", sdrplay_api_RspDxTunerParamsT),
    ]


class sdrplay_api_DeviceParamsT(ctypes.Structure):
    _fields_ = [
        ("devParams", ctypes.POINTER(sdrplay_api_DevParamsT)),
        ("rxChannelA", ctypes.POINTER(sdrplay_api_RxChannelParamsT)),
        ("rxChannelB", ctypes.POINTER(sdrplay_api_RxChannelParamsT)),
    ]


class sdrplay_api_StreamCbParamsT(ctypes.Structure):
    _fields_ = [
        ("firstSampleNum", ctypes.c_uint),
        ("grChanged", ctypes.c_int),
        ("rfChanged", ctypes.c_int),
        ("fsChanged", ctypes.c_int),
        ("numSamples", ctypes.c_uint),
    ]


class sdrplay_api_GainCbParamT(ctypes.Structure):
    _fields_ = [
        ("gRdB", ctypes.c_uint),
        ("lnaGRdB", ctypes.c_uint),
        ("currGain", ctypes.c_double),
    ]


class sdrplay_api_PowerOverloadCbParamT(ctypes.Structure):
    _fields_ = [
        ("powerOverloadChangeType", ctypes.c_int),
    ]


class sdrplay_api_RspDuoModeCbParamT(ctypes.Structure):
    _fields_ = [
        ("modeChangeType", ctypes.c_int),
    ]


class sdrplay_api_EventParamsT(ctypes.Union):
    _fields_ = [
        ("gainParams", sdrplay_api_GainCbParamT),
        ("powerOverloadParams", sdrplay_api_PowerOverloadCbParamT),
        ("rspDuoModeParams", sdrplay_api_RspDuoModeCbParamT),
    ]


STREAM_CB_TYPE = ctypes.CFUNCTYPE(
    None,
    ctypes.POINTER(ctypes.c_short),
    ctypes.POINTER(ctypes.c_short),
    ctypes.POINTER(sdrplay_api_StreamCbParamsT),
    ctypes.c_uint,
    ctypes.c_uint,
    ctypes.c_void_p,
)

# [2026-12-08T01:20:00Z] Original: EVENT_CB_TYPE took ctypes.c_void_p for params
EVENT_CB_TYPE = ctypes.CFUNCTYPE(
    None,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.POINTER(sdrplay_api_EventParamsT),
    ctypes.c_void_p,
)


class sdrplay_api_CallbackFnsT(ctypes.Structure):
    _fields_ = [
        ("StreamACbFn", STREAM_CB_TYPE),
        ("StreamBCbFn", STREAM_CB_TYPE),
        ("EventCbFn", EVENT_CB_TYPE),
    ]


def find_sdrplay_library():
    """Locate the native SDRplay API v3 shared library on Windows, Linux, or macOS."""
    candidates = []
    if sys.platform == "win32":
        prog_files = os.environ.get("ProgramFiles", r"C:\Program Files")
        prog_x86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
        arch_dir = "x64" if ctypes.sizeof(ctypes.c_void_p) == 8 else "x86"
        candidates = [
            os.path.join(prog_files, "SDRplay", "API", arch_dir, "sdrplay_api.dll"),
            os.path.join(prog_files, "SDRplay", "API", "x64", "sdrplay_api.dll"),
            os.path.join(prog_x86, "SDRplay", "API", "x86", "sdrplay_api.dll"),
            "sdrplay_api.dll",
        ]
    elif sys.platform == "darwin":
        candidates = ["/usr/local/lib/libsdrplay_api.dylib", "libsdrplay_api.dylib"]
    else:
        candidates = [
            "/usr/local/lib/libsdrplay_api.so",
            "/usr/lib/libsdrplay_api.so",
            "libsdrplay_api.so",
        ]

    for p in candidates:
        if os.path.isabs(p) and not os.path.exists(p):
            continue
        try:
            return ctypes.CDLL(p), p
        except OSError:
            continue
    return None, None


def probe_native_sdrplay():
    """Query the running SDRplayAPIService via native API v3 and list available devices."""
    lib, lib_path = find_sdrplay_library()
    if lib is None:
        return {
            "libraryFound": False,
            "apiOpen": False,
            "apiVersion": None,
            "devices": [],
            "error": "sdrplay_api library not found on system.",
        }

    lib.sdrplay_api_Open.restype = ctypes.c_int
    lib.sdrplay_api_Close.restype = ctypes.c_int
    lib.sdrplay_api_ApiVersion.argtypes = [ctypes.POINTER(ctypes.c_float)]
    lib.sdrplay_api_ApiVersion.restype = ctypes.c_int
    lib.sdrplay_api_LockDeviceApi.restype = ctypes.c_int
    lib.sdrplay_api_UnlockDeviceApi.restype = ctypes.c_int

    err = lib.sdrplay_api_Open()
    if err != 0:
        return {
            "libraryFound": True,
            "libraryPath": lib_path,
            "apiOpen": False,
            "apiVersion": None,
            "devices": [],
            "error": f"sdrplay_api_Open failed (err={err}). Ensure SDRplayAPIService is running.",
        }

    try:
        ver = ctypes.c_float(0.0)
        lib.sdrplay_api_ApiVersion(ctypes.byref(ver))
        api_ver = round(float(ver.value), 2)

        # 2026-12-07T21:39:00Z: Replaced hardcoded v314 check with header-aware select_device_struct
        # DeviceStruct = sdrplay_api_DeviceT_v314 if api_ver >= 3.135 else sdrplay_api_DeviceT_v307
        DeviceStruct = select_device_struct(api_ver, lib_path)
        lib.sdrplay_api_GetDevices.argtypes = [
            ctypes.POINTER(DeviceStruct),
            ctypes.POINTER(ctypes.c_uint),
            ctypes.c_uint,
        ]
        lib.sdrplay_api_GetDevices.restype = ctypes.c_int

        lib.sdrplay_api_LockDeviceApi()
        try:
            devs = (DeviceStruct * 6)()
            num_devs = ctypes.c_uint(0)
            gerr = lib.sdrplay_api_GetDevices(devs, ctypes.byref(num_devs), 6)
            found = []
            if gerr == 0:
                for i in range(num_devs.value):
                    d = devs[i]
                    ser = d.SerNo.decode("utf-8", errors="ignore").rstrip("\x00")
                    hw = int(d.hwVer)
                    valid = bool(getattr(d, "valid", 1))
                    found.append({
                        "id": f"sdrplay:{i}",
                        "driver": "sdrplay",
                        "index": i,
                        "serial": ser,
                        "hwVer": hw,
                        "model": HW_NAMES.get(hw, f"SDRplay RSP (hw={hw})"),
                        "available": valid,
                    })
            return {
                "libraryFound": True,
                "libraryPath": lib_path,
                "apiOpen": True,
                "apiVersion": api_ver,
                "devices": found,
                "error": None if gerr == 0 else f"GetDevices err={gerr}",
            }
        finally:
            lib.sdrplay_api_UnlockDeviceApi()
    finally:
        lib.sdrplay_api_Close()


def probe_all_devices():
    """
    [2026-12-14T21:15:00Z] Probe both native SDRplay API v3 and native RTL-SDR V3/V4 (librtlsdr).
    Preserves all legacy top-level SDRplay fields while merging all detected receivers into `devices`.
    """
    sdrp = probe_native_sdrplay()
    if HAS_RTLSDR and _rtlsdr is not None:
        rtl = _rtlsdr.probe_native_rtlsdr()
    else:
        rtl = {
            "libraryFound": False,
            "libraryPath": None,
            "devices": [],
            "error": "rtlsdr_driver.py not loaded.",
        }

    air = _airspy.probe_airspy() if _airspy is not None else {
        "libraryFound": False, "devices": [], "error": "airspy_driver.py not loaded."}

    combined_devices = list(sdrp.get("devices") or []) + list(rtl.get("devices") or []) + air["devices"]
    top_error = sdrp.get("error")
    # If at least one SDRplay or RTL-SDR device is detected (or RTL-SDR library is ready), don't treat a missing SDRplay install as an error
    if combined_devices or rtl.get("libraryFound"):
        if not sdrp.get("devices") and not sdrp.get("libraryFound"):
            top_error = None

    return {
        **sdrp,
        "devices": combined_devices,
        "error": top_error,
        "sdrplay": sdrp,
        "rtlsdr": rtl,
        "airspy": air,
    }


# [2026-12-07T23:55:00Z] Original: def resolve_rsp1a_bandwidth(requested_span_hz: int):
def resolve_rsp1a_bandwidth(requested_span_hz: int, if_mode: str = "low_if"):
    """
    Map requested display bandwidth (250 kHz..10 MHz) and IF architecture
    (low_if 1.62 MHz vs low_if_2048 2.048 MHz vs zero_if) to official SDRplay API v3
    (span_hz, hw_fs_hz, stream_rate_hz, bw_khz, if_type_khz, span_decim).

    In Low-IF mode (spans <= 2 MHz):
      - low_if:      fs=6 MSPS, IF=1.620 MHz -> 2.0 MSPS complex IQ (image at +/-3.24 MHz)
      - low_if_2048: fs=8 MSPS, IF=2.048 MHz -> 2.0 MSPS complex IQ (image at +/-4.096 MHz)
    Switching between IF 1.62M, IF 2.05M, and Zero-IF immediately shifts VHF/FM analog images
    and 6 MHz/8 MHz ADC clock birdies without retuning the receiver.
    """
    req = int(requested_span_hz)
    mode_norm = str(if_mode).lower()
    # [2026-12-08T01:20:00Z] Original: use_low_if = str(if_mode).lower() == "low_if" and req <= 3000000
    if mode_norm in ("low_if", "low_if_2048") and req <= 3000000:
        hw_fs = 8000000 if mode_norm == "low_if_2048" else 6000000
        if_khz = 2048 if mode_norm == "low_if_2048" else 1620
        if req <= 350000:
            return 250000, hw_fs, 2000000, 300, if_khz, 8      # 250 kHz Low-IF
        if req <= 750000:
            return 500000, hw_fs, 2000000, 600, if_khz, 4      # 500 kHz Low-IF
        if req <= 1500000:
            return 1000000, hw_fs, 2000000, 1536, if_khz, 2    # 1 MHz Low-IF
        return 2000000, hw_fs, 2000000, 1536, if_khz, 1        # 2 MHz Low-IF

    if req <= 350000:
        return 250000, 2000000, 2000000, 300, 0, 8      # 250 kHz Zero-IF (2 MSPS / 8)
    if req <= 750000:
        return 500000, 2000000, 2000000, 600, 0, 4      # 500 kHz Zero-IF (2 MSPS / 4)
    if req <= 1500000:
        return 1000000, 2000000, 2000000, 1536, 0, 2    # 1 MHz Zero-IF (2 MSPS / 2)
    if req <= 3000000:
        return 2000000, 2000000, 2000000, 1536, 0, 1    # 2 MHz Zero-IF (2 MSPS / 1)
    if req <= 5000000:
        return 4000000, 4000000, 4000000, 5000, 0, 1    # 4 MHz ADC Zero-IF
    if req <= 7000000:
        return 6000000, 6000000, 6000000, 6000, 0, 1    # 6 MHz ADC Zero-IF
    if req <= 9000000:
        return 8000000, 8000000, 8000000, 8000, 0, 1    # 8 MHz ADC Zero-IF
    return 10000000, 10000000, 10000000, 8000, 0, 1     # 10 MHz ADC Zero-IF (8 MHz max analog IF)


# [2026-12-10T19:40:00Z] Extra receivers (2..6) besides the main VFO
MAX_AUX_VFOS = 5
MAX_AUX_HW_RATE = 2500000


class SampleRing:
    """
    [2026-12-11T05:30:00Z] Lock-free single-producer / single-consumer int16 I/Q ring between the SDRplay stream callback
    and the DSP thread (v0.2.41-alpha, issue #11). Replaces deque(maxlen=256) of per-callback numpy copies: at 10 MSPS the
    API calls back ~10,000 times a second, and 256 entries were only ~25 ms of slack, so any pause of the DSP thread longer
    than that silently threw samples away, and each callback paid for two numpy array wrappers and two copies.
    Now the callback does two ctypes.memmove calls into a preallocated buffer of 2^24 samples (1.68 s at 10 MSPS, 8.4 s at
    2 MSPS); the DSP thread reads whole batches. Only the producer moves `written` and only the consumer moves `read`
    (plain ints, safe under the GIL). If the consumer falls more than RESYNC_S behind, it skips to the newest samples and
    counts the gap, so a stall becomes a short drop-out instead of growing latency.
    """

    # [2026-12-11T06:20:00Z] Original: 1 << 23 (0.84 s at 10 MSPS); now 1.68 s (64 MB for I + Q)
    CAP = 1 << 24

    def __init__(self, cap=None):
        self.cap = int(cap or self.CAP)
        self.mask = self.cap - 1
        self.i = np.zeros(self.cap, np.int16)
        self.q = np.zeros(self.cap, np.int16)
        self._i_addr = self.i.ctypes.data
        self._q_addr = self.q.ctypes.data
        self.written = 0
        self.read = 0
        self.dropped = 0  # samples skipped by the consumer (it fell behind)

    def clear(self):
        self.read = self.written

    def available(self):
        return self.written - self.read

    def write_ptr(self, xi, xq, n):
        """From the C callback: xi / xq are int16 pointers holding n samples."""
        if n <= 0:
            return
        if n > self.cap:
            n = self.cap
        pos = self.written & self.mask
        first = min(n, self.cap - pos)
        ctypes.memmove(self._i_addr + pos * 2, xi, first * 2)
        ctypes.memmove(self._q_addr + pos * 2, xq, first * 2)
        if first < n:
            rest = n - first
            ctypes.memmove(self._i_addr, ctypes.cast(xi, ctypes.c_void_p).value + first * 2, rest * 2)
            ctypes.memmove(self._q_addr, ctypes.cast(xq, ctypes.c_void_p).value + first * 2, rest * 2)
        self.written += n

    def write_arrays(self, ia, qa):
        """From Python producers (SoapySDR, rsp_tcp): int16 numpy arrays (may be strided views)."""
        n = min(int(ia.shape[0]), self.cap)
        if n <= 0:
            return
        ia = ia[-n:]
        qa = qa[-n:]
        pos = self.written & self.mask
        first = min(n, self.cap - pos)
        self.i[pos:pos + first] = ia[:first]
        self.q[pos:pos + first] = qa[:first]
        if first < n:
            self.i[: n - first] = ia[first:]
            self.q[: n - first] = qa[first:]
        self.written += n

    def take(self, max_n, resync_n):
        """Up to max_n of the oldest unread samples as (i, q) copies; skips ahead if more than resync_n are waiting."""
        w = self.written
        avail = w - self.read
        if avail > resync_n or avail > self.cap - (self.cap >> 3):
            keep = min(max_n, resync_n // 4)
            self.dropped += avail - keep
            self.read = w - keep
            avail = keep
        n = min(avail, int(max_n))
        if n <= 0:
            return None, None
        pos = self.read & self.mask
        first = min(n, self.cap - pos)
        if first == n:
            i_out = self.i[pos:pos + n].copy()
            q_out = self.q[pos:pos + n].copy()
        else:
            i_out = np.concatenate((self.i[pos:], self.i[: n - first]))
            q_out = np.concatenate((self.q[pos:], self.q[: n - first]))
        self.read += n
        return i_out, q_out


class NcoTable:
    """
    [2026-12-11T05:30:00Z] Cached complex64 phasor table for the DDC frequency shift (issue #11). The old code built
    exp(1j * phase) in complex128 for every input sample: ~220 ms of CPU per second at 10 MSPS, the largest single cost in
    the bridge. The table holds exp(j * inc * k) for k < n once per (offset, rate); each block multiplies it by one
    starting phasor, so the shift costs one complex64 multiply per sample.
    """

    def __init__(self):
        self.inc = None
        self.table = None

    def block(self, phase_inc, phase0, n):
        if self.table is None or self.inc != phase_inc or self.table.shape[0] < n:
            size = max(n, 1 << 16)
            size = 1 << int(np.ceil(np.log2(size)))
            self.table = np.exp(1j * phase_inc * np.arange(size, dtype=np.float64)).astype(np.complex64)
            self.inc = phase_inc
        start = np.complex64(np.exp(1j * phase0))
        return self.table[:n] * start


class PolyphaseDecimator:
    """
    [2026-12-10T05:00:00Z] Stateful multi-stage Kaiser-window FIR decimator for complex I/Q (numpy only).
    The output is flat (< 0.2 dB) to 0.40 x out_rate and more than 90 dB down beyond 0.60 x out_rate, so nothing outside
    the output band can fold into the inner +/-0.40 x out_rate (+/-100 kHz of the 250 kSPS IQDC stream). Large factors
    (e.g. 10 MSPS / 40) run as two stages, 8 then 5. Blocks fed to process() must be a multiple of the total decimation.
    """

    STOP_DB = 92.0

    def __init__(self, in_rate, decim):
        self.in_rate = float(in_rate)
        self.decim = int(decim)
        out_rate = self.in_rate / max(1, self.decim)
        self.stages = []
        rate = self.in_rate
        for f in self._factor(self.decim):
            r_out = rate / f
            pass_hz = 0.40 * out_rate
            # = 0.60 x out_rate on the last stage; earlier stages only have to push their aliases outside +/-0.40 x out_rate
            stop_hz = r_out - 0.40 * out_rate
            taps = self._design(rate, pass_hz, stop_hz, f)
            phases = [np.ascontiguousarray(taps[p::f], dtype=np.float32) for p in range(f)]
            L = phases[0].shape[0]
            # [2026-12-11T06:20:00Z] Block-matrix form for process(): the input viewed as rows of f complex samples
            # (2f float32), G[q] maps row m - q to (re, im) of output m. Original: hist (L - 1) * f + (f - 1) samples.
            G = np.zeros((L, 2 * f, 2), np.float32)
            for q in range(L):
                for p_ in range(f):
                    c = f - 1 - p_
                    h = float(taps[q * f + p_])
                    G[q, 2 * c, 0] = h
                    G[q, 2 * c + 1, 1] = h
            self.stages.append({"D": f, "phases": phases, "L": L, "G": G, "hist": np.zeros((L - 1) * f, np.complex64)})
            rate = r_out

    @staticmethod
    def _factor(d):
        out = []
        while d > 8:
            for f in (8, 5, 4, 3, 2):
                if d % f == 0:
                    out.append(f)
                    d //= f
                    break
            else:
                break
        out.append(d)
        return [f for f in out if f > 1]

    @classmethod
    def _design(cls, fs, pass_hz, stop_hz, D):
        A = cls.STOP_DB
        beta = 0.1102 * (A - 8.7)
        dw = max(1e-4, (stop_hz - pass_hz) / fs)
        n = int(np.ceil((A - 7.95) / (14.36 * dw))) + 1
        n = int(np.ceil(n / D) * D)
        fc = 0.5 * (pass_hz + stop_hz) / fs
        m = np.arange(n) - (n - 1) / 2.0
        h = 2.0 * fc * np.sinc(2.0 * fc * m) * np.kaiser(n, beta)
        return h / np.sum(h)

    def process(self, x):
        """
        [2026-12-11T06:20:00Z] Original: per stage, D x 2 np.convolve calls on strided slices of the real and imaginary
        parts. Now the history + block is viewed as an (n / D) x 2D float32 matrix (no copy) and each stage is L small
        matrix products (BLAS) accumulated into the (re, im) output: same taps and result to float rounding, about
        40 % less CPU (10 MSPS -> 250 kSPS: ~150 -> ~93 ms per second of signal, single BLAS thread).
        """
        y = np.asarray(x, dtype=np.complex64)
        for st in self.stages:
            D = st["D"]
            L = st["L"]
            G = st["G"]
            usable = (y.shape[0] // D) * D
            n_out = usable // D
            buf = np.concatenate((st["hist"], y[:usable]))
            rows = buf.view(np.float32).reshape(-1, 2 * D)
            acc = rows[L - 1:L - 1 + n_out] @ G[0]
            for q in range(1, L):
                acc += rows[L - 1 - q:L - 1 - q + n_out] @ G[q]
            hl = st["hist"].shape[0]
            st["hist"] = buf[buf.shape[0] - hl:] if hl else st["hist"]
            y = np.ascontiguousarray(acc).view(np.complex64).reshape(-1)
        return y


class FftChannelizer:
    """
    [2026-12-10T19:40:00Z] Overlap-save FFT filter bank for the extra receivers (v0.2.35-alpha). One forward FFT of
    M = D x 8192 input samples (hop 3/4 M) is shared by every receiver; each receiver takes the 8192 bins around its
    frequency, multiplies them by a Kaiser low-pass (flat to 0.40 x out_rate, 92 dB down from 0.50 x out_rate, so like the
    PolyphaseDecimator nothing folds into the inner +/-0.40 x out_rate) and runs an 8192-point inverse FFT: 6144 new samples at in_rate / D per hop. About 15 ms
    of CPU per second per receiver at 2 MSPS, against ~150 ms for an NCO + polyphase decimator per receiver.
    The shift is rounded to 4 bins (4 x in_rate / M, 122 Hz at 2 MSPS) so the phase runs on across hops; the frame
    header carries the exact centre, and the browser demodulator removes the remaining offset.
    """

    OUT_N = 8192

    def __init__(self, in_rate, decim):
        self.in_rate = float(in_rate)
        self.decim = int(decim)
        self.M = self.decim * self.OUT_N
        self.H = (self.M * 3) // 4
        self.ov = self.M - self.H
        out_rate = self.in_rate / self.decim
        # Stopband from 0.50 x out_rate: only the 8192 bins inside +/-out_rate/2 are kept, so the response must already be
        # zero at that edge (a cut in the transition band rings across the window edges and clicks at every hop).
        taps = PolyphaseDecimator._design(self.in_rate, 0.40 * out_rate, 0.50 * out_rate, 1)
        if taps.shape[0] - 1 > self.ov:
            taps = taps[: self.ov + 1]
        hf = np.fft.fft(taps.astype(np.float64), self.M)
        # Delay the response so the output lines up with the newest H samples of each window
        self.j = np.arange(-self.OUT_N // 2, self.OUT_N // 2)
        self.h_lp = (hf[self.j % self.M] / self.decim).astype(np.complex64)
        self.out_pos = self.j % self.OUT_N
        self.bin_hz = self.in_rate / self.M
        self.buf = np.zeros(self.ov, np.complex64)

    def push(self, x):
        """Adds samples; returns the spectrum of every complete window."""
        self.buf = np.concatenate((self.buf, np.asarray(x, dtype=np.complex64)))
        specs = []
        while self.buf.shape[0] >= self.M:
            specs.append(np.fft.fft(self.buf[: self.M]).astype(np.complex64))
            self.buf = self.buf[self.H:]
        return specs

    def extract(self, spec, offset_hz):
        """Channel at offset_hz from one window: (complex64 samples at in_rate / D, the offset actually used)."""
        k0 = int(round(offset_hz / self.bin_hz / 4.0)) * 4
        y = np.zeros(self.OUT_N, np.complex64)
        y[self.out_pos] = spec[(k0 + self.j) % self.M] * self.h_lp
        out = np.fft.ifft(y).astype(np.complex64)
        return out[self.ov // self.decim:], k0 * self.bin_hz


class WidebandDspProcessor:
    # [2026-12-11T05:30:00Z] More than this many seconds of samples waiting: skip to the newest (issue #11)
    # [2026-12-11T06:20:00Z] Original: 0.5 (a user saw 444 ms skipped at 10 MHz with the DSP at 74..94 %)
    RESYNC_S = 1.2
    """
    [2026-12-07T22:20:00Z] High-speed vectorized NumPy dual-pipeline DSP engine.
    Consumes raw int16 I/Q chunks at up to 10 MSPS off a non-blocking queue and emits:
      1. 'SPC2' binary frames (~45 FPS): High-definition (4k..128k-pt) Blackman-Harris
         zoomed-window FFT spectrum in calibrated Float32 dBFS.
      2. 'IQDC' binary frames (250 kSPS): Continuous-phase Complex NCO + weighted FIR
         decimated narrowband int16 I/Q channel centered on vfo_freq for crystal-clear audio.
      3. Optional real-time Blind Circularity I/Q Imbalance Cancellation & ADC peak overload monitor.
    """

    def __init__(self, on_frame, target_iq_rate=250000, on_telemetry=None):
        self._on_frame = on_frame
        self._on_telemetry = on_telemetry
        self.target_iq_rate = int(target_iq_rate)
        self.span_rate = 2000000
        self.hw_sample_rate = 2000000  # Callback complex stream rate (2 MSPS in Low-IF, 2..10 MSPS in Zero-IF)
        self.span_decim = 1
        self.center_freq = 7150000
        self.vfo_freq = 7132000
        # [2026-12-07T22:52:00Z] Default to 65536 (64k) FFT for crisp zoomed-in SSB/CW resolution (~30 Hz/bin @ 2 MHz)
        self.fft_size = 65536
        self.view_start_norm = 0.0
        self.view_span_norm = 1.0
        # [2026-12-16T18:30:00Z] Centre the app asked for (differs from center_freq only in RSPdx HDR mode)
        self.display_center_freq = self.center_freq
        self.max_output_bins = 4096
        self.iq_cancel = True
        self.if_type = 0

        self._lock = threading.Lock()
        # [2026-12-07T22:36:00Z] Original: self._queue = deque(maxlen=64)
        # [2026-12-11T05:30:00Z] Original: self._queue = deque(maxlen=256)  (~25 ms of slack at 10 MSPS, issue #11)
        self._ring = SampleRing()
        self._nco = NcoTable()
        # DSP load / drop telemetry (fraction of real time the DSP thread was busy, samples skipped)
        self._busy_s = 0.0
        self._load_t0 = time.monotonic()
        self.dsp_load = 0.0
        self._dropped_reported = 0
        # [2026-12-11T06:20:00Z] Spectrum thread: latest job slot, condition variable, busy time
        self._fft_thread = None
        self._fft_cv = threading.Condition()
        self._fft_job = None
        self._fft_busy_s = 0.0
        self.fft_load = 0.0
        # [2026-12-11T07:20:00Z] Timing readout (issue #11): per-step wall time, the DSP thread's own CPU time (wall much
        # larger than CPU = the thread was waiting for the GIL or for a core), callbacks, process CPU, sent as "dsp_profile"
        self._t_ddc = 0.0
        self._t_fft_prep = 0.0
        self._cpu_busy_s = 0.0
        self._fft_cpu_s = 0.0
        self._cb_count = 0
        self._cb_samples = 0
        self._proc_cpu_t0 = time.process_time()
        self.profile = {}
        self._data_event = threading.Event()
        self._running = False
        self._thread = None

        # Continuous-phase NCO state, blind I/Q imbalance compensator, & decimation accumulators
        self._nco_phase = 0.0
        self._iq_w = complex(0.0, 0.0)
        self._iq_accum = np.empty(0, dtype=np.complex64)
        self._spec_ring = np.zeros(self.fft_size, dtype=np.complex64)
        self._spec_filled = 0
        self._last_spec_time = 0.0
        self._last_telem_time = 0.0
        self._peak_adc_norm = 0.0
        # ~45 FPS rolling overlapped waterfall for crisp vertical definition
        self._spec_interval = 1.0 / 45.0

        # Cached Blackman-Harris window & FIR weights
        self._win_size = 0
        self._window = None
        self._win_norm = 1.0
        self._fir_cache = {}
        # [2026-12-10T05:00:00Z] Stateful anti-alias decimators (IQDC stream + span FFT), rebuilt when the rate changes
        self._ddc_decimator = None
        self._span_decimator = None
        self._span_rest = np.zeros(0, np.complex64)  # input samples left over from the last block
        # [2026-12-10T19:40:00Z] Extra receivers: id -> {"freq"}, all served by one FFT channelizer
        self._aux = {}
        self._aux_chan = None
        # [2026-12-11T06:00:00Z] HD Radio decoder (hd_radio.HdRadioDecoder) fed with every wideband block, or None
        self.hd_tap = None
        # [2026-12-25T22:25:00Z] ADS-B 1090 MHz decoder (adsb_decoder.AdsbDecoder) fed with wideband blocks, or None
        self.adsb_tap = None
        # Aircraft data link channels (datalink_tap.DatalinkTap) fed with wideband blocks, or None
        self.datalink_tap = None
        # [2026-12-15T22:00:00Z] Wideband impulse blanker (full-rate stream) and the spectrum noise floor (median bin, dBFS)
        self.nb = WidebandNoiseBlanker() if HAS_RF_TOOLS else None
        self.noise_floor_db = None
        self.noise_floor_seq = 0
        self._ensure_window(self.fft_size)

    def _ensure_window(self, n):
        if self._win_size == n and self._window is not None:
            return
        idx = np.arange(n, dtype=np.float32)
        t = (2.0 * np.pi * idx) / float(n - 1)
        w = (
            0.35875
            - 0.48829 * np.cos(t)
            + 0.14128 * np.cos(2.0 * t)
            - 0.01168 * np.cos(3.0 * t)
        ).astype(np.float32)
        self._window = w
        self._win_size = n
        # Full-scale int16 is 32768.0; normalize coherent power to calibrated dBFS
        self._win_norm = float(np.sum(w.astype(np.float64) ** 2) * n)

    def _get_decim_weights(self, decim):
        w = self._fir_cache.get(decim)
        if w is None:
            if decim <= 1:
                w = np.array([1.0], dtype=np.float32)
            else:
                # Hann-weighted low-pass decimation kernel (~31 dB sidelobe rejection, ultra-fast)
                raw = np.hanning(decim + 2)[1:-1].astype(np.float32)
                w = raw / np.sum(raw)
            self._fir_cache[decim] = w
        return w

    def configure(
        self,
        center_freq=None,
        vfo_freq=None,
        span_rate=None,
        hw_sample_rate=None,
        span_decim=None,
        fft_size=None,
        view_start_norm=None,
        view_span_norm=None,
        iq_cancel=None,
        if_type=None,
        display_center_freq=None,
    ):
        with self._lock:
            reset_buffers = False
            if center_freq is not None and int(center_freq) != self.center_freq:
                self.center_freq = int(center_freq)
                self._iq_w = complex(0.0, 0.0)
            # [2026-12-16T18:30:00Z] RSPdx HDR: the tuner sits on an HDR frequency, not on the app's centre; the
            # spectrum is cut and labelled around the app's centre (display_center_freq), the DDC uses the real one
            if display_center_freq is not None:
                self.display_center_freq = int(display_center_freq)
            elif center_freq is not None:
                self.display_center_freq = int(center_freq)
            if vfo_freq is not None:
                self.vfo_freq = int(vfo_freq)
            if iq_cancel is not None:
                self.iq_cancel = bool(iq_cancel)
                if not self.iq_cancel:
                    self._iq_w = complex(0.0, 0.0)
            if if_type is not None:
                self.if_type = int(if_type)
                if self.if_type != 0:
                    self._iq_w = complex(0.0, 0.0)
            if view_start_norm is not None:
                self.view_start_norm = max(0.0, min(0.999, float(view_start_norm)))
            if view_span_norm is not None:
                self.view_span_norm = max(0.001, min(1.0, float(view_span_norm)))
            if span_rate is not None and int(span_rate) != self.span_rate:
                self.span_rate = int(span_rate)
                reset_buffers = True
            if hw_sample_rate is not None and int(hw_sample_rate) != self.hw_sample_rate:
                self.hw_sample_rate = int(hw_sample_rate)
                reset_buffers = True
            if span_decim is not None and int(span_decim) != self.span_decim:
                self.span_decim = max(1, int(span_decim))
                reset_buffers = True
            if fft_size is not None:
                sz = int(fft_size)
                if sz in (2048, 4096, 8192, 16384, 32768, 65536, 131072):
                    if sz != self.fft_size:
                        self.fft_size = sz
                        self._ensure_window(sz)
                        self._spec_ring = np.zeros(sz, dtype=np.complex64)
                        self._spec_filled = 0
            if reset_buffers:
                self._iq_accum = np.empty(0, dtype=np.complex64)
                self._spec_ring = np.zeros(self.fft_size, dtype=np.complex64)
                self._spec_filled = 0
                self._nco_phase = 0.0
                self._iq_w = complex(0.0, 0.0)

    def set_aux_vfos(self, vfos):
        """[2026-12-10T19:40:00Z] Sets the extra receivers (list of {"id", "freq"}); keeps NCO / filter state of the ones kept."""
        new = {}
        for v in list(vfos or [])[: MAX_AUX_VFOS * 2]:
            try:
                rid = int(v.get("id"))
                freq = int(v.get("freq"))
            except (TypeError, ValueError, AttributeError):
                continue
            if rid < 2 or rid > MAX_AUX_VFOS + 1 or rid in new:
                continue
            with self._lock:
                st = self._aux.get(rid)
            st = dict(st) if st else {}
            st["freq"] = max(1000, min(2000000000, freq))
            new[rid] = st
        with self._lock:
            self._aux = new

    # [2026-12-07T22:32:00Z] Original: def push_raw_iq(self, i_int16: np.ndarray, q_int16: np.ndarray):
    def push_raw_iq(self, i_int16, q_int16):
        """Python producers (SoapySDR, rsp_tcp): int16 arrays, copied into the sample ring."""
        if not self._running:
            return
        # [2026-12-11T05:30:00Z] Original: self._queue.append((i_int16.copy(), q_int16.copy()))
        self._ring.write_arrays(i_int16, q_int16)
        self._data_event.set()

    def push_raw_ptr(self, xi, xq, n):
        """[2026-12-11T05:30:00Z] SDRplay stream callback: two memmoves into the sample ring, nothing else."""
        if not self._running:
            return
        self._ring.write_ptr(xi, xq, n)
        self._cb_count += 1
        if self._ring.written - self._ring.read >= 16384:
            self._data_event.set()

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._worker_loop, name="rsp1a-dsp", daemon=True)
        self._thread.start()
        self._fft_thread = threading.Thread(target=self._fft_loop, name="rsp1a-fft", daemon=True)
        self._fft_thread.start()

    def stop(self):
        self._running = False
        self._data_event.set()
        if self._thread:
            self._thread.join(timeout=1.5)
            self._thread = None
        if self._fft_thread:
            with self._fft_cv:
                self._fft_cv.notify()
            self._fft_thread.join(timeout=1.5)
            self._fft_thread = None
        self._ring.clear()

    def _worker_loop(self):
        while self._running:
            ring = self._ring
            hw_rate = self.hw_sample_rate
            # [2026-12-07T22:36:00Z] ~16 ms of samples per batch (consistent cadence 250 kHz..10 MHz)
            # [2026-12-11T05:30:00Z] Batches grow to ~64 ms when the thread is behind (fewer, larger numpy calls catch up
            # faster); more than RESYNC_S behind, the ring skips to the newest samples instead of building latency.
            batch = max(32768, int(hw_rate * 0.016))
            if ring.available() < batch:
                self._data_event.wait(timeout=0.02)
                self._data_event.clear()
                if ring.available() < 4096:
                    continue
            max_n = batch if ring.available() < 3 * batch else 4 * batch
            i_raw, q_raw = ring.take(max_n, int(hw_rate * self.RESYNC_S))
            if i_raw is None:
                continue
            t0 = time.monotonic()
            c0 = time.thread_time()
            self._process_batch(i_raw, q_raw)
            t1 = time.monotonic()
            self._cpu_busy_s += time.thread_time() - c0
            self._busy_s += t1 - t0
            if t1 - self._load_t0 >= 2.0:
                span = t1 - self._load_t0
                self.dsp_load = self._busy_s / span
                self.fft_load = self._fft_busy_s / span
                pc = time.process_time()
                self.profile = {
                    "rate_msps": round(hw_rate / 1e6, 1),
                    "dsp_wall_pct": round(100.0 * self._busy_s / span, 1),
                    "dsp_cpu_pct": round(100.0 * self._cpu_busy_s / span, 1),
                    "ddc_ms": round(1000.0 * self._t_ddc / span),
                    "fft_prep_ms": round(1000.0 * self._t_fft_prep / span),
                    "fft_thread_ms": round(1000.0 * self._fft_busy_s / span),
                    "fft_thread_cpu_ms": round(1000.0 * self._fft_cpu_s / span),
                    "callbacks_per_s": round(self._cb_count / span),
                    "process_cpu_pct": round(100.0 * (pc - self._proc_cpu_t0) / span, 1),
                    "blas_threads": os.environ.get("OPENBLAS_NUM_THREADS", "?"),
                }
                self._proc_cpu_t0 = pc
                self._cb_count = 0
                self._t_ddc = 0.0
                self._t_fft_prep = 0.0
                self._cpu_busy_s = 0.0
                self._fft_cpu_s = 0.0
                self._busy_s = 0.0
                self._fft_busy_s = 0.0
                self._load_t0 = t1
                if ring.dropped != self._dropped_reported:
                    gap_ms = (ring.dropped - self._dropped_reported) * 1000.0 / max(1, hw_rate)
                    self._dropped_reported = ring.dropped
                    print(
                        f"[RSP1A Bridge] DSP fell behind at {hw_rate/1e6:.0f} MSPS: skipped {gap_ms:.0f} ms of samples "
                        f"(DSP load {self.dsp_load*100:.0f}%)",
                        file=sys.stderr,
                        flush=True,
                    )

    def _process_batch(self, i_raw, q_raw):
            inv_scale = np.float32(1.0 / 32768.0)
            total_n = i_raw.shape[0]

            # Track raw int16 ADC headroom for front-end overload warnings (mixer ghosts!)
            try:
                # [2026-12-11T05:30:00Z] Original: int(np.max(np.abs(i_raw))) (np.abs made a full copy of each array)
                peak_i = max(int(i_raw.max()), -int(i_raw.min()))
                peak_q = max(int(q_raw.max()), -int(q_raw.min()))
                peak_norm = float(max(peak_i, peak_q)) / 32768.0
                if peak_norm > self._peak_adc_norm:
                    self._peak_adc_norm = peak_norm
                else:
                    self._peak_adc_norm = self._peak_adc_norm * 0.90 + peak_norm * 0.10
                now_t = time.monotonic()
                if self._on_telemetry and (now_t - self._last_telem_time) >= 0.75:
                    self._last_telem_time = now_t
                    self._on_telemetry(self._peak_adc_norm)
            except Exception:
                pass

            with self._lock:
                hw_rate = self.hw_sample_rate
                span_rate = self.span_rate
                span_decim = self.span_decim
                center_freq = self.center_freq
                vfo_freq = self.vfo_freq
                fft_size = self.fft_size
                window = self._window
                win_norm = self._win_norm
                view_start = self.view_start_norm
                view_span = self.view_span_norm
                iq_cancel = self.iq_cancel
                if_type = self.if_type
                display_center = self.display_center_freq

            # [2026-12-07T23:55:00Z] Real-time Blind Circularity I/Q Imbalance Canceller
            # [2026-12-08T00:44:00Z] Original: if iq_cancel and total_n >= 256:
            # Apply only in Zero-IF (if_type == 0); Low-IF hardware digital quadrature is already exact 90 deg
            # [2026-12-11T06:20:00Z] Statistics from every 8th int16 sample (the estimate is smoothed over many blocks
            # anyway), and the int16 -> complex64 conversion, DC removal and correction fused into one real-valued pass
            # per component (y = x - w * conj(x) with x = c - mean, written out in I / Q). Original: complex64 c_raw,
            # then c_dc = c_raw - mean and c_raw = c_dc - w * conj(c_dc), five full complex passes at 10 MSPS.
            mr = mi = 0.0
            apply_iq = False
            if iq_cancel and if_type == 0 and total_n >= 256:
                try:
                    si = i_raw[::8].astype(np.float32) * inv_scale
                    sq = q_raw[::8].astype(np.float32) * inv_scale
                    mr = float(si.mean())
                    mi = float(sq.mean())
                    si -= mr
                    sq -= mi
                    p_tot = float(np.mean(si * si + sq * sq))
                    if p_tot > 1e-9:
                        # mean(x * x) for complex x = (si^2 - sq^2) + 2j si sq
                        w_est = complex(float(np.mean(si * si - sq * sq)), 2.0 * float(np.mean(si * sq))) / (2.0 * p_tot)
                        self._iq_w = 0.92 * self._iq_w + 0.08 * w_est
                        w_mag = abs(self._iq_w)
                        if w_mag > 0.12:
                            self._iq_w *= 0.12 / w_mag
                    apply_iq = abs(self._iq_w) > 1e-5
                except Exception:
                    apply_iq = False

            c_raw = np.empty(total_n, dtype=np.complex64)
            i_f = i_raw.astype(np.float32)
            q_f = q_raw.astype(np.float32)
            if apply_iq:
                a = self._iq_w.real
                b = self._iq_w.imag
                # re = (1 - a) x_r - b x_i,  im = (1 + a) x_i - b x_r,  x = (i, q) / 32768 - mean
                k_re = (1.0 - a) * mr - b * mi
                k_im = (1.0 + a) * mi - b * mr
                sc = float(inv_scale)
                tmp = q_f * np.float32(b * sc)
                re = i_f * np.float32((1.0 - a) * sc)
                re -= tmp
                re -= np.float32(k_re)
                np.multiply(i_f, np.float32(b * sc), out=tmp)
                im = q_f * np.float32((1.0 + a) * sc)
                im -= tmp
                im -= np.float32(k_im)
                c_raw.real = re
                c_raw.imag = im
            else:
                # Convert to normalized complex64 [-1, 1]
                c_raw.real = i_f * inv_scale
                c_raw.imag = q_f * inv_scale

            # [2026-12-25T22:25:00Z] ADS-B 1090 MHz: tap BEFORE wideband noise blanker so 0.5 us pulses aren't blanked
            nb = self.nb
            nb_active = nb is not None and nb.enabled
            adsb = self.adsb_tap
            if adsb is not None and adsb.enabled:
                try:
                    adsb.push(c_raw.copy() if nb_active else c_raw, hw_rate, center_freq)
                except Exception:
                    pass

            # Aircraft data link: before the noise blanker, which would cut holes into the short bursts
            link = self.datalink_tap
            if link is not None and link.enabled:
                link.push(c_raw.copy() if nb_active else c_raw, hw_rate, center_freq)

            # [2026-12-26T17:21:00Z] HD Radio: tap BEFORE wideband noise blanker so WNB zeroing strong AM/FM carriers
            # cannot splatter impulse noise across the NRSC-5 OFDM subcarriers (only copies c_raw when WNB is active)
            hd = self.hd_tap
            if hd is not None and hd.enabled:
                try:
                    hd.push(c_raw.copy() if nb_active else c_raw, hw_rate, center_freq, vfo_freq, span_rate)
                except Exception:
                    pass

            # [2026-12-15T22:00:00Z] Wideband noise blanker: impulses are tallest and shortest at the full stream rate,
            # so they are removed here, before the DDC, the extra receivers and the spectrum
            if nb_active:
                try:
                    nb.process(c_raw, hw_rate)
                except Exception:
                    pass

            # -----------------------------------------------------------------
            # Pipeline 1: Tuned Narrowband DDC -> 250 kSPS 'IQDC' Stream
            # -----------------------------------------------------------------
            t_d = time.monotonic()
            try:
                self._process_ddc(c_raw, hw_rate, center_freq, vfo_freq)
            except Exception:
                pass
            t_f = time.monotonic()
            self._t_ddc += t_f - t_d

            # -----------------------------------------------------------------
            # Pipeline 2: High-Def Rolling-Overlap FFT -> 'SPC2' Stream (~45 FPS)
            # -----------------------------------------------------------------
            try:
                # [2026-12-16T18:30:00Z] HDR: shift the zoom window by the tuner's offset from the app's centre
                shift_norm = (float(display_center) - float(center_freq)) / float(span_rate) if span_rate else 0.0
                self._process_fft(
                    c_raw,
                    span_rate,
                    span_decim,
                    center_freq,
                    fft_size,
                    window,
                    win_norm,
                    view_start,
                    view_span,
                    shift_norm,
                )
            except Exception:
                pass
            self._t_fft_prep += time.monotonic() - t_f

    # [2026-12-07T22:32:00Z] Original: def _process_ddc(self, c_raw: np.ndarray, hw_rate: int, center_freq: int, vfo_freq: int):
    def _process_ddc(self, c_raw, hw_rate: int, center_freq: int, vfo_freq: int):
        decim = max(1, int(round(hw_rate / self.target_iq_rate)))
        if self._iq_accum.shape[0] > 0:
            buf = np.concatenate((self._iq_accum, c_raw))
        else:
            buf = c_raw

        # [2026-12-07T22:36:00Z] Original: out_block = 2048 -> 1024 (~4.1ms smooth streaming granularity)
        out_block = 1024
        min_in = out_block * decim
        if buf.shape[0] < min_in:
            self._iq_accum = buf
            return

        usable = (buf.shape[0] // decim) * decim
        chunk = buf[:usable]
        self._iq_accum = buf[usable:]

        # Clamp VFO offset inside captured ADC bandwidth
        offset_hz = float(vfo_freq - center_freq)
        max_off = hw_rate * 0.48
        if abs(offset_hz) > max_off:
            offset_hz = 0.0
            stream_center = float(center_freq)
        else:
            stream_center = float(vfo_freq)

        # Continuous-phase Complex NCO shift to baseband
        if abs(offset_hz) > 1.0:
            n = chunk.shape[0]
            phase_inc = -2.0 * np.pi * offset_hz / float(hw_rate)
            # [2026-12-11T05:30:00Z] Original: nco = np.exp(1j * (phase + inc * arange(n))) in complex128 per block
            nco = self._nco.block(phase_inc, self._nco_phase, n)
            self._nco_phase = float((self._nco_phase + phase_inc * n) % (2.0 * np.pi))
            shifted = chunk * nco
        else:
            shifted = chunk

        # Weighted low-pass decimation from hw_rate -> 250 kSPS
        # [2026-12-10T05:00:00Z] Original: w = self._get_decim_weights(decim); decimated = shifted.reshape(-1, decim) @ w
        # (8-tap Hann, only 7.7 dB down 249 kHz away: 7074 kHz FT8 folded onto a 6825 kHz CW signal)
        if decim > 1:
            dd = self._ddc_decimator
            if dd is None or dd.decim != decim or dd.in_rate != float(hw_rate):
                dd = PolyphaseDecimator(hw_rate, decim)
                self._ddc_decimator = dd
            decimated = dd.process(shifted)
        else:
            decimated = shifted

        # Convert back to interleaved int16 and frame with 'IQDC' header
        n_out = decimated.shape[0]
        interleaved = np.empty(n_out * 2, dtype=np.int16)
        interleaved[0::2] = np.clip(decimated.real * 32767.0, -32768, 32767).astype(np.int16)
        interleaved[1::2] = np.clip(decimated.imag * 32767.0, -32768, 32767).astype(np.int16)

        # [2026-12-14T21:15:00Z] Original: header = struct.pack("<4sdI", b"IQDC", stream_center, int(self.target_iq_rate))
        actual_iq_rate = max(1, int(round(float(hw_rate) / float(max(1, decim)))))
        header = struct.pack("<4sdI", b"IQDC", stream_center, actual_iq_rate)
        self._on_frame(header + interleaved.tobytes())

        # [2026-12-10T19:40:00Z] Extra receivers: one shared FFT channelizer, one 'IQDX' frame per receiver and hop
        with self._lock:
            aux = list(self._aux.items())
        # Wider spans (4..10 MSPS) would cost a large FFT per hop: extra receivers run at 2 MHz span or less
        if aux and hw_rate <= MAX_AUX_HW_RATE:
            try:
                self._process_aux(aux, chunk, hw_rate, center_freq, decim)
            except Exception as e:
                print(f"[RSP1A Bridge] extra receiver DDC error: {e}", file=sys.stderr, flush=True)
        else:
            self._aux_chan = None

    def _process_aux(self, aux, chunk, hw_rate, center_freq, decim):
        ch = self._aux_chan
        if ch is None or ch.decim != max(1, decim) or ch.in_rate != float(hw_rate):
            ch = FftChannelizer(hw_rate, max(1, decim))
            self._aux_chan = ch
        actual_iq_rate = max(1, int(round(float(hw_rate) / float(max(1, decim)))))
        for spec in ch.push(chunk):
            for rid, st in aux:
                offset_hz = float(st["freq"] - center_freq)
                if abs(offset_hz) > hw_rate * 0.48:
                    continue
                out, actual_off = ch.extract(spec, offset_hz)
                inter = np.empty(out.shape[0] * 2, dtype=np.int16)
                inter[0::2] = np.clip(out.real * 32767.0, -32768, 32767).astype(np.int16)
                inter[1::2] = np.clip(out.imag * 32767.0, -32768, 32767).astype(np.int16)
                # [2026-12-14T21:15:00Z] Original: int(self.target_iq_rate)
                header = struct.pack(
                    "<4sdII", b"IQDX", float(center_freq) + actual_off, actual_iq_rate, int(rid)
                )
                self._on_frame(header + inter.tobytes())

    def _process_fft(
        self,
        c_raw,
        span_rate: int,
        span_decim: int,
        center_freq: int,
        fft_size: int,
        window,
        win_norm: float,
        view_start: float,
        view_span: float,
        shift_norm: float = 0.0,
    ):
        # Decimate raw 2 MSPS ADC stream when viewing 250 kHz / 500 kHz / 1 MHz Zero-IF spans
        if span_decim > 1:
            # [2026-12-22T21:30:00Z] The samples left over (block not a multiple of span_decim) go in front of the next
            # block. They were thrown away, which put a skirt of noise around every strong signal.
            if self._span_rest.shape[0] >= span_decim:
                self._span_rest = self._span_rest[:0]  # the decimation changed
            x = np.concatenate((self._span_rest, c_raw)) if self._span_rest.shape[0] else c_raw
            usable = (x.shape[0] // span_decim) * span_decim
            self._span_rest = x[usable:].copy()
            if usable <= 0:
                return
            # [2026-12-10T05:00:00Z] Original: w_span = self._get_decim_weights(span_decim)
            # span_iq = c_raw[:usable].reshape(-1, span_decim) @ w_span   (same folding as the IQDC stream)
            sd = self._span_decimator
            if sd is None or sd.decim != span_decim:
                sd = PolyphaseDecimator(span_rate * span_decim, span_decim)
                self._span_decimator = sd
            span_iq = sd.process(x[:usable])
        else:
            span_iq = c_raw

        # Roll freshly arrived samples into fixed-length fft_size circular buffer
        ring = self._spec_ring
        if ring.shape[0] != fft_size:
            ring = np.zeros(fft_size, dtype=np.complex64)
            self._spec_ring = ring
            self._spec_filled = 0

        m = span_iq.shape[0]
        if m >= fft_size:
            ring[:] = span_iq[-fft_size:]
            self._spec_filled = fft_size
        else:
            ring[:-m] = ring[m:]
            ring[-m:] = span_iq
            self._spec_filled = min(fft_size, self._spec_filled + m)

        now = time.monotonic()
        # [2026-12-11T06:20:00Z] When the DSP thread is busy (> 60 % of real time) the waterfall drops to ~25 fps so
        # the audio path keeps its headroom (issue #11 follow-up: 74..94 % at 10 MHz on a user's PC)
        interval = self._spec_interval if self.dsp_load < 0.60 else 1.0 / 25.0
        if self._spec_filled < min(fft_size, 4096) or (now - self._last_spec_time) < interval:
            return
        self._last_spec_time = now

        # [2026-12-11T06:20:00Z] The FFT itself runs on its own thread (rsp1a-fft) when the processor is started:
        # numpy's FFT releases the GIL, so it overlaps the DDC on a second core. A frame still being computed when
        # the next one is due is simply replaced by the newer one.
        job = (ring.copy(), span_rate, center_freq, fft_size, window, win_norm, view_start, view_span, shift_norm)
        if self._fft_thread is not None:
            with self._fft_cv:
                self._fft_job = job
                self._fft_cv.notify()
            return
        self._compute_spectrum(*job)

    def _fft_loop(self):
        while self._running:
            with self._fft_cv:
                while self._fft_job is None and self._running:
                    self._fft_cv.wait(timeout=0.2)
                job = self._fft_job
                self._fft_job = None
            if job is None:
                continue
            t0 = time.monotonic()
            c0 = time.thread_time()
            try:
                self._compute_spectrum(*job)
            except Exception as e:
                print(f"[RSP1A Bridge] spectrum error: {e}", file=sys.stderr, flush=True)
            self._fft_busy_s += time.monotonic() - t0
            self._fft_cpu_s += time.thread_time() - c0

    # [2026-12-16T18:30:00Z] shift_norm (RSPdx HDR): app centre minus tuner centre, as a fraction of the span
    def _compute_spectrum(self, ring, span_rate, center_freq, fft_size, window, win_norm, view_start, view_span,
                          shift_norm=0.0):
        # Remove DC bias & compute full high-resolution Blackman-Harris FFT (up to 131072 bins)
        seg = ring - np.mean(ring)
        spec = np.fft.fft(seg * window)
        inv_norm = np.float32(1.0 / win_norm)
        pwr = (spec.real * spec.real + spec.imag * spec.imag) * inv_norm
        pwr_shifted = np.fft.fftshift(pwr)

        # Suppress residual Zero-IF center DC bin cleanly
        mid = fft_size >> 1
        if 1 <= mid < fft_size - 1:
            pwr_shifted[mid] = 0.5 * (pwr_shifted[mid - 1] + pwr_shifted[mid + 1])

        # [2026-12-15T22:00:00Z] Noise floor of the span (median bin, the outer 5 % skipped for the filter roll-off),
        # used by Optimize gain and shown in the app
        try:
            edge = max(1, fft_size // 20)
            step = max(1, fft_size // 8192)  # every n-th bin: ~8k bins are plenty for a median, and cheap
            self.noise_floor_db = float(10.0 * np.log10(float(np.median(pwr_shifted[edge:-edge:step])) + 1e-14))
            self.noise_floor_seq += 1
        except Exception:
            pass

        # Extract zoomed-window slice (+5% safety margin on each edge) at full native sharpness!
        margin = view_span * 0.05
        # [2026-12-16T18:30:00Z] Original: s0 = max(0.0, view_start - margin); s1 = min(1.0, view_start + view_span + margin)
        s0 = max(0.0, view_start + shift_norm - margin)
        s1 = min(1.0, view_start + shift_norm + view_span + margin)
        if s1 - s0 < 2.0 / fft_size:
            return
        b0 = max(0, min(fft_size - 2, int(np.floor(s0 * fft_size))))
        b1 = max(b0 + 2, min(fft_size, int(np.ceil(s1 * fft_size))))

        slice_pwr = pwr_shifted[b0:b1]
        # [2026-12-16T18:30:00Z] reported in the app's frame (minus the HDR shift)
        actual_start_norm = float(b0) / float(fft_size) - shift_norm
        actual_span_norm = float(b1 - b0) / float(fft_size)

        # Peak-preserve downsample ONLY when visible slice exceeds max_output_bins (4096)
        n_vis = slice_pwr.shape[0]
        max_bins = self.max_output_bins
        if n_vis > max_bins:
            # Peak-preserving bin reduction guarantees hairline CW/FM carriers stay 100% sharp
            edges = np.linspace(0, n_vis, max_bins + 1, dtype=np.int32)
            out_pwr = np.maximum.reduceat(slice_pwr, edges[:-1])
        else:
            out_pwr = slice_pwr

        db_spec = (10.0 * np.log10(out_pwr + np.float32(1e-14))).astype(np.float32)

        # Emit high-definition 'SPC2' frame carrying exact zoomed slice bounds
        header = struct.pack(
            "<4sddddI",
            b"SPC2",
            # [2026-12-16T18:30:00Z] Original: float(center_freq) (the tuner); now the app's centre (same without HDR)
            float(center_freq + shift_norm * span_rate),
            float(span_rate),
            actual_start_norm,
            actual_span_norm,
            int(db_spec.shape[0]),
        )
        self._on_frame(header + db_spec.tobytes())


class NativeSdrplayDriver:
    """
    Direct ctypes driver against the running SDRplay API v3 service (sdrplay_api.dll / libsdrplay_api.so).
    Zero SoapySDR or rsp_tcp required.
    """

    # [2026-12-16T18:30:00Z] Class defaults so a driver built without __init__ (tests) behaves as an RSP1A
    hw_ver = SDRPLAY_RSP1A_ID
    antenna = "A"
    hdr = False
    hdr_active = False
    hdr_rf_hz = 0
    hdr_bw = 3
    # [2026-12-20T15:00:00Z] RSP2 port ("A" / "B" / "HIZ"), RSPduo port ("1" / "2" / "HIZ") and the RSPduo's active tuner
    rsp2_antenna = "A"
    rspduo_port = "1"
    tuner = 1

    def __init__(self, target_ws_rate=250000):
        self.lib, self.lib_path = find_sdrplay_library()
        if self.lib is None:
            raise RuntimeError("Native sdrplay_api library not found.")

        self.api_ver = 0.0
        self.dev_struct = None
        self.dev_handle = None
        self.params_ptr = None
        self.cb_fns = None
        self._cb_stream_a = None
        self._cb_stream_b = None
        self._cb_event = None
        self.device_name = "SDRplay RSP1A"
        self.serial = ""
        self.initialized = False

        self.target_ws_rate = target_ws_rate
        # [2026-12-07T23:55:00Z] Default to Low-IF 1.62 MHz for <= 2 MHz spans (zero DC spike & >75 dB image rejection)
        self.if_mode = "low_if"
        self.lo_mode = "auto"
        self.lo_mode_enum = LO_MODE_ENUM["auto"]
        self.iq_cancel = True
        (
            self.span_rate,
            self.hw_sample_rate,
            self.stream_rate,
            self.bw_type,
            self.if_type,
            self.span_decim,
        ) = resolve_rsp1a_bandwidth(2000000, self.if_mode)
        self.center_freq = 7150000
        self.vfo_freq = 7132000
        self.lna_state = 3
        self.ifgr = 38
        self.if_agc = True
        # [2026-12-15T22:00:00Z] IF AGC target level (dBfs), was a constant -30
        self.agc_setpoint = -30
        self.bias_t = False
        self.rf_notch = False
        self.dab_notch = False
        # [2026-12-16T18:30:00Z] v0.2.76-alpha: model (hwVer) of the opened RSP, RSPdx antenna port and HDR mode.
        # hdr is what the app asked for; hdr_active is true only on an RSPdx below 2 MHz, where the tuner then sits
        # on hdr_rf_hz (an allowed HDR frequency) while center_freq stays what the app asked for.
        self.hw_ver = SDRPLAY_RSP1A_ID
        self.antenna = "A"
        self.hdr = False
        self.hdr_active = False
        self.hdr_rf_hz = 0
        self.hdr_bw = 3
        # [2026-12-20T15:00:00Z] v0.2.92-alpha: RSP2 / RSP2pro antenna (A, B, Hi-Z), RSPduo port (Tuner 1, Tuner 2, Tuner 1 Hi-Z) and
        # the tuner sdrplay_api_Update is sent to (2 = Tuner B on an RSPduo using Tuner 2, else 1)
        self.rsp2_antenna = "A"
        self.rspduo_port = "1"
        self.tuner = 1
        self.duo_swaps = 0

        # [2026-12-08T01:20:00Z] Live hardware telemetry from SDRplay EventCallback
        self.hw_overload = False
        self.live_ifgr_db = 38
        self.live_lna_gr_db = 0
        self.live_curr_gain_db = 0.0

        # [2026-12-07T22:20:00Z] Replaced inline boxcar decimation with decoupled WidebandDspProcessor
        self.dsp = None
        self._on_iq_bytes = None
        self._on_telemetry = None
        self._lock = threading.Lock()
        # [2026-12-11T05:30:00Z] Stream watchdog (issue #11): time of the last stream callback, restarts so far
        self._last_cb_time = 0.0
        self._watchdog = None
        self.stream_restarts = 0
        # [2026-12-13T19:40:00Z] Issue #43: sdrplay_api_Update reasons the API refused, re-sent by the watchdog loop
        self._pending_update = 0
        self.update_retries = 0

    # [2026-12-13T19:40:00Z] Tries per sdrplay_api_Update before the reason is left pending for the watchdog
    UPDATE_TRIES = 4

    @property
    def is_rspdx(self) -> bool:
        return int(self.hw_ver) in RSPDX_HW_IDS

    # [2026-12-20T15:00:00Z] v0.2.92-alpha
    @property
    def is_rsp2(self) -> bool:
        return int(self.hw_ver) == SDRPLAY_RSP2_ID

    @property
    def is_rspduo(self) -> bool:
        return int(self.hw_ver) == SDRPLAY_RSPduo_ID

    def hiz_selected(self) -> bool:
        """[2026-12-20T15:00:00Z] The Hi-Z port of an RSP2 / RSPduo is picked (it is used below 60 MHz only)."""
        if self.is_rsp2:
            return self.rsp2_antenna == "HIZ"
        if self.is_rspduo:
            return self.rspduo_port == "HIZ"
        return False

    def antenna_name(self):
        """[2026-12-20T15:00:00Z] Port in use as the app names it (RSPdx A/B/C, RSP2 A/B/HIZ, RSPduo 1/2/HIZ), else None."""
        if self.is_rspdx:
            return self.antenna
        if self.is_rsp2:
            return self.rsp2_antenna
        if self.is_rspduo:
            return self.rspduo_port
        return None

    def antenna_names(self):
        if self.is_rspdx:
            return list(RSPDX_ANTENNAS.keys())
        if self.is_rsp2:
            return list(RSP2_ANTENNAS.keys())
        if self.is_rspduo:
            return list(RSPDUO_PORTS.keys())
        return []

    def bias_t_port(self):
        """[2026-12-20T15:00:00Z] Port the Bias-T powers: RSPdx / RSP2 port B, RSPduo Tuner 2."""
        if self.is_rspdx or self.is_rsp2:
            return "B"
        if self.is_rspduo:
            return "2"
        return None

    def _channel(self):
        """[2026-12-20T15:00:00Z] Channel parameters of the tuner in use (RSPduo on Tuner 2: rxChannelB)."""
        p = self.params_ptr.contents
        if self.is_rspduo and int(self.tuner) == 2 and bool(p.rxChannelB):
            return p.rxChannelB.contents
        return p.rxChannelA.contents

    def tuner_freq(self) -> int:
        """[2026-12-16T18:30:00Z] Frequency the tuner is set to: the HDR frequency while HDR is active."""
        return int(self.hdr_rf_hz) if self.hdr_active else int(self.center_freq)

    def max_lna_state(self, freq_hz=None) -> int:
        """[2026-12-16T18:30:00Z] Highest LNA state of the opened model at this frequency."""
        f = int(self.center_freq if freq_hz is None else freq_hz)
        if self.is_rspdx:
            return len(rspdx_lna_steps_db(f, self.hdr_active)) - 1
        # [2026-12-20T15:00:00Z] RSP2 / RSPduo tables
        if self.is_rsp2 or self.is_rspduo:
            return len(self.lna_steps_db(f)) - 1
        return rsp1a_max_lna_state(f)

    def lna_steps_db(self, freq_hz=None):
        f = int(self.center_freq if freq_hz is None else freq_hz)
        if self.is_rspdx:
            return rspdx_lna_steps_db(f, self.hdr_active)
        if self.is_rsp2:
            return rsp2_lna_steps_db(f, self.hiz_selected())
        if self.is_rspduo:
            return rspduo_lna_steps_db(f, self.hiz_selected())
        return rsp1a_lna_steps_db(f)

    def _plan_hdr(self):
        """[2026-12-16T18:30:00Z] Works out hdr_active / hdr_rf_hz / hdr_bw; returns True when any of them changed."""
        before = (self.hdr_active, self.hdr_rf_hz, self.hdr_bw)
        plan = rspdx_hdr_plan(self.center_freq, self.span_rate) if (self.hdr and self.is_rspdx) else None
        if plan is None:
            self.hdr_active, self.hdr_rf_hz = False, 0
        else:
            self.hdr_active = True
            self.hdr_rf_hz, self.hdr_bw = plan
        return before != (self.hdr_active, self.hdr_rf_hz, self.hdr_bw)

    def _apply_hdr_if_plan(self):
        """[2026-12-16T18:30:00Z] HDR runs in Zero-IF (SDRuno's HDR bands); restores the chosen IF mode otherwise."""
        mode = "zero_if" if self.hdr_active else self.if_mode
        plan = resolve_rsp1a_bandwidth(self.span_rate, mode)
        changed = (plan[1], plan[3], plan[4]) != (self.hw_sample_rate, self.bw_type, self.if_type)
        (
            self.span_rate,
            self.hw_sample_rate,
            self.stream_rate,
            self.bw_type,
            self.if_type,
            self.span_decim,
        ) = plan
        return changed

    def _dsp_centre_kwargs(self):
        """[2026-12-16T18:30:00Z] DSP centre = where the tuner really is; the spectrum is shifted back to the app's."""
        return {"center_freq": self.tuner_freq(), "display_center_freq": int(self.center_freq)}

    def _send_update_ext1(self, ext1: int) -> int:
        """[2026-12-16T18:30:00Z] RSPdx settings: sdrplay_api_Update with reason None and an extension-1 reason."""
        err = 0
        for attempt in range(self.UPDATE_TRIES):
            err = self.lib.sdrplay_api_Update(self.dev_handle, int(self.tuner), 0, ext1)
            if err == 0:
                return 0
            self.update_retries += 1
            if attempt + 1 < self.UPDATE_TRIES:
                time.sleep(0.05 * (attempt + 1))
        print(f"[RSP1A Bridge] sdrplay_api_Update(ext1 0x{ext1:08x}) returned err={err}", flush=True)
        return err

    def _send_update(self, rmask: int) -> int:
        """
        [2026-12-13T19:40:00Z] Issue #43: sdrplay_api_Update with retries. With IF AGC on the AGC loop makes its own gain
        updates, and a Tuner_Gr update sent meanwhile can be refused; before, that was only logged and the LNA change was
        lost until something else re-sent the gain (turning IF AGC off and on). A reason still refused after
        UPDATE_TRIES stays in _pending_update and the watchdog loop sends it again. Call with self._lock held.
        """
        err = 0
        for attempt in range(self.UPDATE_TRIES):
            # [2026-12-20T15:00:00Z] Original: sdrplay_api_Update(self.dev_handle, 1, rmask, 0) (Tuner A, unsigned mask)
            err = self.lib.sdrplay_api_Update(self.dev_handle, int(self.tuner), _c_int(rmask), 0)
            if err == 0:
                self._pending_update &= ~rmask
                return 0
            self.update_retries += 1
            if attempt + 1 < self.UPDATE_TRIES:
                time.sleep(0.05 * (attempt + 1))
        self._pending_update |= rmask
        print(
            f"[RSP1A Bridge] sdrplay_api_Update(0x{rmask:08x}) returned err={err} after {self.UPDATE_TRIES} tries; "
            f"will retry",
            flush=True,
        )
        return err

    def _retry_pending_update(self):
        """[2026-12-13T19:40:00Z] Re-sends refused updates with the current settings (called by the watchdog loop)."""
        with self._lock:
            pending = self._pending_update
            if not pending or not self.initialized or not self.dev_handle or not self.params_ptr:
                return
            self._write_params_to_struct(write_ifgr=(not self.if_agc))
            self._pending_update = 0
            for rmask in (UPDATE_TUNER_FRF, UPDATE_CTRL_AGC, UPDATE_TUNER_GR):
                if pending & rmask:
                    self._send_update(rmask)
                    pending &= ~rmask
            if pending:
                self._send_update(pending)

    # [2026-12-16T18:30:00Z] Original: def open(self, on_iq_bytes, on_telemetry=None):
    def open(self, on_iq_bytes, on_telemetry=None, device_index=None, device_serial=None):
        self._on_iq_bytes = on_iq_bytes
        self._on_telemetry = on_telemetry
        self.dsp = WidebandDspProcessor(
            on_frame=on_iq_bytes,
            target_iq_rate=self.target_ws_rate,
            on_telemetry=on_telemetry,
        )
        self.dsp.configure(
            center_freq=self.center_freq,
            vfo_freq=self.vfo_freq,
            span_rate=self.span_rate,
            hw_sample_rate=self.stream_rate,
            span_decim=self.span_decim,
            iq_cancel=self.iq_cancel,
            if_type=self.if_type,
        )
        self.dsp.start()

        lib = self.lib

        lib.sdrplay_api_Open.restype = ctypes.c_int
        lib.sdrplay_api_Close.restype = ctypes.c_int
        lib.sdrplay_api_ApiVersion.argtypes = [ctypes.POINTER(ctypes.c_float)]
        lib.sdrplay_api_ApiVersion.restype = ctypes.c_int
        lib.sdrplay_api_LockDeviceApi.restype = ctypes.c_int
        lib.sdrplay_api_UnlockDeviceApi.restype = ctypes.c_int

        err = lib.sdrplay_api_Open()
        if err != 0:
            raise RuntimeError(f"sdrplay_api_Open failed (code {err}). Check SDRplayAPIService.")

        ver = ctypes.c_float(0.0)
        lib.sdrplay_api_ApiVersion(ctypes.byref(ver))
        self.api_ver = round(float(ver.value), 2)

        # 2026-12-07T21:39:00Z: Replaced hardcoded v314 check with header-aware select_device_struct
        # DeviceStruct = sdrplay_api_DeviceT_v314 if self.api_ver >= 3.135 else sdrplay_api_DeviceT_v307
        DeviceStruct = select_device_struct(self.api_ver, self.lib_path)
        lib.sdrplay_api_GetDevices.argtypes = [
            ctypes.POINTER(DeviceStruct),
            ctypes.POINTER(ctypes.c_uint),
            ctypes.c_uint,
        ]
        lib.sdrplay_api_GetDevices.restype = ctypes.c_int
        lib.sdrplay_api_SelectDevice.argtypes = [ctypes.POINTER(DeviceStruct)]
        lib.sdrplay_api_SelectDevice.restype = ctypes.c_int
        lib.sdrplay_api_ReleaseDevice.argtypes = [ctypes.POINTER(DeviceStruct)]
        lib.sdrplay_api_ReleaseDevice.restype = ctypes.c_int
        lib.sdrplay_api_GetDeviceParams.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.POINTER(sdrplay_api_DeviceParamsT)),
        ]
        lib.sdrplay_api_GetDeviceParams.restype = ctypes.c_int
        lib.sdrplay_api_Init.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(sdrplay_api_CallbackFnsT),
            ctypes.c_void_p,
        ]
        lib.sdrplay_api_Init.restype = ctypes.c_int
        lib.sdrplay_api_Uninit.argtypes = [ctypes.c_void_p]
        lib.sdrplay_api_Uninit.restype = ctypes.c_int
        lib.sdrplay_api_Update.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
        ]
        lib.sdrplay_api_Update.restype = ctypes.c_int
        # [2026-12-20T15:00:00Z] RSPduo: change between Tuner 1 and Tuner 2 while streaming (single-tuner mode)
        swap = getattr(lib, "sdrplay_api_SwapRspDuoActiveTuner", None)
        if swap is not None:
            try:
                swap.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int), ctypes.c_int]
                swap.restype = ctypes.c_int
            except (AttributeError, TypeError):
                pass

        lib.sdrplay_api_LockDeviceApi()
        try:
            devs = (DeviceStruct * 6)()
            num_devs = ctypes.c_uint(0)
            if lib.sdrplay_api_GetDevices(devs, ctypes.byref(num_devs), 6) != 0 or num_devs.value == 0:
                raise RuntimeError("No idle SDRplay RSP device found via SDRplayAPIService.")

            # [2026-12-16T18:30:00Z] The device picked in the app (serial, else list index) comes first, so two
            # RSPdx (or an RSPdx and an RSP1A) can be told apart. Original: prefer RSP1A / RSP1B, else the first.
            chosen = None
            want_ser = (device_serial or "").strip()
            if want_ser:
                for i in range(num_devs.value):
                    if devs[i].SerNo.decode("utf-8", errors="ignore").rstrip("\x00") == want_ser:
                        chosen = devs[i]
                        break
            if chosen is None and device_index is not None and 0 <= int(device_index) < num_devs.value and (
                    want_ser or int(device_index) > 0):
                chosen = devs[int(device_index)]
            if chosen is None:
                # Prefer RSP1A / RSP1B if multiple devices present
                chosen = devs[0]
                for i in range(num_devs.value):
                    if devs[i].hwVer in (SDRPLAY_RSP1A_ID, SDRPLAY_RSP1B_ID):
                        chosen = devs[i]
                        break

            # [2026-12-20T15:00:00Z] Original: chosen.tuner = 1  # sdrplay_api_Tuner_A
            # RSPduo: single-tuner mode on the tuner of the port picked in the app (Tuner 2 for port "2")
            if int(chosen.hwVer) == SDRPLAY_RSPduo_ID:
                self.tuner = RSPDUO_PORTS.get(self.rspduo_port, (1, 0))[0]
                chosen.rspDuoMode = RSPDUO_MODE_SINGLE_TUNER
            else:
                self.tuner = 1
            chosen.tuner = int(self.tuner)
            if lib.sdrplay_api_SelectDevice(ctypes.byref(chosen)) != 0:
                if int(chosen.hwVer) == SDRPLAY_RSPduo_ID:
                    raise RuntimeError(
                        "sdrplay_api_SelectDevice failed for the RSPduo in single-tuner mode (is another app using "
                        "it in dual-tuner or master mode?).")
                raise RuntimeError("sdrplay_api_SelectDevice failed (device may be busy in another app).")

            self.dev_struct = chosen
            self.dev_handle = chosen.dev
            self.serial = chosen.SerNo.decode("utf-8", errors="ignore").rstrip("\x00")
            self.device_name = HW_NAMES.get(int(chosen.hwVer), f"SDRplay RSP (hw={chosen.hwVer})")
            self.hw_ver = int(chosen.hwVer)
        finally:
            lib.sdrplay_api_UnlockDeviceApi()

        # [2026-12-16T18:30:00Z] RSPdx: HDR below 2 MHz (if asked for) decides the tuner frequency and the IF plan
        if self._plan_hdr() or self.hdr_active:
            self._apply_hdr_if_plan()
            if self.dsp:
                self.dsp.configure(
                    hw_sample_rate=self.stream_rate, span_decim=self.span_decim, if_type=self.if_type,
                    span_rate=self.span_rate, **self._dsp_centre_kwargs(),
                )

        params_ptr = ctypes.POINTER(sdrplay_api_DeviceParamsT)()
        if lib.sdrplay_api_GetDeviceParams(self.dev_handle, ctypes.byref(params_ptr)) != 0:
            raise RuntimeError("sdrplay_api_GetDeviceParams failed.")
        self.params_ptr = params_ptr

        # Apply initial parameters before sdrplay_api_Init
        self._write_params_to_struct()

        # Keep strong Python references to C callbacks so GC never collects them
        self._cb_stream_a = STREAM_CB_TYPE(self._handle_stream_a)
        # [2026-12-20T15:00:00Z] RSPduo on Tuner 2: the samples may come on the B callback (single-tuner mode: only one fires)
        # Original: self._cb_stream_b = STREAM_CB_TYPE(self._handle_stream_noop)
        self._cb_stream_b = STREAM_CB_TYPE(self._handle_stream_a if self.is_rspduo else self._handle_stream_noop)
        self._cb_event = EVENT_CB_TYPE(self._handle_event)
        self.cb_fns = sdrplay_api_CallbackFnsT(self._cb_stream_a, self._cb_stream_b, self._cb_event)

        ierr = lib.sdrplay_api_Init(self.dev_handle, ctypes.byref(self.cb_fns), None)
        if ierr != 0 and self.if_type != 0:
            # Automatic fallback to Zero-IF if an older SDRplay API driver rejects initial Low-IF
            print(f"[RSP1A Bridge] Low-IF Init returned {ierr}; falling back to Zero-IF", flush=True)
            self.if_mode = "zero_if"
            (
                self.span_rate,
                self.hw_sample_rate,
                self.stream_rate,
                self.bw_type,
                self.if_type,
                self.span_decim,
            ) = resolve_rsp1a_bandwidth(self.span_rate, "zero_if")
            self._write_params_to_struct()
            if self.dsp:
                self.dsp.configure(
                    hw_sample_rate=self.stream_rate,
                    span_decim=self.span_decim,
                    if_type=self.if_type,
                )
            ierr = lib.sdrplay_api_Init(self.dev_handle, ctypes.byref(self.cb_fns), None)
        if ierr != 0 and self.hdr_active:
            # [2026-12-16T18:30:00Z] An API / firmware that refuses HDR: run without it rather than not at all
            print(f"[RSP1A Bridge] HDR Init returned {ierr}; starting without HDR", flush=True)
            self.hdr = False
            self._plan_hdr()
            self._apply_hdr_if_plan()
            self._write_params_to_struct()
            if self.dsp:
                self.dsp.configure(
                    hw_sample_rate=self.stream_rate, span_decim=self.span_decim, if_type=self.if_type,
                    span_rate=self.span_rate, **self._dsp_centre_kwargs(),
                )
            ierr = lib.sdrplay_api_Init(self.dev_handle, ctypes.byref(self.cb_fns), None)
        if ierr != 0:
            raise RuntimeError(f"sdrplay_api_Init failed (code {ierr}).")

        self.initialized = True
        self._last_cb_time = time.monotonic()
        if self._watchdog is None:
            self._watchdog = threading.Thread(target=self._watchdog_loop, name="rsp1a-watchdog", daemon=True)
            self._watchdog.start()
        print(
            f"[RSP1A Bridge] Native SDRplay API v{self.api_ver} streaming "
            f"{self.device_name} (S/N {self.serial}) @ {self.span_rate/1e6:.2f} MHz "
            f"(IF={self.if_type} kHz, LO={self.lo_mode})"
            + (f", antenna {self.antenna}, HDR {'on @ ' + str(self.hdr_rf_hz) + ' Hz' if self.hdr_active else 'off'}"
               if self.is_rspdx else "")
            + (f", antenna {self.antenna_name()}" if (self.is_rsp2 or self.is_rspduo) else ""),
            flush=True,
        )
        return self.device_name, self.serial

    # [2026-12-08T01:40:00Z] Original: def _write_params_to_struct(self):
    def _write_params_to_struct(self, write_ifgr: bool = True):
        dp = self.params_ptr.contents.devParams.contents
        # [2026-12-20T15:00:00Z] Original: ch = self.params_ptr.contents.rxChannelA.contents (now the active tuner's channel)
        ch = self._channel()

        dp.fsFreq.fsHz = float(self.hw_sample_rate)
        dp.rsp1aParams.rfNotchEnable = 1 if self.rf_notch else 0
        dp.rsp1aParams.rfDabNotchEnable = 1 if self.dab_notch else 0
        # [2026-12-16T18:30:00Z] RSPdx: antenna, bias-T (port B), notches and HDR live in rspDxParams
        if self.is_rspdx:
            dx = dp.rspDxParams
            dx.antennaSel = int(RSPDX_ANTENNAS.get(self.antenna, 0))
            dx.biasTEnable = 1 if self.bias_t else 0
            dx.rfNotchEnable = 1 if self.rf_notch else 0
            dx.rfDabNotchEnable = 1 if self.dab_notch else 0
            dx.hdrEnable = 1 if self.hdr_active else 0
            ch.rspDxTunerParams.hdrBw = int(self.hdr_bw)
        # [2026-12-20T15:00:00Z] RSP2 / RSP2pro: antenna A / B / Hi-Z, bias-T (port B) and RF notch live in rsp2TunerParams
        if self.is_rsp2:
            ant_sel, am_port = RSP2_ANTENNAS.get(self.rsp2_antenna, RSP2_ANTENNAS["A"])
            r2 = ch.rsp2TunerParams
            r2.antennaSel = int(ant_sel)
            r2.amPortSel = int(am_port)
            r2.biasTEnable = 1 if self.bias_t else 0
            r2.rfNotchEnable = 1 if self.rf_notch else 0
        # [2026-12-20T15:00:00Z] RSPduo: Tuner 1 Hi-Z (AM port), bias-T (Tuner 2), notches (AM notch with the MW/FM notch)
        if self.is_rspduo:
            am_port = RSPDUO_PORTS.get(self.rspduo_port, RSPDUO_PORTS["1"])[1]
            rd = ch.rspDuoTunerParams
            rd.tuner1AmPortSel = int(am_port)
            rd.biasTEnable = 1 if self.bias_t else 0
            rd.rfNotchEnable = 1 if self.rf_notch else 0
            rd.rfDabNotchEnable = 1 if self.dab_notch else 0
            rd.tuner1AmNotchEnable = 1 if (self.rf_notch and am_port == 1) else 0

        # [2026-12-16T18:30:00Z] Original: ch.tunerParams.rfFreq.rfHz = float(self.center_freq)
        ch.tunerParams.rfFreq.rfHz = float(self.tuner_freq())
        # [2026-12-07T23:55:00Z] Original: ch.tunerParams.ifType = 0  # Zero-IF
        ch.tunerParams.ifType = int(self.if_type)
        # [2026-12-08T01:20:00Z] HF LO Plan (120/144/168 MHz) applies only below 60 MHz; use Auto on VHF/UHF
        ch.tunerParams.loMode = int(self.lo_mode_enum) if self.center_freq < 60000000 else 1
        ch.tunerParams.bwType = int(self.bw_type)
        # Only write manual gRdB during Init or when IF AGC is disabled so active AGC loop isn't clobbered
        if write_ifgr or not self.if_agc:
            ch.tunerParams.gain.gRdB = int(max(20, min(59, self.ifgr)))
        # [2026-12-08T01:20:00Z] Original: ch.tunerParams.gain.LNAstate = int(max(0, min(9, self.lna_state)))
        # [2026-12-16T18:30:00Z] Original: max_lna = rsp1a_max_lna_state(self.center_freq) (now per model)
        max_lna = self.max_lna_state()
        ch.tunerParams.gain.LNAstate = int(max(0, min(max_lna, self.lna_state)))

        ch.ctrlParams.dcOffset.DCenable = 1
        ch.ctrlParams.dcOffset.IQenable = 1
        ch.ctrlParams.agc.enable = 2 if self.if_agc else 0  # 2 = AGC_50HZ, 0 = DISABLE
        # [2026-12-08T01:20:00Z] Original: ch.ctrlParams.agc.setPoint_dBfs = -60
        # SDRplay SDRuno standard -30 dBfs gives 30 dB peak headroom without starving 14-bit ADC dynamic range
        # [2026-12-15T22:00:00Z] Original: ch.ctrlParams.agc.setPoint_dBfs = -30 (now settable, default still -30)
        ch.ctrlParams.agc.setPoint_dBfs = int(self.agc_setpoint)
        # [2026-12-20T15:00:00Z] Original: ... if (self.bias_t and not self.is_rspdx) else 0
        ch.rsp1aTunerParams.biasTEnable = 1 if (self.bias_t and not (self.is_rspdx or self.is_rsp2 or self.is_rspduo)) else 0
        # [2026-12-20T15:00:00Z] RSPduo: the other tuner's channel gets the same settings, so a tuner swap starts from them
        if self.is_rspduo:
            p = self.params_ptr.contents
            for other in (p.rxChannelA, p.rxChannelB):
                if bool(other) and ctypes.addressof(other.contents) != ctypes.addressof(ch):
                    ctypes.memmove(ctypes.addressof(other.contents), ctypes.addressof(ch), ctypes.sizeof(ch))

    def _swap_rspduo_tuner(self, new_tuner: int, am_port: int) -> int:
        """
        [2026-12-20T15:00:00Z] v0.2.92-alpha: RSPduo, Tuner 1 <-> Tuner 2 while streaming (single-tuner mode). Uses
        sdrplay_api_SwapRspDuoActiveTuner; if the API lacks it or refuses, the device is released and selected again
        on the new tuner (Uninit, ReleaseDevice, SelectDevice, GetDeviceParams, Init). Call with self._lock held and
        the settings already written (_write_params_to_struct copies them to both channels). Returns 0 on success.
        """
        lib = self.lib
        swap = getattr(lib, "sdrplay_api_SwapRspDuoActiveTuner", None)
        if swap is not None:
            cur = ctypes.c_int(int(self.tuner))
            try:
                err = swap(self.dev_handle, ctypes.byref(cur), int(am_port))
            except Exception as exc:
                print(f"[RSP1A Bridge] RSPduo tuner swap failed: {exc}", flush=True)
                err = -1
            if err == 0:
                self.tuner = int(cur.value) if int(cur.value) in (1, 2) else int(new_tuner)
                self.duo_swaps += 1
                return 0
            print(f"[RSP1A Bridge] SwapRspDuoActiveTuner returned {err}; selecting Tuner {new_tuner} again", flush=True)
        try:
            if self.initialized:
                lib.sdrplay_api_Uninit(self.dev_handle)
            self.initialized = False
            lib.sdrplay_api_LockDeviceApi()
            try:
                lib.sdrplay_api_ReleaseDevice(ctypes.byref(self.dev_struct))
                self.dev_struct.tuner = int(new_tuner)
                self.dev_struct.rspDuoMode = RSPDUO_MODE_SINGLE_TUNER
                if lib.sdrplay_api_SelectDevice(ctypes.byref(self.dev_struct)) != 0:
                    raise RuntimeError("sdrplay_api_SelectDevice failed")
            finally:
                lib.sdrplay_api_UnlockDeviceApi()
            self.dev_handle = self.dev_struct.dev
            self.tuner = int(new_tuner)
            params_ptr = ctypes.POINTER(sdrplay_api_DeviceParamsT)()
            if lib.sdrplay_api_GetDeviceParams(self.dev_handle, ctypes.byref(params_ptr)) != 0:
                raise RuntimeError("sdrplay_api_GetDeviceParams failed")
            self.params_ptr = params_ptr
            self._write_params_to_struct(write_ifgr=True)
            ierr = lib.sdrplay_api_Init(self.dev_handle, ctypes.byref(self.cb_fns), None)
            if ierr != 0:
                raise RuntimeError(f"sdrplay_api_Init failed (code {ierr})")
            self.initialized = True
            self._last_cb_time = time.monotonic()
            self.duo_swaps += 1
            return 0
        except Exception as exc:
            print(f"[RSP1A Bridge] RSPduo tuner change failed: {exc}", flush=True)
            return -1

    def update_config(self, data):
        with self._lock:
            # [2026-12-08T01:40:00Z] Track ONLY actually changed parameters and apply per-category
            # so SDRplay API v3 never rejects unrelated combined flags (e.g. Frf+Gr+Agc+Notch).
            fs_bw_if_reason = 0
            frf_reason = 0
            gr_reason = 0
            agc_reason = 0
            misc_reasons = []

            prev_center_freq = self.center_freq
            if "freq" in data:
                new_freq = max(1000, min(2000000000, int(data["freq"])))
                if new_freq != self.center_freq:
                    self.center_freq = new_freq
                    frf_reason |= UPDATE_TUNER_FRF
                    # [2026-12-13T22:57:00Z] Clear stale hw_overload when retuning so previous band's state never carries over
                    if abs(new_freq - prev_center_freq) > 250000:
                        self.hw_overload = False
                    # Re-sync band-clamped LNA state & HF LO mode when crossing 60 MHz boundary
                    # [2026-12-16T18:30:00Z] RSPdx: its LNA table changes at every band edge, so always re-send
                    if self.is_rspdx and self.lna_steps_db(prev_center_freq) != self.lna_steps_db(self.center_freq):
                        gr_reason |= UPDATE_TUNER_GR
                    if (prev_center_freq < 60000000) != (self.center_freq < 60000000):
                        gr_reason |= UPDATE_TUNER_GR
                        if self.lo_mode_enum != 1:
                            fs_bw_if_reason |= UPDATE_TUNER_LO_MODE

            if "vfo_freq" in data:
                self.vfo_freq = max(1000, min(2000000000, int(data["vfo_freq"])))

            if "if_mode" in data:
                # [2026-12-08T01:20:00Z] Original: new_if_mode = "low_if" if str(data["if_mode"]).lower() == "low_if" else "zero_if"
                raw_if = str(data["if_mode"]).lower()
                new_if_mode = raw_if if raw_if in ("low_if", "low_if_2048", "zero_if") else "low_if"
                if new_if_mode != self.if_mode:
                    self.if_mode = new_if_mode
                    # Force bandwidth/IF resolution recalculation below
                    if "sample_rate" not in data:
                        data = dict(data)
                        data["sample_rate"] = self.span_rate

            if "adsb_wide_if" in data:
                want_wide = bool(data["adsb_wide_if"])
                if want_wide != getattr(self, "adsb_wide_if", False):
                    self.adsb_wide_if = want_wide
                    if "sample_rate" not in data:
                        data = dict(data)
                        data["sample_rate"] = self.span_rate

            if "sample_rate" in data:
                (
                    span_hz,
                    hw_fs_hz,
                    stream_hz,
                    bw_khz,
                    if_khz,
                    span_dec,
                ) = resolve_rsp1a_bandwidth(int(data["sample_rate"]), self.if_mode)
                # [2026-12-26T02:15:00Z] ADS-B 1090 MHz in 2 MSPS Zero-IF: open hardware analog IF filter
                # from 1.536 MHz (+/-768 kHz, which attenuates 1.0 MHz alternating PPM bit runs) to 5.0 MHz
                # while keeping the ADC stream at 2.0 MSPS Zero-IF.
                if getattr(self, "adsb_wide_if", False) and if_khz == 0 and bw_khz < 5000:
                    bw_khz = 5000
                self.span_rate = span_hz
                self.stream_rate = stream_hz
                self.span_decim = span_dec
                if hw_fs_hz != self.hw_sample_rate:
                    self.hw_sample_rate = hw_fs_hz
                    fs_bw_if_reason |= UPDATE_DEV_FS
                if bw_khz != self.bw_type:
                    self.bw_type = bw_khz
                    fs_bw_if_reason |= UPDATE_TUNER_BW
                if if_khz != self.if_type:
                    self.if_type = if_khz
                    fs_bw_if_reason |= UPDATE_TUNER_IF_TYPE

            if "lo_mode" in data:
                lo_key = str(data["lo_mode"]).lower()
                new_lo_enum = LO_MODE_ENUM.get(lo_key, 1)
                if new_lo_enum != self.lo_mode_enum:
                    self.lo_mode = lo_key if lo_key in LO_MODE_ENUM else "auto"
                    self.lo_mode_enum = new_lo_enum
                    # [2026-12-08T01:20:00Z] Original: reason |= UPDATE_TUNER_LO_MODE
                    # Only push LO mode to hardware on HF (<60 MHz); above 60 MHz upconverter is bypassed
                    if self.center_freq < 60000000:
                        fs_bw_if_reason |= UPDATE_TUNER_LO_MODE

            if "iq_cancel" in data:
                self.iq_cancel = bool(data["iq_cancel"])

            if "fft_size" in data and self.dsp:
                self.dsp.configure(fft_size=int(data["fft_size"]))
            # [2026-12-07T22:55:00Z] Forward zoomed view window bounds for full-sharpness SPC2 slicing
            if ("start_norm" in data or "span_norm" in data) and self.dsp:
                self.dsp.configure(
                    view_start_norm=data.get("start_norm"),
                    view_span_norm=data.get("span_norm"),
                )

            if "lna_state" in data:
                new_lna = int(data["lna_state"])
                if new_lna != self.lna_state:
                    self.lna_state = new_lna
                    gr_reason |= UPDATE_TUNER_GR

            if "if_agc" in data:
                new_agc = bool(data["if_agc"])
                if new_agc != self.if_agc:
                    self.if_agc = new_agc
                    agc_reason |= UPDATE_CTRL_AGC
                    if not new_agc:
                        gr_reason |= UPDATE_TUNER_GR

            if "ifgr" in data:
                new_ifgr = int(data["ifgr"])
                if new_ifgr != self.ifgr:
                    self.ifgr = new_ifgr
                    if not self.if_agc:
                        gr_reason |= UPDATE_TUNER_GR

            # [2026-12-15T22:00:00Z] IF AGC setpoint (dBfs)
            if "agc_setpoint" in data:
                new_sp = int(max(-50, min(-15, int(round(float(data["agc_setpoint"]))))))
                if new_sp != self.agc_setpoint:
                    self.agc_setpoint = new_sp
                    agc_reason |= UPDATE_CTRL_AGC

            if "bias_t" in data:
                new_bias = bool(data["bias_t"])
                if new_bias != self.bias_t:
                    self.bias_t = new_bias
                    misc_reasons.append(UPDATE_RSP1A_BIAS_T)

            if "rf_notch" in data or "mw_notch" in data:
                new_rf_notch = bool(data.get("rf_notch", data.get("mw_notch", False)))
                if new_rf_notch != self.rf_notch:
                    self.rf_notch = new_rf_notch
                    misc_reasons.append(UPDATE_RSP1A_RF_NOTCH)

            if "dab_notch" in data:
                new_dab = bool(data["dab_notch"])
                if new_dab != self.dab_notch:
                    self.dab_notch = new_dab
                    misc_reasons.append(UPDATE_RSP1A_DAB_NOTCH)

            # [2026-12-16T18:30:00Z] RSPdx: antenna port and HDR mode; its bias-T / notches use extension-1 reasons
            ext1_reasons = []
            if self.is_rspdx:
                dx_map = {UPDATE_RSP1A_BIAS_T: UPDATE_EXT1_RSPDX_BIAS_T, UPDATE_RSP1A_RF_NOTCH: UPDATE_EXT1_RSPDX_RF_NOTCH,
                          UPDATE_RSP1A_DAB_NOTCH: UPDATE_EXT1_RSPDX_DAB_NOTCH}
                ext1_reasons = [dx_map[r] for r in misc_reasons if r in dx_map]
                misc_reasons = [r for r in misc_reasons if r not in dx_map]
            if "antenna" in data:
                new_ant = str(data["antenna"]).strip().upper()[:1]
                if new_ant in RSPDX_ANTENNAS and new_ant != self.antenna:
                    self.antenna = new_ant
                    if self.is_rspdx:
                        ext1_reasons.append(UPDATE_EXT1_RSPDX_ANTENNA)
            # [2026-12-20T15:00:00Z] v0.2.92-alpha: RSP2 / RSP2pro and RSPduo ports; their bias-T / notches use their own reasons
            if self.is_rsp2:
                r2_map = {UPDATE_RSP1A_BIAS_T: UPDATE_RSP2_BIAS_T, UPDATE_RSP1A_RF_NOTCH: UPDATE_RSP2_RF_NOTCH}
                misc_reasons = [r2_map[r] for r in misc_reasons if r in r2_map]  # the RSP2 has no DAB notch
            elif self.is_rspduo:
                duo_map = {UPDATE_RSP1A_BIAS_T: UPDATE_RSPDUO_BIAS_T, UPDATE_RSP1A_RF_NOTCH: UPDATE_RSPDUO_RF_NOTCH,
                           UPDATE_RSP1A_DAB_NOTCH: UPDATE_RSPDUO_DAB_NOTCH}
                if UPDATE_RSP1A_RF_NOTCH in misc_reasons and self.rspduo_port == "HIZ":
                    misc_reasons.append(UPDATE_RSPDUO_AM_NOTCH)
                misc_reasons = [duo_map.get(r, r) for r in misc_reasons]
            duo_swap = None
            if "rsp2_antenna" in data:
                new_ant = str(data["rsp2_antenna"]).strip().upper().replace("-", "")
                if new_ant in RSP2_ANTENNAS and new_ant != self.rsp2_antenna:
                    old_sel = RSP2_ANTENNAS[self.rsp2_antenna]
                    new_sel = RSP2_ANTENNAS[new_ant]
                    self.rsp2_antenna = new_ant
                    if self.is_rsp2:
                        if old_sel[0] != new_sel[0]:
                            misc_reasons.append(UPDATE_RSP2_ANTENNA)
                        if old_sel[1] != new_sel[1]:
                            misc_reasons.append(UPDATE_RSP2_AM_PORT)
                            gr_reason |= UPDATE_TUNER_GR  # the Hi-Z LNA table differs
            if "rspduo_port" in data:
                new_port = str(data["rspduo_port"]).strip().upper().replace("-", "")
                if new_port in RSPDUO_PORTS and new_port != self.rspduo_port:
                    old_t, old_am = RSPDUO_PORTS[self.rspduo_port]
                    new_t, new_am = RSPDUO_PORTS[new_port]
                    self.rspduo_port = new_port
                    if self.is_rspduo:
                        gr_reason |= UPDATE_TUNER_GR
                        if new_t != int(self.tuner):
                            duo_swap = (new_t, new_am)
                        elif old_am != new_am:
                            misc_reasons.append(UPDATE_RSPDUO_AM_PORT)
                            if self.rf_notch:
                                misc_reasons.append(UPDATE_RSPDUO_AM_NOTCH)
            if "hdr" in data:
                self.hdr = bool(data["hdr"])
            hdr_was = (self.hdr_active, self.hdr_rf_hz, self.hdr_bw)
            hdr_changed = self._plan_hdr()
            # HDR forces Zero-IF: re-plan the IF when HDR toggles, or when the span / IF mode changes while it is on
            if (hdr_changed or (self.hdr_active and ("sample_rate" in data or "if_mode" in data))) \
                    and self._apply_hdr_if_plan():
                fs_bw_if_reason |= UPDATE_DEV_FS | UPDATE_TUNER_BW | UPDATE_TUNER_IF_TYPE
            if hdr_changed:
                if hdr_was[0] != self.hdr_active:
                    ext1_reasons.append(UPDATE_EXT1_RSPDX_HDR_ENABLE)
                    gr_reason |= UPDATE_TUNER_GR  # the LNA table differs in HDR
                if self.hdr_active and hdr_was[2] != self.hdr_bw:
                    ext1_reasons.append(UPDATE_EXT1_RSPDX_HDR_BW)
                if hdr_was[1] != self.hdr_rf_hz:
                    frf_reason |= UPDATE_TUNER_FRF
            elif self.hdr_active and frf_reason:
                # the app moved its centre but the tuner stays on the same HDR frequency
                frf_reason = 0

            if self.dsp:
                self.dsp.configure(
                    # [2026-12-16T18:30:00Z] Original: center_freq=self.center_freq,
                    **self._dsp_centre_kwargs(),
                    vfo_freq=self.vfo_freq,
                    span_rate=self.span_rate,
                    hw_sample_rate=self.stream_rate,
                    span_decim=self.span_decim,
                    iq_cancel=self.iq_cancel,
                    if_type=self.if_type,
                )

            any_hw_change = bool(
                fs_bw_if_reason or frf_reason or gr_reason or agc_reason or misc_reasons or self._pending_update
                or ext1_reasons or duo_swap
            )
            if self.params_ptr and any_hw_change:
                self._write_params_to_struct(write_ifgr=(not self.if_agc))
                # [2026-12-20T15:00:00Z] RSPduo Tuner 1 <-> Tuner 2: swap first, then re-send the settings to the new tuner
                if duo_swap and self.initialized:
                    if self._swap_rspduo_tuner(*duo_swap) == 0:
                        self._write_params_to_struct(write_ifgr=(not self.if_agc))
                        frf_reason |= UPDATE_TUNER_FRF
                        gr_reason |= UPDATE_TUNER_GR
                        agc_reason |= UPDATE_CTRL_AGC
                        for r in (UPDATE_RSPDUO_BIAS_T, UPDATE_RSPDUO_RF_NOTCH, UPDATE_RSPDUO_DAB_NOTCH):
                            if r not in misc_reasons:
                                misc_reasons.append(r)
                if self.initialized:
                    # 1. Sample rate / IF / Bandwidth / LO Mode (may require Uninit/Init in API v3)
                    if fs_bw_if_reason:
                        err = self.lib.sdrplay_api_Update(self.dev_handle, int(self.tuner), fs_bw_if_reason, 0)
                        if err != 0:
                            print(
                                f"[RSP1A Bridge] Update(0x{fs_bw_if_reason:08x}) returned {err}; re-initializing cleanly",
                                flush=True,
                            )
                            try:
                                self.lib.sdrplay_api_Uninit(self.dev_handle)
                                self._write_params_to_struct(write_ifgr=True)
                                rerr = self.lib.sdrplay_api_Init(self.dev_handle, ctypes.byref(self.cb_fns), None)
                                if rerr != 0 and self.if_type != 0:
                                    print(
                                        f"[RSP1A Bridge] Low-IF ({self.if_type} kHz) re-init returned {rerr}; falling back to Zero-IF",
                                        flush=True,
                                    )
                                    self.if_mode = "zero_if"
                                    (
                                        self.span_rate,
                                        self.hw_sample_rate,
                                        self.stream_rate,
                                        self.bw_type,
                                        self.if_type,
                                        self.span_decim,
                                    ) = resolve_rsp1a_bandwidth(self.span_rate, "zero_if")
                                    self._write_params_to_struct(write_ifgr=True)
                                    if self.dsp:
                                        self.dsp.configure(
                                            hw_sample_rate=self.stream_rate,
                                            span_decim=self.span_decim,
                                            if_type=self.if_type,
                                        )
                                    self.lib.sdrplay_api_Init(self.dev_handle, ctypes.byref(self.cb_fns), None)
                                # Full Uninit/Init already applied all params cleanly
                                self._pending_update = 0
                                return
                            except Exception as exc:
                                print(f"[RSP1A Bridge] Re-init warning: {exc}", flush=True)

                    # 2. Apply independent runtime updates cleanly one category at a time
                    # [2026-12-13T19:40:00Z] Issue #43: anything still pending from a refused update goes along, and
                    # each update retries (_send_update) instead of being logged and forgotten
                    pending = self._pending_update
                    if pending & UPDATE_TUNER_FRF:
                        frf_reason |= UPDATE_TUNER_FRF
                    if pending & UPDATE_CTRL_AGC:
                        agc_reason |= UPDATE_CTRL_AGC
                    if pending & UPDATE_TUNER_GR:
                        gr_reason |= UPDATE_TUNER_GR
                    self._pending_update &= ~(UPDATE_TUNER_FRF | UPDATE_CTRL_AGC | UPDATE_TUNER_GR)
                    # [2026-12-16T18:30:00Z] Leaving HDR: switch it off before the tuner moves off the HDR frequency
                    if UPDATE_EXT1_RSPDX_HDR_ENABLE in ext1_reasons and not self.hdr_active:
                        self._send_update_ext1(UPDATE_EXT1_RSPDX_HDR_ENABLE)
                        ext1_reasons = [r for r in ext1_reasons if r != UPDATE_EXT1_RSPDX_HDR_ENABLE]
                    for rmask in ([frf_reason] if frf_reason else []) + \
                                 ([agc_reason] if agc_reason else []) + \
                                 ([gr_reason] if gr_reason else []) + \
                                 misc_reasons:
                        self._send_update(rmask)
                    # [2026-12-16T18:30:00Z] RSPdx settings, one extension-1 reason at a time (HDR enable first)
                    for ext1 in sorted(set(ext1_reasons)):
                        self._send_update_ext1(ext1)

    def _handle_stream_noop(self, xi, xq, params, num_samples, reset, cb_ctx):
        pass

    # [2026-12-11T05:30:00Z] Seconds without a stream callback before the watchdog restarts the stream
    STALL_S = 2.0

    def _watchdog_loop(self):
        """
        [2026-12-11T05:30:00Z] Issue #11: at 10 MSPS the stream could stop for good, and only a bandwidth change (which
        re-applies the sample rate through sdrplay_api_Update) brought it back. If no samples arrive for STALL_S while the
        device is initialised, re-initialise the stream (Uninit + Init) with the current settings, at most every 5 s.
        """
        last_restart = 0.0
        while self.dsp is not None:
            time.sleep(0.5)
            if not self.initialized or not self.dev_handle:
                continue
            # [2026-12-13T19:40:00Z] Issue #43: re-send gain / AGC / frequency updates the API refused
            if self._pending_update:
                try:
                    self._retry_pending_update()
                except Exception as exc:
                    print(f"[RSP1A Bridge] Pending update retry failed: {exc}", file=sys.stderr, flush=True)
            now = time.monotonic()
            if now - self._last_cb_time < self.STALL_S or now - last_restart < 5.0:
                continue
            last_restart = now
            print(
                f"[RSP1A Bridge] No samples for {now - self._last_cb_time:.1f} s at {self.span_rate/1e6:.0f} MHz: "
                f"restarting the stream",
                file=sys.stderr,
                flush=True,
            )
            try:
                with self._lock:
                    # update_config may have re-initialised the stream while we waited for the lock
                    if not self.initialized or time.monotonic() - self._last_cb_time < self.STALL_S:
                        continue
                    self.stream_restarts += 1
                    self.lib.sdrplay_api_Uninit(self.dev_handle)
                    self._write_params_to_struct(write_ifgr=True)
                    err = self.lib.sdrplay_api_Init(self.dev_handle, ctypes.byref(self.cb_fns), None)
                    self._last_cb_time = time.monotonic()
                    if err != 0:
                        print(f"[RSP1A Bridge] Stream restart: sdrplay_api_Init returned {err}", file=sys.stderr, flush=True)
            except Exception as exc:
                print(f"[RSP1A Bridge] Stream restart failed: {exc}", file=sys.stderr, flush=True)

    def _ack_overload_async(self, tuner: int):
        try:
            if self.initialized and self.dev_handle:
                self.lib.sdrplay_api_Update(self.dev_handle, int(tuner), UPDATE_CTRL_OVERLOAD_ACK, 0)
        except Exception:
            pass

    def _handle_event(self, event_id, tuner, params, cb_ctx):
        # [2026-12-08T01:20:00Z] Original: pass
        # Capture live hardware IFGR/LNA-GR changes and RF front-end Power Overload events
        if not params:
            return
        try:
            ev = params.contents
            if event_id == EVENT_GAIN_CHANGE:
                self.live_ifgr_db = int(ev.gainParams.gRdB)
                self.live_lna_gr_db = int(ev.gainParams.lnaGRdB)
                self.live_curr_gain_db = float(ev.gainParams.currGain)
            elif event_id == EVENT_POWER_OVERLOAD_CHANGE:
                otype = int(ev.powerOverloadParams.powerOverloadChangeType)
                self.hw_overload = (otype == OVERLOAD_DETECTED)
                threading.Thread(
                    target=self._ack_overload_async,
                    args=(int(tuner),),
                    daemon=True,
                ).start()
        except Exception:
            pass

    def _handle_stream_a(self, xi, xq, params, num_samples, reset, cb_ctx):
        if num_samples == 0 or not self.dsp:
            return
        try:
            # Non-blocking enqueue so 10 MSPS USB streaming never drops callbacks
            # [2026-12-11T05:30:00Z] Original: np.ctypeslib.as_array(xi / xq) + push_raw_iq (two wrappers, two copies,
            # one deque entry per callback); now two memmoves into the sample ring (issue #11)
            self._last_cb_time = time.monotonic()
            self.dsp.push_raw_ptr(xi, xq, int(num_samples))
        except Exception:
            pass

    def close(self):
        if self.dsp:
            self.dsp.stop()
            self.dsp = None
        self._watchdog = None
        if self.initialized and self.dev_handle:
            try:
                self.lib.sdrplay_api_Uninit(self.dev_handle)
            except Exception:
                pass
            self.initialized = False
        if self.dev_struct is not None:
            try:
                self.lib.sdrplay_api_ReleaseDevice(ctypes.byref(self.dev_struct))
            except Exception:
                pass
            self.dev_struct = None
        try:
            self.lib.sdrplay_api_Close()
        except Exception:
            pass


# =============================================================================
# Unified Controller (Native SDRplay API v3 / RTL-SDR V3/V4 / SoapySDR / rsp_tcp / rtl_tcp)
# =============================================================================

class Rsp1aController:
    # [2026-12-14T21:15:00Z] Original: def __init__(self, use_rsp_tcp=None, decimate_to=250000):
    def __init__(
        self,
        use_rsp_tcp=None,
        decimate_to=250000,
        driver="auto",
        device_index=0,
        device_serial=None,
        use_rtl_tcp=None,
        use_spyserver=None,
        use_soapy_remote=None,
        use_hpsdr=None,
    ):
        self.use_hpsdr = use_hpsdr
        self.use_rsp_tcp = use_rsp_tcp
        self.use_rtl_tcp = use_rtl_tcp
        self.use_spyserver = use_spyserver
        self.use_soapy_remote = use_soapy_remote
        self.spyserver = None
        # [2026-12-22T03:00:00Z] SoapyRemote: settings already sent (no RPC for unchanged ones), rate the radio delivers;
        # PPM 0 is the radio's own default
        self._soapy_sent = {"ppm": 0}
        self._soapy_rate = 0
        self._tcp_leftover = b""
        self.requested_driver = str(driver or "auto").lower()
        self.requested_device_index = int(device_index) if device_index is not None else 0
        self.requested_device_serial = (device_serial or "").strip() or None
        self.hw_family = "sdrplay"  # "sdrplay" | "rtlsdr" | "airspy" | "hpsdr"
        self._rtl_u8_lut = None

        self.target_ws_rate = decimate_to
        self.span_rate = 2000000
        self.hw_sample_rate = 2000000
        self.span_decim = 1
        self.center_freq = 7150000
        self.vfo_freq = 7132000
        self.lna_state = 2
        self.ifgr = 38
        self.if_agc = True
        self.bias_t = False
        self.rf_notch = False
        self.dab_notch = False
        # [2026-12-14T21:15:00Z] RTL-SDR fallback state (for rtl_tcp relay mode)
        self.rtl_gain_db = 29.7
        self.rtl_tuner_agc = False
        self.rtl_agc = False
        self.rtl_direct_sampling = "auto"
        self.rtl_direct_sampling_active = 0
        self.rtl_ppm = 0
        self.rtl_offset_tuning = False
        self.rtl_tuner_name = "Unknown"
        self.rtl_variant = "v3"
        # [2026-12-13T19:40:00Z] Issue #43: LNA Auto (the bridge picks the LNA state)
        self.lna_auto = False
        self.lna_auto_ctl = LnaAutoGain()
        self._lna_auto_busy = False
        # [2026-12-15T22:00:00Z] v0.2.64-alpha: wideband noise blanker settings (applied to whichever DSP engine runs),
        # IF AGC setpoint for the rsp_tcp / Soapy paths' status, and the Optimize gain worker state
        self.wb_nb = False
        self.wb_nb_threshold = 6.0
        self.agc_setpoint = -30
        self._gain_opt_running = False
        self._gain_opt_abort = False

        self.native_driver = None
        self.fallback_dsp = None
        self.sdr = None
        self.rx_stream = None
        self.tcp_sock = None
        self.running = False
        self.loop = None
        self.clients = set()
        self.device_name = "SDRplay RSP1A"
        self.serial = ""
        # [2026-12-11T05:30:00Z] Per-client count of queued frames, frames skipped because a client was behind
        self._pending = {}
        self.frames_skipped = 0

    # [2026-12-11T05:30:00Z] Frames queued for one client before spectrum frames are skipped / everything is skipped
    MAX_PENDING_SPECTRUM = 32
    MAX_PENDING_ALL = 256

    def _is_rtlsdr(self) -> bool:
        return self.hw_family == "rtlsdr" or getattr(self.native_driver, "hw_family", "") == "rtlsdr"

    def _is_airspy(self) -> bool:
        return self.hw_family == "airspy"

    def _is_hpsdr(self) -> bool:
        return self.hw_family == "hpsdr"

    def iq_rate(self) -> int:
        """[2026-12-22T21:30:00Z] Rate of the IQDC stream, as WidebandDspProcessor._process_ddc makes it."""
        hw_rate = int(self.native_driver.hw_sample_rate if self.native_driver else self.hw_sample_rate)
        return int(round(hw_rate / max(1, int(round(hw_rate / self.target_ws_rate)))))

    def get_hw_status_fields(self) -> dict:
        """[2026-12-14T21:15:00Z] Return hardware-family metadata merged into device_info and status telemetry."""
        nd = self.native_driver
        if nd is not None and hasattr(nd, "get_status_fields"):
            return nd.get_status_fields()
        if self._is_rtlsdr():
            gains = list(_rtlsdr.DEFAULT_R82XX_GAINS_DB) if HAS_RTLSDR and _rtlsdr else [0.0, 14.4, 29.7, 49.6]
            fields = {
                "hw_family": "rtlsdr",
                "rtlsdr_variant": self.rtl_variant,
                "tuner_name": self.rtl_tuner_name,
                "tuner_gains_db": gains,
                "rtl_gain_db": round(float(self.rtl_gain_db), 1),
                "rtl_tuner_agc": bool(self.rtl_tuner_agc),
                "rtl_agc": bool(self.rtl_agc),
                "rtl_direct_sampling": self.rtl_direct_sampling,
                "rtl_direct_sampling_active": int(self.rtl_direct_sampling_active),
                "rtl_ppm": int(self.rtl_ppm),
                "rtl_offset_tuning": bool(self.rtl_offset_tuning),
                "has_bias_tee": True,
                "freq_min_hz": 500000,
                "freq_max_hz": 1766000000,
                "adc_bits": 8,
            }
            if self.spyserver:
                # [2026-12-22T21:30:00Z] What this server offers, instead of the RTL-SDR's own list
                fields["span_options"] = self.spyserver.sample_rates()
                fields["freq_min_hz"] = self.spyserver.min_freq
                fields["freq_max_hz"] = self.spyserver.max_freq
                fields.pop("adc_bits")
            return fields
        # [2026-12-15T22:00:00Z] ADC resolution at the ADC rate in use, IF AGC setpoint
        adc_rate = int(nd.hw_sample_rate) if nd is not None else int(self.hw_sample_rate)
        fields = {
            "hw_family": "sdrplay",
            "freq_min_hz": 1000,
            "freq_max_hz": 2000000000,
            "adc_bits": adc_bits_rsp1a(adc_rate),
            "adc_rate_hz": adc_rate,
            "agc_setpoint": int(getattr(nd, "agc_setpoint", self.agc_setpoint)),
        }
        # [2026-12-16T18:30:00Z] v0.2.76-alpha: the SDRplay model, and the RSPdx's antenna port and HDR state
        if nd is not None and hasattr(nd, "hw_ver"):
            rspdx = bool(nd.is_rspdx)
            # [2026-12-20T15:00:00Z] v0.2.92-alpha: + RSP2 / RSPduo (model key, port in use, ports, Bias-T port, tuner)
            # Original: "sdrplay_model": "rspdx" if rspdx else ("rsp1b" if ... else "rsp1a"), antenna / antennas /
            # bias_t_port for the RSPdx only
            fields.update({
                "sdrplay_hw_ver": int(nd.hw_ver),
                "sdrplay_model": sdrplay_model_key(nd.hw_ver),
                "antenna": nd.antenna_name(),
                "antennas": nd.antenna_names(),
                "hdr": bool(nd.hdr) if rspdx else False,
                "hdr_active": bool(nd.hdr_active),
                "hdr_rf_hz": int(nd.hdr_rf_hz) if nd.hdr_active else None,
                "hdr_bw_hz": RSPDX_HDR_BW_HZ[int(nd.hdr_bw)] if nd.hdr_active else None,
                "bias_t_port": nd.bias_t_port(),
                "sdrplay_tuner": int(nd.tuner) if nd.is_rspduo else None,
            })
        return fields

    def _broadcast_bytes(self, payload: bytes):
        # [2026-12-11T05:30:00Z] Original: one run_coroutine_threadsafe per frame and client with no limit. If the event
        # loop or the browser fell behind, the queued sends (and the audio latency) grew without bound (issue #11). Now
        # waterfall frames are skipped first, and IQ frames only when a client is hopelessly behind.
        if self.loop and self.clients:
            is_spectrum = payload[:4] == b"SPC2"
            for ws in list(self.clients):
                pending = self._pending.get(ws, 0)
                if pending >= self.MAX_PENDING_ALL or (is_spectrum and pending >= self.MAX_PENDING_SPECTRUM):
                    self.frames_skipped += 1
                    continue
                self._pending[ws] = pending + 1
                asyncio.run_coroutine_threadsafe(self._safe_send(ws, payload, counted=True), self.loop)

    def _broadcast_adc_telemetry(self, peak_norm: float):
        if not self.loop or not self.clients:
            return
        nd = self.native_driver
        is_rtl = self._is_rtlsdr()
        no_lna = is_rtl or self._is_airspy() or self._is_hpsdr()  # no SDRplay LNA states
        active_span = int(nd.span_rate) if nd else int(self.span_rate)
        active_freq = int(nd.center_freq) if nd else int(self.center_freq)
        active_if = nd.if_type if nd else 0
        active_lo = nd.lo_mode if nd else "auto"
        hw_overload = bool(nd.hw_overload) if nd else False
        live_ifgr_db = int(nd.live_ifgr_db) if nd else int(self.ifgr)
        live_lna_gr_db = int(nd.live_lna_gr_db) if nd else 0
        hf_lo_active = (nd.center_freq < 60000000) if nd else (self.center_freq < 60000000)
        dsp = nd.dsp if nd else self.fallback_dsp
        # [2026-12-13T19:40:00Z] Issue #43: LNA Auto runs on this ~0.75 s telemetry tick (SDRplay only)
        if not no_lna:
            self._run_lna_auto(peak_norm, hw_overload, live_ifgr_db)
        active_lna = int(nd.lna_state) if nd else int(self.lna_state)
        payload = {
            "type": "status",
            # [2026-12-08T01:40:00Z] Always include live sample_rate & freq so UI never reverts to stale 2 MHz
            "sample_rate": active_span,
            "iq_rate": self.iq_rate(),
            "freq": active_freq,
            "adc_peak_pct": round(min(100.0, peak_norm * 100.0), 1),
            # [2026-12-08T01:20:00Z] Original: "adc_overload": peak_norm >= 0.85,
            "adc_overload": hw_overload or (peak_norm >= (0.90 if is_rtl else 0.85)),
            "hw_overload": hw_overload,
            "live_ifgr_db": live_ifgr_db,
            "live_lna_gr_db": live_lna_gr_db,
            "lna_auto": False if no_lna else bool(self.lna_auto),
            # [2026-12-16T18:30:00Z] Original: rsp1a_max_lna_state / rsp1a_lna_steps_db (now the opened model's table)
            "lna_state": 0 if no_lna else min(active_lna, self._max_lna(active_freq)),
            "lna_steps_db": [] if no_lna else list(self._lna_steps(active_freq)),
            "active_if_type": active_if,
            "active_lo_mode": active_lo,
            "hf_lo_active": hf_lo_active,
            # [2026-12-11T05:30:00Z] Issue #11 diagnostics: DSP thread busy fraction (1.0 = cannot keep up), samples
            # skipped because it fell behind, stream restarts by the watchdog, frames skipped for a slow client
            "dsp_load_pct": round(100.0 * float(getattr(dsp, "dsp_load", 0.0)), 1) if dsp else None,
            "dsp_dropped_ms": round(1000.0 * dsp._ring.dropped / max(1, dsp.hw_sample_rate)) if dsp else 0,
            "stream_restarts": int(nd.stream_restarts) if nd else 0,
            "frames_skipped": int(self.frames_skipped),
            # [2026-12-11T07:20:00Z] Timing readout (see WidebandDspProcessor.profile)
            "dsp_profile": dict(getattr(dsp, "profile", {}) or {}) if dsp else {},
            # [2026-12-15T22:00:00Z] Wideband noise blanker activity and the span's noise floor
            "wb_nb": self._nb_status(dsp),
            "noise_floor_db": round(float(dsp.noise_floor_db), 1) if dsp is not None and dsp.noise_floor_db is not None else None,
            "gain_opt_running": bool(self._gain_opt_running),
        }
        payload.update(self.get_hw_status_fields())
        msg = json.dumps(payload)
        for ws in list(self.clients):
            asyncio.run_coroutine_threadsafe(self._safe_send(ws, msg), self.loop)

    # ------------------------------------------------------------------------------------------------------------------
    # [2026-12-15T22:00:00Z] v0.2.64-alpha: wideband noise blanker + Optimize gain
    # ------------------------------------------------------------------------------------------------------------------
    GAIN_KEYS = ("lna_state", "lna_auto", "if_agc", "ifgr", "rtl_gain_db", "rtl_tuner_agc", "rtl_agc")

    def _current_dsp(self):
        nd = self.native_driver
        return getattr(nd, "dsp", None) if nd is not None else self.fallback_dsp

    def _sync_nb(self, dsp=None):
        dsp = dsp or self._current_dsp()
        nb = getattr(dsp, "nb", None) if dsp is not None else None
        if nb is not None:
            nb.configure(enabled=self.wb_nb, threshold=self.wb_nb_threshold)

    def _nb_status(self, dsp):
        self._sync_nb(dsp)
        nb = getattr(dsp, "nb", None) if dsp is not None else None
        st = {"available": nb is not None, "enabled": bool(self.wb_nb), "threshold": float(self.wb_nb_threshold)}
        if nb is not None:
            st.update(nb.take_stats())
        return st

    def _send_json(self, obj):
        if not self.loop or not self.clients:
            return
        msg = json.dumps(obj)
        for ws in list(self.clients):
            asyncio.run_coroutine_threadsafe(self._safe_send(ws, msg), self.loop)

    def start_gain_optimizer(self):
        nd = self.native_driver
        if not HAS_RF_TOOLS:
            self._send_json({"type": "gain_opt", "state": "error", "message": "bridge/rf_tools.py is missing."})
            return
        if self._gain_opt_running:
            return
        if nd is None or getattr(nd, "dsp", None) is None:
            self._send_json({
                "type": "gain_opt",
                "state": "error",
                "message": "Optimize gain needs the built-in SDRplay or RTL-SDR driver (not rsp_tcp / rtl_tcp / SoapySDR).",
            })
            return
        if self._is_airspy() or self._is_hpsdr():
            self._send_json({"type": "gain_opt", "state": "error", "message": "Optimize gain is not available for this radio."})
            return
        self._gain_opt_running = True
        self._gain_opt_abort = False
        threading.Thread(target=self._gain_opt_worker, name="gain-optimizer", daemon=True).start()

    def _gain_opt_worker(self):
        nd = self.native_driver
        dsp = nd.dsp
        is_rtl = self._is_rtlsdr()
        start_freq = int(nd.center_freq)
        saved = {}
        result = None
        try:
            if is_rtl:
                if int(getattr(nd, "rtl_direct_sampling_active", 0)) != 0:
                    raise RuntimeError("Direct sampling (HF on the V3) has no tuner gain to optimize.")
                saved = {"rtl_tuner_agc": bool(nd.rtl_tuner_agc), "rtl_agc": bool(nd.rtl_agc), "rtl_gain_db": float(nd.rtl_gain_db)}
                nd.update_config({"rtl_tuner_agc": False, "rtl_agc": False})
                gains = sorted(set(float(g) for g in (nd.tuner_gains_db or [])))
                if len(gains) < 2:
                    raise RuntimeError("The tuner reported no gain table.")
                count = min(12, len(gains))
                picks = sorted(set(int(round(i * (len(gains) - 1) / (count - 1))) for i in range(count)))
                steps = [(gains[i], gains[i]) for i in picks]

                def apply(g):
                    nd.update_config({"rtl_gain_db": g})
            else:
                freq = int(nd.center_freq)
                saved = {"if_agc": bool(nd.if_agc), "ifgr": int(nd.ifgr), "lna_state": int(nd.lna_state), "lna_auto": bool(self.lna_auto)}
                self.lna_auto = False
                self.lna_auto_ctl.reset()
                ifgr_now = int(nd.live_ifgr_db) if nd.if_agc else int(nd.ifgr)
                nd.update_config({"if_agc": False, "ifgr": max(20, min(59, ifgr_now))})
                # [2026-12-16T18:30:00Z] the opened model's LNA table (RSPdx has up to 28 states)
                steps_db = list(self._lna_steps(freq))
                max_state = min(self._max_lna(freq), len(steps_db) - 1)
                steps = [(s, -float(steps_db[s])) for s in range(0, max_state + 1)]

                def apply(s):
                    nd.hw_overload = False
                    nd.update_config({"lna_state": int(s)})

            def measure():
                dsp._peak_adc_norm = 0.0
                nd.hw_overload = False
                seq = dsp.noise_floor_seq
                vals = []
                peak = 0.0
                overload = False
                t_end = time.monotonic() + 0.5
                while time.monotonic() < t_end:
                    time.sleep(0.04)
                    if dsp.noise_floor_seq != seq and dsp.noise_floor_db is not None:
                        seq = dsp.noise_floor_seq
                        vals.append(float(dsp.noise_floor_db))
                    peak = max(peak, float(dsp._peak_adc_norm))
                    overload = overload or bool(getattr(nd, "hw_overload", False))
                if not vals:
                    vals = [float(dsp.noise_floor_db if dsp.noise_floor_db is not None else -140.0)]
                vals.sort()
                return vals[len(vals) // 2], peak, overload

            def progress(i, n, row):
                self._send_json({"type": "gain_opt", "state": "running", "step": i, "steps": n, "row": row})

            def should_abort():
                return self._gain_opt_abort or abs(int(nd.center_freq) - start_freq) > 250000 or self.native_driver is not nd

            self._send_json({"type": "gain_opt", "state": "running", "step": 0, "steps": len(steps), "hw_family": "rtlsdr" if is_rtl else "sdrplay"})
            opt = GainOptimizer(apply, measure, settle_s=0.6, progress=progress, should_abort=should_abort)
            # [2027-01-01T20:30:00Z] issue #125: name the step as the gain slider does, and say what was switched off
            result = opt.run(steps, None if is_rtl else (lambda s: f"LNA {int(s)}"))
            if not result.get("ok"):
                if self._gain_opt_abort:
                    raise RuntimeError("Stopped. The gain is back to what it was.")
                raise RuntimeError(result.get("message", "Optimize gain failed."))
            chosen = result["chosen"]
            auto_off = ""
            if is_rtl and saved["rtl_tuner_agc"]:
                auto_off = " Tuner AGC is now off, so this gain stays."
            elif not is_rtl and saved["lna_auto"]:
                auto_off = " LNA Auto is now off, so this step stays."
            msg = {
                "type": "gain_opt",
                "state": "done",
                "rows": result.get("rows", []),
                "chosen": chosen,
                "message": result.get("message", "") + auto_off,
                "snr_gain_db": result.get("snr_gain_db"),
                "hw_family": "rtlsdr" if is_rtl else "sdrplay",
            }
            if is_rtl:
                nd.update_config({"rtl_gain_db": float(chosen), "rtl_agc": saved["rtl_agc"]})
                msg["rtl_gain_db"] = float(chosen)
            else:
                restore = {"lna_state": int(chosen), "if_agc": saved["if_agc"]}
                if not saved["if_agc"]:
                    restore["ifgr"] = saved["ifgr"]
                nd.update_config(restore)
                self.lna_state = int(chosen)
                msg["lna_state"] = int(chosen)
                msg["lna_auto"] = False
            print(f"[RSP1A Bridge] Optimize gain: {msg['message']}", flush=True)
            self._send_json(msg)
        except Exception as exc:
            try:
                if saved:
                    if is_rtl:
                        nd.update_config(saved)
                    else:
                        nd.update_config({k: v for k, v in saved.items() if k != "lna_auto"})
                        self.lna_auto = bool(saved.get("lna_auto", False))
            except Exception:
                pass
            print(f"[RSP1A Bridge] Optimize gain: {exc}", file=sys.stderr, flush=True)
            self._send_json({
                "type": "gain_opt",
                "state": "error",
                "message": str(exc),
                "rows": (result or {}).get("rows", []),
            })
        finally:
            self._gain_opt_running = False

    def _max_lna(self, freq_hz: int) -> int:
        """[2026-12-16T18:30:00Z] Highest LNA state of the opened SDRplay model (RSPdx: 18..27, RSP1A: 6..9)."""
        nd = self.native_driver
        if nd is not None and hasattr(nd, "max_lna_state"):
            return nd.max_lna_state(freq_hz)
        return rsp1a_max_lna_state(freq_hz)

    def _lna_steps(self, freq_hz: int):
        nd = self.native_driver
        if nd is not None and hasattr(nd, "lna_steps_db"):
            return nd.lna_steps_db(freq_hz)
        return rsp1a_lna_steps_db(freq_hz)

    def _run_lna_auto(self, peak_norm: float, hw_overload: bool, live_ifgr_db: int):
        """[2026-12-13T19:40:00Z] Issue #43: one LnaAutoGain step; a new state is applied off the DSP thread."""
        if not self.lna_auto or self._lna_auto_busy or self._is_rtlsdr():
            return
        nd = self.native_driver
        freq = int(nd.center_freq) if nd else int(self.center_freq)
        # [2026-12-13T22:57:00Z] Original: step(..., ifgr_db=int(live_ifgr_db)) without steps_db or pending_gr guard
        pending_gr = bool(nd and (getattr(nd, "_pending_update", 0) & UPDATE_TUNER_GR))
        new = self.lna_auto_ctl.step(
            time.monotonic(),
            lna=int(nd.lna_state) if nd else int(self.lna_state),
            max_lna=self._max_lna(freq),
            overload=hw_overload,
            adc_peak=float(peak_norm),
            agc_on=bool(nd.if_agc) if nd else bool(self.if_agc),
            ifgr_db=int(live_ifgr_db),
            steps_db=self._lna_steps(freq),
            pending_gr=pending_gr,
        )
        if new is None:
            return
        self._lna_auto_busy = True

        def apply():
            try:
                self._set_lna_state(new)
            except Exception as exc:
                print(f"[RSP1A Bridge] LNA Auto: {exc}", file=sys.stderr, flush=True)
            finally:
                self._lna_auto_busy = False

        threading.Thread(target=apply, daemon=True).start()

    def _set_lna_state(self, state: int):
        self.lna_state = int(state)
        if self.native_driver:
            self.native_driver.update_config({"lna_state": int(state)})
        else:
            self.apply_config()

    def _open_native_rtlsdr(self):
        if not HAS_RTLSDR or _rtlsdr is None:
            raise RuntimeError("bridge/rtlsdr_driver.py could not be loaded.")
        drv = _rtlsdr.NativeRtlSdrDriver(
            dsp_cls=WidebandDspProcessor,
            target_ws_rate=self.target_ws_rate,
            device_index=self.requested_device_index,
            serial=self.requested_device_serial,
        )
        self.device_name, self.serial = drv.open(
            self._broadcast_bytes,
            on_telemetry=self._broadcast_adc_telemetry,
        )
        self.native_driver = drv
        self.hw_family = "rtlsdr"
        self.span_rate = drv.span_rate
        self.hw_sample_rate = drv.hw_sample_rate
        self.span_decim = drv.span_decim
        self.center_freq = drv.center_freq
        self.vfo_freq = drv.vfo_freq
        return self.device_name

    def _open_native_airspy(self, kind):
        """[2026-12-22T21:30:00Z] kind: "airspyhf" (HF+ / Discovery) or "airspy" (R2 / Mini)"""
        if _airspy is None:
            raise RuntimeError("bridge/airspy_driver.py could not be loaded.")
        drv = _airspy.NativeAirspyDriver(
            kind,
            dsp_cls=WidebandDspProcessor,
            target_ws_rate=self.target_ws_rate,
            device_index=self.requested_device_index,
            serial=self.requested_device_serial,
        )
        self.device_name, self.serial = drv.open(self._broadcast_bytes, on_telemetry=self._broadcast_adc_telemetry)
        self.native_driver = drv
        self.hw_family = "airspy"
        self._take_native_tuning()
        return self.device_name

    def _open_hpsdr(self):
        """[2026-12-30T05:10:00Z] use_hpsdr: "auto" (find it) or the radio's address"""
        if _hpsdr is None:
            raise RuntimeError("bridge/hpsdr_driver.py could not be loaded.")
        host, port = None, _hpsdr.DEFAULT_PORT
        if self.use_hpsdr != "auto":
            host, port = parse_host_port(self.use_hpsdr, port)
        drv = _hpsdr.NativeHpsdrDriver(WidebandDspProcessor, target_ws_rate=self.target_ws_rate, host=host, port=port)
        self.device_name, self.serial = drv.open(self._broadcast_bytes, on_telemetry=self._broadcast_adc_telemetry)
        self.native_driver = drv
        self.hw_family = "hpsdr"
        self._take_native_tuning()
        return self.device_name

    def _take_native_tuning(self):
        nd = self.native_driver
        self.center_freq, self.vfo_freq = int(nd.center_freq), int(nd.vfo_freq)
        self.span_rate, self.hw_sample_rate = int(nd.span_rate), int(nd.hw_sample_rate)
        self.span_decim = int(nd.span_decim)

    def open_device(self):
        if self.use_hpsdr:
            return self._open_hpsdr()

        # 1. Explicit rtl_tcp relay mode (RTL-SDR over TCP)
        if self.use_rtl_tcp:
            host, port = parse_host_port(self.use_rtl_tcp, 1234) if parse_host_port else (self.use_rtl_tcp.split(":")[0], int(self.use_rtl_tcp.split(":")[1]))
            self.tcp_sock = socket.create_connection((host, int(port)), timeout=5)
            # [2026-12-28T21:20:00Z] Original: one recv(12), and any other server or no greeting at all counted as connected
            header = b""
            try:
                while len(header) < 12:
                    part = self.tcp_sock.recv(12 - len(header))
                    if not part:
                        raise RuntimeError("the server closed the connection; another program may be using it")
                    header += part
            except socket.timeout:
                raise RuntimeError("connected, but the server sent nothing; another program may be using it") from None
            if header[:4] != b"RTL0":
                raise RuntimeError("not an rtl_tcp server")
            tuner_type = struct.unpack(">4sII", header)[1]
            self.hw_family = "rtlsdr"
            self.rtl_tuner_name = (
                _rtlsdr.TUNER_NAMES.get(tuner_type, f"Tuner #{tuner_type}") if HAS_RTLSDR and _rtlsdr else f"Tuner #{tuner_type}"
            )
            self.rtl_variant = "v4" if (HAS_RTLSDR and _rtlsdr and tuner_type == _rtlsdr.RTLSDR_TUNER_R828D) else "v3"
            self._rtl_u8_lut = np.round((np.arange(256, dtype=np.float32) - 127.5) * 256.0).astype(np.int16)
            self.span_rate, self.hw_sample_rate, self.span_decim = (
                _rtlsdr.resolve_rtlsdr_bandwidth(self.span_rate) if HAS_RTLSDR and _rtlsdr else (2000000, 2000000, 1)
            )
            print(f"[RTL-SDR Bridge] Connected to rtl_tcp at {host}:{port} ({self.rtl_tuner_name})", flush=True)
            self.apply_config()
            self.fallback_dsp = WidebandDspProcessor(
                self._broadcast_bytes,
                target_iq_rate=self.target_ws_rate,
                on_telemetry=self._broadcast_adc_telemetry,
            )
            self.fallback_dsp.configure(
                center_freq=self.center_freq,
                vfo_freq=self.vfo_freq,
                span_rate=self.span_rate,
                hw_sample_rate=self.hw_sample_rate,
                span_decim=self.span_decim,
                iq_cancel=False,
                if_type=0,
            )
            self.fallback_dsp.start()
            self.device_name = f"RTL-SDR ({self.rtl_tuner_name} via rtl_tcp {host}:{port})"
            return self.device_name

        # 2. Explicit rsp_tcp relay mode
        if self.use_rsp_tcp:
            host, port = parse_host_port(self.use_rsp_tcp, 1234) if parse_host_port else (self.use_rsp_tcp.split(":")[0], int(self.use_rsp_tcp.split(":")[1]))
            self.tcp_sock = socket.create_connection((host, int(port)), timeout=5)
            header = self.tcp_sock.recv(12)
            print(f"[RSP1A Bridge] Connected to rsp_tcp at {host}:{port} (hdr={header[:4]})", flush=True)
            self.apply_config()
            self.fallback_dsp = WidebandDspProcessor(
                self._broadcast_bytes,
                target_iq_rate=self.target_ws_rate,
                on_telemetry=self._broadcast_adc_telemetry,
            )
            self.fallback_dsp.configure(
                center_freq=self.center_freq,
                vfo_freq=self.vfo_freq,
                span_rate=self.span_rate,
                hw_sample_rate=self.hw_sample_rate,
                span_decim=self.span_decim,
                iq_cancel=False,
                if_type=0,
            )
            self.fallback_dsp.start()
            self.device_name = f"SDRplay RSP (via rsp_tcp {host}:{port})"
            return self.device_name

        # 2b. Explicit SpyServer network client mode (Airspy / RTL-SDR over TCP)
        if self.use_spyserver:
            if not HAS_NETWORK_SDR or SpyServerClient is None or parse_host_port is None:
                raise RuntimeError("bridge/network_sdr.py is missing; cannot connect to SpyServer.")
            host, port = parse_host_port(self.use_spyserver, 5555)
            client = SpyServerClient(host, port, timeout=5.0)
            dev_name = client.connect(
                center_freq_hz=int(self.center_freq),
                desired_rate_hz=int(self.span_rate),
                gain=10,
            )
            self.spyserver = client
            self.hw_family = client.hw_family
            self.span_rate = int(client.sample_rate)
            self.hw_sample_rate = int(client.sample_rate)
            self.span_decim = 1
            print(f"[Network Bridge] Connected to SpyServer at {host}:{port} ({dev_name}, {self.span_rate} Hz)", flush=True)
            self.fallback_dsp = WidebandDspProcessor(
                self._broadcast_bytes,
                target_iq_rate=self.target_ws_rate,
                on_telemetry=self._broadcast_adc_telemetry,
            )
            self.fallback_dsp.configure(
                center_freq=self.center_freq,
                vfo_freq=self.vfo_freq,
                span_rate=self.span_rate,
                hw_sample_rate=self.hw_sample_rate,
                span_decim=1,
                iq_cancel=False,
                if_type=0,
            )
            self.fallback_dsp.start()
            self.device_name = f"{dev_name} ({host}:{port})"
            return self.device_name

        # 2c. Explicit SoapyRemote network client mode (SoapySDRServer)
        if self.use_soapy_remote:
            if _soapy is None or not _soapy.library_status()["available"]:
                why = _soapy.library_status()["error"] if _soapy else "bridge/soapysdr/soapy_lib.py could not be loaded"
                raise RuntimeError(
                    f"SOAPY_LIBRARY_MISSING: the SoapyRemote library could not be loaded ({why}). "
                    "On Linux run once: bash bridge/soapysdr/build_soapy_remote.sh --native"
                )
            if parse_host_port is None:
                raise RuntimeError("bridge/network_sdr.py is missing; cannot connect to SoapyRemote.")
            host, port = parse_host_port(self.use_soapy_remote, 55132)
            # A plain TCP connect first: SoapySDR itself only says "no match" when the server cannot be reached
            socket.create_connection((host, port), timeout=5).close()
            self.sdr = _soapy.SoapyRemoteDevice(host, port)
            hw_key = self.sdr.getHardwareKey() or "SoapyRemote"
            if "sdrplay" not in self.sdr.getDriverKey().lower():
                # Any other radio: one overall gain in dB, so it gets the app's RTL-SDR gain control
                self.hw_family = "rtlsdr"
                self.rtl_tuner_name = hw_key
                self.rtl_variant = "generic"
            self.apply_config()
            # TCP stream: UDP (SoapyRemote's default) loses samples on Wi-Fi and needs an open port in Windows Firewall
            self.rx_stream = self.sdr.setupStream(_soapy.RX, _soapy.CS16, args={"remote:prot": "tcp"})
            self.sdr.activateStream(self.rx_stream)
            self.fallback_dsp = WidebandDspProcessor(
                self._broadcast_bytes,
                target_iq_rate=self.target_ws_rate,
                on_telemetry=self._broadcast_adc_telemetry,
            )
            self.fallback_dsp.configure(
                center_freq=self.center_freq,
                vfo_freq=self.vfo_freq,
                span_rate=self.span_rate,
                hw_sample_rate=self.hw_sample_rate,
                span_decim=self.span_decim,
                iq_cancel=False,
                if_type=0,
            )
            self.fallback_dsp.start()
            self.device_name = f"{hw_key} (via SoapyRemote {host}:{port})"
            print(f"[Network Bridge] Connected to SoapyRemote at {host}:{port} ({hw_key})", flush=True)
            return self.device_name

        # 3. Explicit RTL-SDR driver requested
        if self.requested_driver == "rtlsdr":
            return self._open_native_rtlsdr()

        # 3b. [2026-12-22T21:30:00Z] Explicit Airspy driver requested
        if self.requested_driver in ("airspyhf", "airspy"):
            return self._open_native_airspy(self.requested_driver)

        # 4. Direct Native SDRplay API v3 ctypes driver (preferred when requested or in auto mode if RSP present)
        sdrplay_err = None
        if self.requested_driver in ("auto", "sdrplay"):
            lib, _ = find_sdrplay_library()
            if lib is not None:
                try:
                    drv = NativeSdrplayDriver(target_ws_rate=self.target_ws_rate)
                    # [2026-12-16T18:30:00Z] the device picked in the app (serial / index) is opened, not just the first
                    self.device_name, self.serial = drv.open(
                        self._broadcast_bytes,
                        on_telemetry=self._broadcast_adc_telemetry,
                        device_index=self.requested_device_index if self.requested_driver == "sdrplay" else None,
                        device_serial=self.requested_device_serial,
                    )
                    self.native_driver = drv
                    self.hw_family = "sdrplay"
                    return self.device_name
                except Exception as exc:
                    sdrplay_err = exc
                    if self.requested_driver == "sdrplay":
                        raise

        # 5. Auto-detect RTL-SDR Blog V3 / V4 when no SDRplay device was available
        rtlsdr_err = None
        if self.requested_driver == "auto" and HAS_RTLSDR and _rtlsdr is not None:
            rtl_lib, _ = _rtlsdr.find_rtlsdr_library()
            if rtl_lib is not None:
                try:
                    return self._open_native_rtlsdr()
                except Exception as exc:
                    rtlsdr_err = exc

        # 5b. [2026-12-22T21:30:00Z] Auto-detect Airspy: only a radio that is really plugged in is tried
        airspy_err = None
        if self.requested_driver == "auto" and _airspy is not None:
            for dev in _airspy.probe_airspy()["devices"]:
                try:
                    return self._open_native_airspy(dev["driver"])
                except Exception as exc:
                    airspy_err = exc

        # 6. Fallback: SoapySDRPlay3
        if HAS_SOAPY and self.requested_driver in ("auto", "sdrplay"):
            results = SoapySDR.Device.enumerate(dict(driver="sdrplay"))
            if results:
                self.sdr = SoapySDR.Device(dict(driver="sdrplay"))
                self.apply_config()
                self.rx_stream = self.sdr.setupStream(SOAPY_SDR_RX, SOAPY_SDR_CS16)
                self.sdr.activateStream(self.rx_stream)
                self.fallback_dsp = WidebandDspProcessor(
                    self._broadcast_bytes,
                    target_iq_rate=self.target_ws_rate,
                    on_telemetry=self._broadcast_adc_telemetry,
                )
                self.fallback_dsp.start()
                hw_info = self.sdr.getHardwareInfo()
                self.device_name = hw_info.get("hardware", "SDRplay RSP1A")
                self.hw_family = "sdrplay"
                return self.device_name

        details = []
        if sdrplay_err:
            details.append(f"SDRplay: {sdrplay_err}")
        if rtlsdr_err:
            details.append(f"RTL-SDR: {rtlsdr_err}")
        if airspy_err:
            details.append(f"Airspy: {airspy_err}")
        detail_str = f" ({'; '.join(details)})" if details else ""
        raise RuntimeError(
            "No SDRplay RSP, RTL-SDR V3/V4 or Airspy hardware could be opened"
            f"{detail_str}. Check SDRplayAPIService or plug in an RTL-SDR V3/V4 with WinUSB (Zadig) & rtlsdr.dll."
        )

    def apply_config(self):
        if self.spyserver:
            try:
                self.spyserver.set_frequency(int(self.center_freq))
                new_rate = self.spyserver.set_sample_rate(int(self.span_rate))
                self.span_rate = new_rate
                self.hw_sample_rate = new_rate
                self.span_decim = 1
                if self.spyserver.max_gain_index > 0:
                    g_idx = int(round((self.rtl_gain_db / 50.0) * self.spyserver.max_gain_index))
                    self.spyserver.set_gain(g_idx)
            except OSError:
                pass
            return

        if self.tcp_sock and self.use_rtl_tcp:
            ds_mode = 0
            if self.rtl_direct_sampling == "i":
                ds_mode = 1
            elif self.rtl_direct_sampling == "q":
                ds_mode = 2
            elif self.rtl_direct_sampling == "auto" and self.rtl_variant != "v4":
                ds_mode = 2 if int(self.center_freq) < 24000000 else 0
            self.rtl_direct_sampling_active = ds_mode
            cmds = [
                (0x09, ds_mode),                                     # direct sampling
                (0x02, int(self.hw_sample_rate)),                    # sample rate
                (0x01, int(self.center_freq)),                       # center freq
                (0x05, int(self.rtl_ppm) & 0xFFFFFFFF),              # freq correction ppm
                (0x08, 1 if self.rtl_agc else 0),                    # rtl2832u digital agc
                (0x03, 0 if self.rtl_tuner_agc else 1),              # gain mode (0=auto, 1=manual)
                (0x04, int(round(self.rtl_gain_db * 10.0))),         # gain in tenths of dB
                (0x0A, 1 if self.rtl_offset_tuning else 0),          # offset tuning
                (0x0E, 1 if self.bias_t else 0),                     # bias tee
            ]
            for cid, val in cmds:
                try:
                    self.tcp_sock.sendall(struct.pack(">BI", cid, val))
                except OSError:
                    pass
            return

        if self.tcp_sock:
            cmds = [
                (0x01, int(self.center_freq)),
                (0x02, int(self.hw_sample_rate)),
                (0x03, 0 if self.if_agc else 1),
                (0x20, int(self.lna_state)),
                (0x21, int(self.ifgr)),
                (0x24, 1 if self.bias_t else 0),
                (0x25, 1 if self.rf_notch else 0),
                (0x26, 1 if self.dab_notch else 0),
            ]
            for cid, val in cmds:
                try:
                    self.tcp_sock.sendall(struct.pack(">BI", cid, val))
                except OSError:
                    pass
            return

        if self.sdr and self.use_soapy_remote:
            self._apply_soapy_remote()
            return

        if self.sdr:
            self.sdr.setSampleRate(SOAPY_SDR_RX, 0, float(self.hw_sample_rate))
            self.sdr.setFrequency(SOAPY_SDR_RX, 0, float(self.center_freq))
            self.sdr.setGainMode(SOAPY_SDR_RX, 0, bool(self.if_agc))
            try:
                self.sdr.setGain(SOAPY_SDR_RX, 0, "IFGR", float(self.ifgr))
                self.sdr.setGain(SOAPY_SDR_RX, 0, "RFGR", float(self.lna_state))
                self.sdr.writeSetting("biasT_ctrl", "true" if self.bias_t else "false")
                self.sdr.writeSetting("rfnotch_ctrl", "true" if self.rf_notch else "false")
                self.sdr.writeSetting("dabnotch_ctrl", "true" if self.dab_notch else "false")
            except Exception as e:
                print(f"[RSP1A Bridge] Soapy setting warning: {e}")

    def _apply_soapy_remote(self):
        """[2026-12-22T03:00:00Z] Sends changed settings to the SoapySDRServer radio; what it refuses is logged once."""
        dev, ch = self.sdr, (_soapy.RX, 0)

        def put(key, value, fn):
            if self._soapy_sent.get(key) == value:
                return
            self._soapy_sent[key] = value
            try:
                fn(value)
            except RuntimeError as exc:
                print(f"[Network Bridge] SoapyRemote: {exc}", file=sys.stderr, flush=True)

        want = int(self.hw_sample_rate)
        if want not in (self._soapy_sent.get("rate"), self._soapy_rate):
            self._soapy_sent["rate"] = want
            rate = want
            ranges = dev.getSampleRateRange(*ch)
            if ranges and not any(lo <= want <= hi for lo, hi in ranges):
                rate = min((edge for r in ranges for edge in r), key=lambda edge: abs(edge - want))
            try:
                dev.setSampleRate(*ch, rate)
            except RuntimeError as exc:
                print(f"[Network Bridge] SoapyRemote: {exc}", file=sys.stderr, flush=True)
            self._soapy_rate = int(round(dev.getSampleRate(*ch))) or want
        if self._soapy_rate != want:
            # The radio cannot do the requested rate: show what it really delivers
            self.hw_sample_rate = self.span_rate = self._soapy_rate
            self.span_decim = 1

        put("freq", int(self.center_freq), lambda v: dev.setFrequency(*ch, v))
        if self._is_rtlsdr():
            put("ppm", int(self.rtl_ppm), lambda v: dev.setFrequencyCorrection(*ch, v))
            put("agc", bool(self.rtl_tuner_agc), lambda v: dev.setGainMode(*ch, v))
            if not self.rtl_tuner_agc:
                put("gain", float(self.rtl_gain_db), lambda v: dev.setGain(*ch, v))
            else:
                self._soapy_sent.pop("gain", None)
            return
        put("agc", bool(self.if_agc), lambda v: dev.setGainMode(*ch, v))
        put("ifgr", float(self.ifgr), lambda v: dev.setGain(*ch, "IFGR", v))
        put("rfgr", float(self.lna_state), lambda v: dev.setGain(*ch, "RFGR", v))
        for key, on in (("biasT_ctrl", self.bias_t), ("rfnotch_ctrl", self.rf_notch), ("dabnotch_ctrl", self.dab_notch)):
            put(key, "true" if on else "false", lambda v, k=key: dev.writeSetting(k, v))

    def set_aux_vfos(self, vfos):
        """[2026-12-10T19:40:00Z] Extra receivers: kept here so a DSP engine created later gets them too."""
        self.aux_vfos = list(vfos or [])
        for dsp in (getattr(self.native_driver, "dsp", None) if self.native_driver else None, self.fallback_dsp):
            if dsp is not None:
                dsp.set_aux_vfos(self.aux_vfos)

    def set_hd_tap(self, hd):
        """[2026-12-11T06:00:00Z] Connects the HD Radio decoder to whichever DSP engine is running."""
        self.hd_tap = hd
        for dsp in (getattr(self.native_driver, "dsp", None) if self.native_driver else None, self.fallback_dsp):
            if dsp is not None:
                dsp.hd_tap = hd

    def set_adsb_tap(self, adsb):
        """[2026-12-25T22:25:00Z] Connects the ADS-B 1090 MHz decoder to whichever DSP engine is running."""
        self.adsb_tap = adsb
        for dsp in (getattr(self.native_driver, "dsp", None) if self.native_driver else None, self.fallback_dsp):
            if dsp is not None:
                dsp.adsb_tap = adsb

    def set_datalink_tap(self, link):
        """Connects the aircraft data link channels to whichever DSP engine is running."""
        self.datalink_tap = link
        for dsp in (getattr(self.native_driver, "dsp", None) if self.native_driver else None, self.fallback_dsp):
            if dsp is not None:
                dsp.datalink_tap = link

    def handle_command(self, data):
        # [2026-12-15T22:00:00Z] v0.2.64-alpha: Optimize gain, wideband noise blanker, IF AGC setpoint
        if data.get("cmd") == "optimize_gain":
            self.start_gain_optimizer()
            return
        if data.get("cmd") == "optimize_gain_stop":
            self._gain_opt_abort = True
            return
        if "wb_nb" in data or "wb_nb_threshold" in data:
            if "wb_nb" in data:
                self.wb_nb = bool(data["wb_nb"])
            if "wb_nb_threshold" in data:
                try:
                    self.wb_nb_threshold = float(max(2.0, min(20.0, float(data["wb_nb_threshold"]))))  # [2026-12-16] was 2.5
                except (TypeError, ValueError):
                    pass
            self._sync_nb()
        if "agc_setpoint" in data:
            try:
                self.agc_setpoint = int(max(-50, min(-15, int(round(float(data["agc_setpoint"]))))))
            except (TypeError, ValueError):
                data = {k: v for k, v in data.items() if k != "agc_setpoint"}
        if self._gain_opt_running:
            # the optimizer owns the gain until it is done
            data = {k: v for k, v in data.items() if k not in self.GAIN_KEYS}

        # [2026-12-14T21:15:00Z] Native RTL-SDR V3/V4 driver handles its own bandwidth, gain, direct sampling, PPM, Bias-T
        # [2026-12-22T21:30:00Z] and so does the Airspy driver
        if self.native_driver and (self._is_rtlsdr() or self._is_airspy() or self._is_hpsdr()):
            self.native_driver.update_config(data)
            self._take_native_tuning()
            return

        # [2026-12-13T19:40:00Z] Issue #43: LNA Auto on / off; while on, the app's lna_state is ignored
        if not self._is_rtlsdr():
            if "lna_auto" in data:
                new_auto = bool(data["lna_auto"])
                if new_auto != self.lna_auto:
                    self.lna_auto = new_auto
                    self.lna_auto_ctl.reset()
            if self.lna_auto and "lna_state" in data:
                data = {k: v for k, v in data.items() if k != "lna_state"}

        # [2026-12-13T22:57:00Z] Detect major band/frequency/bandwidth/IF changes to reset stale Auto LNA floor
        prev_freq = int(self.native_driver.center_freq) if self.native_driver else int(self.center_freq)
        prev_span = int(self.native_driver.span_rate) if self.native_driver else int(self.span_rate)
        prev_if_mode = self.native_driver.if_mode if self.native_driver else None
        retuned = False
        if "freq" in data:
            new_freq = int(data["freq"])
            if abs(new_freq - prev_freq) > 250000:
                retuned = True
            self.center_freq = new_freq
        if "vfo_freq" in data:
            self.vfo_freq = int(data["vfo_freq"])
        if "sample_rate" in data:
            if self._is_rtlsdr() and HAS_RTLSDR and _rtlsdr is not None:
                span_hz, adc_hz, span_dec = _rtlsdr.resolve_rtlsdr_bandwidth(int(data["sample_rate"]))
            else:
                span_hz, adc_hz, _, _, _, span_dec = resolve_rsp1a_bandwidth(
                    int(data["sample_rate"]),
                    "zero_if",
                )
            if span_hz != prev_span:
                retuned = True
            self.span_rate = span_hz
            self.hw_sample_rate = adc_hz
            self.span_decim = span_dec
        if "if_mode" in data and prev_if_mode is not None:
            if str(data["if_mode"]).lower() != str(prev_if_mode).lower():
                retuned = True
        if retuned and self.lna_auto and not self._is_rtlsdr():
            self.lna_auto_ctl.on_retune(time.monotonic())

        if self.native_driver:
            self.native_driver.update_config(data)
            return

        if "lna_state" in data:
            self.lna_state = int(data["lna_state"])
        if "ifgr" in data:
            self.ifgr = int(data["ifgr"])
        if "if_agc" in data:
            self.if_agc = bool(data["if_agc"])
        if "bias_t" in data:
            self.bias_t = bool(data["bias_t"])
        if "rf_notch" in data or "mw_notch" in data:
            self.rf_notch = bool(data.get("rf_notch", data.get("mw_notch", False)))
        if "dab_notch" in data:
            self.dab_notch = bool(data["dab_notch"])
        if "rtl_gain_db" in data:
            self.rtl_gain_db = float(data["rtl_gain_db"])
        if "rtl_tuner_agc" in data:
            self.rtl_tuner_agc = bool(data["rtl_tuner_agc"])
        if "rtl_agc" in data:
            self.rtl_agc = bool(data["rtl_agc"])
        if "rtl_direct_sampling" in data:
            self.rtl_direct_sampling = str(data["rtl_direct_sampling"]).lower()
        if "rtl_ppm" in data:
            self.rtl_ppm = int(round(float(data["rtl_ppm"])))
        if "rtl_offset_tuning" in data:
            self.rtl_offset_tuning = bool(data["rtl_offset_tuning"])

        # [2026-12-22T03:00:00Z] Radio first, then the DSP: a network radio may deliver another rate than requested, and the
        # DSP must use that one. Original: DSP configured before apply_config()
        # Skip hardware re-apply when only view window or fft_size changed
        if data.get("cmd") not in ("set_view", "set_fft_size", "set_vfo"):
            self.apply_config()

        if self.fallback_dsp:
            self.fallback_dsp.configure(
                center_freq=self.center_freq,
                vfo_freq=self.vfo_freq,
                span_rate=self.span_rate,
                hw_sample_rate=self.hw_sample_rate,
                span_decim=self.span_decim,
                fft_size=data.get("fft_size"),
                view_start_norm=data.get("start_norm"),
                view_span_norm=data.get("span_norm"),
                iq_cancel=data.get("iq_cancel"),
            )

    def stream_worker(self):
        # Only needed for SoapySDR, rsp_tcp, or rtl_tcp; native drivers push via C callback
        if self.native_driver:
            return

        chunk_complex = 32768
        buf = np.empty(chunk_complex * 2, dtype=np.int16)

        while self.running:
            if not self.clients:
                time.sleep(0.05)
                continue

            if self.spyserver:
                try:
                    iq = self.spyserver.read_iq_int16()
                    if iq is not None and self.fallback_dsp:
                        self.fallback_dsp.push_raw_iq(iq[0], iq[1])
                except (EOFError, OSError):
                    time.sleep(0.05)
            elif self.sdr and self.rx_stream:
                sr = self.sdr.readStream(self.rx_stream, [buf], chunk_complex, timeoutUs=200000)
                if sr.ret <= 0:
                    if sr.ret < -1:  # not a plain timeout: the link or the remote radio failed, do not spin
                        time.sleep(0.05)
                    continue
                n = sr.ret
                if self.fallback_dsp:
                    self.fallback_dsp.push_raw_iq(buf[0 : n * 2 : 2], buf[1 : n * 2 : 2])
            elif self.tcp_sock and self.use_rtl_tcp:
                raw = self.tcp_sock.recv(chunk_complex * 2)
                if not raw:
                    time.sleep(0.02)
                    continue
                if self._tcp_leftover:
                    raw = self._tcp_leftover + raw
                    self._tcp_leftover = b""
                usable = (len(raw) // 2) * 2
                if usable < len(raw):
                    self._tcp_leftover = raw[usable:]
                if usable > 0 and self.fallback_dsp and self._rtl_u8_lut is not None:
                    u8 = np.frombuffer(raw[:usable], dtype=np.uint8)
                    lut = self._rtl_u8_lut
                    self.fallback_dsp.push_raw_iq(lut[u8[0::2]], lut[u8[1::2]])
            elif self.tcp_sock:
                raw = self.tcp_sock.recv(chunk_complex * 4)
                if not raw:
                    time.sleep(0.02)
                    continue
                if self._tcp_leftover:
                    raw = self._tcp_leftover + raw
                    self._tcp_leftover = b""
                usable = (len(raw) // 4) * 4
                if usable < len(raw):
                    self._tcp_leftover = raw[usable:]
                if usable > 0 and self.fallback_dsp:
                    arr = np.frombuffer(raw[:usable], dtype=np.int16)
                    self.fallback_dsp.push_raw_iq(arr[0::2], arr[1::2])
            else:
                time.sleep(0.05)

    async def _safe_send(self, ws, payload, counted=False):
        try:
            await ws.send(payload)
        except Exception:
            self.clients.discard(ws)
        finally:
            if counted:
                n = self._pending.get(ws, 1) - 1
                if n > 0 and ws in self.clients:
                    self._pending[ws] = n
                else:
                    self._pending.pop(ws, None)

    def bias_off(self):
        """
        [2026-12-22T21:30:00Z] Last client gone: no power on the antenna socket. The app ends this process right after
        Disconnect, on Windows without any clean-up, so close() is too late. A client that comes back sends its setting.
        """
        nd = self.native_driver
        if (self._is_airspy() or self._is_rtlsdr()) and getattr(nd, "bias_t", False):
            self.handle_command({"bias_t": False})
        if self._is_hpsdr() and nd is not None:
            nd.pause()

    def client_joined(self):
        """[2026-12-30T05:10:00Z] An app window connected: a network radio that was released starts again."""
        if self._is_hpsdr() and self.native_driver is not None:
            self.native_driver.resume()

    def close(self):
        self.running = False
        if self.spyserver:
            self.spyserver.close()
            self.spyserver = None
        if self.tcp_sock:
            try:
                self.tcp_sock.close()
            except Exception:
                pass
            self.tcp_sock = None
        if self.native_driver:
            self.native_driver.close()
            self.native_driver = None
        if self.fallback_dsp:
            self.fallback_dsp.stop()
            self.fallback_dsp = None
        if self.sdr and self.rx_stream:
            try:
                self.sdr.deactivateStream(self.rx_stream)
                self.sdr.closeStream(self.rx_stream)
                if hasattr(self.sdr, "close"):
                    self.sdr.close()
            except Exception:
                pass
        if self.tcp_sock:
            try:
                self.tcp_sock.close()
            except Exception:
                pass


# =============================================================================
# [2026-12-28T19:19:00Z] KiwiSDR web receiver
# =============================================================================

class KiwiController(Rsp1aController):
    """
    A KiwiSDR as the radio. The Kiwi makes the narrow I/Q and the waterfall itself, so there is no wideband DSP here: no
    extra receivers, HD Radio, ADS-B, Wideband NB or gain settings.
    """

    # A public Kiwi has a few channels for everybody: without an app this long, the channel is given back
    IDLE_S = 10.0
    FIRST_CLIENT_S = 30.0

    def __init__(self, address, user_name=""):
        super().__init__()
        self.hw_family = "kiwi"
        self.address = address
        self.user_name = user_name
        self.kiwi = None
        self.finished = None  # asyncio.Event of run_server
        self._status_at = 0.0

    def open_device(self):
        host, port = parse_host_port(self.address, _kiwi.DEFAULT_PORT)
        self.kiwi = _kiwi.KiwiReceiver(
            host, port, self.user_name, on_iq=self._on_iq, on_spectrum=self._on_spectrum, on_end=self._on_end)
        self.kiwi.start()
        self.device_name = f"KiwiSDR {host}:{port}"
        self._take_tuning()
        print(f"[Kiwi Bridge] Receiving from {host}:{port}, I/Q {self.kiwi.audio_rate} Hz", flush=True)
        return self.device_name

    def _take_tuning(self):
        k = self.kiwi
        self.center_freq, self.vfo_freq, self.span_rate = int(k.center_hz), int(k.vfo_hz), int(k.span_hz)

    def iq_rate(self) -> int:
        return int(self.kiwi.iq_rate)

    def get_hw_status_fields(self) -> dict:
        k = self.kiwi
        return {
            "hw_family": "kiwi",
            "freq_min_hz": k.freq_min,
            "freq_max_hz": k.freq_max,
            "span_options": k.span_options(),
            "max_aux_vfos": 0,
            "kiwi_iq_bandwidth_hz": int(k.audio_rate),
            "kiwi_waterfall": bool(k.has_waterfall),
        }

    def _on_iq(self, center_hz, rate, samples):
        self._broadcast_bytes(struct.pack("<4sdI", b"IQDC", float(center_hz), int(rate)) + samples.tobytes())
        now = time.monotonic()
        if now - self._status_at >= 0.75:
            self._status_at = now
            self._send_json({
                "type": "status", "sample_rate": int(self.span_rate), "iq_rate": self.iq_rate(),
                "freq": int(self.center_freq), "adc_overload": now - self.kiwi.adc_overload_at < 1.5,
                "hw_overload": False, "frames_skipped": int(self.frames_skipped), **self.get_hw_status_fields(),
            })

    def _on_spectrum(self, center_hz, span_hz, start_norm, span_norm, db):
        self._broadcast_bytes(
            struct.pack("<4sddddI", b"SPC2", float(center_hz), float(span_hz), start_norm, span_norm, len(db))
            + db.astype("<f4").tobytes())

    def _on_end(self, end):
        """The Kiwi ended the reception: tell the app why, then end this process."""
        print(f"KIWI_ENDED: {self.address}: {end}", file=sys.stderr, flush=True)
        self._send_json({"type": "kiwi_end", "address": self.address, "reason": end.reason, "value": end.value})
        self._finish_soon(1.0)

    def _finish_soon(self, delay_s=0.0):
        if self.loop and self.finished:
            self.loop.call_soon_threadsafe(self.loop.call_later, delay_s, self.finished.set)

    def stream_worker(self):
        """The Kiwi pushes its data itself; this thread only watches for an app that is gone."""
        last_client = time.monotonic() + self.FIRST_CLIENT_S - self.IDLE_S
        while self.running:
            now = time.monotonic()
            if self.clients:
                last_client = now
            elif now - last_client > self.IDLE_S:
                print("[Kiwi Bridge] No app connected: the receiver channel is given back", flush=True)
                self._finish_soon()
                return
            time.sleep(0.25)

    def set_aux_vfos(self, vfos):
        pass

    def handle_command(self, data):
        def number(key):
            v = data.get(key)
            return float(v) if isinstance(v, (int, float)) and np.isfinite(v) else None

        start, span = number("start_norm"), number("span_norm")
        self.kiwi.update(
            center_hz=number("freq"), vfo_hz=number("vfo_freq"), span_hz=number("sample_rate"),
            view=(start, span) if start is not None and span is not None else None)
        self._take_tuning()

    def close(self):
        if self.kiwi:
            self.kiwi.close()
        super().close()


# =============================================================================
# Optional ETSI TETRA speech codec (EN 300 395-2) pipeline
# [2026-12-09T03:20:00Z] cdecoder (channel decoding) -> sdecoder (ACELP synthesis) over pipes
# =============================================================================

class TetraCodecPipeline:
    """Runs 'cdecoder - - | sdecoder - -' persistently and feeds it osmo-tetra style 690-word blocks."""

    BLOCK_WORDS = 690
    PCM_BYTES = 240 * 2  # one 30 ms speech frame at 8 kHz, int16

    def __init__(self, codec_dir, on_pcm):
        self.codec_dir = os.path.abspath(codec_dir)
        self.on_pcm = on_pcm
        exe = ".exe" if os.name == "nt" else ""
        self.cdec_path = os.path.join(self.codec_dir, "cdecoder" + exe)
        self.sdec_path = os.path.join(self.codec_dir, "sdecoder" + exe)
        self.available = self._files_present()
        self.error = ""
        self.lock = threading.Lock()
        self.p1 = None
        self.p2 = None
        self.q = queue.Queue(maxsize=64)
        self.blocks_in = 0
        self.frames_out = 0
        self.restarts = 0
        self.running = False

    def watch_paths(self):
        """Files that must all exist before a new build is loaded (see CodecInstallWatcher)."""
        return [[self.cdec_path, self.sdec_path]]

    def _files_present(self):
        return os.path.isfile(self.cdec_path) and os.path.isfile(self.sdec_path)

    def reload(self):
        """Looks for cdecoder / sdecoder again, so a codec built while the bridge runs works without a reconnect."""
        self.available = self._files_present()
        self.error = ""
        self.restarts = 0
        return self.status()

    def status(self):
        if not self.available:
            return {
                "state": "missing",
                "message": (
                    "ETSI TETRA codec not installed (in the SDRME_SDR app: Help > Install TETRA codec)"
                    if getattr(sys, "frozen", False)
                    else "ETSI TETRA codec not installed (run bridge/tetra_codec/build_tetra_codec.py)"
                ),
                "dir": self.codec_dir,
            }
        if self.error:
            return {"state": "error", "message": self.error, "dir": self.codec_dir}
        return {"state": "ready", "message": "ETSI EN 300 395-2 codec ready", "dir": self.codec_dir}

    def start(self):
        if not self.available or self.running:
            return
        self.running = True
        threading.Thread(target=self._writer, daemon=True).start()

    def stop(self):
        self.running = False
        self._kill()

    def _kill(self):
        with self.lock:
            for p in (self.p1, self.p2):
                if p is not None:
                    try:
                        p.kill()
                    except Exception:
                        pass
            self.p1 = None
            self.p2 = None

    def _spawn(self):
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        p1 = subprocess.Popen(
            [self.cdec_path, "-", "-"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, cwd=self.codec_dir, creationflags=flags,
        )
        p2 = subprocess.Popen(
            [self.sdec_path, "-", "-"], stdin=p1.stdout, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, cwd=self.codec_dir, creationflags=flags,
        )
        p1.stdout.close()  # sdecoder owns the read end now
        with self.lock:
            self.p1, self.p2 = p1, p2
        threading.Thread(target=self._reader, args=(p2,), daemon=True).start()
        print(f"[TETRA codec] pipeline started ({self.codec_dir})", flush=True)

    def _reader(self, p2):
        out = p2.stdout
        while self.running:
            buf = b""
            while len(buf) < self.PCM_BYTES:
                chunk = out.read(self.PCM_BYTES - len(buf))
                if not chunk:
                    return
                buf += chunk
            self.frames_out += 1
            try:
                self.on_pcm(buf)
            except Exception:
                pass

    def _writer(self):
        while self.running:
            try:
                block = self.q.get(timeout=0.5)
            except queue.Empty:
                continue
            if block is None:
                # Reset request: restart the codec so stale ACELP state is dropped
                self._kill()
                continue
            for attempt in range(2):
                try:
                    if self.p1 is None or self.p1.poll() is not None:
                        self._kill()
                        self._spawn()
                        self.restarts += 1
                    self.p1.stdin.write(block)
                    self.p1.stdin.flush()
                    self.error = ""
                    break
                except Exception as exc:
                    self.error = f"TETRA codec pipeline failed: {exc}"
                    print(f"[TETRA codec] {self.error}", flush=True)
                    self._kill()
                    if self.restarts > 20:
                        time.sleep(2.0)

    @staticmethod
    def build_block(bits432):
        """osmo-tetra traffic dump layout: 6 x (0x6B21+i header + 114 soft bits), bit 1 -> -127, 0 -> +127."""
        block = [0] * TetraCodecPipeline.BLOCK_WORDS
        for i in range(6):
            block[115 * i] = 0x6B21 + i
        for seg, (dst, src, n) in enumerate(((1, 0, 114), (116, 114, 114), (231, 228, 114), (346, 342, 90))):
            for k in range(n):
                block[dst + k] = -127 if bits432[src + k] else 127
        return struct.pack("<690h", *block)

    def handle(self, cmd):
        """Handles a WebSocket command. Returns a status dict when tetra_reload is requested."""
        name = cmd.get("cmd")
        if name == "tetra_reload":
            return self.reload()
        if name == "tetra_reset":
            if self.running:
                try:
                    self.q.put_nowait(None)
                except queue.Full:
                    pass
            return
        if name != "tetra_tch" or not self.available:
            return
        hexbits = cmd.get("bits", "")
        try:
            raw = bytes.fromhex(hexbits)
        except ValueError:
            return
        if len(raw) < 54:
            return
        bits = [(raw[i >> 3] >> (7 - (i & 7))) & 1 for i in range(432)]
        self.start()
        try:
            self.q.put_nowait(self.build_block(bits))
            self.blocks_in += 1
        except queue.Full:
            pass  # codec fell behind; drop rather than add latency


class CodecInstallWatcher:
    """
    Loads a user-built codec into the running bridge as soon as its build has finished, however the build was started
    (External Codecs Setup, the desktop Help menu, a terminal, or files copied by hand).

    add() takes: watch_paths() -> list of file groups (a group counts once all its files exist), is_ready() -> bool and
    load() -> None. poll() runs every POLL_SECONDS. It only looks at codecs that are not ready, and loads one when its
    files are the same in two polls in a row, so a file that the compiler is still writing is left alone. The same files
    are tried once; a library that fails to load is tried again only after it changes.
    """

    POLL_SECONDS = 2.0

    def __init__(self):
        self.items = []

    def add(self, name, watch_paths, is_ready, load):
        self.items.append({
            "name": name, "watch_paths": watch_paths, "is_ready": is_ready, "load": load, "seen": None,
            # Files already there at the start were tried when the bridge started
            "tried": self._signature(watch_paths()),
        })

    @staticmethod
    def _signature(groups):
        found = []
        for group in groups:
            try:
                stats = [(p, os.stat(p)) for p in group]
            except OSError:
                continue
            if all(st.st_size > 0 for _, st in stats):
                found.append(tuple((p, st.st_mtime_ns, st.st_size) for p, st in stats))
        return tuple(found)

    def poll(self):
        """Returns the names of the codecs loaded in this poll."""
        loaded = []
        for it in self.items:
            if it["is_ready"]():
                it["seen"] = None
                continue
            sig = self._signature(it["watch_paths"]())
            if not sig:
                it["tried"] = None  # removed: the same files may come back
            elif sig != it["tried"] and sig == it["seen"]:
                it["tried"] = sig
                it["load"]()
                loaded.append(it["name"])
            it["seen"] = sig
        return loaded


async def run_server(args):
    # [2026-12-07T21:44:00Z] Original: if not HAS_WEBSOCKETS:
    if not HAS_WEBSOCKETS or not HAS_NUMPY:
        missing = []
        if not HAS_WEBSOCKETS:
            missing.append("websockets")
        if not HAS_NUMPY:
            missing.append("numpy")
        print(
            f"Missing Python package(s): {', '.join(missing)}. "
            "Install once with: pip install websockets numpy pyserial",
            file=sys.stderr,
        )
        sys.exit(2)

    # [2026-12-14T21:15:00Z] Original: ctrl = Rsp1aController(use_rsp_tcp=args.rsp_tcp, decimate_to=args.ws_rate)
    ctrl = KiwiController(args.kiwi, args.kiwi_user) if args.kiwi else Rsp1aController(
        use_rsp_tcp=args.rsp_tcp,
        use_rtl_tcp=args.rtl_tcp,
        use_spyserver=args.spyserver,
        use_soapy_remote=args.soapy_remote,
        use_hpsdr=args.hpsdr,
        decimate_to=args.ws_rate,
        driver=args.driver,
        device_index=args.device_index,
        device_serial=args.device_serial,
    )
    # [2026-12-22T03:00:00Z] One clear last line for a network server that cannot be used (the app looks for this marker)
    network = next(
        ((name, addr) for name, addr in (
            ("rtl_tcp", args.rtl_tcp), ("rsp_tcp", args.rsp_tcp), ("SpyServer", args.spyserver),
            ("SoapyRemote", args.soapy_remote)) if addr), None)
    try:
        device_name = ctrl.open_device()
    except _kiwi.KiwiEnded as exc:
        print(f"KIWI_ENDED: {args.kiwi}: {exc}", file=sys.stderr, flush=True)
        sys.exit(3)
    except Exception as exc:
        if args.hpsdr and str(exc).startswith("HPSDR_"):
            print(str(exc), file=sys.stderr, flush=True)
            sys.exit(3)
        if network is None or "SOAPY_LIBRARY_MISSING" in str(exc):
            raise
        reason = " ".join(str(exc).split()) or type(exc).__name__
        print(f"NETWORK_SDR_UNREACHABLE: {network[0]} {network[1]}: {reason}", file=sys.stderr, flush=True)
        sys.exit(3)
    ctrl.loop = asyncio.get_running_loop()
    ctrl.running = True
    finished = asyncio.Event()  # set by a stop request, or by a KiwiSDR that ended
    ctrl.finished = finished
    watch_stop_request(args.stop_file, asyncio.get_running_loop(), finished)

    if not ctrl.native_driver:
        worker = threading.Thread(target=ctrl.stream_worker, daemon=True)
        worker.start()

    # [2026-12-09T03:20:00Z] Optional ETSI TETRA codec (user-built, see bridge/tetra_codec/)
    def _send_tetra_pcm(pcm_bytes):
        msg = json.dumps({"type": "tetra_pcm", "pcm": base64.b64encode(pcm_bytes).decode("ascii")})
        ctrl._broadcast_bytes(msg)

    tetra_dir = args.tetra_codec_dir or os.environ.get("SDRME_TETRA_CODEC_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "tetra_codec", "bin"
    )
    tetra = TetraCodecPipeline(tetra_dir, _send_tetra_pcm)
    tstat = tetra.status()
    print(f"[RSP1A Bridge] TETRA codec: {tstat['state']} ({tstat['message']})", flush=True)

    # Optional external user-supplied AMBE+2 vocoder (not shipped due to US 8,359,197 B2)
    def _send_ambe2_pcm(pcm_bytes):
        msg = json.dumps({"type": "ambe2_pcm", "pcm": base64.b64encode(pcm_bytes).decode("ascii")})
        ctrl._broadcast_bytes(msg)

    ambe2_dir = args.ambe2_codec_dir or os.environ.get("SDRME_AMBE2_CODEC_DIR") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "ambe2_codec", "bin"
    )
    ambe2 = _ambe2.Ambe2CodecPipeline(ambe2_dir, _send_ambe2_pcm) if HAS_AMBE2 else None

    def _ambe2_status():
        if ambe2:
            return ambe2.status()
        return {"state": "missing", "message": "External AMBE+2 loader unavailable", "path": "", "dir": ambe2_dir}

    astat = _ambe2_status()
    print(f"[RSP1A Bridge] AMBE+2 codec: {astat['state']} ({astat['message']})", flush=True)

    # [2026-12-10T05:30:00Z] CAT control: programs set SDRME's frequency/mode, SDRME tuning updates them
    def _send_cat_set(freq_hz, app_mode, source):
        payload = {"type": "cat_set", "freq": int(freq_hz), "source": source}
        if app_mode:
            payload["mode"] = app_mode
        ctrl._broadcast_bytes(json.dumps(payload))

    cat = CatManager(on_external_change=_send_cat_set, rigctld_host=args.cat_host) if HAS_CAT else None

    # [2026-12-11T06:00:00Z] HD Radio (nrsc5): idle until the web app sends hd_config enabled
    hd = _hd.HdRadioDecoder(lambda d: ctrl._broadcast_bytes(json.dumps(d)), ctrl._broadcast_bytes) if HAS_HD else None
    if hd:
        ctrl.set_hd_tap(hd)
        print(
            "[RSP1A Bridge] HD Radio: "
            + (f"nrsc5 {hd.lib['version']} ({hd.lib['path']})" if hd.lib["available"] else hd.lib["error"]),
            flush=True,
        )

    # [2026-12-25T22:25:00Z] ADS-B 1090 MHz: idle until the web app sends adsb_config enabled
    adsb = _adsb.AdsbDecoder(lambda d: ctrl._broadcast_bytes(json.dumps(d))) if HAS_ADSB else None
    if adsb:
        ctrl.set_adsb_tap(adsb)
        print("[RSP1A Bridge] ADS-B: Mode S 1090 MHz decoder ready", flush=True)
    datalink = _datalink.DatalinkTap(ctrl._broadcast_bytes) if _datalink else None
    ctrl.set_datalink_tap(datalink)

    def _adsb_state():
        if adsb:
            return adsb.snapshot()
        return {"type": "adsb_state", "enabled": False, "available": False, "aircraft": [], "frameRate": 0, "totalFrames": 0}

    def _hd_status():
        if hd:
            return hd.status()
        return {"type": "hd_status", "state": "missing", "available": False, "enabled": False,
                "message": "HD Radio module failed to load (see the bridge console)"}

    def _cat_ports_msg():
        return json.dumps({
            "type": "cat_ports",
            "ports": list_serial_ports() if HAS_CAT else [],
            "pyserial": bool(_cat.HAS_PYSERIAL) if HAS_CAT else False,
            "available": HAS_CAT,
            "python": sys.executable,
            "python_version": sys.version.split()[0],
        })

    def _radio_models_msg():
        """Radios for Follow my radio (Hamlib's list)."""
        try:
            return json.dumps({"type": "cat_radio_models", "models": radio_link.list_models(),
                               "version": radio_link.hamlib_version(), "error": ""})
        except radio_link.LinkError as exc:
            return json.dumps({"type": "cat_radio_models", "models": [], "version": "", "error": str(exc)})

    def _handle_cat(cmd):
        name = cmd.get("cmd")
        if not cat:
            return None
        if name == "cat_config":
            cat.configure(cmd)
            return json.dumps({"type": "cat_status", **cat.status()})
        if name == "cat_state":
            cat.update_from_app(cmd.get("freq"), cmd.get("mode"), cmd.get("freq_user"), cmd.get("mode_user"))
            return None
        if name == "cat_radio_models":
            return _radio_models_msg()
        if name == "cat_list_ports":
            return _cat_ports_msg()
        return None

    async def _install_pyserial(ws):
        ok, message = await asyncio.to_thread(_cat.install_pyserial)
        if ok and cat:
            cat.configure(cat.config)  # re-open the ports that failed for lack of pyserial
        ctrl._broadcast_bytes(json.dumps({"type": "cat_install", "ok": ok, "message": message}))
        ctrl._broadcast_bytes(await asyncio.to_thread(_cat_ports_msg))
        if cat:
            ctrl._broadcast_bytes(json.dumps({"type": "cat_status", **cat.status()}))

    # Codecs built while the bridge runs are loaded without a reconnect; every web client gets the new status
    def _load_tetra():
        ctrl._broadcast_bytes(json.dumps({"type": "tetra_codec", **tetra.reload()}))

    def _load_ambe2():
        ctrl._broadcast_bytes(json.dumps({"type": "ambe2_codec", **ambe2.reload()}))

    codec_watch = CodecInstallWatcher()
    codec_watch.add("TETRA", tetra.watch_paths, lambda: tetra.status()["state"] == "ready", _load_tetra)
    if ambe2:
        codec_watch.add("AMBE+2", ambe2.watch_paths, lambda: ambe2.status()["state"] == "ready", _load_ambe2)
    if hd:
        codec_watch.add("HD Radio", _hd.nrsc5_watch_paths, lambda: bool(hd.lib["available"]), hd.reload)

    async def _codec_watch_loop():
        while True:
            await asyncio.sleep(codec_watch.POLL_SECONDS)
            try:
                for name in codec_watch.poll():
                    print(f"[RSP1A Bridge] {name} codec files found, loaded without a reconnect", flush=True)
            except Exception as exc:  # the radio must keep running whatever a codec library does
                print(f"[RSP1A Bridge] Codec check failed: {exc}", file=sys.stderr, flush=True)

    async def _cat_status_loop():
        while True:
            await asyncio.sleep(1.0)
            if cat and cat.active and ctrl.clients:
                st = await asyncio.to_thread(cat.status)
                ctrl._broadcast_bytes(json.dumps({"type": "cat_status", **st}))

    async def handler(ws):
        ctrl.clients.add(ws)
        ctrl.client_joined()
        print(f"[RSP1A Bridge] Web client connected ({len(ctrl.clients)} active)", flush=True)
        await ws.send(json.dumps({
            "type": "device_info",
            "device": device_name,
            "serial": ctrl.serial,
            "sample_rate": ctrl.native_driver.span_rate if ctrl.native_driver else ctrl.span_rate,
            "iq_rate": ctrl.iq_rate(),
            "freq": ctrl.native_driver.center_freq if ctrl.native_driver else ctrl.center_freq,
            # [2026-12-07T22:55:00Z] Original: "protocol": "dual_spec_iqdc_v2",
            "protocol": "dual_spc2_iqdc_v3",
            "format": "int16",
            "tetra_codec": tetra.status(),
            "ambe2_codec": _ambe2_status(),
            "max_aux_vfos": MAX_AUX_VFOS,
            "hd_radio": {k: v for k, v in _hd_status().items() if k in ("state", "available", "version", "message")},
            **ctrl.get_hw_status_fields(),
        }))
        await ws.send(json.dumps(_hd_status()))
        await ws.send(json.dumps(_adsb_state()))
        await ws.send(json.dumps({"type": "tetra_codec", **tetra.status()}))
        await ws.send(json.dumps({"type": "ambe2_codec", **_ambe2_status()}))
        await ws.send(await asyncio.to_thread(_cat_ports_msg))
        if cat:
            await ws.send(json.dumps({"type": "cat_status", **cat.status()}))
        try:
            async for msg in ws:
                if isinstance(msg, str):
                    cmd = json.loads(msg)
                    if str(cmd.get("cmd", "")).startswith("tetra_"):
                        updated = tetra.handle(cmd)
                        if updated is not None:
                            ctrl._broadcast_bytes(json.dumps({"type": "tetra_codec", **updated}))
                        continue
                    if str(cmd.get("cmd", "")).startswith("ambe2_"):
                        if ambe2:
                            updated = ambe2.handle(cmd)
                            if updated is not None:
                                ctrl._broadcast_bytes(json.dumps({"type": "ambe2_codec", **updated}))
                        elif cmd.get("cmd") == "ambe2_reload":
                            await ws.send(json.dumps({"type": "ambe2_codec", **_ambe2_status()}))
                        continue
                    if cmd.get("cmd") == "hd_config":
                        if hd:
                            hd.configure(cmd)
                        else:
                            await ws.send(json.dumps(_hd_status()))
                        continue
                    if cmd.get("cmd") == "hd_reload":
                        if hd:
                            hd.reload(cmd.get("path"))
                        else:
                            await ws.send(json.dumps(_hd_status()))
                        continue
                    if cmd.get("cmd") == "adsb_config":
                        if adsb:
                            adsb.configure(cmd)
                            if ctrl.native_driver and ctrl.hw_family == "sdrplay":
                                ctrl.native_driver.update_config({"adsb_wide_if": bool(adsb.enabled)})
                        else:
                            await ws.send(json.dumps(_adsb_state()))
                        continue
                    if cmd.get("cmd") == "datalink_config":
                        if datalink:
                            datalink.configure(cmd)
                        continue
                    if cmd.get("cmd") == "set_aux_vfos":
                        ctrl.set_aux_vfos(cmd.get("vfos", []))
                        continue
                    if cmd.get("cmd") == "cat_install_pyserial" and HAS_CAT:
                        asyncio.create_task(_install_pyserial(ws))
                        continue
                    if str(cmd.get("cmd", "")).startswith("cat_"):
                        # [2026-12-10T06:40:00Z] Off the event loop: port open / listing can block for seconds
                        # cat_state stays inline (fast, and its order matters while tuning)
                        if cmd.get("cmd") == "cat_state":
                            reply = _handle_cat(cmd)
                        else:
                            reply = await asyncio.to_thread(_handle_cat, cmd)
                        if reply:
                            await ws.send(reply)
                        continue
                    ctrl.handle_command(cmd)
        finally:
            ctrl.clients.discard(ws)
            if not ctrl.clients:
                ctrl.bias_off()
                if datalink:
                    datalink.configure({"enabled": False})
                if adsb and adsb.enabled:
                    adsb.configure({"enabled": False})
                    if ctrl.native_driver and ctrl.hw_family == "sdrplay":
                        ctrl.native_driver.update_config({"adsb_wide_if": False})
            print("[RSP1A Bridge] Web client disconnected", flush=True)

    print(
        f"[RSP1A Bridge] READY ws://{args.host}:{args.port} "
        f"({device_name}, span={ctrl.span_rate/1e6:.2f} MHz, DDC={args.ws_rate/1000:.0f} kSPS)",
        flush=True,
    )
    status_task = asyncio.create_task(_cat_status_loop())
    codec_task = asyncio.create_task(_codec_watch_loop())
    try:
        async with websockets.serve(handler, args.host, args.port, max_size=None, close_timeout=1):
            await finished.wait()
    finally:
        status_task.cancel()
        codec_task.cancel()
        ctrl.close()  # first: the radio must be free whatever happens to the rest
        print("[RSP1A Bridge] Radio released", flush=True)
        if cat:
            cat.stop()
        tetra.stop()
        if hd:
            hd.close()


STOP_LIMIT_S = 5.0


def watch_stop_request(stop_file, loop, finished):
    """
    Ends the bridge in order when the app creates stop_file (all systems) or sends SIGTERM (Linux / macOS). Windows has no
    signal that a process without a console can answer. A driver that does not return is given up after STOP_LIMIT_S.
    """
    def give_up():
        print("[RSP1A Bridge] The radio driver did not answer in time, stopping anyway", file=sys.stderr, flush=True)
        os._exit(4)

    def request():
        timer = threading.Timer(STOP_LIMIT_S, give_up)
        timer.daemon = True
        timer.start()
        try:
            loop.call_soon_threadsafe(finished.set)
        except RuntimeError:
            pass  # the loop has ended already

    if os.name != "nt":
        loop.add_signal_handler(signal.SIGTERM, request)
    if not stop_file:
        return

    def watch():
        while not os.path.exists(stop_file):
            time.sleep(0.1)
        try:
            os.remove(stop_file)
        except OSError:
            pass
        request()

    threading.Thread(target=watch, daemon=True).start()


def exit_with_parent(poll_s=1.0):
    """Linux / macOS: a crashed app cannot stop its bridge. The parent process number changes when the parent ends."""
    parent = os.getppid()

    def watch():
        while os.getppid() == parent:
            time.sleep(poll_s)
        os.kill(os.getpid(), signal.SIGTERM)
        time.sleep(STOP_LIMIT_S + 1)  # still here: it hangs in a radio library
        os._exit(4)

    threading.Thread(target=watch, daemon=True).start()


def main():
    try:
        faulthandler.enable()  # a crash or a hang (SIGABRT from server.ts) in a radio library leaves its place in the log
    except (AttributeError, OSError, RuntimeError, ValueError):
        pass  # no usable stderr
    parser = argparse.ArgumentParser(description="SDRplay RSP1A & RTL-SDR V3/V4 Native WebSocket I/Q Bridge")
    parser.add_argument("--probe", action="store_true", help="Probe SDRplay API & RTL-SDR devices and output JSON")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--driver",
        choices=("auto", "sdrplay", "rtlsdr", "airspyhf", "airspy"),
        default="auto",
        help="Preferred hardware driver (auto, sdrplay, rtlsdr, airspyhf = HF+ / Discovery, airspy = R2 / Mini)",
    )
    parser.add_argument("--device-index", type=int, default=0, help="Device index (RTL-SDR, and SDRplay when --driver sdrplay; v0.2.76-alpha)")
    parser.add_argument("--device-serial", default=None, help="Optional device serial number to open")
    parser.add_argument("--rsp-tcp", default=None, help="Optional rsp_tcp host:port relay mode")
    parser.add_argument("--rtl-tcp", default=None, help="Optional rtl_tcp host:port relay mode")
    parser.add_argument("--spyserver", default=None, help="Optional Airspy SpyServer host:port client mode")
    parser.add_argument("--soapy-remote", default=None, help="Optional SoapyRemote host:port client mode")
    parser.add_argument("--hpsdr", default=None,
                        help="Optional Hermes Lite 2 / openHPSDR Protocol 1 radio: its address, or auto to find it")
    parser.add_argument("--kiwi", default=None, help="Optional KiwiSDR web receiver host:port client mode")
    parser.add_argument("--kiwi-user", default="", help="Name the owner of the KiwiSDR sees (optional)")
    parser.add_argument("--exit-with-parent", action="store_true",
                        help="End when the program that started the bridge is gone (Linux / macOS)")
    parser.add_argument("--stop-file", default=None,
                        help="Release the radio and end as soon as this file exists (the app creates it)")
    parser.add_argument("--ws-rate", type=int, default=250000, help="Decimated WebSocket IQ rate (Hz)")
    parser.add_argument(
        "--tetra-codec-dir",
        default=None,
        help="Folder holding the built ETSI TETRA cdecoder/sdecoder (default: bridge/tetra_codec/bin)",
    )
    parser.add_argument(
        "--ambe2-codec-dir",
        default=None,
        help="Folder holding an optional user-supplied mbelib/mbelib-neo shared library (default: bridge/ambe2_codec/bin)",
    )
    parser.add_argument(
        "--cat-host",
        default="127.0.0.1",
        help="Listen address of the rigctld-compatible CAT server (default 127.0.0.1; 0.0.0.0 for other PCs)",
    )
    parser.add_argument("--list-ports", action="store_true", help="List serial ports for CAT and exit")
    args = parser.parse_args()

    if args.list_ports:
        print(json.dumps(list_serial_ports() if HAS_CAT else [], indent=2))
        return

    if args.probe:
        # [2026-12-14T21:15:00Z] Original: print(json.dumps(probe_native_sdrplay()))
        print(json.dumps(probe_all_devices()))
        return

    if args.exit_with_parent and os.name != "nt":
        exit_with_parent()

    # [2026-12-11T05:30:00Z] Hand the GIL over every 1 ms instead of 5 ms, so the SDRplay stream callback (up to ~10,000
    # a second at 10 MSPS) and the WebSocket loop never wait long behind the DSP thread (issue #11)
    sys.setswitchinterval(0.001)
    # [2026-12-11T07:40:00Z] Windows: run the bridge one step above normal priority. A user's timing readout while the
    # Snipping Tool editor opened: DSP thread busy 98 % of the time but on the CPU only 54 % (waiting for a core), and
    # the RSP1A callbacks fell from 4990 to 4381 a second. The bridge uses ~30 % of one core, so this costs others little.
    if os.name == "nt":
        try:
            k32 = ctypes.windll.kernel32
            k32.SetPriorityClass(k32.GetCurrentProcess(), 0x00008000)  # ABOVE_NORMAL_PRIORITY_CLASS
        except Exception:
            pass
    try:
        asyncio.run(run_server(args))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
