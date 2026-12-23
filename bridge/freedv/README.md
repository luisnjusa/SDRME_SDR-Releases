# FreeDV decoder libraries

Used by `bridge/freedv_server.py` (the FreeDV decoder process, v0.2.65-alpha) through `bridge/freedv/freedv_libs.py` (ctypes).

| File | What | Source | Licence |
|---|---|---|---|
| `win64/libcodec2.dll` | codec2 1.2.0: FreeDV 700D, 700E, 1600 modems, Codec 2 speech, reliable text | https://github.com/drowe67/codec2, commit `06d4c11e699b0351765f10398abb4f663a984f36` (tag 1.2.0) | LGPL-2.1 (`LICENSE-codec2.txt`) |
| `win64/librade.dll` | rade_c: FreeDV RADE V1 / V2 receiver and transmitter, FARGAN vocoder | https://github.com/freedv/rade_c, commit `28d4483acf7e4926a198b55d4efe1727d1b8dec5` (API 2.5) | BSD-2-Clause (`LICENSE-rade.txt`) |
| (inside `librade.dll`) | Opus 1.6.1 (FARGAN / LPCNet DSP code) | https://downloads.xiph.org/releases/opus/opus-1.6.1.tar.gz, sha256 `6ffcb593207be92584df15b32466ed64bbec99109f007c82205f0194572411a1` | BSD-3-Clause (`LICENSE-opus.txt`) |
| `rade_text.py` | RADE V1 end-of-over and V2 streamed callsign (LDPC 112,56 + CRC-8), Python port | freedv-gui `src/rade_text.cpp` / freedv-backend | BSD-2-Clause (`LICENSE-rade-text.txt`) |

The Windows DLLs are cross-compiled with MinGW-w64 and linked with `-static`, so they need no other DLL (they import only KERNEL32, msvcrt and ADVAPI32). The desktop installer bundles them into `sdrme-bridge\_internal\freedv\`.

## Rebuilding

```bash
# Windows DLLs (from Linux with mingw-w64, cmake, git, curl):
bash bridge/freedv/build_freedv_libs.sh            # = --win64, writes bridge/freedv/win64/
# This machine (Linux / macOS, for running from source there):
bash bridge/freedv/build_freedv_libs.sh --native   # writes bridge/freedv/linux64/ or macos/ (git-ignored)
```

rade_c's build downloads the Opus tarball; set `OPUS_TARBALL=/path/opus-1.6.1.tar.gz` to build offline. `FREEDV_WORK` sets the work folder. The library search order is `SDRME_FREEDV_LIB_DIR`, the frozen bundle's `freedv/`, then `bridge/freedv/<platform>/`.

LGPL note: codec2 is loaded as a separate DLL, so it can be replaced with your own build of the same API.
