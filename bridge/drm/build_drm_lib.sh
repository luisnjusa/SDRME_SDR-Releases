#!/usr/bin/env bash
# Builds the DRM (Digital Radio Mondiale) decoder library SDRME_SDR loads from bridge/drm/ (see README.md there).
#
#   Dream  (GPL-2.0-or-later, Drm-tools/dream, pinned commit): the DRM receiver
#   FFTW   (GPL-2.0-or-later, 3.3.10, from Ubuntu's source archive): Fourier transforms, linked in
#   --win64   (default) cross-compile libsdrmedrm.dll for Windows x64 with MinGW-w64 -> bridge/drm/win64/
#             (-static: needs only Windows' own DLLs)
#   --native  build libsdrmedrm.so for this Linux PC -> bridge/drm/linux64/ (not committed)
# Needs: sudo apt install git cmake build-essential g++-mingw-w64-x86-64-posix curl
# AAC sound is not in the library: it loads the user's own libfdk-aac (bridge/aac_codec/).
#
# Changes to Dream's source, all made by this script: src/ of this folder is added as src/sdrme/, the sound cards are
# replaced by memory queues, the codec list is only our AAC loader, and the network sockets, the transmitter and the
# Journaline decoder (free for non-commercial use only) are left out.
#
# Usage (repo root):  bash bridge/drm/build_drm_lib.sh [--win64|--native]
set -euo pipefail

DREAM_REPO="https://github.com/Drm-tools/dream.git"
DREAM_COMMIT="17871660bf17cb3ff9c1f00a12454e85800e98cf"    # main 2026-12-29
FFTW_URL="http://archive.ubuntu.com/ubuntu/pool/main/f/fftw3/fftw3_3.3.10.orig.tar.gz"
FFTW_SHA256="5499874012aa6ea6c597b8c3807494e271ab2426a889e95d5cc4d154b825e8a0"

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:---win64}"
WORK="${DRM_WORK:-$(mktemp -d)}"
mkdir -p "$WORK"
JOBS="$(nproc 2>/dev/null || echo 2)"

case "$TARGET" in
  --win64)
    P=win64; EXT=dll; STRIP=x86_64-w64-mingw32-strip
    CM=(-DCMAKE_SYSTEM_NAME=Windows -DCMAKE_C_COMPILER=x86_64-w64-mingw32-gcc-posix
        -DCMAKE_CXX_COMPILER=x86_64-w64-mingw32-g++-posix -DCMAKE_SHARED_LINKER_FLAGS=-static)
    FF=(--host=x86_64-w64-mingw32 --with-our-malloc) ;;
  --native)
    P=linux64; EXT=so; STRIP=strip
    CM=(-DCMAKE_SHARED_LINKER_FLAGS="-static-libstdc++ -static-libgcc -Wl,--exclude-libs,ALL")
    FF=() ;;
  *) echo "usage: $0 [--win64|--native]" >&2; exit 2 ;;
esac

echo "[build_drm_lib] Dream ${DREAM_COMMIT:0:7} + FFTW 3.3.10 -> ${P} (work dir ${WORK})"
if [ ! -d "$WORK/dream/.git" ]; then
  git -C "$WORK" init -q dream
  git -C "$WORK/dream" fetch -q --depth 1 "$DREAM_REPO" "$DREAM_COMMIT"
  git -C "$WORK/dream" checkout -q FETCH_HEAD
fi
if [ ! -d "$WORK/fftw3-3.3.10" ] && [ ! -d "$WORK/fftw-3.3.10" ]; then
  curl -fsSL -o "$WORK/fftw.tgz" "$FFTW_URL"
  echo "$FFTW_SHA256  $WORK/fftw.tgz" | sha256sum -c -
  tar -xzf "$WORK/fftw.tgz" -C "$WORK"
fi
FFTW_SRC="$(ls -d "$WORK"/fftw*-3.3.10 | head -n 1)"

FFTW_OUT="$WORK/fftw-$P"
if [ ! -f "$FFTW_OUT/lib/libfftw3.a" ]; then
  mkdir -p "$WORK/fftw-build-$P"
  (cd "$WORK/fftw-build-$P" && "$FFTW_SRC/configure" --prefix="$FFTW_OUT" --disable-shared --enable-static \
     --with-pic --disable-fortran --disable-doc --enable-sse2 --enable-avx "${FF[@]}" >/dev/null &&
     make -j"$JOBS" >/dev/null 2>&1 && make install >/dev/null 2>&1)
fi

S="$WORK/src-$P"
rm -rf "$S"
mkdir -p "$S/cmake"
cp -r "$WORK/dream/src" "$S/src"
cp "$WORK/dream/cmake/Sources.cmake" "$S/cmake/"
cp "$HERE/CMakeLists.txt" "$S/"
cp -r "$HERE/src" "$S/src/sdrme"
rm -rf "$S/src/datadecoding/journaline" "$S"/src/datadecoding/{Journaline,Experiment}.cpp
mv "$S"/src/sdrme/{Journaline,Experiment}.h "$S/src/datadecoding/"

# left out of Dream's source list
sed -i -E '/Journaline|Experiment|journaline|DrmTransmitter|DrmSimulation|MDISource|PacketSocket\.cpp|TxClock|soundnull|soundstdio|aac_codec|opus_codec|xhe_aac_codec|ctransmitdata/d' \
  "$S/cmake/Sources.cmake"
# sound cards -> memory queues
sed -i -E 's/#ifdef _WIN32/#if 0/; s/#include "soundnull.h"/#include "..\/sdrme\/sdrme_sound.h"/; /#include "soundstdio.h"/d
  s/new CSoundInStdin\(\)/new SdrmeSoundIn()/; s/new CSoundOutStdout\(\)/new SdrmeSoundOut()/; /push_back\(new CSoundOutNull/d' \
  "$S/src/sound/soundfactory.cpp"
# codec list -> our AAC loader
sed -i -E 's/#include "aac_codec.h"/#include "..\/sdrme\/aac_library.h"/; /#include "opus_codec.h"/d
  s/new AacCodec\b/new AacLibraryCodec/; /new OpusCodec/d' "$S/src/sourcedecoders/AudioCodec.cpp"
# no network
sed -i -E 's/new CPacketSocketNative/nullptr/' "$S/src/MDI/MDIRSCI.cpp" "$S/src/MDI/RSISubscriber.cpp"
sed -i -E 's/^(\s*)bOK = source->SetOrigin\(str\);/\1return false;/' "$S/src/MDI/MDIRSCI.cpp"
sed -i -E 's/bool bOk = pSocket->SetDestination\(d\);/bool bOk = false;/' "$S/src/MDI/RSISubscriber.cpp"
grep -q SdrmeSoundIn "$S/src/sound/soundfactory.cpp" && grep -q SdrmeSoundOut "$S/src/sound/soundfactory.cpp"
grep -q AacLibraryCodec "$S/src/sourcedecoders/AudioCodec.cpp"

cmake -S "$S" -B "$S/build" -DCMAKE_BUILD_TYPE=Release -DFFTW_DIR="$FFTW_OUT" "${CM[@]}" >/dev/null
cmake --build "$S/build" -j"$JOBS"

mkdir -p "$HERE/$P"
"$STRIP" -o "$HERE/$P/libsdrmedrm.$EXT" "$S/build/libsdrmedrm.$EXT"
cp "$WORK/dream/COPYING" "$HERE/LICENSE-dream.txt"
cp "$FFTW_SRC/COPYING" "$HERE/LICENSE-fftw.txt"
cat "$FFTW_SRC/COPYRIGHT" >> "$HERE/LICENSE-fftw.txt"
ls -la "$HERE/$P"
if [ "$P" = win64 ]; then x86_64-w64-mingw32-objdump -p "$HERE/$P/libsdrmedrm.dll" | grep "DLL Name"; fi
echo "[build_drm_lib] done -> $HERE/$P"
