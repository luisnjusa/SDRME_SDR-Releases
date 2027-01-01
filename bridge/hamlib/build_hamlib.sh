#!/usr/bin/env bash
# Gets Hamlib's rigctld program for Follow my radio (bridge/radio_link.py; see README.md there).
#   --win64   (default) the files of the official Windows x64 release -> win64/ (committed)
#   --native  builds rigctld for this Linux PC from the official source -> linux64/ (not committed; CI builds it)
#             Needs: sudo apt install curl build-essential
# Both downloads are checked against the SHA-256 below.
# Usage (repo root):  bash bridge/hamlib/build_hamlib.sh [--win64|--native]
set -euo pipefail

VERSION="4.7.2"
SOURCE_SHA256="ae1fcf2dbc80ea0786ea8f047b09399c3f7737d1930442f61a031708ed33e88f"
WIN64_SHA256="8553bc6c5c6032e8debf99c017e98f58fed7e07e7c25d04815dc3e8bbe3304c7"
URL="https://github.com/Hamlib/Hamlib/releases/download/$VERSION"

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

fetch() {   # fetch <file> <sha256>
  curl -sSLf --retry 3 -o "$WORK/$1" "$URL/$1"
  echo "$2  $WORK/$1" | sha256sum -c -
}

case "${1:---win64}" in
  --win64)
    fetch "hamlib-w64-$VERSION.zip" "$WIN64_SHA256"
    mkdir -p "$HERE/win64"
    unzip -q -o -j "$WORK/hamlib-w64-$VERSION.zip" -d "$HERE/win64" \
      "*/bin/rigctld.exe" "*/bin/libhamlib-4.dll" "*/bin/libusb-1.0.dll" "*/bin/libgcc_s_seh-1.dll" "*/bin/libwinpthread-1.dll"
    ls -la "$HERE/win64" ;;
  --native)
    fetch "hamlib-$VERSION.tar.gz" "$SOURCE_SHA256"
    tar -xzf "$WORK/hamlib-$VERSION.tar.gz" -C "$WORK"
    cd "$WORK/hamlib-$VERSION"
    # One file without libusb: only a few receivers on a special USB chip need that
    ./configure --quiet --disable-shared --enable-static --without-readline --without-libusb --without-cxx-binding --disable-winradio
    for part in lib security src; do make -s -j"$(nproc)" -C "$part"; done
    make -s -j"$(nproc)" -C tests rigctld
    mkdir -p "$HERE/linux64"
    strip -o "$HERE/linux64/rigctld" tests/rigctld
    "$HERE/linux64/rigctld" -V
    ls -la "$HERE/linux64" ;;
  *) echo "usage: $0 [--win64|--native]" >&2; exit 2 ;;
esac
