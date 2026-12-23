#!/usr/bin/env bash
# Builds the SoapyRemote client library SDRME_SDR loads from bridge/soapysdr/ (see README.md there).
#
# Changelog (UTC):
# - 2026-12-22T03:00:00Z: Created (SoapyRemote in the installers). SoapySDR 0.8.1 + SoapyRemote 0.5.4, both BSL-1.0,
#   in one library: the SoapySDR C API with the "remote" driver linked in and no plugin loading.
#     --win64   (default) cross-compile libsoapyremote.dll for Windows x64 with MinGW-w64 -> bridge/soapysdr/win64/
#               (-static: needs only Windows' own DLLs; committed)
#     --native  build libsoapyremote.so for this Linux PC -> bridge/soapysdr/linux64/ (not committed; CI builds it)
#   Needs: sudo apt install git cmake build-essential g++-mingw-w64-x86-64
#
# Usage (repo root):  bash bridge/soapysdr/build_soapy_remote.sh [--win64|--native]
set -euo pipefail

SOAPYSDR_REPO="https://github.com/pothosware/SoapySDR.git"
SOAPYSDR_COMMIT="1cf5a539a21414ff509ff7d0eedfc5fa8edb90c6"      # tag soapy-sdr-0.8.1
SOAPYREMOTE_REPO="https://github.com/pothosware/SoapyRemote.git"
SOAPYREMOTE_COMMIT="bd10a2e4a916bf66f0faa36dca7f043d4268138c"   # tag soapy-remote-0.5.4

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:---win64}"
WORK="${SOAPY_WORK:-$(mktemp -d)}"
mkdir -p "$WORK"

fetch() {   # fetch <repo> <commit> <dir>
  if [ ! -d "$WORK/$3/.git" ]; then
    git -C "$WORK" init -q "$3"
    git -C "$WORK/$3" fetch -q --depth 1 "$1" "$2"
    git -C "$WORK/$3" checkout -q FETCH_HEAD
  fi
}
echo "[build_soapy_remote] SoapySDR ${SOAPYSDR_COMMIT:0:7} + SoapyRemote ${SOAPYREMOTE_COMMIT:0:7} -> ${TARGET} (work dir ${WORK})"
fetch "$SOAPYSDR_REPO" "$SOAPYSDR_COMMIT" SoapySDR
fetch "$SOAPYREMOTE_REPO" "$SOAPYREMOTE_COMMIT" SoapyRemote

ARGS=(-DCMAKE_BUILD_TYPE=Release -DSOAPYSDR_SRC="$WORK/SoapySDR" -DSOAPYREMOTE_SRC="$WORK/SoapyRemote")
case "$TARGET" in
  --win64)
    CXX=x86_64-w64-mingw32-g++-posix
    command -v "$CXX" >/dev/null || CXX=x86_64-w64-mingw32-g++
    ARGS+=(-DCMAKE_SYSTEM_NAME=Windows -DCMAKE_CXX_COMPILER="$CXX")
    OUT="$HERE/win64"; EXT=dll; STRIP=x86_64-w64-mingw32-strip ;;
  --native)
    OUT="$HERE/linux64"; EXT=so; STRIP=strip ;;
  *) echo "usage: $0 [--win64|--native]" >&2; exit 2 ;;
esac
BUILD="$WORK/build$TARGET"
cmake -S "$HERE/src" -B "$BUILD" "${ARGS[@]}"
cmake --build "$BUILD" -j"$(nproc 2>/dev/null || echo 2)"

mkdir -p "$OUT"
"$STRIP" -o "$OUT/libsoapyremote.$EXT" "$BUILD/libsoapyremote.$EXT"
cp "$WORK/SoapySDR/LICENSE_1_0.txt" "$HERE/LICENSE-soapysdr.txt"
if [ "$TARGET" = "--win64" ]; then
  x86_64-w64-mingw32-objdump -p "$OUT/libsoapyremote.dll" | grep "DLL Name"
fi
ls -la "$OUT"
sha256sum "$OUT/libsoapyremote.$EXT"
