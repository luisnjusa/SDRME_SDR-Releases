#!/usr/bin/env bash
# Rebuilds the HD Radio decoder library (nrsc5) that SDRME_SDR ships in bridge/nrsc5/.
#
# Changelog (UTC):
# - 2026-12-11T06:00:00Z: Created (v0.2.42-alpha). Builds nrsc5 at the pinned commit below.
#     --win64   (default) cross-compile libnrsc5.dll for Windows x64 with MinGW-w64 -> bridge/nrsc5/win64/
#               (static FFTW / libusb / rtl-sdr / faad2 inside: the DLL needs only Windows' own DLLs)
#     --native  build libnrsc5.so for this Linux PC -> bridge/nrsc5/linux64/ (not committed)
#   Runs on Ubuntu / Debian / WSL (the .github/workflows/nrsc5-library.yml workflow runs it on GitHub too).
#   Needs: sudo apt install git cmake autoconf automake libtool pkgconf texinfo mingw-w64
#          (--native also: libfftw3-dev librtlsdr-dev libao-dev libusb-1.0-0-dev)
#
# Usage (repo root):  bash bridge/nrsc5/build_nrsc5.sh [--win64|--native]
set -euo pipefail

NRSC5_REPO="https://github.com/theori-io/nrsc5.git"
NRSC5_COMMIT="33f891201616a7c2d85a51c1beef651d475b5381"   # master, 2026-11-30 (version string "33f8912")

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:---win64}"
WORK="${NRSC5_WORK:-$(mktemp -d)}"

echo "[build_nrsc5] nrsc5 ${NRSC5_COMMIT} -> ${TARGET} (work dir ${WORK})"
git -C "$WORK" init -q nrsc5
git -C "$WORK/nrsc5" fetch -q --depth 1 "$NRSC5_REPO" "$NRSC5_COMMIT"
git -C "$WORK/nrsc5" checkout -q FETCH_HEAD
cd "$WORK/nrsc5"

case "$TARGET" in
  --win64)
    support/win-cross-compile 64 --cmake-args="-DUSE_SSE=ON" -j"$(nproc)"
    mkdir -p "$HERE/win64"
    x86_64-w64-mingw32-strip -o "$HERE/win64/libnrsc5.dll" build-win64/bin/libnrsc5.dll
    OUT="$HERE/win64/libnrsc5.dll"
    ;;
  --native)
    mkdir -p build-native && cd build-native
    cmake -DUSE_SSE=ON .. && make -j"$(nproc)"
    mkdir -p "$HERE/linux64"
    cp src/libnrsc5.so "$HERE/linux64/libnrsc5.so"
    OUT="$HERE/linux64/libnrsc5.so"
    cd ..
    ;;
  *)
    echo "usage: $0 [--win64|--native]" >&2
    exit 2
    ;;
esac

# The Python wrapper must come from the same commit as the library (its structs mirror nrsc5.h)
cp support/nrsc5.py "$HERE/nrsc5.py"
cp LICENSE "$HERE/LICENSE-nrsc5.txt"
echo "[build_nrsc5] OK: $OUT"
sha256sum "$OUT"
