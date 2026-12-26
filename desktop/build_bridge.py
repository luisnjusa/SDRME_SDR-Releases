#!/usr/bin/env python3
"""
Freezes the RSP1A bridge (Python + numpy + websockets + pyserial) into build/bridge-dist/sdrme-bridge/ with
PyInstaller, so the SDRME_SDR desktop app runs without a Python install.

Changelog (UTC):
- 2026-12-10T20:30:00Z: Created (v0.2.36-alpha). One-folder build (not one-file: a one-file exe unpacks itself on
  every start and runs as two processes, which makes Disconnect / quit leave a process behind).
- 2026-12-11T06:00:00Z: HD Radio (v0.2.42-alpha): bundles bridge/hd_radio.py, nrsc5's Python wrapper and the
  library bridge/nrsc5/win64/libnrsc5.dll (as _internal/nrsc5/libnrsc5.dll); the self-test fails the build when the
  frozen bridge cannot load it.
- 2026-12-14T21:10:00Z: RTL-SDR V3/V4 support (branch rtl-sdr-support): bundles bridge/rtlsdr_driver.py and any
  x64 RTL-SDR Blog DLLs placed in bridge/rtlsdr/win64/ into _internal/rtlsdr/.
- 2026-12-16T00:20:00Z: FreeDV decoder (v0.2.65-alpha): bundles bridge/freedv_server.py, bridge/freedv/freedv_libs.py,
  rade_text.py and the libraries bridge/freedv/win64/libcodec2.dll + librade.dll (as _internal/freedv/); the self-test
  fails the Windows build when the frozen bridge cannot load them.
- 2026-12-16T15:40:00Z: Licences (v0.2.75-alpha): ships the licence files of the frozen parts in _internal/: Python's
  LICENSE.txt (_internal/licenses/), numpy / websockets / pyserial *.dist-info (--copy-metadata), the full GPL-3.0 text
  next to libnrsc5 and GPL-2.0 next to the RTL-SDR Blog driver.
- 2026-12-17T00:40:00Z: WSJT-X digital modes (v0.2.81-alpha): bundles bridge/wsjtx_server.py, bridge/wsjtx/*.py and
  the FT8 / FT4 library bridge/wsjtx/win64/libftx.dll (ft8_lib, MIT; as _internal/wsjtx/); the self-test fails the
  Windows build when the frozen bridge cannot load it. WSJT-X's own jt9 / wsprd are not bundled (found at run time).
- 2026-12-16T21:45:00Z: v0.2.83-alpha (Linux desktop build): unchanged search, now fed on Linux by the CI linux job
  (bridge/nrsc5/linux64, bridge/freedv/linux64, bridge/rtlsdr/linux64 from build_rtlsdr_linux.sh). With
  SDRME_REQUIRE_NATIVE_LIBS=1 the self-test fails on Linux too when a library is missing (see desktop_entry.py).
- 2026-12-22T03:00:00Z: SoapyRemote: bundles bridge/soapysdr/soapy_lib.py and libsoapyremote (as _internal/soapysdr/); the
  self-test fails the Windows and CI Linux builds when the frozen bridge cannot load it.
- 2026-12-22T21:30:00Z: Airspy: bundles bridge/airspy_driver.py, libairspyhf and libairspy with their licences (as _internal/airspy/);
  same self-test rule.

Usage (repo root or desktop/):
    pip install -r bridge/requirements.txt pyinstaller
    python desktop/build_bridge.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRIDGE = os.path.join(ROOT, "bridge")
BUILD = os.path.join(ROOT, "build")
LICENSES = os.path.join(ROOT, "licenses")


def main():
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onedir", "--console",
        "--name", "sdrme-bridge",
        "--distpath", os.path.join(BUILD, "bridge-dist"),
        "--workpath", os.path.join(BUILD, "pyinstaller"),
        "--specpath", os.path.join(BUILD, "pyinstaller"),
        "--paths", BRIDGE,
        "--paths", os.path.join(BRIDGE, "tetra_codec"),
        "--paths", os.path.join(BRIDGE, "nrsc5"),
        "--paths", os.path.join(BRIDGE, "freedv"),
        "--paths", os.path.join(BRIDGE, "wsjtx"),
        "--paths", os.path.join(BRIDGE, "soapysdr"),
        "--hidden-import", "cat_control",
        "--hidden-import", "hd_radio",
        "--hidden-import", "adsb_decoder",
        "--hidden-import", "nrsc5",
        "--hidden-import", "rtlsdr_driver",
        "--hidden-import", "airspy_driver",
        "--hidden-import", "rf_tools",
        "--hidden-import", "build_tetra_codec",
        "--hidden-import", "freedv_server",
        "--hidden-import", "freedv_libs",
        "--hidden-import", "rade_text",
        "--hidden-import", "wsjtx_server",
        "--hidden-import", "ftx_lib",
        "--hidden-import", "wsjtx_engines",
        "--hidden-import", "wsjtx_udp",
        "--hidden-import", "spot_reporters",
        "--hidden-import", "network_sdr",
        "--hidden-import", "soapy_lib",
        "--collect-submodules", "websockets",
        "--collect-submodules", "serial",
        # Licence files of the bundled Python packages (their *.dist-info, incl. numpy's OpenBLAS / GCC runtime notices)
        "--copy-metadata", "numpy",
        "--copy-metadata", "websockets",
        "--copy-metadata", "pyserial",
        # Optional extras the bridge can use when present on a developer PC; not shipped. SoapyRemote does not need the
        # SoapySDR module: it uses the bundled bridge/soapysdr library (below).
        "--exclude-module", "SoapySDR",
        "--exclude-module", "tkinter",
        "--exclude-module", "matplotlib",
        "--exclude-module", "scipy",
    ]
    # HD Radio decoder library (GPL-3.0, see bridge/nrsc5/README.md); Windows build committed, other OSes built locally
    plat = "win64" if os.name == "nt" else ("macos" if sys.platform == "darwin" else "linux64")
    lib_name = {"win64": "libnrsc5.dll", "macos": "libnrsc5.dylib", "linux64": "libnrsc5.so"}[plat]
    lib = os.path.join(BRIDGE, "nrsc5", plat, lib_name)
    if os.path.isfile(lib):
        cmd += ["--add-binary", f"{lib}{os.pathsep}nrsc5"]
        for extra in ("LICENSE-nrsc5.txt", "README.md"):
            cmd += ["--add-data", f"{os.path.join(BRIDGE, 'nrsc5', extra)}{os.pathsep}nrsc5"]
        cmd += ["--add-data", f"{os.path.join(LICENSES, 'GPL-3.0.txt')}{os.pathsep}nrsc5"]
    elif os.name == "nt":
        sys.exit(f"[build_bridge] {lib} is missing: git pull, or rebuild it with bridge/nrsc5/build_nrsc5.sh")
    else:
        print(f"[build_bridge] {lib} not found: this build has no HD Radio (bridge/nrsc5/build_nrsc5.sh --native)")

    # RTL-SDR Blog V3/V4 native driver library (optional; CI downloads via bridge/rtlsdr/fetch_rtlsdr_dll.py)
    rtlsdr_dir = os.path.join(BRIDGE, "rtlsdr", plat)
    rtlsdr_ext = {"win64": ".dll", "macos": ".dylib", "linux64": ".so"}[plat]
    rtlsdr_bundled = 0
    if os.path.isdir(rtlsdr_dir):
        for fname in sorted(os.listdir(rtlsdr_dir)):
            if fname.lower().endswith(rtlsdr_ext) or ".so." in fname.lower():
                cmd += ["--add-binary", f"{os.path.join(rtlsdr_dir, fname)}{os.pathsep}rtlsdr"]
                rtlsdr_bundled += 1
    rtlsdr_readme = os.path.join(BRIDGE, "rtlsdr", "README.md")
    if rtlsdr_bundled > 0 and os.path.isfile(rtlsdr_readme):
        cmd += ["--add-data", f"{rtlsdr_readme}{os.pathsep}rtlsdr"]
    if rtlsdr_bundled > 0:
        cmd += ["--add-data", f"{os.path.join(LICENSES, 'GPL-2.0.txt')}{os.pathsep}rtlsdr"]
    if rtlsdr_bundled > 0:
        print(f"[build_bridge] Bundling {rtlsdr_bundled} RTL-SDR library file(s) from {rtlsdr_dir}", flush=True)
    else:
        print(f"[build_bridge] No RTL-SDR libraries in {rtlsdr_dir} (run bridge/rtlsdr/fetch_rtlsdr_dll.py to bundle V3/V4 support)")

    # SoapyRemote client library (SoapySDR + SoapyRemote, BSL-1.0; see bridge/soapysdr/README.md)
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

    # Airspy HF+ and R2 / Mini (BSD-3-Clause / MIT, with libusb LGPL-2.1 linked in on Windows; see bridge/airspy/README.md)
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

    # FreeDV decoder libraries (codec2 LGPL-2.1, RADE BSD-2 + Opus BSD; see bridge/freedv/README.md)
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

    # WSJT-X digital modes: built-in FT8 / FT4 decoder library (ft8_lib, MIT; see bridge/wsjtx/README.md)
    ftx = os.path.join(BRIDGE, "wsjtx", plat, "libftx" + fdv_ext)
    if os.path.isfile(ftx):
        cmd += ["--add-binary", f"{ftx}{os.pathsep}wsjtx"]
        for extra in ("README.md", "LICENSE-ft8_lib.txt"):
            cmd += ["--add-data", f"{os.path.join(BRIDGE, 'wsjtx', extra)}{os.pathsep}wsjtx"]
    elif os.name == "nt":
        sys.exit("[build_bridge] bridge/wsjtx/win64/libftx.dll is missing: git pull, or rebuild with bridge/wsjtx/build_ftx_lib.sh")
    else:
        print(f"[build_bridge] No FT8/FT4 library in bridge/wsjtx/{plat} (bash bridge/wsjtx/build_ftx_lib.sh --native)")

    # Python's own licence (PSF-2.0) for the frozen interpreter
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

    exe = os.path.join(BUILD, "bridge-dist", "sdrme-bridge", "sdrme-bridge" + (".exe" if os.name == "nt" else ""))
    out = subprocess.run([exe, "--probe"], capture_output=True, text=True, timeout=120)
    print(f"[build_bridge] self-test: sdrme-bridge --probe -> {out.stdout.strip()[:300]}", flush=True)
    if out.returncode != 0 or not out.stdout.strip().startswith("{"):
        print(out.stderr, file=sys.stderr)
        sys.exit("[build_bridge] The frozen bridge did not answer --probe with JSON.")
    chk = subprocess.run([exe, "self-test"], capture_output=True, text=True, timeout=120)
    print(f"[build_bridge] self-test: {chk.stdout.strip()}", flush=True)
    if chk.returncode != 0:
        print(chk.stderr, file=sys.stderr)
        sys.exit("[build_bridge] A bundled module is missing (numpy / websockets / pyserial / nrsc5 / FreeDV / FT8 / SoapyRemote / RTL-SDR / Airspy).")
    print(f"[build_bridge] OK: {exe}", flush=True)


if __name__ == "__main__":
    main()
