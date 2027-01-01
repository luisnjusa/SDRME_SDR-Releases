#!/usr/bin/env python3
"""
Builds the standalone RSP1A bridge runtime into build/bridge-dist/sdrme-bridge/, so the SDRME_SDR
desktop app runs without requiring a separate Python install.

- On Windows (default): uses the official PSF-signed Python 3.12 Embeddable Package
  (python-3.12.10-embed-amd64.zip) + pip-installed wheels (numpy, websockets, pyserial) + bridge .py
  files and win64/ native DLLs. Avoids the unsigned PyInstaller bootloader that triggers Windows
  Defender / Edge false positives. Set SDRME_USE_PYINSTALLER=1 to force the legacy PyInstaller path.
- On Linux / macOS: freezes with PyInstaller (--onedir) as before.

Changelog (UTC):
- 2026-12-10T20:30:00Z: Created (v0.2.36-alpha). One-folder build (not one-file).
- 2026-12-14T21:10:00Z: RTL-SDR V3/V4 support: bundles bridge/rtlsdr_driver.py and x64 RTL-SDR Blog DLLs.
- 2026-12-16T00:20:00Z: FreeDV decoder (v0.2.65-alpha): bundles freedv_server.py and libcodec2 / librade.
- 2026-12-16T15:40:00Z: Licences (v0.2.75-alpha): ships Python/package/library licence files.
- 2026-12-17T00:40:00Z: WSJT-X digital modes (v0.2.81-alpha): bundles wsjtx_server.py and libftx.
- 2026-12-16T21:45:00Z: v0.2.83-alpha: Linux desktop build support with SDRME_REQUIRE_NATIVE_LIBS=1.
- 2026-12-22T03:00:00Z: SoapyRemote client library (libsoapyremote).
- 2026-12-22T21:30:00Z: Airspy HF+ and R2 / Mini libraries.
- 2026-12-28T19:19:00Z: KiwiSDR client (kiwi_sdr).
- 2026-12-30T05:10:00Z: Hermes Lite 2 / openHPSDR driver (hpsdr_driver).
- 2026-12-29: DRM decoder: bundles drm_server.py and libsdrmedrm; the AAC library stays with the user (not bundled).
- 2026-12-27: HD Radio (nrsc5) moved to external user-supplied model (not bundled).
- 2026-12-27: v0.2.104-alpha: Windows uses official PSF-signed Python 3.12 Embeddable runtime instead
  of PyInstaller to eliminate antivirus false positives.
- 2027-01-01: Follow my radio (radio_link): bundles Hamlib's rigctld program.

Usage (repo root or desktop/):
    pip install -r bridge/requirements.txt
    python desktop/build_bridge.py
"""
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRIDGE = os.path.join(ROOT, "bridge")
BUILD = os.path.join(ROOT, "build")
CACHE = os.path.join(BUILD, "cache")
LICENSES = os.path.join(ROOT, "licenses")
DIST_DIR = os.path.join(BUILD, "bridge-dist", "sdrme-bridge")

EMBED_PY_VERSION = "3.12.10"
EMBED_PY_ZIP_NAME = f"python-{EMBED_PY_VERSION}-embed-amd64.zip"
EMBED_PY_URL = f"https://www.python.org/ftp/python/{EMBED_PY_VERSION}/{EMBED_PY_ZIP_NAME}"
EMBED_SUBDIRS = ("tetra_codec", "ambe2_codec", "nrsc5", "freedv", "drm", "aac_codec", "wsjtx", "soapysdr", "airspy", "rtlsdr", "hamlib")
HAMLIB_WIN64 = ("rigctld.exe", "libhamlib-4.dll", "libusb-1.0.dll", "libgcc_s_seh-1.dll", "libwinpthread-1.dll")
HAMLIB_LICENSES = ("LGPL-2.1.txt", "GPL-2.0.txt", "GPL-3.0.txt", "GCC-Runtime-Library-Exception.txt", "winpthreads-MIT-BSD-3-Clause.txt")


def _run_self_tests(cmd_prefix, label):
    out = subprocess.run(cmd_prefix + ["--probe"], capture_output=True, text=True, timeout=120)
    print(f"[build_bridge] self-test ({label}): --probe -> {out.stdout.strip()[:300]}", flush=True)
    if out.returncode != 0 or not out.stdout.strip().startswith("{"):
        print(out.stderr, file=sys.stderr)
        sys.exit(f"[build_bridge] The bridge ({label}) did not answer --probe with JSON.")
    chk = subprocess.run(cmd_prefix + ["self-test"], capture_output=True, text=True, timeout=120)
    print(f"[build_bridge] self-test ({label}): {chk.stdout.strip()}", flush=True)
    if chk.returncode != 0:
        print(chk.stderr, file=sys.stderr)
        sys.exit(
            "[build_bridge] A bundled module is missing "
            "(numpy / websockets / pyserial / FreeDV / FT8 / SoapyRemote / RTL-SDR / Airspy / Hamlib)."
        )


def _download_embed_python():
    os.makedirs(CACHE, exist_ok=True)
    zip_path = os.path.join(CACHE, EMBED_PY_ZIP_NAME)
    if os.path.isfile(zip_path) and os.path.getsize(zip_path) > 5_000_000:
        print(f"[build_bridge] Using cached {zip_path}", flush=True)
        return zip_path
    print(f"[build_bridge] Downloading official PSF-signed {EMBED_PY_URL} ...", flush=True)
    tmp_path = zip_path + ".part"
    urllib.request.urlretrieve(EMBED_PY_URL, tmp_path)
    os.replace(tmp_path, zip_path)
    return zip_path


def _copy_if_file(src, dst):
    if os.path.isfile(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        return True
    return False


def build_windows_embeddable():
    """Assembles build/bridge-dist/sdrme-bridge/ using the official PSF-signed Python 3.12 Embeddable zip."""
    zip_path = _download_embed_python()
    if os.path.isdir(DIST_DIR):
        shutil.rmtree(DIST_DIR)
    os.makedirs(DIST_DIR, exist_ok=True)

    print(f"[build_bridge] Extracting {EMBED_PY_ZIP_NAME} -> {DIST_DIR}", flush=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(DIST_DIR)

    # Write ._pth so embedded python.exe sees site-packages and app/ bridge subpackages
    pth_path = os.path.join(DIST_DIR, "python312._pth")
    pth_lines = [
        "python312.zip",
        ".",
        "Lib/site-packages",
        "app",
        "app/tetra_codec",
        "app/ambe2_codec",
        "app/nrsc5",
        "app/freedv",
        "app/drm",
        "app/aac_codec",
        "app/wsjtx",
        "app/soapysdr",
        "import site",
        "",
    ]
    with open(pth_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(pth_lines))

    # Install wheel dependencies (with *.dist-info licences) into Lib/site-packages
    site_packages = os.path.join(DIST_DIR, "Lib", "site-packages")
    os.makedirs(site_packages, exist_ok=True)
    req_file = os.path.join(BRIDGE, "requirements.txt")
    pip_cmd = [
        sys.executable, "-m", "pip", "install",
        "--no-user",
        "--no-warn-script-location",
        "--only-binary=:all:",
        "--python-version", "3.12",
        "--platform", "win_amd64",
        "--target", site_packages,
        "-r", req_file,
        "-c", os.path.join(BRIDGE, "constraints-app.txt"),
    ]
    print("[build_bridge] " + " ".join(pip_cmd), flush=True)
    subprocess.run(pip_cmd, check=True, cwd=ROOT)

    # Copy bridge Python sources into app/ (mirrors bridge/ layout, excludes user-built/untracked artifacts)
    app_dir = os.path.join(DIST_DIR, "app")
    os.makedirs(app_dir, exist_ok=True)
    for fname in sorted(os.listdir(BRIDGE)):
        if fname.endswith(".py") and fname != "stt_server.py":
            _copy_if_file(os.path.join(BRIDGE, fname), os.path.join(app_dir, fname))

    for sub in EMBED_SUBDIRS:
        src_sub = os.path.join(BRIDGE, sub)
        if not os.path.isdir(src_sub):
            continue
        dst_sub = os.path.join(app_dir, sub)
        os.makedirs(dst_sub, exist_ok=True)
        for fname in sorted(os.listdir(src_sub)):
            src_f = os.path.join(src_sub, fname)
            if not os.path.isfile(src_f):
                continue
            low = fname.lower()
            if (
                low.endswith(".py")
                or low == "readme.md"
                or (low.startswith("license") and low.endswith(".txt"))
                or low == "52-sdrme-airspy.rules"
            ):
                _copy_if_file(src_f, os.path.join(dst_sub, fname))

    # Copy native win64 DLLs (never bundle nrsc5, tetra_codec/bin, ambe2_codec/bin or aac_codec/bin)
    print("[build_bridge] HD Radio (nrsc5): external user-supplied library (not bundled)")

    # RTL-SDR Blog V3/V4 (optional; CI downloads via bridge/rtlsdr/fetch_rtlsdr_dll.py)
    rtlsdr_src = os.path.join(BRIDGE, "rtlsdr", "win64")
    rtlsdr_dst = os.path.join(app_dir, "rtlsdr", "win64")
    rtlsdr_bundled = 0
    if os.path.isdir(rtlsdr_src):
        for fname in sorted(os.listdir(rtlsdr_src)):
            if fname.lower().endswith(".dll"):
                _copy_if_file(os.path.join(rtlsdr_src, fname), os.path.join(rtlsdr_dst, fname))
                rtlsdr_bundled += 1
    if rtlsdr_bundled > 0:
        _copy_if_file(os.path.join(rtlsdr_src, "RELEASE_TAG.txt"), os.path.join(rtlsdr_dst, "RELEASE_TAG.txt"))
        _copy_if_file(os.path.join(LICENSES, "GPL-2.0.txt"), os.path.join(app_dir, "rtlsdr", "GPL-2.0.txt"))
        print(f"[build_bridge] Bundled {rtlsdr_bundled} RTL-SDR DLL file(s) from {rtlsdr_src}", flush=True)
    else:
        print(f"[build_bridge] No RTL-SDR DLLs in {rtlsdr_src} (run bridge/rtlsdr/fetch_rtlsdr_dll.py to bundle V3/V4)")

    # Required Windows native DLLs (SoapyRemote, Airspy, FreeDV/M17, FT8/FT4)
    soapy_src = os.path.join(BRIDGE, "soapysdr", "win64", "libsoapyremote.dll")
    if not _copy_if_file(soapy_src, os.path.join(app_dir, "soapysdr", "win64", "libsoapyremote.dll")):
        sys.exit(f"[build_bridge] {soapy_src} is missing: git pull, or rebuild it with bridge/soapysdr/build_soapy_remote.sh")

    air_missing = []
    for name in ("airspyhf.dll", "airspy.dll"):
        src_f = os.path.join(BRIDGE, "airspy", "win64", name)
        if not _copy_if_file(src_f, os.path.join(app_dir, "airspy", "win64", name)):
            air_missing.append(name)
    if air_missing:
        sys.exit(f"[build_bridge] bridge/airspy/win64/{', '.join(air_missing)} missing: git pull, or rebuild with bridge/airspy/build_airspy.sh")
    _copy_if_file(os.path.join(LICENSES, "LGPL-2.1.txt"), os.path.join(app_dir, "airspy", "LGPL-2.1.txt"))

    fdv_missing = []
    for name in ("libcodec2.dll", "librade.dll"):
        src_f = os.path.join(BRIDGE, "freedv", "win64", name)
        if not _copy_if_file(src_f, os.path.join(app_dir, "freedv", "win64", name)):
            fdv_missing.append(name)
    if fdv_missing:
        sys.exit(f"[build_bridge] bridge/freedv/win64/{', '.join(fdv_missing)} missing: git pull, or rebuild with bridge/freedv/build_freedv_libs.sh")

    drm_src = os.path.join(BRIDGE, "drm", "win64", "libsdrmedrm.dll")
    if not _copy_if_file(drm_src, os.path.join(app_dir, "drm", "win64", "libsdrmedrm.dll")):
        sys.exit(f"[build_bridge] {drm_src} is missing: git pull, or rebuild with bridge/drm/build_drm_lib.sh")

    ftx_src = os.path.join(BRIDGE, "wsjtx", "win64", "libftx.dll")
    if not _copy_if_file(ftx_src, os.path.join(app_dir, "wsjtx", "win64", "libftx.dll")):
        sys.exit(f"[build_bridge] {ftx_src} is missing: git pull, or rebuild with bridge/wsjtx/build_ftx_lib.sh")

    ham_missing = [name for name in HAMLIB_WIN64
                   if not _copy_if_file(os.path.join(BRIDGE, "hamlib", "win64", name), os.path.join(app_dir, "hamlib", "win64", name))]
    if ham_missing:
        sys.exit(f"[build_bridge] bridge/hamlib/win64/{', '.join(ham_missing)} missing: git pull, or get them with bridge/hamlib/build_hamlib.sh")
    for name in HAMLIB_LICENSES:
        _copy_if_file(os.path.join(LICENSES, name), os.path.join(app_dir, "hamlib", name))

    # Python's own PSF-2.0 licence text (already in embeddable zip as LICENSE.txt; also mirror to licenses/)
    if not _copy_if_file(os.path.join(DIST_DIR, "LICENSE.txt"), os.path.join(DIST_DIR, "licenses", "LICENSE.txt")):
        for name in ("LICENSE.txt", "LICENSE"):
            if _copy_if_file(os.path.join(sys.base_prefix, name), os.path.join(DIST_DIR, "licenses", "LICENSE.txt")):
                break

    python_exe = os.path.join(DIST_DIR, "python.exe")
    entry_py = os.path.join(app_dir, "desktop_entry.py")
    _run_self_tests([python_exe, entry_py], "PSF-signed Python 3.12 embeddable")
    print(f"[build_bridge] OK: {python_exe} {entry_py}", flush=True)


def build_pyinstaller():
    """Legacy PyInstaller --onedir build (Linux / macOS, or Windows when SDRME_USE_PYINSTALLER=1)."""
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onedir", "--console",
        "--name", "sdrme-bridge",
        "--distpath", os.path.join(BUILD, "bridge-dist"),
        "--workpath", os.path.join(BUILD, "pyinstaller"),
        "--specpath", os.path.join(BUILD, "pyinstaller"),
        "--paths", BRIDGE,
        "--paths", os.path.join(BRIDGE, "tetra_codec"),
        "--paths", os.path.join(BRIDGE, "ambe2_codec"),
        "--paths", os.path.join(BRIDGE, "nrsc5"),
        "--paths", os.path.join(BRIDGE, "freedv"),
        "--paths", os.path.join(BRIDGE, "drm"),
        "--paths", os.path.join(BRIDGE, "aac_codec"),
        "--paths", os.path.join(BRIDGE, "wsjtx"),
        "--paths", os.path.join(BRIDGE, "soapysdr"),
        "--hidden-import", "cat_control",
        "--hidden-import", "radio_link",
        "--hidden-import", "hd_radio",
        "--hidden-import", "adsb_decoder",
        "--hidden-import", "datalink_tap",
        "--hidden-import", "nrsc5",
        "--hidden-import", "rtlsdr_driver",
        "--hidden-import", "airspy_driver",
        "--hidden-import", "rf_tools",
        "--hidden-import", "build_tetra_codec",
        "--hidden-import", "ambe2_codec",
        "--hidden-import", "build_ambe2_codec",
        "--hidden-import", "freedv_server",
        "--hidden-import", "freedv_libs",
        "--hidden-import", "rade_text",
        "--hidden-import", "drm_server",
        "--hidden-import", "drm_lib",
        "--hidden-import", "build_aac_codec",
        "--hidden-import", "wsjtx_server",
        "--hidden-import", "ftx_lib",
        "--hidden-import", "wsjtx_engines",
        "--hidden-import", "wsjtx_udp",
        "--hidden-import", "spot_reporters",
        "--hidden-import", "network_sdr",
        "--hidden-import", "kiwi_sdr",
        "--hidden-import", "hpsdr_driver",
        "--hidden-import", "soapy_lib",
        "--collect-submodules", "websockets",
        "--collect-submodules", "serial",
        "--copy-metadata", "numpy",
        "--copy-metadata", "websockets",
        "--copy-metadata", "pyserial",
        "--exclude-module", "SoapySDR",
        "--exclude-module", "tkinter",
        "--exclude-module", "matplotlib",
        "--exclude-module", "scipy",
    ]
    plat = "win64" if os.name == "nt" else ("macos" if sys.platform == "darwin" else "linux64")
    for extra in ("LICENSE-nrsc5.txt", "README.md"):
        extra_path = os.path.join(BRIDGE, "nrsc5", extra)
        if os.path.isfile(extra_path):
            cmd += ["--add-data", f"{extra_path}{os.pathsep}nrsc5"]
    print("[build_bridge] HD Radio (nrsc5): external user-supplied library (not bundled)")

    rtlsdr_dir = os.path.join(BRIDGE, "rtlsdr", plat)
    rtlsdr_ext = {"win64": ".dll", "macos": ".dylib", "linux64": ".so"}[plat]
    rtlsdr_bundled = 0
    if os.path.isdir(rtlsdr_dir):
        for fname in sorted(os.listdir(rtlsdr_dir)):
            if fname.lower().endswith(rtlsdr_ext) or ".so." in fname.lower():
                cmd += ["--add-binary", f"{os.path.join(rtlsdr_dir, fname)}{os.pathsep}rtlsdr"]
                rtlsdr_bundled += 1
    rtlsdr_tag = os.path.join(rtlsdr_dir, "RELEASE_TAG.txt")
    if rtlsdr_bundled > 0 and os.path.isfile(rtlsdr_tag):
        cmd += ["--add-data", f"{rtlsdr_tag}{os.pathsep}rtlsdr"]
    rtlsdr_readme = os.path.join(BRIDGE, "rtlsdr", "README.md")
    if rtlsdr_bundled > 0 and os.path.isfile(rtlsdr_readme):
        cmd += ["--add-data", f"{rtlsdr_readme}{os.pathsep}rtlsdr"]
    if rtlsdr_bundled > 0:
        cmd += ["--add-data", f"{os.path.join(LICENSES, 'GPL-2.0.txt')}{os.pathsep}rtlsdr"]
    if rtlsdr_bundled > 0:
        print(f"[build_bridge] Bundling {rtlsdr_bundled} RTL-SDR library file(s) from {rtlsdr_dir}", flush=True)
    else:
        print(f"[build_bridge] No RTL-SDR libraries in {rtlsdr_dir} (run bridge/rtlsdr/fetch_rtlsdr_dll.py to bundle V3/V4 support)")

    soapy_name = {"win64": "libsoapyremote.dll", "macos": "libsoapyremote.dylib", "linux64": "libsoapyremote.so"}[plat]
    soapy = os.path.join(BRIDGE, "soapysdr", plat, soapy_name)
    if os.path.isfile(soapy):
        cmd += ["--add-binary", f"{soapy}{os.pathsep}soapysdr"]
        for extra in ("LICENSE-soapysdr.txt", "README.md"):
            cmd += ["--add-data", f"{os.path.join(BRIDGE, 'soapysdr', extra)}{os.pathsep}soapysdr"]
    elif os.name == "nt":
        sys.exit(f"[build_bridge] {soapy} is missing: git pull, or rebuild it with bridge/soapysdr/build_soapy_remote.sh")
    else:
        print(f"[build_bridge] {soapy} not found: this build has no SoapyRemote (bridge/soapysdr/build_soapy_remote.sh --native)")

    air_pre, air_ext = {"win64": ("", ".dll"), "macos": ("lib", ".dylib"), "linux64": ("lib", ".so")}[plat]
    air_libs = [os.path.join(BRIDGE, "airspy", plat, air_pre + n + air_ext) for n in ("airspyhf", "airspy")]
    if all(os.path.isfile(f) for f in air_libs):
        for f in air_libs:
            cmd += ["--add-binary", f"{f}{os.pathsep}airspy"]
        for extra in ("README.md", "LICENSE-libairspyhf.txt", "LICENSE-libairspy.txt", "52-sdrme-airspy.rules"):
            cmd += ["--add-data", f"{os.path.join(BRIDGE, 'airspy', extra)}{os.pathsep}airspy"]
        cmd += ["--add-data", f"{os.path.join(LICENSES, 'LGPL-2.1.txt')}{os.pathsep}airspy"]
    elif os.name == "nt":
        sys.exit("[build_bridge] bridge/airspy/win64/*.dll are missing: git pull, or rebuild with bridge/airspy/build_airspy.sh")
    else:
        print(f"[build_bridge] No Airspy libraries in bridge/airspy/{plat} (bash bridge/airspy/build_airspy.sh --native)")

    fdv_ext = {"win64": ".dll", "macos": ".dylib", "linux64": ".so"}[plat]
    fdv_bundled = 0
    for base in ("libcodec2", "librade"):
        f = os.path.join(BRIDGE, "freedv", plat, base + fdv_ext)
        if os.path.isfile(f):
            cmd += ["--add-binary", f"{f}{os.pathsep}freedv"]
            fdv_bundled += 1
    if fdv_bundled:
        for extra in ("README.md", "LICENSE-codec2.txt", "LICENSE-rade.txt", "LICENSE-opus.txt", "LICENSE-rade-text.txt"):
            if os.path.isfile(os.path.join(BRIDGE, "freedv", extra)):
                cmd += ["--add-data", f"{os.path.join(BRIDGE, 'freedv', extra)}{os.pathsep}freedv"]
    elif os.name == "nt":
        sys.exit("[build_bridge] bridge/freedv/win64/*.dll are missing: git pull, or rebuild with bridge/freedv/build_freedv_libs.sh")
    else:
        print(f"[build_bridge] No FreeDV libraries in bridge/freedv/{plat} (bash bridge/freedv/build_freedv_libs.sh --native)")

    drm = os.path.join(BRIDGE, "drm", plat, "libsdrmedrm" + fdv_ext)
    if os.path.isfile(drm):
        cmd += ["--add-binary", f"{drm}{os.pathsep}drm"]
        for extra in ("README.md", "LICENSE-dream.txt", "LICENSE-fftw.txt"):
            cmd += ["--add-data", f"{os.path.join(BRIDGE, 'drm', extra)}{os.pathsep}drm"]
    elif os.name == "nt":
        sys.exit("[build_bridge] bridge/drm/win64/libsdrmedrm.dll is missing: git pull, or rebuild with bridge/drm/build_drm_lib.sh")
    else:
        print(f"[build_bridge] No DRM library in bridge/drm/{plat} (bash bridge/drm/build_drm_lib.sh --native)")

    ftx = os.path.join(BRIDGE, "wsjtx", plat, "libftx" + fdv_ext)
    if os.path.isfile(ftx):
        cmd += ["--add-binary", f"{ftx}{os.pathsep}wsjtx"]
        for extra in ("README.md", "LICENSE-ft8_lib.txt"):
            cmd += ["--add-data", f"{os.path.join(BRIDGE, 'wsjtx', extra)}{os.pathsep}wsjtx"]
    elif os.name == "nt":
        sys.exit("[build_bridge] bridge/wsjtx/win64/libftx.dll is missing: git pull, or rebuild with bridge/wsjtx/build_ftx_lib.sh")
    else:
        print(f"[build_bridge] No FT8/FT4 library in bridge/wsjtx/{plat} (bash bridge/wsjtx/build_ftx_lib.sh --native)")

    ham_names = HAMLIB_WIN64 if os.name == "nt" else ("rigctld",)
    ham_files = [os.path.join(BRIDGE, "hamlib", plat, name) for name in ham_names]
    if all(os.path.isfile(f) for f in ham_files):
        for f in ham_files:
            cmd += ["--add-binary", f"{f}{os.pathsep}hamlib"]
        for f in [os.path.join(BRIDGE, "hamlib", "README.md")] + [os.path.join(LICENSES, name) for name in HAMLIB_LICENSES]:
            cmd += ["--add-data", f"{f}{os.pathsep}hamlib"]
    elif os.name == "nt":
        sys.exit("[build_bridge] bridge/hamlib/win64 is not complete: git pull, or get the files with bridge/hamlib/build_hamlib.sh")
    else:
        print(f"[build_bridge] No rigctld in bridge/hamlib/{plat}: no Follow my radio (bash bridge/hamlib/build_hamlib.sh --native)")

    for name in ("LICENSE.txt", "LICENSE"):
        py_lic = os.path.join(sys.base_prefix, name)
        if os.path.isfile(py_lic):
            cmd += ["--add-data", f"{py_lic}{os.pathsep}licenses"]
            break
    else:
        print("[build_bridge] Python LICENSE.txt not found next to the interpreter; resources/licenses still lists it")

    icon = os.path.join(ROOT, "launcher", "windows", "sdrme_sdr.ico")
    if os.name == "nt" and os.path.isfile(icon):
        cmd += ["--icon", icon]
    cmd.append(os.path.join(BRIDGE, "desktop_entry.py"))
    print("[build_bridge] " + " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True, cwd=ROOT)

    exe = os.path.join(DIST_DIR, "sdrme-bridge" + (".exe" if os.name == "nt" else ""))
    _run_self_tests([exe], "PyInstaller")
    print(f"[build_bridge] OK: {exe}", flush=True)


def main():
    if os.name == "nt" and os.environ.get("SDRME_USE_PYINSTALLER") != "1":
        build_windows_embeddable()
    else:
        build_pyinstaller()


if __name__ == "__main__":
    main()
