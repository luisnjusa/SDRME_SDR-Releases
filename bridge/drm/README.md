# DRM decoder library

Used by `bridge/drm_server.py` (the DRM decoder process) through `bridge/drm/drm_lib.py` (ctypes). DRM (Digital Radio Mondiale) is digital broadcasting on long, medium and short wave.

| File | What | Source | Licence |
|---|---|---|---|
| `win64/libsdrmedrm.dll` | The receiver of the Dream project, without a window, behind a small C interface (`src/drm_api.cpp`) | https://github.com/Drm-tools/dream, commit `17871660bf17cb3ff9c1f00a12454e85800e98cf` | GPL-2.0-or-later (`LICENSE-dream.txt`) |
| (inside it) | FFTW 3.3.10 | https://www.fftw.org | GPL-2.0-or-later (`LICENSE-fftw.txt`) |
| `src/` | Our part: sound queues, loader of the AAC library, C interface | this folder | GPL-3.0-or-later |

`build_drm_lib.sh` downloads these exact versions, applies our changes and builds the library. Its first lines list the changes.

## Not included

- **AAC and xHE-AAC**, the sound formats of DRM. They are covered by patents. The library loads the user's own `libfdk-aac` from `bridge/aac_codec/bin/` (or `SDRME_AAC_CODEC_DIR`), which `bridge/aac_codec/build_aac_codec.py --download` builds from the published source code. Do not share the built library together with this program. Without it, station names, texts and signal quality still work.
- **Journaline**, the news text service. The decoder that Dream uses for it is free for non-commercial use only, which does not fit the GPL.

## Rebuilding

```bash
# Windows DLL (from Linux with g++-mingw-w64-x86-64-posix, cmake, git, curl):
bash bridge/drm/build_drm_lib.sh            # = --win64, writes bridge/drm/win64/
# This Linux PC (for running from source there):
bash bridge/drm/build_drm_lib.sh --native   # writes bridge/drm/linux64/ (git-ignored)
```

`DRM_WORK` keeps the downloads and object files in a folder of your choice. Test: `python bridge/drm_server.py --check`, then `python bridge/drm_server.py --file rx.wav --out sound.wav` with a 48 kHz WAV that has the DRM signal around 10 kHz.
