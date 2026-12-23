#!/usr/bin/env python3
"""
Build the ETSI TETRA speech codec (EN 300 395-2) decoders for the SDRME RSP1A bridge.

Changelog (UTC):
- 2026-12-09T03:10:00Z: Initial builder. Takes the ETSI reference zip the user downloaded
  (en_30039502v010301p0.zip), verifies it, applies the osmo-tetra portability fixes
  (stdint typedefs, round -> etsi_round, lower-case file names) plus a forced-include
  shim that lets cdecoder/sdecoder stream through stdin/stdout ("-"), then compiles
  bin/cdecoder(.exe) and bin/sdecoder(.exe) with gcc / clang / zig cc and self-tests them.
- 2026-12-10T20:30:00Z: v0.2.36-alpha desktop app: --out (codec folder, default $SDRME_TETRA_CODEC_DIR or
  bin/) and --work (download + build folder) so the installed app can build into a user-writable folder
  (%LOCALAPPDATA%\SDRME_SDR\tetra_codec) instead of Program Files. Waits for Enter before closing when it was
  started from the desktop app's Help menu (--pause), so the user can read the result.

The ETSI source code is NOT part of this repository and is never committed: each user
downloads it from ETSI and builds it locally. The ETSI licence terms apply to the result.

Usage (from the repo root):
    python bridge/tetra_codec/build_tetra_codec.py
    python bridge/tetra_codec/build_tetra_codec.py --zip C:/Users/me/Downloads/en_30039502v010301p0.zip
"""

import argparse
import hashlib
import io
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
WORK_DIR = HERE  # where a downloaded zip is saved; --work changes it
ZIP_NAME = "en_30039502v010301p0.zip"
ZIP_URL = "https://www.etsi.org/deliver/etsi_en/300300_300399/30039502/01.03.01_60/" + ZIP_NAME
ZIP_MD5 = "a8115fe68ef8f8cc466f4192572a1e3e"
BUILD_DIR = os.path.join(HERE, "build")
BIN_DIR = os.environ.get("SDRME_TETRA_CODEC_DIR") or os.path.join(HERE, "bin")
EXE = ".exe" if os.name == "nt" else ""


# Forced-include shim: makes "-" mean stdin/stdout (binary, unbuffered) and keeps every
# printf/puts on stderr so stdout carries only codec samples.
SHIM_H = r"""
#ifndef SDRME_STDIO_SHIM_H
#define SDRME_STDIO_SHIM_H
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifdef _WIN32
#include <io.h>
#include <fcntl.h>
#endif
static FILE *sdrme_fopen(const char *name, const char *mode)
{
    if (name && strcmp(name, "-") == 0) {
        int is_read = (mode && mode[0] == 'r');
        FILE *f = is_read ? stdin : stdout;
#ifdef _WIN32
        _setmode(_fileno(f), _O_BINARY);
#endif
        setvbuf(f, NULL, _IONBF, 0);
        return f;
    }
    return fopen(name, mode);
}
#define fopen(n, m) sdrme_fopen((n), (m))
#define printf(...) fprintf(stderr, __VA_ARGS__)
#define puts(s) (fputs((s), stderr), fputc('\n', stderr))
#endif
"""


def log(msg):
    print(f"[tetra-codec] {msg}", flush=True)


def fail(msg):
    print(f"\n[tetra-codec] ERROR: {msg}\n", file=sys.stderr, flush=True)
    sys.exit(1)


def find_zip(explicit):
    if explicit:
        if not os.path.isfile(explicit):
            fail(f"Zip not found: {explicit}")
        return explicit
    candidates = [os.path.join(WORK_DIR, ZIP_NAME), os.path.join(HERE, ZIP_NAME)]
    downloads = os.path.join(os.path.expanduser("~"), "Downloads", ZIP_NAME)
    candidates.append(downloads)
    for c in candidates:
        if os.path.isfile(c):
            return c
    for name in os.listdir(HERE):
        if name.lower().startswith("en_300395") and name.lower().endswith(".zip"):
            return os.path.join(HERE, name)
    log(f"No local zip found, trying to download {ZIP_URL} ...")
    try:
        req = urllib.request.Request(ZIP_URL, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        dest = os.path.join(WORK_DIR, ZIP_NAME)
        os.makedirs(WORK_DIR, exist_ok=True)
        with open(dest, "wb") as f:
            f.write(data)
        return dest
    except Exception as exc:  # noqa: BLE001
        fail(
            f"Could not download the codec automatically ({exc}).\n"
            f"Open this link in your browser and save the file:\n  {ZIP_URL}\n"
            f"then put {ZIP_NAME} in your Downloads folder or in:\n  {WORK_DIR}\nand run this again."
        )
    return None


def extract_lower(zip_bytes, dest):
    """Extract a zip with lower-case names (like 'unzip -L'); recurse into nested zips."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            rel = info.filename.replace("\\", "/").lower()
            data = zf.read(info)
            if rel.endswith(".zip"):
                extract_lower(data, os.path.join(dest, os.path.splitext(rel)[0]))
                continue
            out = os.path.join(dest, *rel.split("/"))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with open(out, "wb") as f:
                f.write(data)


def find_ccode_dir(root):
    for dirpath, _, files in os.walk(root):
        names = {n.lower() for n in files}
        if "sdecoder.c" in names and "cdecoder.c" in names:
            return dirpath
    return None


def patch_sources(src):
    n_round = 0
    for name in os.listdir(src):
        path = os.path.join(src, name)
        if not name.endswith((".c", ".h", ".tab")):
            continue
        with open(path, "r", encoding="latin-1") as f:
            text = f.read()
        orig = text
        # osmo-tetra round_private.patch: avoid clashing with C99 round()
        text, k = re.subn(r"\bround\s*\(", "etsi_round(", text)
        n_round += k
        # osmo-tetra fix_64bit.patch: Word32 must be 32 bits on LP64 systems
        text = re.sub(r"typedef\s+short\s+Word16\s*;", "typedef int16_t Word16;", text)
        text = re.sub(r"typedef\s+long\s+Word32\s*;", "typedef int32_t Word32;", text)
        # osmo-tetra filename-case.patch: files were extracted lower-case
        text = re.sub(r'(#\s*include\s*")([^"]+)(")', lambda m: m.group(1) + m.group(2).lower() + m.group(3), text)
        if text != orig:
            with open(path, "w", encoding="latin-1", newline="") as f:
                f.write(text)
    log(f"Patched sources (round -> etsi_round: {n_round} sites)")


def parse_makefile_srcs(src):
    mk = None
    for name in os.listdir(src):
        if name.lower() == "makefile":
            mk = os.path.join(src, name)
    if not mk:
        return {}
    with open(mk, "r", encoding="latin-1") as f:
        text = f.read().replace("\\\r\n", " ").replace("\\\n", " ")
    out = {}
    for var, prog in (("SRCS3", "sdecoder"), ("SRCS4", "cdecoder")):
        m = re.search(rf"^\s*{var}\s*=\s*(.+)$", text, re.MULTILINE)
        if m:
            files = [w.lower() for w in m.group(1).split() if w.lower().endswith(".c")]
            if files and f"{prog}.c" in files:
                out[prog] = files
    return out


def fallback_srcs(src, prog):
    """If the makefile cannot be parsed: the program's own file plus every .c without a main()."""
    files = [f"{prog}.c"]
    for name in sorted(os.listdir(src)):
        if not name.endswith(".c") or name == f"{prog}.c":
            continue
        with open(os.path.join(src, name), "r", encoding="latin-1") as f:
            if not re.search(r"\bmain\s*\(", f.read()):
                files.append(name)
    return files


def find_compiler(explicit):
    cands = []
    if explicit:
        cands.append(explicit.split())
    if os.environ.get("CC"):
        cands.append(os.environ["CC"].split())
    cands += [["gcc"], ["clang"], ["cc"], ["zig", "cc"]]
    if os.name == "nt":
        for p in (r"C:\msys64\ucrt64\bin\gcc.exe", r"C:\msys64\mingw64\bin\gcc.exe",
                  r"C:\mingw64\bin\gcc.exe", r"C:\winlibs\mingw64\bin\gcc.exe"):
            cands.append([p])
        local = os.environ.get("LOCALAPPDATA", "")
        pkgs = os.path.join(local, "Microsoft", "WinGet", "Packages")
        if os.path.isdir(pkgs):
            for d in os.listdir(pkgs):
                if d.lower().startswith("brechtsanders.winlibs"):
                    g = os.path.join(pkgs, d, "mingw64", "bin", "gcc.exe")
                    if os.path.isfile(g):
                        cands.append([g])
    for c in cands:
        exe = shutil.which(c[0]) or (c[0] if os.path.isfile(c[0]) else None)
        if exe:
            return [exe] + c[1:]
    return None


def compile_prog(cc, src, files, prog):
    out = os.path.join(BIN_DIR, prog + EXE)
    cmd = cc + ["-O2", "-w", "-I", src, "-include", os.path.join(src, "sdrme_stdio.h")]
    cmd += [os.path.join(src, f) for f in files] + ["-o", out]
    if os.name != "nt":
        cmd.append("-lm")
    log(f"Compiling {prog}{EXE} ...")
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(res.stdout + res.stderr, file=sys.stderr)
        fail(f"{prog} failed to compile (see compiler output above).")
    return out


def self_test(cdec, sdec):
    """Push 4 synthetic TCH/S blocks through 'cdecoder - - | sdecoder - -' and count PCM samples."""
    rng = random.Random(1)
    blob = bytearray()
    for _ in range(4):
        block = [0] * 690
        for i in range(6):
            block[115 * i] = 0x6B21 + i
        bits = [rng.randint(0, 1) for _ in range(432)]
        for i in range(114):
            block[1 + i] = -127 if bits[i] else 127
            block[116 + i] = -127 if bits[114 + i] else 127
            block[231 + i] = -127 if bits[228 + i] else 127
        for i in range(90):
            block[346 + i] = -127 if bits[342 + i] else 127
        blob += struct.pack("<690h", *block)
    p1 = subprocess.Popen([cdec, "-", "-"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL)
    p2 = subprocess.Popen([sdec, "-", "-"], stdin=p1.stdout, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL)
    p1.stdout.close()
    p1.stdin.write(bytes(blob))
    p1.stdin.close()
    pcm, _ = p2.communicate(timeout=30)
    p1.wait(timeout=10)
    samples = len(pcm) // 2
    if samples != 4 * 2 * 240:
        fail(f"Self-test produced {samples} samples (expected 1920). The build is not usable.")
    log("Self-test OK: 4 TETRA frames -> 8 speech frames -> 1920 PCM samples @ 8 kHz")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the ETSI TETRA codec for the SDRME bridge")
    ap.add_argument("--zip", help=f"Path to {ZIP_NAME} (default: look next to this script and in Downloads)")
    ap.add_argument("--cc", help="Compiler command, e.g. gcc, clang or 'zig cc'")
    ap.add_argument("--skip-md5", action="store_true", help="Build even if the zip checksum differs")
    ap.add_argument("--out", help="Folder for cdecoder/sdecoder (default: $SDRME_TETRA_CODEC_DIR or bin/ here)")
    ap.add_argument("--work", help="Folder for the downloaded zip and the build files (default: this folder)")
    ap.add_argument("--pause", action="store_true", help="Wait for Enter before exiting (desktop app)")
    args = ap.parse_args(argv)
    if args.pause:
        import atexit
        atexit.register(lambda: input("\nPress Enter to close this window..."))
    global BIN_DIR, BUILD_DIR, WORK_DIR
    if args.out:
        BIN_DIR = os.path.abspath(args.out)
    if args.work:
        WORK_DIR = os.path.abspath(args.work)
        BUILD_DIR = os.path.join(WORK_DIR, "build")

    zpath = find_zip(args.zip)
    log(f"Using {zpath}")
    with open(zpath, "rb") as f:
        zbytes = f.read()
    md5 = hashlib.md5(zbytes).hexdigest()
    if md5 != ZIP_MD5:
        msg = f"Checksum {md5} does not match the ETSI V1.3.1 release ({ZIP_MD5})."
        if not args.skip_md5:
            fail(msg + " Re-download it, or pass --skip-md5 to try anyway.")
        log("WARNING: " + msg)
    else:
        log("Checksum OK (ETSI EN 300 395-2 V1.3.1)")

    cc = find_compiler(args.cc)
    if not cc:
        fail(
            "No C compiler found. On Windows 11 run:\n"
            "  winget install BrechtSanders.WinLibs.POSIX.UCRT\n"
            "then close and reopen PowerShell (or restart SDRME_SDR) and run the TETRA codec setup again."
        )
    log(f"Compiler: {' '.join(cc)}")

    if os.path.isdir(BUILD_DIR):
        shutil.rmtree(BUILD_DIR)
    extract_lower(zbytes, os.path.join(BUILD_DIR, "etsi"))
    ccode = find_ccode_dir(os.path.join(BUILD_DIR, "etsi"))
    if not ccode:
        fail("Could not find c-code/sdecoder.c inside the zip. Is this the right ETSI file?")
    src = os.path.join(BUILD_DIR, "src")
    shutil.copytree(ccode, src)
    patch_sources(src)
    with open(os.path.join(src, "sdrme_stdio.h"), "w", newline="\n") as f:
        f.write(SHIM_H)

    srcs = parse_makefile_srcs(src)
    os.makedirs(BIN_DIR, exist_ok=True)
    bins = {}
    for prog in ("cdecoder", "sdecoder"):
        files = srcs.get(prog) or fallback_srcs(src, prog)
        files = [f for f in files if os.path.isfile(os.path.join(src, f))]
        bins[prog] = compile_prog(cc, src, files, prog)

    self_test(bins["cdecoder"], bins["sdecoder"])
    log(f"Done. Codec installed in {BIN_DIR}")
    log("Restart the RSP1A bridge (Disconnect, then Connect in SDRME); it will report 'TETRA codec: ready'.")


if __name__ == "__main__":
    main()
