#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""
Aircraft data link channels (VHF ACARS and VDL Mode 2) for the web app.

Cuts up to 24 narrow channels out of the full-rate I/Q stream, so that every channel inside the radio's bandwidth is
received at once. The messages are decoded in the app; this part only filters. It has its own thread and does nothing
until the app sends {"cmd": "datalink_config", "enabled": true, "channels": [Hz, ...]}.

Frame to the app ("IQDN", little endian), one per filter step (about 31 ms):
  4s magic, uint32 number of channels, float32 sample rate, uint32 samples per channel,
  per channel: float64 centre in Hz, float32 scale (value of the largest int16),
  then per channel the interleaved int16 I/Q samples.
"""

import queue
import struct
import sys
import threading

import numpy as np

MAX_CHANNELS = 24
OUT_RATE = 50_000
PASS_HZ = 13_000.0  # flat to here
STOP_HZ = 20_000.0  # nothing from here on
OUT_N = 2048


class ChannelBank:
    """Overlap-save filter bank: one FFT of the wide stream, then a small inverse FFT per channel."""

    def __init__(self, in_rate):
        self.in_rate = float(in_rate)
        self.decim = max(1, int(self.in_rate // OUT_RATE))
        self.out_rate = self.in_rate / self.decim
        self.size = self.decim * OUT_N
        self.keep = self.size // 4
        self.bins = np.arange(-OUT_N // 2, OUT_N // 2)
        self.pos = self.bins % OUT_N
        x = np.clip((np.abs(self.bins) * self.in_rate / self.size - PASS_HZ) / (STOP_HZ - PASS_HZ), 0.0, 1.0)
        self.shape = ((0.5 + 0.5 * np.cos(np.pi * x)) / self.decim).astype(np.float32)
        self.parts = [np.zeros(self.keep, np.complex64)]
        self.have = self.keep

    def push(self, x):
        """Adds samples; returns the spectra of the complete windows."""
        self.parts.append(np.asarray(x, dtype=np.complex64))
        self.have += len(x)
        if self.have < self.size:
            return []
        buf = np.concatenate(self.parts)
        spectra = []
        at = 0
        while len(buf) - at >= self.size:
            spectra.append(np.fft.fft(buf[at:at + self.size]))
            at += self.size - self.keep
        self.parts = [buf[at:]]
        self.have = len(buf) - at
        return spectra

    def cut(self, spectrum, offset_hz):
        """One channel: (samples, offset really used). Steps of 4 bins keep the phase running on from window to window."""
        k0 = int(round(offset_hz * self.size / self.in_rate / 4.0)) * 4
        y = np.zeros(OUT_N, np.complex64)
        y[self.pos] = spectrum[(k0 + self.bins) % self.size] * self.shape
        # The filter reaches to both sides, so both ends of the window are left out
        return np.fft.ifft(y)[OUT_N // 8:-OUT_N // 8], k0 * self.in_rate / self.size


def pack_frame(rate, channels):
    """channels: list of (centre in Hz, complex samples), all of the same length."""
    head = [struct.pack("<4sIfI", b"IQDN", len(channels), rate, len(channels[0][1]))]
    data = []
    for hz, x in channels:
        iq = np.empty(2 * len(x), np.float32)
        iq[0::2] = x.real
        iq[1::2] = x.imag
        peak = max(float(np.max(np.abs(iq))), 1e-9)
        head.append(struct.pack("<df", hz, peak))
        data.append(np.round(iq * (32767.0 / peak)).astype("<i2").tobytes())
    return b"".join(head + data)


class DatalinkTap:
    def __init__(self, on_frame):
        self._on_frame = on_frame
        self.enabled = False
        self.channels = []
        self._q = queue.Queue(maxsize=32)
        self._thread = None

    def configure(self, cmd):
        freqs = []
        for f in cmd.get("channels") or []:
            try:
                freqs.append(float(f))
            except (TypeError, ValueError):
                continue
        self.channels = freqs[:MAX_CHANNELS]
        self.enabled = bool(cmd.get("enabled")) and bool(self.channels)
        if self.enabled and self._thread is None:
            self._thread = threading.Thread(target=self._run, name="datalink-channels", daemon=True)
            self._thread.start()

    def push(self, x, rate, center_hz):
        """Called by the DSP thread with every block; never waits."""
        try:
            self._q.put_nowait((x, float(rate), float(center_hz)))
        except queue.Full:
            pass

    def _run(self):
        bank = None
        tuned = None
        while True:
            x, rate, center = self._q.get()
            if not self.enabled:
                bank = None
                continue
            try:
                if bank is None or tuned != (rate, center):
                    bank = ChannelBank(rate)
                    tuned = (rate, center)
                offsets = [f - center for f in self.channels if abs(f - center) < rate / 2 - 5000]
                for spectrum in bank.push(x):
                    if not offsets:
                        continue
                    out = []
                    for off in offsets:
                        y, used = bank.cut(spectrum, off)
                        out.append((center + used, y))
                    self._on_frame(pack_frame(bank.out_rate, out))
            except Exception as err:  # keep the radio running whatever happens here
                bank = None
                print(f"[Data link] {err}", file=sys.stderr, flush=True)
