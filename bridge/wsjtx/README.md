# WSJT-X digital mode decoders

Used by `bridge/wsjtx_server.py` (the WSJT-X decoder process, v0.2.81-alpha, ws://127.0.0.1:8768). Receive only.

| File | What | Source | Licence |
|---|---|---|---|
| `win64/libftx.dll` | ft8_lib FT8 / FT4 decoder + `ftx_wrapper.c` (WSJT-style SNR, callsign hash table, DXpedition and contest messages) | https://github.com/kgoba/ft8_lib, commit `9fec6ca39886edbf96f4f5e71edc76da5074e871` | MIT (`LICENSE-ft8_lib.txt`) |
| `ftx_lib.py` | ctypes loader, decode depths, DT correction, test signal synthesis | SDRME_SDR | GPL-3.0-or-later |
| `wsjtx_engines.py` | Mode table, WSJT-X `jt9` / `wsprd` runner and output parsers | SDRME_SDR | GPL-3.0-or-later |
| `wsjtx_udp.py` | WSJT-X UDP protocol (magic `0xADBCCBDA`, schema 2) for GridTracker2 / JTAlert | SDRME_SDR, written from `NetworkMessage.hpp` | GPL-3.0-or-later |

WSJT-X itself (`jt9.exe`, `wsprd.exe`, GPL-3.0) is **not** included. When it is installed (for example
`C:\WSJT\wsjtx\bin`), the server finds it and uses it for JT65, JT9, JT4, Q65, FST4, FST4W and WSPR; a custom path
can be set in the panel's settings. MSK144 is decoded only inside the WSJT-X program, so it is not available here.

The DLL is cross-compiled with MinGW-w64 and linked with `-static` (imports only KERNEL32 and msvcrt). The desktop
installer bundles it into `sdrme-bridge\_internal\wsjtx\`.

## Rebuilding

```bash
bash bridge/wsjtx/build_ftx_lib.sh            # = --win64, writes bridge/wsjtx/win64/libftx.dll
bash bridge/wsjtx/build_ftx_lib.sh --native   # writes bridge/wsjtx/linux64/libftx.so (git-ignored)
```

The library search order is `SDRME_FTX_LIB_DIR`, the frozen bundle's `wsjtx/`, then `bridge/wsjtx/<platform>/`.

## Checks

```bash
python bridge/wsjtx_server.py --check                      # engines, libftx, WSJT-X path, clock
python bridge/wsjtx_server.py --file x.wav --mode FT8      # decode a 12 kHz WAV
python bridge/wsjtx_server.py --udp-test                   # send Heartbeat/Status/Decode to 127.0.0.1:2237
npm run test:wsjtx
```
