#!/usr/bin/env bash
# Builds the two FreeDV decoder libraries SDRME_SDR loads from bridge/freedv/ (see README.md there).
#
# Changelog (UTC):
# - 2026-12-15T23:00:00Z: Created (v0.2.65-alpha, FreeDV decoder).
#     libcodec2  (LGPL-2.1, drowe67/codec2 tag 1.2.0, the version freedv-gui ships): classic FreeDV 700D / 700E / 1600
#     librade    (BSD-2-Clause, freedv/rade_c, pinned to the commit freedv-backend uses): RADE V1 / V2 (+ Opus 1.6.1,
#                BSD, linked in privately for the FARGAN vocoder)
#     --win64   (default) cross-compile libcodec2.dll + librade.dll for Windows x64 with MinGW-w64 -> bridge/freedv/win64/
#               (-static: libgcc / libssp / winpthread inside, so the DLLs need only Windows' own DLLs)
#     --native  build libcodec2.so + librade.so for this Linux PC -> bridge/freedv/linux64/ (not committed)
#   Runs on Ubuntu / Debian / WSL (.github/workflows/freedv-libraries.yml runs it on GitHub).
#   Needs: sudo apt install git cmake build-essential mingw-w64 curl
#   Opus: downloaded from downloads.xiph.org (sha256 checked by rade_c) unless OPUS_TARBALL=/path/opus-1.6.1.tar.gz.
#
# Usage (repo root):  bash bridge/freedv/build_freedv_libs.sh [--win64|--native]
set -euo pipefail

CODEC2_REPO="https://github.com/drowe67/codec2.git"
CODEC2_COMMIT="06d4c11e699b0351765f10398abb4f663a984f36"   # tag 1.2.0
RADE_REPO="https://github.com/freedv/rade_c.git"
RADE_COMMIT="28d4483acf7e4926a198b55d4efe1727d1b8dec5"     # main 2026-12-14 (API 2.5), = freedv-backend's RADE_C_GIT_TAG
OPUS_SHA256="6ffcb593207be92584df15b32466ed64bbec99109f007c82205f0194572411a1"   # opus-1.6.1.tar.gz

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:---win64}"
WORK="${FREEDV_WORK:-$(mktemp -d)}"
mkdir -p "$WORK"
JOBS="$(nproc 2>/dev/null || echo 2)"

fetch() {   # fetch <repo> <commit> <dir>
  if [ ! -d "$WORK/$3/.git" ]; then
    git -C "$WORK" init -q "$3"
    git -C "$WORK/$3" fetch -q --depth 1 "$1" "$2"
    git -C "$WORK/$3" checkout -q FETCH_HEAD
  fi
}

echo "[build_freedv_libs] codec2 ${CODEC2_COMMIT:0:7} + rade_c ${RADE_COMMIT:0:7} -> ${TARGET} (work dir ${WORK})"
fetch "$CODEC2_REPO" "$CODEC2_COMMIT" codec2
fetch "$RADE_REPO" "$RADE_COMMIT" rade_c

OPUS_ARGS=()
if [ -n "${OPUS_TARBALL:-}" ]; then
  echo "${OPUS_SHA256}  ${OPUS_TARBALL}" | sha256sum -c -
  OPUS_ARGS=("-DOPUS_URL=$(readlink -f "$OPUS_TARBALL")" "-DOPUS_URL_HASH=SHA256=${OPUS_SHA256}")
fi

case "$TARGET" in
  --win64)
    TC="$WORK/rade_c/cmake/toolchain-mingw64.cmake"
    STATIC=(-DCMAKE_SHARED_LINKER_FLAGS="-static" -DCMAKE_EXE_LINKER_FLAGS="-static")
    OUT="$HERE/win64"; EXT=dll; STRIP=x86_64-w64-mingw32-strip
    CODEC2_LIB=src/libcodec2.dll; RADE_LIB=src/librade.dll
    rm -rf "$WORK/codec2/build-win64" "$WORK/rade_c/build-win64"
    cmake -S "$WORK/codec2" -B "$WORK/codec2/build-win64" -DCMAKE_TOOLCHAIN_FILE="$TC" -DCMAKE_BUILD_TYPE=Release \
      -DUNITTEST=OFF "${STATIC[@]}"
    cmake --build "$WORK/codec2/build-win64" --target codec2 -j"$JOBS"
    cmake -S "$WORK/rade_c" -B "$WORK/rade_c/build-win64" -DCMAKE_TOOLCHAIN_FILE="$TC" -DCMAKE_BUILD_TYPE=Release \
      "${STATIC[@]}" "${OPUS_ARGS[@]}"
    cmake --build "$WORK/rade_c/build-win64" --target rade -j"$JOBS"
    B=build-win64
    ;;
  --native)
    OUT="$HERE/linux64"; EXT=so; STRIP=strip
    CODEC2_LIB=src/libcodec2.so; RADE_LIB=src/librade.so
    cmake -S "$WORK/codec2" -B "$WORK/codec2/build-native" -DCMAKE_BUILD_TYPE=Release -DUNITTEST=OFF
    cmake --build "$WORK/codec2/build-native" --target codec2 -j"$JOBS"
    cmake -S "$WORK/rade_c" -B "$WORK/rade_c/build-native" -DCMAKE_BUILD_TYPE=Release "${OPUS_ARGS[@]}"
    cmake --build "$WORK/rade_c/build-native" --target rade -j"$JOBS"
    B=build-native
    ;;
  *)
    echo "usage: $0 [--win64|--native]" >&2; exit 2 ;;
esac

mkdir -p "$OUT"
"$STRIP" -o "$OUT/libcodec2.$EXT" "$(readlink -f "$WORK/codec2/$B/$CODEC2_LIB")"
"$STRIP" -o "$OUT/librade.$EXT" "$(readlink -f "$WORK/rade_c/$B/$RADE_LIB")"
cp "$WORK/codec2/COPYING" "$HERE/LICENSE-codec2.txt"
cp "$WORK/rade_c/LICENSE" "$HERE/LICENSE-rade.txt"
OPUS_COPYING="$(find "$WORK/rade_c/$B" -maxdepth 6 -name COPYING -path '*opus*' | head -n 1)"
[ -n "$OPUS_COPYING" ] && cp "$OPUS_COPYING" "$HERE/LICENSE-opus.txt"
ls -la "$OUT"
if [ "$TARGET" = "--win64" ]; then
  for f in "$OUT"/*.dll; do
    echo "$f imports:"; x86_64-w64-mingw32-objdump -p "$f" | grep "DLL Name" || true
  done
fi
echo "[build_freedv_libs] done -> $OUT"
