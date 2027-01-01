<!--
Changelog (UTC):
- 2026-12-23T03:05:00Z: Created: the bridge is published on SDRME_SDR-Releases as source code
- 2026-12-29T23:45:00Z: Next version (branch feature/drm-decoder, not released yet): built-in DRM (Digital Radio Mondiale) decoder with AAC and xHE-AAC (`npm run test:drm-decoder`)
- 2027-01-01T20:00:00Z: Next version (branch feature/follow-my-radio, not released yet): Follow my radio, a real radio and SDRMe on the same frequency and mode, both ways, for about 300 radios (`npm run test:radio-link`)
-->
# SDRME_SDR bridge: source code

The bridge is the Python program that connects SDRMe Spectrum to the radio. It reads the radio, sends the signal to the
app over a WebSocket, and runs the native decoders, such as HD Radio, FreeDV and FT8. In the installed app it is
`resources\bridge\sdrme-bridge.exe`.

**Licence:** GNU General Public License v3.0 or later, see [LICENSE](../LICENSE). The libraries it uses have their own
licences, see [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md).

**Where this code is published:** `bridge/` and `desktop/build_bridge.py` are on
[SDRME_SDR-Releases](https://github.com/luisnjusa/SDRME_SDR-Releases). From v0.2.98-alpha on, each release tag there has
the source of the bridge in that installer. The app's screens and its browser decoders are a separate program and are
not published.

## Build it

You need Python 3.12. Run the commands in the folder that contains `bridge` and `desktop`.

**1. Get the native libraries.** The `.dll` files are not on the public page. Copy them from the installed app
(`resources\bridge\_internal\<name>`) into `bridge\<name>\win64`, or build them from source on Linux or WSL:

| Folder | Library | Command |
|---|---|---|
| `drm` | DRM | `bash bridge/drm/build_drm_lib.sh --win64` |
| `freedv` | FreeDV, M17 | `bash bridge/freedv/build_freedv_libs.sh --win64` |
| `wsjtx` | FT8 / FT4 | `bash bridge/wsjtx/build_ftx_lib.sh --win64` |
| `soapysdr` | SoapyRemote | `bash bridge/soapysdr/build_soapy_remote.sh --win64` |
| `airspy` | Airspy | `bash bridge/airspy/build_airspy.sh --win64` |
| `hamlib` | Hamlib's rigctld (Follow my radio) | `bash bridge/hamlib/build_hamlib.sh --win64` |
| `rtlsdr` | RTL-SDR Blog driver | `python bridge/rtlsdr/fetch_rtlsdr_dll.py` (Linux: `bash bridge/rtlsdr/build_rtlsdr_linux.sh`) |

Optional user-supplied codec (not bundled in `resources\bridge\_internal`): build `libnrsc5` for HD Radio yourself with `bash bridge/nrsc5/build_nrsc5.sh --win64` (or `--native` on Linux / macOS).

For a Linux bridge, use `--native` instead of `--win64`.

**2. Build the program:**

```
python -m pip install -r bridge/requirements.txt pyinstaller
python desktop/build_bridge.py
```

The result is in `build/bridge-dist/sdrme-bridge/`. To use it in the installed app, replace the contents of
`resources\bridge` with it.

**Run it without building:** `python bridge/rsp1a_ws_bridge.py`. Add `--help` to see the options.
