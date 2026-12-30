#!/usr/bin/env python3
"""
SDRME_SDR DRM (Digital Radio Mondiale) decoder process: DRM30 stations on long, medium and short wave.

Runs next to the radio bridge, never inside it (like freedv_server.py), so decoding cannot disturb the receiver audio.
The web app sends the 20 kHz wide signal around the tuned frequency; this process answers with the station's stereo
sound, its name, text messages and the signal quality. The decoder is the Dream project's receiver (bridge/drm/).

Run by the local server (server.ts: POST /api/drm/start) as:
    python bridge/drm_server.py --host 127.0.0.1 --port 8769
(the desktop app runs `sdrme-bridge.exe drm-server --port 8769`). Other commands (PowerShell, repo folder):
    python bridge/drm_server.py --check                        # are the libraries found and loadable? (JSON)
    python bridge/drm_server.py --file rx.wav --out sound.wav  # decode a 48 kHz WAV, signal around 10 kHz (test)

WebSocket protocol (ws://127.0.0.1:8769, one receiver at a time):
    client -> server  binary int16 LE mono 48000 Hz, the tuned frequency at 10 kHz, any block length
    client -> server  text   {"type":"restart"} after tuning, {"type":"service","index":n} another programme
    server -> client  binary uint32 LE sample rate + uint32 LE channels + int16 LE interleaved sound
    server -> client  text   {"type":"hello", libs} on connect, {"type":"status", libs, ...} twice a second,
                             {"type":"error","error","busy"} when the decoder cannot be used

Requirements: numpy, websockets (bridge/requirements.txt) and libsdrmedrm in bridge/drm/<platform>/.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "drm"))

import numpy as np  # noqa: E402

import drm_lib  # noqa: E402

RATE = drm_lib.RATE
SOUND_PERIOD_S = 0.05
STATUS_PERIOD_S = 0.5
AAC_CHECK_S = 2.0           # how often a missing AAC library is looked for
MAX_BACKLOG_S = 2.0         # waiting signal beyond this is dropped (the decoder fell behind)
ALLOWED_ORIGIN_HOSTS = ("localhost", "127.0.0.1", "::1")


def lower_process_priority() -> None:
    """Below normal priority: the bridge and the browser's audio always win."""
    try:
        if sys.platform == "win32":
            import ctypes

            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
        else:
            os.nice(10)
    except Exception:  # noqa: BLE001
        pass


def origin_allowed(origin: str | None) -> bool:
    if not origin:
        return True  # not a browser (tests, tools)
    from urllib.parse import urlparse

    try:
        return (urlparse(origin).hostname or "") in ALLOWED_ORIGIN_HOSTS
    except ValueError:
        return False


def libs() -> dict:
    return {"aac": bool(drm_lib.aac_path), "aacError": drm_lib.aac_error}


async def handle(ws) -> None:
    headers = getattr(getattr(ws, "request", None), "headers", None) or getattr(ws, "request_headers", {}) or {}
    if not origin_allowed(headers.get("Origin")):
        await ws.close(code=1008, reason="origin not allowed")
        return
    try:
        rx = drm_lib.DrmReceiver()
    except RuntimeError as e:
        busy = str(e) == "busy"
        text = "Another receiver is already decoding DRM. Only one can at a time." if busy else str(e)
        await ws.send(json.dumps({"type": "error", "error": text, "busy": busy}))
        await ws.close()
        return
    dropped = 0.0

    async def output():
        next_status = next_aac = 0.0
        while True:
            sound = rx.pull()
            if len(sound):
                await ws.send(struct.pack("<II", RATE, 2) + sound.astype("<i2").tobytes())
            now = time.monotonic()
            if not drm_lib.aac_path and now >= next_aac:
                next_aac = now + AAC_CHECK_S
                if drm_lib.load_aac():
                    print(f"[drm] AAC library: {drm_lib.aac_path}", flush=True)
                    rx.restart()    # picks the decoder for the running station again
            if now >= next_status:
                next_status = now + STATUS_PERIOD_S
                await ws.send(json.dumps({"type": "status", **libs(), "droppedS": round(dropped, 1), **rx.status()}))
            await asyncio.sleep(SOUND_PERIOD_S)

    task = None
    try:
        await ws.send(json.dumps({"type": "hello", **libs()}))
        task = asyncio.create_task(output())
        async for msg in ws:
            if isinstance(msg, (bytes, bytearray)):
                x = np.frombuffer(bytes(msg[: len(msg) // 2 * 2]), dtype="<i2")
                if rx.push(x[:0]) > MAX_BACKLOG_S * RATE:
                    dropped += len(x) / RATE
                else:
                    rx.push(x)
                continue
            try:
                obj = json.loads(msg)
                if obj.get("type") == "restart":
                    rx.restart()
                elif obj.get("type") == "service":
                    rx.select(int(obj.get("index")))
            except (ValueError, TypeError, AttributeError):
                continue
    except Exception:  # noqa: BLE001  (connection closed)
        pass
    finally:
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        rx.close()


async def serve(host: str, port: int) -> None:
    import websockets

    async with websockets.serve(handle, host, port, max_size=2 ** 22):
        print(f"[drm] listening on ws://{host}:{port}", flush=True)
        await asyncio.Future()


def decode_file(path: str, out: str | None) -> dict:
    import wave

    with wave.open(path, "rb") as w:
        if w.getsampwidth() != 2 or w.getframerate() != RATE:
            raise SystemExit("The WAV must be 16-bit, 48000 Hz")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")[:: w.getnchannels()]
    drm_lib.load_aac()
    rx = drm_lib.DrmReceiver()
    sound, best = [], {}
    t0 = time.process_time()
    for i in range(0, len(x), RATE // 10):
        rx.push(x[i:i + RATE // 10])
        while rx.push(x[:0]) > RATE // 2:
            time.sleep(0.002)
        sound.append(rx.pull())
        st = rx.status()
        if "error" in st:
            raise SystemExit(st["error"])
        if any(s.get("label") for s in st.get("services", [])):
            # keep the text, it is not in every status
            texts = {s["index"]: s.get("text") for s in best.get("services", [])}
            best = st
            for s in st["services"]:
                s["text"] = s.get("text") or texts.get(s["index"]) or ""
    time.sleep(0.5)
    sound.append(rx.pull())
    rx.close()
    pcm = np.concatenate(sound)
    if out:
        with wave.open(out, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm.astype("<i2").tobytes())
    return {**best, **libs(), "seconds": round(len(x) / RATE, 1), "soundSeconds": round(len(pcm) / 2 / RATE, 1),
            "soundRms": round(float(np.sqrt(np.mean(pcm.astype(np.float64) ** 2))) if len(pcm) else 0.0, 1),
            "cpuPct": round(100 * (time.process_time() - t0) * RATE / max(1, len(x)), 1)}


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="SDRME_SDR DRM (Digital Radio Mondiale) decoder")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8769)
    ap.add_argument("--check", action="store_true", help="print which libraries load (JSON) and exit")
    ap.add_argument("--file", help="decode a 48 kHz WAV with the signal around 10 kHz and exit (test)")
    ap.add_argument("--out", help="with --file: write the station's sound to this WAV")
    args = ap.parse_args(argv)
    if args.check:
        st = drm_lib.library_status()
        print(json.dumps(st))
        sys.exit(0 if st["drm"] else 1)
    if args.file:
        print(json.dumps(decode_file(args.file, args.out), ensure_ascii=True))
        return
    lower_process_priority()
    if drm_lib.load() is None:
        sys.exit(f"[drm] {drm_lib.library_status()['drmError']}")
    drm_lib.load_aac()
    try:
        asyncio.run(serve(args.host, args.port))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
