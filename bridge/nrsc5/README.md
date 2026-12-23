<!--
Changelog (UTC):
- 2026-12-11T06:00:00Z: Created (v0.2.42-alpha)
-->
# nrsc5: the HD Radio decoder inside SDRME_SDR

SDRME_SDR decodes HD Radio (NRSC-5 / IBOC) with **nrsc5** (https://github.com/theori-io/nrsc5), an open-source
decoder. The bridge (`bridge/hd_radio.py`) loads the library with `ctypes` and feeds it the FM station's signal.

| File | What it is |
|---|---|
| `win64/libnrsc5.dll` | nrsc5 for Windows x64, ready to use. Self-contained: FFTW 3.3.10, libusb 1.0.27, rtl-sdr 2.0.2 and faad2 2.11.2 (with nrsc5's HDC patch) are linked in statically, so it needs only Windows' own DLLs (KERNEL32, msvcrt, WS2_32). |
| `nrsc5.py` | nrsc5's own Python wrapper (`support/nrsc5.py`), unchanged. It must match the library's commit. |
| `LICENSE-nrsc5.txt` | nrsc5's licence, GPL-3.0-or-later. |
| `build_nrsc5.sh` | Rebuilds the library from source (Ubuntu / Debian / WSL, or the *nrsc5 library* GitHub workflow). |

**Version:** nrsc5 commit `33f891201616a7c2d85a51c1beef651d475b5381` (2026-11-30, reports itself as `33f8912`).
Built 2026-12-11 with `build_nrsc5.sh --win64` (MinGW-w64 GCC 13, `-DUSE_SSE=ON`), then stripped.
SHA-256 of `win64/libnrsc5.dll`: `fb16f9d3a360bd22c4b2a9149b25f16cfc93cf45abbcb07959bf12502f9ee81a`.

**Source code (GPL):** the exact sources are nrsc5 at the commit above plus the dependency versions listed in its
`CMakeLists.txt` (FFTW from fftw.org, libusb, rtl-sdr from osmocom, faad2 from knik0). `build_nrsc5.sh` fetches them
and rebuilds the same library.

**Linux / macOS:** run `bash bridge/nrsc5/build_nrsc5.sh --native` (writes `linux64/libnrsc5.so`, not committed), or
install nrsc5 system-wide (`make install`): the bridge also finds a system `libnrsc5`. `SDRME_NRSC5_DIR` points the
bridge at any other folder.

## Licensing, in plain words
- nrsc5 is GPL-3.0. Using it yourself is fine. If you give the app (or the installer) to someone else, the GPL asks
  that they can get nrsc5's source code too: point them to the nrsc5 repository and the commit above, and keep
  `LICENSE-nrsc5.txt` with it (the installer does).
- HD Radio's audio codec (HDC) is patented and owned by Xperi. nrsc5's HDC decoder was written by reverse engineering,
  without a licence from Xperi. Personal, non-commercial listening is how nrsc5 is normally used; selling or
  distributing an HD Radio receiver commercially would need a licence. Keep that in mind before sharing installers
  widely.
