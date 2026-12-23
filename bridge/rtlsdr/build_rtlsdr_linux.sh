#!/usr/bin/env bash
# Builds the RTL-SDR Blog driver library (librtlsdr.so, V3 + V4) for Linux x64 into bridge/rtlsdr/linux64/.
#
# Changelog (UTC):
# - 2026-12-16T21:30:00Z: Created (v0.2.80-alpha, Linux desktop build). The Linux counterpart of fetch_rtlsdr_dll.py:
#   the RTL-SDR Blog project publishes Windows DLLs only, so Linux builds it from source at the pinned commit below.
#   Built with DETACH_KERNEL_DRIVER=ON, so the DVB-T TV driver (dvb_usb_rtl28xxu) does not have to be blacklisted.
#   Also copies the project's udev rule (rtl-sdr.rules), which lets a normal user open the dongle.
#   Used by .github/workflows/desktop-build.yml (linux job) and by developers running `npm run dev` on Linux.
#   Needs: sudo apt install git cmake build-essential pkgconf libusb-1.0-0-dev
#
# Usage (repo root):  bash bridge/rtlsdr/build_rtlsdr_linux.sh
set -euo pipefail

RTLSDR_REPO="https://github.com/rtlsdrblog/rtl-sdr-blog.git"
RTLSDR_COMMIT="81c394da3c97542734d16899d8b34c2fb62d76ba"   # master, 2026-12-09

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${RTLSDR_WORK:-$(mktemp -d)}"
OUT_DIR="$HERE/linux64"

echo "[build_rtlsdr] rtl-sdr-blog ${RTLSDR_COMMIT} (work dir ${WORK})"
git -C "$WORK" init -q rtl-sdr-blog
git -C "$WORK/rtl-sdr-blog" fetch -q --depth 1 "$RTLSDR_REPO" "$RTLSDR_COMMIT"
git -C "$WORK/rtl-sdr-blog" checkout -q FETCH_HEAD
cd "$WORK/rtl-sdr-blog"

cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DDETACH_KERNEL_DRIVER=ON -DINSTALL_UDEV_RULES=OFF
cmake --build build --target rtlsdr -j"$(nproc)"

mkdir -p "$OUT_DIR"
lib="$(find build/src -maxdepth 1 -name 'librtlsdr.so.*' -type f | head -n1)"
[ -n "$lib" ] || { echo "[build_rtlsdr] librtlsdr.so not built" >&2; exit 1; }
strip -o "$OUT_DIR/librtlsdr.so" "$lib"
cp rtl-sdr.rules "$OUT_DIR/rtl-sdr.rules"
cp COPYING "$OUT_DIR/COPYING-rtl-sdr-blog.txt"
echo "[build_rtlsdr] OK: $OUT_DIR/librtlsdr.so"
sha256sum "$OUT_DIR/librtlsdr.so"
