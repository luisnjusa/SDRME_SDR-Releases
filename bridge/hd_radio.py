#!/usr/bin/env python3
"""
HD Radio (NRSC-5 / IBOC) decoding for the SDRME RSP1A bridge, using the open-source nrsc5 library.

Changelog (UTC):
- 2026-12-11T06:00:00Z: Created (v0.2.42-alpha). The bridge cuts the ~400 kHz around the tuned FM station out of the
  wideband RSP1A stream, resamples it exactly to 744 187.5 SPS (nrsc5's native FM rate) with an overlap-save FFT
  resampler, and feeds it to libnrsc5 (bridge/nrsc5/, loaded with ctypes through nrsc5's own Python wrapper).
  Audio of the chosen program (HD1..HD8) goes back to the web app as 'HDAU' binary frames (44.1 kHz stereo int16);
  station name, slogan, song title / artist, program list and signal quality go back as {"type": "hd_status"}.
  Command from the web app: {"cmd": "hd_config", "enabled": bool, "program": 0..7}.
- 2026-12-11T06:40:00Z: The cut-out frequency is fixed when the station is tuned: VFO moves under 3 kHz (AFC, fine
  tuning) no longer shift it, because every shift was a phase jump that made nrsc5 drop its lock (live test).
  nrsc5 tracks offsets of a few kHz itself. A new centre frequency or a bigger move re-tunes as before.
- 2026-12-11T06:55:00Z: SIG event is a plain list in nrsc5's wrapper: read it as such.

nrsc5 is GPL-3.0 (bridge/nrsc5/LICENSE-nrsc5.txt). Its HDC audio decoder is reverse-engineered from a patented codec:
see README "HD Radio" for what that means when sharing the app.
"""

import ctypes
import ctypes.util
import math
import os
import struct
import sys
import threading
import time
from collections import deque

try:
    import numpy as np  # type: ignore
except ImportError:  # pragma: no cover (--probe without numpy)
    np = None

HERE = os.path.dirname(os.path.abspath(__file__))
NRSC5_DIR = os.path.join(HERE, "nrsc5")

NATIVE_FM_RATE = 744187.5  # = 11907 x 62.5 Hz
AUDIO_RATE = 44100
MAX_PROGRAMS = 8
HDAU_MAGIC = b"HDAU"
# HD sidebands of a hybrid FM station sit 129..199 kHz each side of the carrier (extended hybrid down to ~101 kHz)
HD_HALF_BW_HZ = 200000


def _lib_names():
    if os.name == "nt":
        return ["libnrsc5.dll"]
    if sys.platform == "darwin":
        return ["libnrsc5.dylib"]
    return ["libnrsc5.so", "libnrsc5.so.0"]


def nrsc5_search_dirs():
    """Folders searched for libnrsc5, first match wins."""
    dirs = []
    env = os.environ.get("SDRME_NRSC5_DIR")
    if env:
        dirs.append(env)
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:  # frozen bridge (desktop app): desktop/build_bridge.py puts the library in <_internal>/nrsc5
        dirs.append(os.path.join(meipass, "nrsc5"))
    if getattr(sys, "frozen", False):
        dirs.append(os.path.join(os.path.dirname(sys.executable), "nrsc5"))
    plat = "win64" if os.name == "nt" else ("macos" if sys.platform == "darwin" else "linux64")
    dirs.append(os.path.join(NRSC5_DIR, plat))  # source checkout (npm run dev)
    dirs.append(NRSC5_DIR)
    return dirs


def find_libnrsc5():
    for d in nrsc5_search_dirs():
        for name in _lib_names():
            p = os.path.join(d, name)
            if os.path.isfile(p):
                return p
    found = ctypes.util.find_library("nrsc5")  # Linux / macOS system install (make install)
    return found or None


def _import_wrapper():
    """nrsc5's own ctypes wrapper (bridge/nrsc5/nrsc5.py, copied from the same nrsc5 commit as the library)."""
    if NRSC5_DIR not in sys.path:
        sys.path.insert(0, NRSC5_DIR)
    import nrsc5  # noqa: E402  (bundled as a hidden import in the frozen bridge)

    return nrsc5


_LIB_STATE = {"tried": False, "mod": None, "path": None, "version": None, "error": ""}


def load_nrsc5():
    """Loads libnrsc5 once. Returns (wrapper module or None, status dict)."""
    st = _LIB_STATE
    if not st["tried"]:
        st["tried"] = True
        path = find_libnrsc5()
        if not path:
            st["error"] = "libnrsc5 not found (looked in: " + "; ".join(nrsc5_search_dirs()) + ")"
        else:
            try:
                mod = _import_wrapper()
                if os.name == "nt" and os.path.isabs(path):
                    # The DLL is self-contained (static FFTW / libusb / rtl-sdr), but keep its folder on the search path
                    try:
                        os.add_dll_directory(os.path.dirname(path))
                    except (AttributeError, OSError):
                        pass
                mod.NRSC5.libnrsc5 = ctypes.CDLL(path)
                st["mod"] = mod
                st["path"] = path
                try:
                    st["version"] = mod.NRSC5.get_version()
                except Exception:
                    st["version"] = "unknown"
            except Exception as e:  # pragma: no cover (depends on the PC)
                st["error"] = f"could not load {path}: {e}"
    status = {"available": st["mod"] is not None, "path": st["path"], "version": st["version"], "error": st["error"]}
    return st["mod"], status


class FftResampler:
    """
    Overlap-save FFT channel filter + exact rational resampler: complex samples at in_rate -> out_rate (744 187.5 SPS by
    default), centred on offset_hz. Every supported RSP1A stream rate (2, 2.048, 4, 6, 8, 10 MSPS) and 744 187.5
    (11907 x 62.5) share a 62.5 Hz grid, so a window of M = 4 x in_rate / 62.5 input samples maps exactly onto
    K = 4 x 11907 output samples: keep the K bins around the station, multiply by a Kaiser low-pass (flat to +/-220 kHz,
    92 dB down by +/-360 kHz, i.e. zero at the +/-372 kHz output edge, so the cut does not ring), inverse FFT of K points.
    Hop = 3/4 window. The shift is rounded to 4 bins (62.5 Hz) so the phase runs on across hops; nrsc5 tracks the
    remaining offset itself. (scripts/test_hd_radio.py also uses it the other way round, to upsample a test file.)
    """

    L = 4

    def __init__(self, in_rate, out_rate=NATIVE_FM_RATE, pass_hz=220000.0, stop_hz=360000.0):
        self.in_rate = float(in_rate)
        self.out_rate = float(out_rate)
        a, b = int(round(2 * self.in_rate)), int(round(2 * self.out_rate))
        if abs(a - 2 * self.in_rate) > 1e-6 or abs(b - 2 * self.out_rate) > 1e-6:
            raise ValueError(f"unsupported sample rate pair {in_rate} -> {out_rate}")
        g = math.gcd(a, b)
        base_in, base_out = a // g, b // g
        if base_in > 400000 or base_out > 400000:
            raise ValueError(f"HD Radio needs a stream rate on a 62.5 Hz grid (got {in_rate})")
        self.M = self.L * base_in
        self.K = self.L * base_out
        self.H = (self.L - 1) * base_in
        self.ov = self.M - self.H
        self.ov_out = base_out  # = ov * K / M
        self.bin_hz = self.in_rate / self.M
        taps = self._design(self.in_rate, pass_hz, stop_hz)
        if taps.shape[0] - 1 > self.ov:
            taps = taps[: self.ov + 1]
        hf = np.fft.fft(taps.astype(np.float64), self.M)
        self.j = np.arange(-self.K // 2, self.K // 2)
        h = hf[self.j % self.M] * (self.K / self.M)
        h[np.abs(self.j) >= min(self.M, self.K) // 2] = 0.0  # upsampling: no spectral images
        self.h_lp = h.astype(np.complex64)
        self.out_pos = self.j % self.K
        self.buf = np.zeros(self.ov, np.complex64)
        self.offset_used_hz = 0.0

    @staticmethod
    def _design(fs, pass_hz, stop_hz, stop_db=92.0):
        beta = 0.1102 * (stop_db - 8.7)
        dw = max(1e-4, (stop_hz - pass_hz) / fs)
        n = int(np.ceil((stop_db - 7.95) / (14.36 * dw))) + 1
        fc = 0.5 * (pass_hz + stop_hz) / fs
        m = np.arange(n) - (n - 1) / 2.0
        h = 2.0 * fc * np.sinc(2.0 * fc * m) * np.kaiser(n, beta)
        return h / np.sum(h)

    def process(self, x, offset_hz=0.0):
        """Adds samples at in_rate; returns complex64 samples at out_rate (possibly empty)."""
        self.buf = np.concatenate((self.buf, np.asarray(x, dtype=np.complex64)))
        k0 = int(round(offset_hz / self.bin_hz / self.L)) * self.L
        self.offset_used_hz = k0 * self.bin_hz
        outs = []
        while self.buf.shape[0] >= self.M:
            spec = np.fft.fft(self.buf[: self.M])
            y = np.zeros(self.K, np.complex64)
            y[self.out_pos] = spec[(k0 + self.j) % self.M] * self.h_lp
            outs.append(np.fft.ifft(y).astype(np.complex64)[self.ov_out:])
            self.buf = self.buf[self.H:]
        if not outs:
            return np.empty(0, np.complex64)
        return outs[0] if len(outs) == 1 else np.concatenate(outs)


class HdRadioDecoder:
    """
    Owns one nrsc5 pipe session and a worker thread. The DSP thread calls push() with every wideband block (cheap: a
    reference is queued); the worker resamples, converts to int16 and pipes the samples into nrsc5, whose callbacks
    (on the same worker thread) produce audio and metadata.
    """

    QUEUE_SECONDS = 1.0

    def __init__(self, send_json, send_bytes):
        self._send_json = send_json
        self._send_bytes = send_bytes
        self.mod, self.lib = load_nrsc5()
        self.enabled = False
        self.program = 0
        self.band = "fm"  # "fm" (WFM 744.1875 kSPS) or "am" (MW AM 46.51171875 kSPS)
        self._lock = threading.Lock()
        self._q = deque()
        self._q_samples = 0
        self._event = threading.Event()
        self._thread = None
        self._running = False
        self._radio = None
        self._resampler = None
        self._resampler_band = None
        self._am_tail = np.empty(0, np.complex64)
        self._tuned_vfo = None
        self._tuned_center = None
        self._tuned_offset = 0.0
        self._agc = 0.25
        self._dropped_blocks = 0
        self._span_rate = None
        self._reset_info()
        self._last_status = 0.0
        self._status_dirty = True

    # ---------------------------------------------------------------- state shown in the app
    def _reset_info(self):
        self.state = "searching"
        self.station = {}
        self.programs = {}  # program -> {"type": str, "access": str}
        self.id3 = {}  # program -> {"title", "artist", "album", "genre"}
        self.mer = None
        self.ber = None
        self.freq_offset = None
        self.audio_frames = 0
        self.audio_errors = 0
        self.last_audio_t = 0.0
        self._audio_recent = deque(maxlen=32)  # 1 = valid frame, 0 = UNAVAILABLE / DECODING_ERROR
        self._consec_ok = 0
        self._consec_bad = 0
        self._audio_blended = False

    def status(self):
        if not self.lib["available"]:
            state, message = "missing", (
                "nrsc5 library missing: " + (self.lib["error"] or "?")
                + (" (reinstall SDRME_SDR)" if getattr(sys, "frozen", False) else " (git pull: bridge/nrsc5/)")
            )
        elif not self.enabled:
            state, message = "off", "HD Radio off"
        else:
            state = self.state
            message = {
                "searching": "Looking for HD Radio sidebands...",
                "synced": "HD Radio",
                "lost": "HD signal lost, searching again...",
                "narrow": "Set the span to 500 kHz or more: the HD sidebands sit up to 200 kHz each side of the station",
                "outside": "The station is too close to the edge of the captured span",
                "error": "HD decoder error",
            }.get(state, state)
            if state == "synced" and self.last_audio_t and time.monotonic() - self.last_audio_t > 3.0:
                message = "HD Radio synced, waiting for audio of this program"
        audio_quality = (
            round(100.0 * sum(self._audio_recent) / len(self._audio_recent))
            if self._audio_recent
            else None
        )
        return {
            "type": "hd_status",
            "state": state,
            "message": message,
            "available": self.lib["available"],
            "version": self.lib["version"],
            "enabled": self.enabled,
            "band": self.band,
            "program": self.program,
            "programs": [
                {"program": p, **info} for p, info in sorted(self.programs.items())
            ],
            "station": self.station,
            "id3": self.id3.get(self.program, {}),
            "mer": self.mer,
            "ber": self.ber,
            "freq_offset": self.freq_offset,
            "audio_frames": self.audio_frames,
            "audio_quality": audio_quality,
            "audio_blended": self._audio_blended,
        }

    def _publish(self, force=False):
        now = time.monotonic()
        if force or (self._status_dirty and now - self._last_status >= 0.25) or now - self._last_status >= 1.0:
            self._last_status = now
            self._status_dirty = False
            try:
                self._send_json(self.status())
            except Exception:
                pass

    # ---------------------------------------------------------------- control (websocket thread)
    def configure(self, cmd):
        enabled = bool(cmd.get("enabled", self.enabled))
        program = cmd.get("program", self.program)
        band = "am" if str(cmd.get("band", self.band)).lower() == "am" else "fm"
        try:
            program = max(0, min(MAX_PROGRAMS - 1, int(program)))
        except (TypeError, ValueError):
            program = self.program
        self.program = program
        band_changed = band != self.band
        self.band = band
        if enabled and self.lib["available"]:
            if not self.enabled:
                self.enabled = True
                self._start()
            elif band_changed:
                self._stop()
                self._start()
        elif not enabled and self.enabled:
            self.enabled = False
            self._stop()
        self._status_dirty = True
        self._publish(force=True)

    def _start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._worker, name="hd-radio", daemon=True)
        self._thread.start()

    def _stop(self):
        self._running = False
        self._event.set()
        t = self._thread
        if t:
            t.join(timeout=2.0)
        self._thread = None
        with self._lock:
            self._q.clear()
            self._q_samples = 0

    def close(self):
        self.enabled = False
        self._stop()

    # ---------------------------------------------------------------- data in (DSP thread)
    def push(self, c_raw, hw_rate, center_freq, vfo_freq, span_rate=None):
        """Called by WidebandDspProcessor for every block (complex64, normalised). Must stay cheap."""
        if not self._running:
            return
        n = c_raw.shape[0]
        with self._lock:
            self._q.append((c_raw, int(hw_rate), int(center_freq), int(vfo_freq), span_rate))
            self._q_samples += n
            # Bounded latency: if the decoder falls behind by more than QUEUE_SECONDS, drop the oldest blocks
            while self._q_samples > hw_rate * self.QUEUE_SECONDS and len(self._q) > 1:
                old = self._q.popleft()
                self._q_samples -= old[0].shape[0]
                self._dropped_blocks += 1
        self._event.set()

    # ---------------------------------------------------------------- worker
    def _open_radio(self):
        mod = self.mod
        radio = mod.NRSC5(lambda t, e: self._on_event(t, e))
        radio.open_pipe()
        radio.set_mode(mod.Mode.AM if self.band == "am" else mod.Mode.FM)
        radio.start()
        return radio

    def _close_radio(self):
        if self._radio is not None:
            try:
                self._radio.stop()
                self._radio.close()
            except Exception:
                pass
            self._radio = None

    def _retune(self):
        self._reset_info()
        self._agc = 0.25
        self._am_tail = np.empty(0, np.complex64)
        if self._radio is not None:
            try:
                self._radio.reset()
            except Exception:
                self._close_radio()
        self._status_dirty = True

    def _worker(self):
        try:
            self._radio = self._open_radio()
        except Exception as e:
            self.state = "error"
            print(f"[RSP1A Bridge] HD Radio: could not start nrsc5: {e}", file=sys.stderr, flush=True)
            self._publish(force=True)
            self._running = False
            return
        self._reset_info()
        self._tuned_vfo = None
        self._resampler = None
        print(f"[RSP1A Bridge] HD Radio decoder started (nrsc5 {self.lib['version']})", flush=True)
        self._publish(force=True)
        while self._running:
            with self._lock:
                item = self._q.popleft() if self._q else None
                if item is not None:
                    self._q_samples -= item[0].shape[0]
            if item is None:
                self._event.wait(timeout=0.2)
                self._event.clear()
                self._publish()
                continue
            try:
                self._process(*item)
            except Exception as e:  # keep the bridge alive whatever nrsc5 does
                print(f"[RSP1A Bridge] HD Radio error: {e}", file=sys.stderr, flush=True)
                self.state = "error"
                self._status_dirty = True
                self._close_radio()
                try:
                    self._radio = self._open_radio()
                except Exception:
                    self._running = False
            self._publish()
        self._close_radio()
        self._resampler = None
        print("[RSP1A Bridge] HD Radio decoder stopped", flush=True)

    def _process(self, c_raw, hw_rate, center_freq, vfo_freq, span_rate):
        is_am = self.band == "am"
        offset = float(vfo_freq - center_freq)
        half_bw = 18000 if is_am else HD_HALF_BW_HZ
        if abs(offset) + half_bw + (5000 if is_am else 20000) > hw_rate * 0.5:
            if self.state != "outside":
                self.state = "outside"
                self._status_dirty = True
            return
        if not is_am and span_rate is not None and span_rate < 500000:
            # 250 kHz span: the RSP1A's analog IF filter is 300 kHz wide and cuts the FM HD sidebands off
            if self.state != "narrow":
                self.state = "narrow"
                self._status_dirty = True
            return
        if self.state in ("outside", "narrow"):
            self.state = "searching"
            self._status_dirty = True
        rs = self._resampler
        if rs is None or rs.in_rate != float(hw_rate) or self._resampler_band != self.band:
            rs = (
                FftResampler(hw_rate, pass_hz=16000.0, stop_hz=22000.0)
                if is_am
                else FftResampler(hw_rate)
            )
            self._resampler = rs
            self._resampler_band = self.band
            self._am_tail = np.empty(0, np.complex64)
            self._tuned_vfo = None
        retune_tol = 500 if is_am else 3000
        if (
            self._tuned_vfo is None
            or abs(vfo_freq - self._tuned_vfo) > retune_tol
            or center_freq != self._tuned_center
        ):
            if self._tuned_vfo is not None:
                self._retune()
            self._tuned_vfo = vfo_freq
            self._tuned_center = center_freq
            self._tuned_offset = offset
        # Small VFO moves keep the same cut-out (a shift would be a phase jump that breaks nrsc5's lock)
        y = rs.process(c_raw, self._tuned_offset)
        if y.shape[0] == 0 or self._radio is None:
            return
        if is_am:
            # Exact 16:1 decimation from 744 187.5 SPS -> 46 511.71875 SPS (nrsc5 native AM rate)
            buf = np.concatenate((self._am_tail, y)) if self._am_tail.shape[0] else y
            take = (buf.shape[0] // 16) * 16
            self._am_tail = buf[take:]
            if take == 0:
                return
            y = buf[:take:16]
        # Slow AGC so the int16 samples use the range well whatever the RF gain is (nrsc5 is level-independent)
        rms = float(np.sqrt(np.mean(y.real * y.real + y.imag * y.imag))) + 1e-9
        target = 0.12 / rms
        self._agc = target if self._agc <= 0 else self._agc * 0.8 + target * 0.2
        g = min(self._agc, 2000.0)
        inter = np.empty(y.shape[0] * 2, np.float32)
        inter[0::2] = y.real * g
        inter[1::2] = y.imag * g
        pcm = np.clip(inter * 32767.0, -32768, 32767).astype(np.int16)
        self._radio.pipe_samples_cs16(pcm.tobytes())

    # ---------------------------------------------------------------- nrsc5 callbacks (worker thread)
    def _on_event(self, evt_type, evt):
        mod = self.mod
        E = mod.EventType
        try:
            if evt_type == E.AUDIO:
                if evt.program == self.program:
                    bad = bool(evt.flags & (mod.AudioFlags.DECODING_ERROR | mod.AudioFlags.UNAVAILABLE))
                    if evt.flags & mod.AudioFlags.DECODING_ERROR:
                        self.audio_errors += 1
                    self._audio_recent.append(0 if bad else 1)
                    if bad:
                        self._consec_bad += 1
                        self._consec_ok = 0
                    else:
                        self._consec_ok += 1
                        self._consec_bad = 0
                    ratio = sum(self._audio_recent) / len(self._audio_recent)
                    prev_blend = self._audio_blended
                    if not self._audio_blended:
                        # Engage HD audio once we have a clean run (avoids choppy lock on marginal AM/FM signals)
                        if self._consec_ok >= 8 and ratio >= 0.70:
                            self._audio_blended = True
                    else:
                        # Blend back to analog on sustained dropouts (>=8 consecutive bad frames or <50% valid)
                        if self._consec_bad >= 8 or (len(self._audio_recent) >= 16 and ratio < 0.50):
                            self._audio_blended = False
                    if self._audio_blended != prev_blend:
                        self._status_dirty = True
                    self.audio_frames += 1
                    self.last_audio_t = time.monotonic()
                    if self._audio_blended:
                        hdr = struct.pack("<4sII", HDAU_MAGIC, int(evt.program), AUDIO_RATE)
                        self._send_bytes(hdr + bytes(evt.data))
            elif evt_type == E.SYNC:
                self.state = "synced"
                self.freq_offset = round(float(evt.freq_offset))
                self._status_dirty = True
            elif evt_type == E.LOST_SYNC:
                self.state = "lost"
                self._status_dirty = True
            elif evt_type == E.MER:
                self.mer = round(float(min(evt.lower, evt.upper)), 1)
            elif evt_type == E.BER:
                self.ber = float(evt.cber)
            elif evt_type == E.ID3:
                d = self.id3.setdefault(int(evt.program), {})
                for k in ("title", "artist", "album", "genre"):
                    v = getattr(evt, k, None)
                    if v:
                        d[k] = v.strip()
                self._status_dirty = True
            elif evt_type == E.STATION_NAME:
                self.station["name"] = (evt.name or "").strip()
                self._status_dirty = True
            elif evt_type == E.STATION_SLOGAN:
                self.station["slogan"] = (evt.slogan or "").strip()
                self._status_dirty = True
            elif evt_type == E.STATION_MESSAGE:
                self.station["message"] = (evt.message or "").strip()
                self._status_dirty = True
            elif evt_type == E.STATION_ID:
                self.station["country"] = evt.country_code
                self.station["fcc_facility_id"] = evt.fcc_facility_id
                self._status_dirty = True
            elif evt_type == E.STATION_LOCATION:
                self.station["location"] = [round(evt.latitude, 4), round(evt.longitude, 4)]
            elif evt_type == E.SIS:
                for asd in evt.audio_services or []:
                    self._set_program(asd.program, asd.type, asd.access)
                if evt.name:
                    self.station["name"] = evt.name.strip()
                self._status_dirty = True
            elif evt_type == E.AUDIO_SERVICE_DESCRIPTOR:
                self._set_program(evt.program, evt.type, evt.access)
            elif evt_type == E.AUDIO_SERVICE:
                self._set_program(evt.program, evt.type, evt.access)
            elif evt_type == E.SIG:
                # nrsc5's wrapper hands SIG over as a plain list of SIGService (not a SIG tuple)
                for svc in (evt if isinstance(evt, list) else getattr(evt, "services", None)) or []:
                    if svc.type == mod.ServiceType.AUDIO and svc.number >= 1:
                        p = int(svc.number) - 1
                        info = self.programs.setdefault(p, {"type": "", "access": "public"})
                        if svc.name:
                            info["name"] = svc.name.strip()
                self._status_dirty = True
        except Exception as e:  # pragma: no cover
            print(f"[RSP1A Bridge] HD Radio event {evt_type}: {e}", file=sys.stderr, flush=True)

    def _set_program(self, program, ptype, access):
        mod = self.mod
        p = int(program)
        if p < 0 or p >= MAX_PROGRAMS:
            return
        info = self.programs.setdefault(p, {"type": "", "access": "public"})
        try:
            info["type"] = mod.NRSC5.program_type_name(ptype)
        except Exception:
            info["type"] = getattr(ptype, "name", "").replace("_", " ").title()
        info["access"] = "restricted" if getattr(access, "name", "") == "RESTRICTED" else "public"
        self._status_dirty = True
