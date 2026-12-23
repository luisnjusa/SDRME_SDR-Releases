#!/usr/bin/env bash
# Builds libftx, the FT8 / FT4 decoder library SDRME_SDR loads from bridge/wsjtx/ (see README.md there).
#
# Changelog (UTC):
# - 2026-12-17T01:00:00Z: Created (v0.2.81-alpha, WSJT-X style digital modes).
#     ft8_lib (MIT, kgoba/ft8_lib, pinned commit) + ftx_wrapper.c (this folder) -> one shared library, no other deps.
#     --win64   (default) cross-compile libftx.dll for Windows x64 with MinGW-w64 -> bridge/wsjtx/win64/ (-static)
#     --native  build libftx.so for this Linux PC -> bridge/wsjtx/linux64/ (not committed; the Linux build runs this)
#   Needs: sudo apt install git build-essential mingw-w64
#
# Usage (repo root):  bash bridge/wsjtx/build_ftx_lib.sh [--win64|--native]
set -euo pipefail

FT8LIB_REPO="https://github.com/kgoba/ft8_lib.git"
FT8LIB_COMMIT="9fec6ca39886edbf96f4f5e71edc76da5074e871"   # master 2025-08-24

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:---win64}"
WORK="${FTX_WORK:-$(mktemp -d)}"
mkdir -p "$WORK"

if [ ! -d "$WORK/ft8_lib/.git" ]; then
  git -C "$WORK" init -q ft8_lib
  git -C "$WORK/ft8_lib" fetch -q --depth 1 "$FT8LIB_REPO" "$FT8LIB_COMMIT"
  git -C "$WORK/ft8_lib" checkout -q FETCH_HEAD
fi
SRC="$WORK/ft8_lib"
FILES=("$HERE/ftx_wrapper.c" "$SRC"/ft8/*.c "$SRC"/fft/*.c "$SRC/common/monitor.c")
CFLAGS=(-O3 -std=gnu11 -DHAVE_STPCPY "-DLOG_PRINTF(...)=((void)0)" -I"$SRC" -fvisibility=hidden)

case "$TARGET" in
  --win64)
    OUT="$HERE/win64"; mkdir -p "$OUT"
    x86_64-w64-mingw32-gcc "${CFLAGS[@]}" -shared -static -static-libgcc -o "$OUT/libftx.dll" "${FILES[@]}" -lm
    x86_64-w64-mingw32-strip "$OUT/libftx.dll"
    echo "imports:"; x86_64-w64-mingw32-objdump -p "$OUT/libftx.dll" | grep "DLL Name" || true
    ;;
  --native)
    OUT="$HERE/linux64"; mkdir -p "$OUT"
    gcc "${CFLAGS[@]}" -fPIC -shared -o "$OUT/libftx.so" "${FILES[@]}" -lm
    strip "$OUT/libftx.so"
    ;;
  *)
    echo "usage: $0 [--win64|--native]" >&2; exit 2 ;;
esac
cp "$SRC/LICENSE" "$HERE/LICENSE-ft8_lib.txt"
ls -la "$OUT"
echo "[build_ftx_lib] done -> $OUT"
