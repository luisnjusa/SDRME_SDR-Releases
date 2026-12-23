#!/usr/bin/env python3
"""
SDRME_SDR FreeDV decoder (v0.2.65-alpha): classic FreeDV 700D / 700E / 1600 (codec2) and RADE V1 / V2 (rade_c).
Also the Codec 2 speech decoder for M17 voice (v0.2.76-alpha).

Changelog (UTC):
- 2026-12-23T19:17:00Z: RADE V2 is part of Auto (FreeDV 3.0 transmits nothing else). The RADE decoders do not lock on other
  signals, but the classic ones do lock on RADE for seconds, so in Auto a synced RADE decoder always wins, and a classic
  mode cannot start within RADE_HOLD_S of RADE sync. RADE V2 callsigns are decoded (rade_text.V2TextDecoder).
- 2026-12-15T23:45:00Z: Created. Runs in its own process, next to the RSP1A bridge but never inside it (like the
  Whisper stt_server.py), so a RADE neural decode can never take the GIL or a core from the bridge's DSP thread and
  the receiver audio stays glitch-free. Below-normal process priority. The web app demodulates USB as usual, resamples
  the audio to 8 kHz and streams it here over a WebSocket; this process answers with decoded speech (8 kHz classic,
  16 kHz RADE) and status (sync, SNR, frequency offset, callsign).
- 2026-12-16T16:30:00Z: v0.2.76-alpha: Codec 2 frame decoding for M17 voice on the same connection type
  ({"type":"codec2","mode":"3200"|"1600"}, then binary Codec 2 frames in, 8 kHz speech out). M17 is demodulated
  and FEC-decoded in the web app; only its Codec 2 bytes (16 bytes per 40 ms) come here.

Run by the local server (server.ts: POST /api/freedv/start) as:
    python bridge/freedv_server.py --host 127.0.0.1 --port 8767
(the desktop app runs `sdrme-bridge.exe freedv-server --port 8767`). Other commands (PowerShell, repo folder):
    python bridge/freedv_server.py --check                 # are libcodec2 / librade found and loadable? (JSON)
    python bridge/freedv_server.py --file rx.wav --mode auto --out speech.wav
                                                           # decode a WAV of USB audio (any rate, mono) (test)

WebSocket protocol (ws://127.0.0.1:8767, one receiver per connection):
    client -> server  text   {"type":"config","mode":"auto|700D|700E|1600|RADEV1|RADEV2","rx":1}
    client -> server  binary int16 LE mono 8000 Hz modem audio (USB demodulated), any block length
    server -> client  binary uint32 LE sample rate + int16 LE mono decoded speech (only while in sync)
    server -> client  text   {"type":"status", ...} every 250 ms, {"type":"callsign", ...} when one is decoded,
                             {"type":"hello", libs} on connect, {"type":"error","error"} on a bad config
  M17 voice (v0.2.76-alpha), instead of the FreeDV config:
    client -> server  text   {"type":"codec2","mode":"3200"|"1600","rx":1}
    client -> server  binary Codec 2 frames (8 bytes each for 3200 and for 1600), any whole number of frames
    server -> client  binary uint32 LE 8000 + int16 LE mono speech (the same format as above)
Auto runs RADE V2 + RADE V1 + 700D + 700E + 1600 side by side and plays whichever is in sync, RADE first.

Requirements: numpy, websockets (bridge/requirements.txt) and the libraries in bridge/freedv/<platform>/.
"""
from __future__ import annotations

import argparse
import asyncio
import concurrent.futures
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "freedv"))

import numpy as np  # noqa: E402

import freedv_libs  # noqa: E402

MODEM_RATE = 8000
AUTO_MODES = ("RADEV2", "RADEV1", "700D", "700E", "1600")
ALL_MODES = ("700D", "700E", "1600", "RADEV1", "RADEV2")
STATUS_PERIOD_S = 0.25
MAX_BACKLOG_S = 1.5      # queued modem audio beyond this is dropped (the decoder fell behind)
# A decoder must hold sync this long (and reach this SNR) before its speech is played. Classic 1600 (FDMDV) and, on
# other OFDM signals, 700D / 700E sync briefly on noise or on the wrong waveform; RADE's own acquisition is strict.
# The speech decoded while a decoder is being confirmed is kept and played once it is confirmed.
CONFIRM = {"1600": (1.2, 1.0), "700D": (0.6, -1.0), "700E": (0.6, -1.0), "RADEV1": (0.0, -99.0), "RADEV2": (0.0, -99.0)}
# After RADE was in sync, Auto does not start a classic mode for this long: they false-sync on RADE through a fade.
RADE_HOLD_S = 3.0
ALLOWED_ORIGIN_HOSTS = ("localhost", "127.0.0.1", "[::1]")


def lower_process_priority() -> None:
    """Below normal priority: the bridge, the browser's audio thread and fax / digital-mode programs always win."""
    try:
        if sys.platform == "win32":
            import ctypes

            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
        else:
            os.nice(10)
    except Exception:  # noqa: BLE001
        pass


def make_decoder(mode: str):
    if mode in freedv_libs.CLASSIC_MODES:
        return freedv_libs.ClassicDecoder(mode)
    if mode == "RADEV1":
        return freedv_libs.RadeDecoder(v2=False)
    if mode == "RADEV2":
        return freedv_libs.RadeDecoder(v2=True)
    raise ValueError(f"unknown FreeDV mode {mode!r}")


class Session:
    """The decoders of one receiver. process() runs on the session's own worker thread, one block at a time."""

    def __init__(self):
        self.mode = None
        self.decoders: dict[str, object] = {}
        self.errors: dict[str, str] = {}
        self.active: str | None = None
        self.callsign: str | None = None
        self.callsign_mode: str | None = None
        self.callsign_at: float | None = None
        self.new_callsigns: list[dict] = []
        self.blocks = 0
        self.dropped_s = 0.0
        self.cpu_s = 0.0
        self.audio_s = 0.0
        self.sync_since: float | None = None
        self.sync_run: dict[str, float] = {}       # seconds each decoder has been in sync without a break
        self.held: dict[str, list] = {}            # speech of a decoder still being confirmed
        self.rade_quiet_s = RADE_HOLD_S            # seconds since a RADE decoder was in sync

    def configure(self, mode: str) -> None:
        mode = (mode or "auto").upper()
        if mode == "AUTO":
            mode = "auto"
        if mode != "auto" and mode not in ALL_MODES:
            raise ValueError(f"unknown FreeDV mode {mode!r}")
        if mode == self.mode:
            return
        self.close()
        self.mode = mode
        self.errors = {}
        for m in AUTO_MODES if mode == "auto" else (mode,):
            try:
                self.decoders[m] = make_decoder(m)
            except Exception as e:  # noqa: BLE001
                self.errors[m] = str(e)
        self.active = None
        self.sync_since = None
        self.sync_run = {m: 0.0 for m in self.decoders}
        self.held = {m: [] for m in self.decoders}
        self.rade_quiet_s = RADE_HOLD_S

    def confirmed(self, m: str) -> bool:
        d = self.decoders[m]
        need_s, min_snr = CONFIRM.get(m, (0.0, -99.0))
        return d.sync and self.sync_run.get(m, 0.0) >= need_s and d.snr >= min_snr

    def process(self, samples: np.ndarray) -> tuple[int, np.ndarray] | None:
        t0 = time.perf_counter()
        outs = {m: d.process(samples) for m, d in self.decoders.items()}
        block_s = len(samples) / MODEM_RATE
        for m, d in self.decoders.items():
            self.sync_run[m] = self.sync_run.get(m, 0.0) + block_s if d.sync else 0.0
            if not d.sync:
                self.held[m] = []
            elif not self.confirmed(m) and len(outs[m]):
                self.held[m].append(outs[m])
                if sum(len(a) for a in self.held[m]) > 3 * d.speech_rate:
                    self.held[m].pop(0)
        for m, d in self.decoders.items():
            if getattr(d, "new_callsign", False):
                d.new_callsign = False
                self.callsign, self.callsign_mode, self.callsign_at = d.callsign, m, time.time()
                self.new_callsigns.append({"callsign": d.callsign, "mode": m, "at": self.callsign_at})
        # Keep the decoder that is playing while it stays in sync; otherwise take the in-sync one with the best SNR.
        # RADE in sync goes before any classic mode, also before one that is already playing.
        rade_synced = any(m.startswith("RADE") and self.confirmed(m) for m in self.decoders)
        self.rade_quiet_s = 0.0 if rade_synced else self.rade_quiet_s + block_s
        classic_ok = self.rade_quiet_s >= RADE_HOLD_S
        cur = self.decoders.get(self.active) if self.active else None
        if cur is None or not cur.sync or (rade_synced and not self.active.startswith("RADE")):
            synced = [(d.snr, m) for m, d in self.decoders.items()
                      if self.confirmed(m) and (classic_ok or m.startswith("RADE"))]
            new_active = max(synced)[1] if synced else None
            if new_active != self.active:
                self.sync_since = time.time() if new_active else None
                if new_active and self.held.get(new_active):
                    # play what was decoded while it was being confirmed
                    outs[new_active] = np.concatenate([*self.held[new_active], outs[new_active]])
                    self.held[new_active] = []
            self.active = new_active
        self.blocks += 1
        self.audio_s += len(samples) / MODEM_RATE
        self.cpu_s += time.perf_counter() - t0
        if self.active and len(outs[self.active]):
            return self.decoders[self.active].speech_rate, outs[self.active]
        return None

    def status(self) -> dict:
        dec = {}
        for m, d in self.decoders.items():
            dec[m] = d.status()
        active = self.decoders.get(self.active) if self.active else None
        st = active.status() if active else {"sync": False, "snr": None}
        return {
            "type": "status",
            "mode": self.mode,
            "active": self.active,
            "sync": bool(st.get("sync")),
            "snr": st.get("snr"),
            "foff": st.get("foff"),
            "mistune": st.get("mistune"),
            "syncSeconds": round(time.time() - self.sync_since, 1) if self.sync_since else 0,
            "callsign": self.callsign,
            "callsignMode": self.callsign_mode,
            "callsignAt": self.callsign_at,
            "decoders": dec,
            "errors": self.errors,
            "cpuPct": round(100.0 * self.cpu_s / self.audio_s, 1) if self.audio_s > 0 else 0.0,
            "droppedS": round(self.dropped_s, 2),
        }

    def close(self) -> None:
        for d in self.decoders.values():
            try:
                d.close()
            except Exception:  # noqa: BLE001
                pass
        self.decoders = {}


def origin_allowed(origin: str | None) -> bool:
    if not origin:
        return True  # not a browser (tests, tools)
    try:
        from urllib.parse import urlparse

        host = urlparse(origin).hostname or ""
    except Exception:  # noqa: BLE001
        return False
    return host in ALLOWED_ORIGIN_HOSTS or host == "::1"


async def handle(ws) -> None:
    headers = getattr(getattr(ws, "request", None), "headers", None) or getattr(ws, "request_headers", {}) or {}
    origin = headers.get("Origin") if hasattr(headers, "get") else None
    if not origin_allowed(origin):
        await ws.close(code=1008, reason="origin not allowed")
        return
    loop = asyncio.get_running_loop()
    worker = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="freedv")
    session = Session()
    queue: asyncio.Queue = asyncio.Queue()
    queued_s = [0.0]
    closed = asyncio.Event()

    await ws.send(json.dumps({"type": "hello", "libs": freedv_libs.library_status(), "modes": ["auto", *ALL_MODES],
                              "codec2Modes": ["3200", "1600"]}))
    # [2026-12-16T16:30:00Z] M17 voice: plain Codec 2 frames on this connection once a "codec2" message arrives
    c2 = {"dec": None, "mode": None}

    async def decode_loop():
        while not closed.is_set():
            item = await queue.get()
            if item is None:
                break
            kind, payload = item
            if kind == "c2config":
                try:
                    if c2["dec"] is not None:
                        c2["dec"].close()
                    c2["dec"] = await loop.run_in_executor(worker, freedv_libs.Codec2Speech, payload)
                    c2["mode"] = payload
                    await ws.send(json.dumps({"type": "codec2", "mode": payload, "ok": True}))
                except Exception as e:  # noqa: BLE001
                    c2["dec"], c2["mode"] = None, None
                    await ws.send(json.dumps({"type": "error", "error": f"Codec 2 {payload}: {e}"}))
                continue
            if kind == "c2":
                if c2["dec"] is None:
                    continue
                speech = await loop.run_in_executor(worker, c2["dec"].decode, payload)
                if len(speech):
                    await ws.send(struct.pack("<I", 8000) + speech.astype("<i2").tobytes())
                continue
            if kind == "config":
                try:
                    await loop.run_in_executor(worker, session.configure, payload)
                    await ws.send(json.dumps(session.status()))
                except Exception as e:  # noqa: BLE001
                    await ws.send(json.dumps({"type": "error", "error": str(e)}))
                continue
            queued_s[0] -= len(payload) / MODEM_RATE
            if session.mode is None:
                await loop.run_in_executor(worker, session.configure, "auto")
            res = await loop.run_in_executor(worker, session.process, payload)
            if res is not None:
                rate, speech = res
                await ws.send(struct.pack("<I", rate) + speech.astype("<i2").tobytes())
            while session.new_callsigns:
                await ws.send(json.dumps({"type": "callsign", **session.new_callsigns.pop(0)}))

    async def status_loop():
        while not closed.is_set():
            await asyncio.sleep(STATUS_PERIOD_S)
            if session.mode is not None:
                try:
                    await ws.send(json.dumps(session.status()))
                except Exception:  # noqa: BLE001
                    return

    tasks = [asyncio.create_task(decode_loop()), asyncio.create_task(status_loop())]
    try:
        async for msg in ws:
            if isinstance(msg, (bytes, bytearray)):
                if c2["mode"] is not None:
                    queue.put_nowait(("c2", bytes(msg)))
                    continue
                if len(msg) < 2:
                    continue
                samples = np.frombuffer(bytes(msg[: len(msg) // 2 * 2]), dtype="<i2").astype(np.int16)
                if queued_s[0] > MAX_BACKLOG_S:
                    session.dropped_s += len(samples) / MODEM_RATE
                    continue
                queued_s[0] += len(samples) / MODEM_RATE
                queue.put_nowait(("audio", samples))
            else:
                try:
                    obj = json.loads(msg)
                except ValueError:
                    continue
                if obj.get("type") == "config":
                    queue.put_nowait(("config", str(obj.get("mode") or "auto")))
                elif obj.get("type") == "codec2":
                    # set the mode before any frame is queued, so frames are never taken for modem audio
                    c2["mode"] = str(obj.get("mode") or "3200")
                    queue.put_nowait(("c2config", c2["mode"]))
    except Exception:  # noqa: BLE001  (connection closed)
        pass
    finally:
        closed.set()
        queue.put_nowait(None)
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await loop.run_in_executor(worker, session.close)
        if c2["dec"] is not None:
            c2["dec"].close()
        worker.shutdown(wait=False)


async def serve(host: str, port: int) -> None:
    import websockets

    async with websockets.serve(handle, host, port, max_size=2 ** 22):
        print(f"[freedv] listening on ws://{host}:{port}", flush=True)
        await asyncio.Future()


def read_wav_mono_8k(path: str) -> np.ndarray:
    import wave

    with wave.open(path, "rb") as w:
        rate, ch, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width != 2:
        raise SystemExit("WAV must be 16-bit PCM")
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64)
    if ch > 1:
        x = x[::ch]
    if rate != MODEM_RATE:
        # windowed-sinc low-pass at 3.6 kHz, then resample by linear interpolation (test helper only)
        fc = 3600.0 / rate
        n = np.arange(-160, 161)
        h = 2 * fc * np.sinc(2 * fc * n) * np.blackman(len(n))
        x = np.convolve(x, h / h.sum(), mode="same")
        t = np.arange(0, len(x) - 1, rate / MODEM_RATE)
        x = np.interp(t, np.arange(len(x)), x)
    return np.clip(np.round(x), -32767, 32767).astype(np.int16)


def decode_file(path: str, mode: str, out: str | None) -> None:
    x = read_wav_mono_8k(path)
    s = Session()
    s.configure(mode)
    speech = []
    rate = None
    sync_blocks = 0
    blocks = 0
    for i in range(0, len(x), 320):
        r = s.process(x[i:i + 320])
        blocks += 1
        sync_blocks += 1 if s.active else 0
        if r:
            if rate is None:
                rate = r[0]
            if r[0] == rate:
                speech.append(r[1])
    st = s.status()
    st.update({"seconds": round(len(x) / MODEM_RATE, 2), "syncFraction": round(sync_blocks / max(1, blocks), 3),
               "speechSeconds": round(sum(len(a) for a in speech) / (rate or 1), 2),
               "callsigns": sorted({c["callsign"] for c in s.new_callsigns})})
    print(json.dumps(st))
    if out and speech:
        import wave

        with wave.open(out, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(rate)
            w.writeframes(np.concatenate(speech).astype("<i2").tobytes())


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="SDRME_SDR FreeDV decoder (classic codec2 modes and RADE)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8767)
    ap.add_argument("--check", action="store_true", help="print which decoder libraries load (JSON) and exit")
    ap.add_argument("--file", help="decode a WAV of USB audio and exit (test)")
    ap.add_argument("--mode", default="auto", help="auto, 700D, 700E, 1600, RADEV1 or RADEV2 (with --file)")
    ap.add_argument("--out", help="with --file: write the decoded speech to this WAV")
    args = ap.parse_args(argv)
    if args.check:
        st = freedv_libs.library_status()
        print(json.dumps(st))
        sys.exit(0 if st["codec2"] or st["rade"] else 1)
    if args.file:
        decode_file(args.file, args.mode, args.out)
        return
    lower_process_priority()
    try:
        asyncio.run(serve(args.host, args.port))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
