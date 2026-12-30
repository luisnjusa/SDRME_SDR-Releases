#!/usr/bin/env python3
"""
Local builder for the user's own AAC / xHE-AAC decoder library (libfdk-aac), which gives DRM stations their sound.

SDRME_SDR does NOT ship AAC code or binaries: the FDK AAC licence grants no patent rights ("NO PATENT LICENSE") and
AAC / xHE-AAC patents are licensed by their owners (Via Licensing Alliance). If the laws where you live allow it, this
script downloads the library's source and compiles the decoder half of it on your own PC.

Usage:
    python bridge/aac_codec/build_aac_codec.py --download
    python bridge/aac_codec/build_aac_codec.py --archive path/to/fdk-aac-2.0.3.tar.gz
    python bridge/aac_codec/build_aac_codec.py --out <dir> --work <dir> --pause
"""

from __future__ import annotations

import argparse
import concurrent.futures
import ctypes
import glob
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ambe2_codec"))

import build_ambe2_codec as common  # noqa: E402  (the same search for the user's compiler and Downloads folder)

ARCHIVE = "fdk-aac-2.0.3.tar.gz"
URL = "https://downloads.sourceforge.net/project/opencore-amr/fdk-aac/" + ARCHIVE
SHA256 = "829b6b89eef382409cda6857fd82af84fabb63417b08ede9ea7a553f811cb79e"
# the decoder and what it needs; the encoder folders are not compiled
PARTS = ("libAACdec", "libArithCoding", "libDRCdec", "libFDK", "libMpegTPDec", "libPCMutils", "libSACdec", "libSBRdec", "libSYS")


def log(msg: str) -> None:
    print(f"[AAC Builder] {msg}", flush=True)


def is_genuine(path: str) -> bool:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest() == SHA256


def find_archive(explicit: str, work_dir: str, allow_download: bool) -> str:
    candidates = [explicit] if explicit else [os.path.join(d, ARCHIVE) for d in (work_dir, *common._downloads_dirs())]
    for p in candidates:
        if os.path.isfile(p):
            if is_genuine(p):
                return os.path.abspath(p)
            log(f"{p} is not the original {ARCHIVE} (damaged or changed), so it is not used.")
    if explicit or not allow_download:
        raise RuntimeError(f"{ARCHIVE} not found. Download it from\n    {URL}\nto your Downloads folder and try again.")
    dest = os.path.join(work_dir, ARCHIVE)
    log(f"Downloading the FDK AAC source from {URL} ...")
    try:
        urllib.request.urlretrieve(URL, dest + ".part")
    except OSError as e:
        raise RuntimeError(f"The download failed ({e}).\nCheck your internet connection, or download\n    {URL}\n"
                           "in your browser to your Downloads folder, then try again.") from e
    if not is_genuine(dest + ".part"):
        os.unlink(dest + ".part")
        raise RuntimeError("The downloaded file is not the expected one. Please try again later.")
    os.replace(dest + ".part", dest)
    return os.path.abspath(dest)


def extract(archive: str, build_dir: str) -> str:
    shutil.rmtree(build_dir, ignore_errors=True)
    os.makedirs(build_dir, exist_ok=True)
    log(f"Extracting {archive} ...")
    root = os.path.realpath(build_dir)
    with tarfile.open(archive, "r:gz") as tf:
        for m in tf.getmembers():
            if m.isfile() and os.path.realpath(os.path.join(root, m.name)).startswith(root + os.sep):
                tf.extract(m, root)
    return os.path.join(root, ARCHIVE[: -len(".tar.gz")])


def build(cc: list[str], src: str, out_dir: str) -> str:
    files = sorted(f for p in PARTS for f in glob.glob(os.path.join(src, p, "src", "*.cpp")))
    if len(files) < 80:
        raise RuntimeError("The source archive is not complete.")
    # The headers of the encoder's bit stream part are named by shared files
    inc = [f"-I{os.path.join(src, p, 'include')}" for p in (*PARTS, "libMpegTPEnc") if os.path.isdir(os.path.join(src, p, "include"))]
    env = common._tool_env(cc)
    flags = ["-O2", "-w", "-fno-exceptions", "-fno-rtti", *([] if os.name == "nt" else ["-fPIC"])]
    log(f"Compiling {len(files)} source files (about a minute) ...")

    def compile_one(f: str) -> str:
        o = os.path.join(src, os.path.basename(f)[:-4] + ".o")
        r = subprocess.run([*cc, *flags, *inc, "-c", f, "-o", o], env=env, capture_output=True, text=True, errors="replace")
        if r.returncode:
            text = (r.stderr or r.stdout).strip()
            if "cc1plus" in text or "not installed" in text:
                raise RuntimeError("Your compiler cannot build C++. Install it, then try again:\n"
                                   "    sudo apt install g++      (Fedora: sudo dnf install gcc-c++)")
            raise RuntimeError(f"{os.path.basename(f)} did not compile:\n{text[-1500:]}")
        return o

    with concurrent.futures.ThreadPoolExecutor(max(1, os.cpu_count() or 1)) as pool:
        objects = list(pool.map(compile_one, files))
    os.makedirs(out_dir, exist_ok=True)
    name, link = (("libfdk-aac.dll", ["-shared", "-static-libgcc"]) if os.name == "nt" else
                  ("libfdk-aac.dylib", ["-dynamiclib"]) if sys.platform == "darwin" else ("libfdk-aac.so", ["-shared"]))
    out = os.path.join(out_dir, name)
    # build next to it and swap in at the end: a running decoder must never load half a file
    subprocess.run([*cc, *link, *objects, "-o", out + ".tmp", *([] if os.name == "nt" else ["-lm"])], check=True, env=env)
    self_test(out + ".tmp")
    os.replace(out + ".tmp", out)
    shutil.copyfile(os.path.join(src, "NOTICE"), os.path.join(out_dir, "LICENSE-fdk-aac.txt"))
    try:
        os.unlink(os.path.join(out_dir, "aac_path.txt"))
    except OSError:
        pass
    return out


def self_test(path: str) -> None:
    """Opens a decoder for DRM in a second process, so that this one does not keep the file in use on Windows."""
    code = ("import ctypes,sys;l=ctypes.CDLL(sys.argv[1]);o=l.aacDecoder_Open;o.restype=ctypes.c_void_p;"
            "h=o(12,3);l.aacDecoder_ConfigRaw;l.aacDecoder_DecodeFrame;sys.exit(0 if h else 1)")
    if getattr(sys, "frozen", False):
        lib = ctypes.CDLL(path)
        lib.aacDecoder_Open.restype = ctypes.c_void_p
        ok = bool(lib.aacDecoder_Open(12, 3))
        if os.name == "nt":
            ctypes.windll.kernel32.FreeLibrary(ctypes.c_void_p(lib._handle))
    else:
        ok = subprocess.run([sys.executable, "-c", code, path], check=False).returncode == 0
    if not ok:
        raise RuntimeError("The library was built but does not work.")
    log("Self-test OK: the DRM decoder of the library opens.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the user's own AAC / xHE-AAC decoder library locally.")
    parser.add_argument("--archive", default="", help=f"Path to {ARCHIVE}.")
    parser.add_argument("--download", action="store_true", help=f"Download {ARCHIVE}.")
    parser.add_argument("--out", default="", help="Output folder for the built library.")
    parser.add_argument("--work", default="", help="Working folder for the download and the build.")
    parser.add_argument("--cc", default="", help="C/C++ compiler command (default: auto-detect).")
    parser.add_argument("--pause", action="store_true", help="Wait for Enter before exiting.")
    args = parser.parse_args(argv)
    work_dir = os.path.abspath(args.work or HERE)
    out_dir = os.path.abspath(args.out or os.environ.get("SDRME_AAC_CODEC_DIR") or os.path.join(HERE, "bin"))
    code = 0
    try:
        log("NOTICE: AAC and xHE-AAC may be covered by patents. The FDK AAC licence gives no patent rights.")
        log("Only build and use this library if the laws where you live allow it.")
        os.makedirs(work_dir, exist_ok=True)
        cc = common.find_compiler(args.cc)
        build_dir = os.path.join(work_dir, "build")
        src = extract(find_archive(args.archive, work_dir, args.download), build_dir)
        path = build(cc, src, out_dir)
        shutil.rmtree(build_dir, ignore_errors=True)
        log(f"Done! Built: {path}")
        log("DRM stations have sound now. If the DRM panel is open, it turns on by itself in a few seconds.")
    except Exception as exc:  # noqa: BLE001
        log(f"ERROR: {exc}")
        code = 1
    if args.pause:
        try:
            input("\nPress Enter to close...")
        except EOFError:
            pass
    return code


if __name__ == "__main__":
    sys.exit(main())
