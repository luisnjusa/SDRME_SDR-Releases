#!/usr/bin/env python3
"""
Entry point of the frozen (PyInstaller) RSP1A bridge that ships inside the SDRME_SDR desktop app.

Changelog (UTC):
- 2026-12-10T20:30:00Z: Created (v0.2.36-alpha). One executable, sdrme-bridge(.exe), does two jobs:
    sdrme-bridge [bridge options]                 -> runs rsp1a_ws_bridge.py (same options: --probe, --port, ...)
    sdrme-bridge build-tetra-codec [options]      -> runs tetra_codec/build_tetra_codec.py (--out, --work, --pause)
    sdrme-bridge self-test                        -> checks numpy / websockets / pyserial are bundled (build check)
  The desktop app's server starts the first form when you click Connect; Help > Install TETRA codec starts the
  second in its own console window. `npm run dev` keeps running the .py files with your own Python as before.
- 2026-12-11T07:00:00Z: One BLAS thread by default, set before anything imports numpy (issue #11, see rsp1a_ws_bridge.py).
- 2026-12-11T06:00:00Z: self-test also loads the bundled HD Radio library (nrsc5) and reports its version; on Windows
  a missing library fails the test (v0.2.42-alpha).
- 2026-12-14T21:10:00Z: RTL-SDR V3/V4 support (branch rtl-sdr-support): self-test imports rtlsdr_driver and reports
  whether the bundled rtlsdr library loaded.
- 2026-12-14T22:48:00Z: Fix self-test AttributeError in Windows installer build: call rtlsdr_driver.find_rtlsdr_library()
  (returns (lib, path)) instead of load_rtlsdr_library().
- 2026-12-16T00:20:00Z: v0.2.65-alpha: `sdrme-bridge freedv-server [--port 8767]` runs the FreeDV decoder
  (freedv_server.py, its own process: the server starts it when a receiver selects FREEDV). self-test loads the
  bundled libcodec2 / librade; on Windows a missing library fails the test.
- 2026-12-17T00:40:00Z: v0.2.81-alpha: `sdrme-bridge wsjtx-server [--port 8768]` runs the WSJT-X digital modes decoder
  (wsjtx_server.py, its own process). self-test loads the bundled libftx (FT8 / FT4); on Windows a missing library
  fails the test.
- 2026-12-16T21:30:00Z: v0.2.83-alpha (Linux desktop build): with SDRME_REQUIRE_NATIVE_LIBS=1 (set by the Linux CI job)
  a missing HD Radio, FreeDV, FT8/FT4 or RTL-SDR library fails the self-test on Linux / macOS too.
- 2026-12-22T03:00:00Z: self-test also loads the bundled SoapyRemote library (libsoapyremote); same strict rule.
- 2026-12-28: self-test fails when numpy needs a newer processor than SSE3 (the bridge stopped on older PCs).
- 2026-12-28: Linux: secure downloads (codec sources) also work on systems that keep their certificates in another
  folder than the build system (Fedora, openSUSE).
- 2026-12-29: `sdrme-bridge drm-server [--port 8769]` runs the DRM decoder (drm_server.py), `build-aac-codec` builds the
  user's own AAC library for its sound; self-test loads the bundled libsdrmedrm; same strict rule.
- 2026-12-22T21:30:00Z: self-test also loads both bundled Airspy libraries; same strict rule.
- 2027-01-01: self-test also runs the bundled rigctld (Follow my radio) with Hamlib's test radio; same strict rule.
"""

import os
import platform
import sys

for _blas_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_blas_var, "1")



def _find_system_certificates():
    """The bundled Python looks for HTTPS certificates where Ubuntu keeps them; other Linux systems use other places."""
    if not sys.platform.startswith("linux") or os.environ.get("SSL_CERT_FILE"):
        return
    if os.path.isfile("/usr/lib/ssl/cert.pem") or os.path.isdir("/usr/lib/ssl/certs"):
        return
    for path in ("/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt",
                 "/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem", "/etc/ssl/ca-bundle.pem", "/etc/ssl/cert.pem"):
        if os.path.isfile(path):
            os.environ["SSL_CERT_FILE"] = path
            return


_find_system_certificates()


def self_test():
    """Used by desktop/build_bridge.py: every module the bridge needs must be inside the frozen build."""
    import json

    import numpy
    import serial
    import websockets

    import airspy_driver
    import ambe2_codec  # noqa: F401
    import build_aac_codec  # noqa: F401
    import build_ambe2_codec  # noqa: F401
    import build_tetra_codec  # noqa: F401
    import cat_control  # noqa: F401
    import hd_radio
    import hpsdr_driver  # noqa: F401
    import radio_link
    import rsp1a_ws_bridge
    import rtlsdr_driver
    import drm_lib
    import drm_server  # noqa: F401
    import freedv_libs
    import freedv_server  # noqa: F401
    import ftx_lib
    import soapy_lib
    import wsjtx_server  # noqa: F401

    _, hd = hd_radio.load_nrsc5()
    # [2026-12-14T22:48:00Z] Original: _, rtlsdr_err = rtlsdr_driver.load_rtlsdr_library()
    rtlsdr_lib, rtlsdr_path = rtlsdr_driver.find_rtlsdr_library()
    fdv = freedv_libs.library_status()
    drm_error = None
    try:
        drm_lib.DrmReceiver().close()   # starts and ends its thread, not just the load
    except RuntimeError as exc:
        drm_error = str(exc)
    ftx = ftx_lib.library_status()
    soapy = soapy_lib.library_status()
    airspy = {kind: airspy_driver.library_status(kind) for kind in (airspy_driver.HF, airspy_driver.R2)}
    airspy_probe = airspy_driver.probe_airspy()  # runs libusb, not just the load
    # A connection nobody answers must come back as an error: runs the library's sockets and C++ exceptions, not just the load
    soapy_error = None
    if soapy["available"]:
        try:
            soapy_lib.SoapyRemoteDevice("127.0.0.1", 9, timeout_us=200_000)
        except RuntimeError as exc:
            soapy_error = str(exc)

    radio = radio_error = None
    try:
        radio = radio_link.self_test()   # tunes Hamlib's test radio, not just the start of the program
    except (radio_link.LinkError, OSError) as exc:
        radio_error = str(exc)

    print(json.dumps({
        "numpy": numpy.__version__,
        "websockets": websockets.__version__,
        "pyserial": serial.__version__,
        "cat": rsp1a_ws_bridge.HAS_CAT,
        "nrsc5": hd["version"] if hd["available"] else None,
        # [2026-12-14T22:48:00Z] Original: "rtlsdr": rtlsdr_err is None,
        # [2026-12-14T22:48:00Z] Original: "rtlsdrError": rtlsdr_err,
        "rtlsdr": rtlsdr_lib is not None,
        "rtlsdrPath": rtlsdr_path,
        "freedvCodec2": fdv["codec2"],
        "freedvRade": fdv["rade"],
        "drm": drm_error is None,
        "ftx": ftx["ftxVersion"],
        "soapyRemote": soapy["version"],
        "soapyRemoteNoServer": soapy_error,
        "airspy": {kind: st["version"] for kind, st in airspy.items()},
        "airspyProbeError": airspy_probe["error"],
        "rigctld": radio,
        "python": sys.version.split()[0],
    }))
    # [2026-12-16T21:30:00Z] Original: Windows only (sys.platform == "win32"); CI on Linux sets SDRME_REQUIRE_NATIVE_LIBS=1
    strict = sys.platform == "win32" or os.environ.get("SDRME_REQUIRE_NATIVE_LIBS") == "1"
    # numpy built for x86-64-v2 kills the bridge with "Illegal instruction" on older processors (bridge/constraints-app.txt)
    from numpy._core._multiarray_umath import __cpu_baseline__
    too_new = sorted(set(__cpu_baseline__) - {"SSE", "SSE2", "SSE3"})
    if strict and platform.machine().lower() in ("x86_64", "amd64") and too_new:
        print(f"numpy {numpy.__version__} needs a newer processor ({', '.join(too_new)}); see bridge/constraints-app.txt",
              file=sys.stderr)
        sys.exit(1)
    # HD Radio (libnrsc5) is external / user-supplied (not bundled), so a missing library must not fail self-test.
    if strict and not (fdv["codec2"] and fdv["rade"]):
        print(f"FreeDV libraries missing: {fdv['codec2Error'] or ''} {fdv['radeError'] or ''}", file=sys.stderr)
        sys.exit(1)
    if strict and drm_error:
        print(f"DRM library missing or not working: {drm_error}", file=sys.stderr)
        sys.exit(1)
    # [2026-12-18] Original (v0.2.81): sys.platform == "win32" only; strict also covers the Linux CI build
    if strict and not ftx["ftx"]:
        print(f"FT8/FT4 library missing: {ftx['ftxError']}", file=sys.stderr)
        sys.exit(1)
    if strict and not soapy_error:
        print(f"SoapyRemote library missing or not working: {soapy['error']}", file=sys.stderr)
        sys.exit(1)
    airspy_errors = [st["error"] for st in airspy.values() if not st["available"]]
    if strict and (airspy_errors or airspy_probe["error"]):
        print(f"Airspy library missing or not working: {airspy_errors or airspy_probe['error']}", file=sys.stderr)
        sys.exit(1)
    if strict and radio_error:
        print(f"Hamlib's rigctld missing or not working: {radio_error}", file=sys.stderr)
        sys.exit(1)
    # The bundled RTL-SDR Blog library must be the one loaded (a system osmocom librtlsdr does not drive the V4's HF)
    bundle = getattr(sys, "_MEIPASS", "")
    rtl_bundled = rtlsdr_lib is not None and bool(bundle) and str(rtlsdr_path or "").startswith(bundle)
    if os.environ.get("SDRME_REQUIRE_NATIVE_LIBS") == "1" and not rtl_bundled:
        print(f"Bundled RTL-SDR Blog library missing (loaded: {rtlsdr_path}); run bash bridge/rtlsdr/build_rtlsdr_linux.sh",
              file=sys.stderr)
        sys.exit(1)


def run():
    if len(sys.argv) > 1 and sys.argv[1] == "self-test":
        self_test()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "freedv-server":
        import freedv_server  # bridge/freedv_server.py; bridge/freedv is on PyInstaller's search path

        freedv_server.main(sys.argv[2:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "drm-server":
        import drm_server  # bridge/drm_server.py; bridge/drm is on PyInstaller's search path

        drm_server.main(sys.argv[2:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "build-aac-codec":
        import build_aac_codec  # bridge/aac_codec is on PyInstaller's search path (desktop/build_bridge.py)

        sys.exit(build_aac_codec.main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == "wsjtx-server":
        import wsjtx_server  # bridge/wsjtx_server.py; bridge/wsjtx is on PyInstaller's search path

        wsjtx_server.main(sys.argv[2:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "build-tetra-codec":
        import build_tetra_codec  # bridge/tetra_codec is on PyInstaller's search path (desktop/build_bridge.py)

        build_tetra_codec.main(sys.argv[2:])
        return
    if len(sys.argv) > 1 and sys.argv[1] == "build-ambe2-codec":
        import build_ambe2_codec  # bridge/ambe2_codec is on PyInstaller's search path (desktop/build_bridge.py)

        build_ambe2_codec.main(sys.argv[2:])
        return
    import rsp1a_ws_bridge

    rsp1a_ws_bridge.main()


if __name__ == "__main__":
    run()
