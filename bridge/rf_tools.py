#!/usr/bin/env python3
"""
RF front-end helpers for the bridge (v0.2.64-alpha, RF sensitivity / selectivity work).

Changelog (UTC):
- 2026-12-15T22:00:00Z: New module.
  * WidebandNoiseBlanker: impulse blanker on the full-rate stream (2..10 MSPS), before the DDC, the extra receivers and
    the spectrum. An impulse is tallest and shortest at full bandwidth, so it is found and removed there far more
    cleanly than after the 250 kSPS channel. Threshold = N x a robust reference level (median of 64-sample block
    means, so impulses and short bursts do not raise it), each hit blanks ~1 us before and ~4 us after (hang), and a
    batch with more than MAX_BLANK_FRACTION over the threshold is left alone (a strong signal, not impulses).
  * GainOptimizer: one-shot "Optimize gain". Steps the front-end gain (RSP1A LNA states or RTL-SDR tuner gains) with
    the IF / tuner AGC frozen, measures the spectrum noise floor, ADC peak and overload at each step, and picks the
    LEAST gain whose relative SNR (gain - noise floor) is within SNR_MARGIN_DB of the best, with ADC headroom. More gain
    than that only raises the antenna noise with the signal and costs headroom; less gain lets the receiver's own noise
    in.
  * adc_bits_rsp1a(): RSP1A ADC resolution at a given ADC sample rate (SDRplay RSP1A datasheet: 14-bit below 6.048
    MSPS, 12-bit to 8.064 MSPS, 10-bit to 9.216 MSPS, 8-bit above).
- 2026-12-16T05:45:00Z: v0.2.70-alpha "extreme" range for the wideband NB. Threshold now 2.0..20 (was 2.5..20;
  MIN_THRESHOLD). Below ~3x plain receiver noise starts to cross the threshold (Rayleigh: P(|x| > k x mean) =
  exp(-pi k^2 / 4), 0.9 % at 3x, 4.4 % at 2x), and each crossing blanks a ~5 us window, so at 2x the blanker would
  zero ~1/3 of pure noise and cost ~4 dB of carrier. New cap for the extreme range only (threshold < CAP_ABOVE = 3x):
  peaks >= 3x are always blanked (so extreme is never weaker than 3.0x); the extra, weaker peaks are blanked strongest
  first only until the blank windows would cover MAX_MASK_FRACTION (10 %) of the batch. Settings of 3x and up are
  unchanged. Capped batches are counted ("capped").
"""

import time

try:
    import numpy as np
except ImportError:  # pragma: no cover - --probe works without numpy
    np = None


def adc_bits_rsp1a(adc_rate_hz: float) -> int:
    fs = float(adc_rate_hz)
    if fs < 6048000:
        return 14
    if fs < 8064000:
        return 12
    if fs < 9216000:
        return 10
    return 8


class WidebandNoiseBlanker:
    """Impulse blanker for complex64 blocks at the ADC stream rate. process() works in place."""

    MAX_BLANK_FRACTION = 0.20
    # [2026-12-16T05:45:00Z] Most of a batch the blank windows may cover (the extreme 2.0..3.0x range hits this)
    MAX_MASK_FRACTION = 0.10
    CAP_ABOVE = 3.0  # thresholds below this are the "extreme" range and use the cap
    MIN_THRESHOLD = 2.0  # [2026-12-16T05:45:00Z] Original: 2.5
    MAX_THRESHOLD = 20.0
    BLOCK = 64

    def __init__(self):
        self.enabled = False
        self.threshold = 6.0  # x reference magnitude (Gaussian noise alone crosses 6x about once per 10^12 samples)
        self._ref = None
        self.blanked = 0
        self.total = 0
        self.skipped_batches = 0
        self.impulses = 0
        self.capped_batches = 0

    def configure(self, enabled=None, threshold=None):
        if enabled is not None:
            new = bool(enabled)
            if new and not self.enabled:
                self._ref = None
            self.enabled = new
        if threshold is not None:
            self.threshold = float(max(self.MIN_THRESHOLD, min(self.MAX_THRESHOLD, float(threshold))))

    def take_stats(self):
        """Blanked fraction (%) and impulses since the last call, then reset the counters."""
        pct = 100.0 * self.blanked / self.total if self.total else 0.0
        out = {
            "blanked_pct": round(pct, 3),
            "impulses": int(self.impulses),
            "skipped": int(self.skipped_batches),
            "capped": int(self.capped_batches),
        }
        self.blanked = 0
        self.total = 0
        self.impulses = 0
        self.skipped_batches = 0
        self.capped_batches = 0
        return out

    def process(self, c, rate_hz: float) -> int:
        """Blank impulses in `c` (complex64, modified in place). Returns the number of samples blanked."""
        if not self.enabled or np is None:
            return 0
        n = int(c.shape[0])
        self.total += n
        nb = n // self.BLOCK
        if nb < 4:
            return 0
        mag = np.abs(c)
        blk = mag[: nb * self.BLOCK].reshape(nb, self.BLOCK).mean(axis=1)
        ref_now = float(np.median(blk))
        if ref_now <= 0.0:
            return 0
        self._ref = ref_now if self._ref is None else 0.8 * self._ref + 0.2 * ref_now
        thr = np.float32(self.threshold * self._ref)
        hits = np.flatnonzero(mag > thr)
        if hits.size == 0:
            return 0
        if hits.size > self.MAX_BLANK_FRACTION * n:
            self.skipped_batches += 1
            return 0
        pre = max(1, int(round(rate_hz * 1e-6)))
        post = max(2, int(round(rate_hz * 4e-6)))
        # [2026-12-16T05:45:00Z] Extreme range (threshold below CAP_ABOVE x): peaks at or above CAP_ABOVE x are always
        # blanked, exactly as at 3.0x; the extra, weaker peaks between the threshold and CAP_ABOVE x (mostly plain
        # noise) are blanked strongest first, only until the windows would cover MAX_MASK_FRACTION of the batch.
        if self.threshold < self.CAP_ABOVE:
            win = pre + post + 1
            budget = int(self.MAX_MASK_FRACTION * n / win)
            peaks = mag[hits]
            firm = peaks >= np.float32(self.CAP_ABOVE * self._ref)
            weak = np.flatnonzero(~firm)
            room = max(0, budget - int(np.count_nonzero(firm)))
            if weak.size > room:
                self.capped_batches += 1
                if room > 0:
                    keep = weak[np.argpartition(peaks[weak], weak.size - room)[weak.size - room:]]
                    firm[keep] = True
                hits = hits[firm]
                if hits.size == 0:
                    return 0
        starts = np.clip(hits - pre, 0, n)
        ends = np.clip(hits + post + 1, 0, n)
        edge = np.bincount(starts, minlength=n + 1)[: n + 1].astype(np.int32)
        edge -= np.bincount(ends, minlength=n + 1)[: n + 1].astype(np.int32)
        mask = np.cumsum(edge[:n]) > 0
        count = int(np.count_nonzero(mask))
        c[mask] = 0
        self.blanked += count
        # separate impulses = runs of blanked samples
        self.impulses += int(np.count_nonzero(np.diff(mask.astype(np.int8)) == 1) + (1 if mask[0] else 0))
        return count


class GainOptimizer:
    """
    Steps a list of gain settings and picks the best one.

    steps: list of (setting, gain_db) in any order; gain_db is the relative front-end gain (higher = more gain).
    apply(setting): sets the hardware.
    measure(): returns (floor_db, adc_peak 0..1, overload bool) averaged over a short window, after settling.
    progress(i, n, row): optional callback after each step.
    """

    SNR_MARGIN_DB = 0.7
    MAX_ADC_PEAK = 0.50  # leave >= 6 dB ADC headroom for the chosen setting
    STOP_ADC_PEAK = 0.80  # stop stepping up once the ADC is this hot

    def __init__(self, apply, measure, settle_s=0.6, progress=None, sleep=time.sleep, should_abort=None):
        self.apply = apply
        self.measure = measure
        self.settle_s = float(settle_s)
        self.progress = progress
        self.sleep = sleep
        self.should_abort = should_abort or (lambda: False)

    def run(self, steps, label=None):
        ordered = sorted(steps, key=lambda s: s[1])  # least gain first
        rows = []
        for i, (setting, gain_db) in enumerate(ordered):
            if self.should_abort():
                return {"ok": False, "message": "Stopped (the frequency or device changed).", "rows": rows}
            self.apply(setting)
            self.sleep(self.settle_s)
            floor_db, peak, overload = self.measure()
            row = {
                "setting": setting,
                "gain_db": round(float(gain_db), 1) + 0.0,
                "floor_db": round(float(floor_db), 2),
                "snr_rel_db": round(float(gain_db) - float(floor_db), 2),
                "adc_peak": round(float(peak), 3),
                "overload": bool(overload),
            }
            rows.append(row)
            if self.progress:
                self.progress(i + 1, len(ordered), row)
            if overload or peak >= self.STOP_ADC_PEAK:
                break  # more gain only overloads further
        return self.choose(rows, label)

    @classmethod
    def choose(cls, rows, label=None):
        """label(setting): the name of a setting as the app shows it, e.g. "LNA 6" (2027-01-01, issue #125)."""
        def name(row):
            db = f"{row['gain_db'] + 0.0:+.1f} dB"
            return f"{label(row['setting'])} ({db})" if label else f"gain {db}"

        valid = [r for r in rows if not r["overload"] and r["adc_peak"] < cls.MAX_ADC_PEAK]
        if not valid:
            if not rows:
                return {"ok": False, "message": "No measurements.", "rows": rows}
            least = min(rows, key=lambda r: r["gain_db"])
            return {
                "ok": True,
                "chosen": least["setting"],
                "rows": rows,
                "message": "Strong signals overload the receiver even at the lowest gain tested: chose the least gain"
                + (f", {label(least['setting'])}" if label else "") + ". "
                "Try the MW/FM or DAB notch, or a band-pass filter.",
            }
        best = max(r["snr_rel_db"] for r in valid)
        good = [r for r in valid if r["snr_rel_db"] >= best - cls.SNR_MARGIN_DB]
        pick = min(good, key=lambda r: r["gain_db"])
        top = max(valid, key=lambda r: r["gain_db"])
        if pick is top and top is not max(rows, key=lambda r: r["gain_db"]):
            note = "limited by ADC headroom"
        elif pick is top:
            note = "the receiver's own noise still dominates: an antenna LNA (Bias-T) would help"
        else:
            note = "antenna noise dominates above this gain"
        return {
            "ok": True,
            "chosen": pick["setting"],
            "rows": rows,
            "snr_gain_db": round(pick["snr_rel_db"] - min(r["snr_rel_db"] for r in valid), 1),
            "message": f"Chose {name(pick)}. {note[0].upper()}{note[1:]}.",
        }
