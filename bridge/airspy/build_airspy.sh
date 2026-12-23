#!/usr/bin/env bash
# Builds the Airspy USB libraries SDRME_SDR loads from bridge/airspy/ (see README.md there).
#
# Changelog (UTC):
# - 2026-12-22T21:30:00Z: Created. libairspyhf (HF+ / HF+ Discovery) and libairspy (R2 / Mini).
#     --win64   (default) cross-compile airspyhf.dll and airspy.dll for Windows x64 with MinGW-w64 -> win64/
#               (libusb and winpthreads linked in: needs only Windows' own DLLs; committed)
#     --native  build libairspyhf.so and libairspy.so for this Linux PC -> linux64/ (not committed; CI builds them)
#   Needs: sudo apt install git curl build-essential libusb-1.0-0-dev pkgconf gcc-mingw-w64-x86-64
#
# LICENCE: do not move AIRSPY_COMMIT forward without reading every file header. It is the last libairspy commit before
# 2025-06-11, when upstream limited iqconverter_*.c / .h to "the Airspy ecosystem" and prohibited other redistribution,
# which the GPL-3.0 app cannot ship. check_licence() below stops the build if such text is found.
#
# Usage (repo root):  bash bridge/airspy/build_airspy.sh [--win64|--native]
set -euo pipefail

AIRSPYHF_REPO="https://github.com/airspy/airspyhf.git"
AIRSPYHF_COMMIT="eebf116c4a1dc52a6978a3a1f7968a5fa7f065f9"   # 2026-11-24, libairspyhf 1.8.1
AIRSPY_REPO="https://github.com/airspy/airspyone_host.git"
AIRSPY_COMMIT="bd15be38e91ebaa3e0bebb1e320255bde4ccf059"     # 2025-01-26, libairspy 1.0.12
LIBUSB_VERSION="1.0.27"
LIBUSB_SHA256="ffaa41d741a8a3bee244ac8e54a72ea05bf2879663c098c82fc5757853441575"

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:---win64}"
WORK="${AIRSPY_WORK:-$(mktemp -d)}"
mkdir -p "$WORK"

fetch() {   # fetch <repo> <commit> <dir>
  if [ ! -d "$WORK/$3/.git" ]; then
    git -C "$WORK" init -q "$3"
    git -C "$WORK/$3" fetch -q --depth 1 "$1" "$2"
    git -C "$WORK/$3" checkout -q FETCH_HEAD
  fi
}
check_licence() {   # check_licence <source dir>
  if grep -rniE "airspy ecosystem|strictly prohibited" "$1"; then
    echo "[build_airspy] these files may not be redistributed with SDRME_SDR; use the pinned commit" >&2
    exit 1
  fi
}
echo "[build_airspy] libairspyhf ${AIRSPYHF_COMMIT:0:7} + libairspy ${AIRSPY_COMMIT:0:7} -> ${TARGET} (work dir ${WORK})"
fetch "$AIRSPYHF_REPO" "$AIRSPYHF_COMMIT" airspyhf
fetch "$AIRSPY_REPO" "$AIRSPY_COMMIT" airspyone_host
HF="$WORK/airspyhf/libairspyhf/src"
R2="$WORK/airspyone_host/libairspy/src"
check_licence "$HF"
check_licence "$R2"

case "$TARGET" in
  --win64)
    HOST=x86_64-w64-mingw32
    CC="$HOST-gcc-posix"
    command -v "$CC" >/dev/null || CC="$HOST-gcc"
    USB="$WORK/libusb-$LIBUSB_VERSION"
    if [ ! -f "$USB/libusb/.libs/libusb-1.0.a" ]; then
      curl -sSLf -o "$WORK/libusb.tar.bz2" \
        "https://github.com/libusb/libusb/releases/download/v$LIBUSB_VERSION/libusb-$LIBUSB_VERSION.tar.bz2"
      echo "$LIBUSB_SHA256  $WORK/libusb.tar.bz2" | sha256sum -c -
      tar -xjf "$WORK/libusb.tar.bz2" -C "$WORK"
      (cd "$USB" && ./configure --quiet --host="$HOST" CC="$CC" --disable-shared --enable-static && make -s -j"$(nproc)" -C libusb)
    fi
    FLAGS=(-I"$USB/libusb")
    LIBS=("$USB/libusb/.libs/libusb-1.0.a" -static -static-libgcc -lpthread)
    OUT="$HERE/win64"; PRE=""; EXT=dll; STRIP="$HOST-strip" ;;
  --native)
    CC=gcc
    read -ra FLAGS <<<"$(pkg-config --cflags libusb-1.0) -fPIC -fvisibility=default"
    read -ra LIBS <<<"$(pkg-config --libs libusb-1.0) -lpthread -lm"
    OUT="$HERE/linux64"; PRE=lib; EXT=so; STRIP=strip ;;
  *) echo "usage: $0 [--win64|--native]" >&2; exit 2 ;;
esac

mkdir -p "$OUT"
"$CC" -O2 -shared "${FLAGS[@]}" "$HF/airspyhf.c" "$HF/iqbalancer.c" "${LIBS[@]}" -o "$WORK/airspyhf.$EXT"
"$CC" -O2 -shared "${FLAGS[@]}" "$R2/airspy.c" "$R2/iqconverter_float.c" "$R2/iqconverter_int16.c" "${LIBS[@]}" -o "$WORK/airspy.$EXT"
for n in airspyhf airspy; do "$STRIP" -o "$OUT/$PRE$n.$EXT" "$WORK/$n.$EXT"; done

if [ "$TARGET" = "--win64" ]; then
  for n in airspyhf airspy; do "$HOST-objdump" -p "$OUT/$n.dll" | grep "DLL Name"; done
fi
ls -la "$OUT"
sha256sum "$OUT"/*."$EXT"
