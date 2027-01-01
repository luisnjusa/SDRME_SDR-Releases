<!--
Changelog (UTC):
- 2026-12-16T15:40:00Z: Created (v0.2.75-alpha): audit of every third-party part, with licences, patent notes and
  what sharing the app requires. Mirrors src/data/thirdPartyCredits.ts (Settings > Licences); `npm run test:credits`
  checks that the two match.
- 2026-12-16T15:45:00Z: DVSI patent status (Google Patents labels), M17 / Codec 2 note.
- 2026-12-16T16:30:00Z: v0.2.76-alpha: codec2 also decodes M17 voice; M17 specification and libm17 listed as references.
- 2026-12-17T01:05:00Z: v0.2.81-alpha: ft8_lib (libftx.dll) for the FT8 / FT4 panel; WSJT-X jt9 / wsprd as optional, user-installed.
- 2026-12-23T02:57:00Z: The source section names the original project of each GPL / LGPL part and no longer links to the private repository.
- 2026-12-23T03:05:00Z: The bridge's own source code is published on SDRME_SDR-Releases
- 2026-12-28T19:29:00Z: KiwiSDR public list and receivers (online service)
- 2026-12-28T19:56:00Z: KiwiSDR licence review: server, kiwiclient and Dyatlov listed as references; note about the list data
- 2026-12-28T20:08:00Z: world-atlas / Natural Earth (map of the KiwiSDR receivers)
- 2026-12-29T09:00:00Z: NASA Blue Marble and Black Marble pictures (Live Contact Map), shipped with the app
- 2026-12-29T19:00:00Z: ADS-B 3D view (NASA pictures, Natural Earth); Google Earth Pro, when installed by the user
- 2026-12-29T23:45:00Z: Next version (branch feature/drm-decoder, not released yet): built-in DRM (Digital Radio Mondiale) decoder with AAC and xHE-AAC (`npm run test:drm-decoder`)
- 2026-12-30T05:45:00Z: Next version (branch feature/hermes-lite-2, not released yet): Hermes Lite 2 and other openHPSDR Protocol 1 radios on the network, receive only (`npm run test:hpsdr`)
- 2026-12-31T04:30:00Z: Jost and Kaushan Script fonts, Poly Haven veneer photos (vintage radio panel)
- 2027-01-01T20:00:00Z: Hamlib (rigctld) with libusb, libgcc and winpthreads (Follow my radio)
- 2027-01-01T22:00:00Z: CB radio panel: studio light from Poly Haven (CC0), same fonts as the vintage radio
-->
# Third-party notices and licences

The **SDRME_SDR Hardware Bridge** (`bridge/`, `desktop/build_bridge.py`) is free software under the **GNU General Public
License v3.0 or later** ([LICENSE](LICENSE)), with its full source code published on `SDRME_SDR-Releases`. The
**SDRMe Spectrum app** (`src/`, `server.ts`, desktop shell) is a separate program provided free for personal use while
its source code remains private; it contains no third-party GPL code and talks to the GPL-3.0 bridge only over local
loopback WebSocket / HTTP connections. The full licence texts are in [licenses/](licenses/); the desktop installers put
them in `<install folder>\resources\licenses\`. In the app, **Settings > Licences** shows the same list.

This page states facts about the licences. It is not legal advice.

## In plain English

- **You can give the app away for free.** Every part that ships with it allows that.
- **Keep these licence files with the app.** The hardware bridge (GPL-3.0-or-later) and RTL-SDR Blog driver (GPL-2.0-or-later)
  require that anyone who gets the app can also get their source code. Where to get it is listed under *Source code of
  the GPL and LGPL parts*.
- **Never ship the TETRA voice codec, an AMBE+2 vocoder, an AAC library, or precompiled `libnrsc5`.** Each user downloads and builds the
  ETSI TETRA codec on their own PC. **AMBE+2** (`3600x2450`, used by DMR, YSF DN/V-D1, NXDN, P25 Phase 2) is **not**
  shipped in SDRME_SDR due to DVSI's US patent `US 8,359,197 B2` (listed as active until May 2028); users may load their
  own external `mbelib` / `mbelib-neo` shared library if permitted by local law. **HD Radio (`libnrsc5`)** is likewise
  **not** shipped precompiled (HD Radio and HDC belong to Xperi); users may supply their own compiled `libnrsc5` library.
- **Patents are a separate question from licences.** Google Patents lists the IMBE (P25 Phase 1, YSF VW), original
  AMBE (D-Star), and voiced phase-regeneration (`US 5,701,390`) patents as expired; AMBE+2 has one US patent listed as
  active until May 2028 (see *Patents and trademarks*). HD Radio's audio codec belongs to Xperi.

## Built into the app (browser and desktop)

| Part | Used for | Licence | Licence file |
|---|---|---|---|
| React, React DOM, scheduler | User interface | MIT | `npm-bundled-notices.txt` |
| Lucide icons (lucide-react) | Icons | ISC | `npm-bundled-notices.txt` |
| Jost and Kaushan Script fonts | Lettering of the vintage radio and the CB radio panel. Jost: The Jost Project Authors; Kaushan Script: Pablo Impallari and Igino Marini. From `@fontsource/jost` and `@fontsource/kaushan-script`, unchanged | OFL-1.1 | `npm-bundled-notices.txt` |
| Poly Haven wood photos | Wood of the vintage radio panel: [Okoume Veneer](https://polyhaven.com/a/okoume_veneer) and [Sapele Veneer 02](https://polyhaven.com/a/sapele_veneer_02) by Jenelle van Heerden, stained darker for this app; shipped with the app | [CC0 1.0](https://polyhaven.com/license) (public domain, no credit required) | |
| Poly Haven studio light | Light and reflections in the pictures of the CB radio panel, which are made from our own 3D model. From `@pmndrs/assets`; the file itself is not part of the app | [CC0 1.0](https://polyhaven.com/license) (public domain, no credit required) | |
| satellite.js | Satellite orbits (SGP4) for the SSTV Doppler correction | MIT | `npm-bundled-notices.txt` |
| @airframes/acars-decoder | Contents of ACARS messages in plain words (ACARS and VDL2 modes), with the FANS CPDLC and ADS-C formats (https://github.com/airframesio/acars-decoder-typescript) | MIT | `npm-bundled-notices.txt` |
| pako | Unpacks compressed ACARS messages (part of @airframes/acars-decoder) | MIT and Zlib | `npm-bundled-notices.txt` |
| world-atlas (Natural Earth) | World map of the KiwiSDR receivers: land, borders and country names; coasts and borders in the Live Contact Map and in the ADS-B 3D view; shipped with the app (https://www.naturalearthdata.com) | ISC (package); map data public domain | `npm-bundled-notices.txt` |
| NASA Blue Marble and Black Marble | Pictures of the earth by day and by night in the Live Contact Map of the FT8 / FT4 panel and in the ADS-B 3D view (GIBS layers BlueMarble_ShadedRelief_Bathymetry and VIIRS_Black_Marble), shipped with the app. We acknowledge the use of imagery provided by services from NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS). NASA does not endorse this app | NASA open data ([data use guidance](https://www.earthdata.nasa.gov/learn/use-data/data-use-policy)), with acknowledgement | |
| PyIRI (International Reference Ionosphere) | Table of the ionosphere (`src/data/ionosphere.bin`) for the band estimate of the Propagation window: monthly medians with the CCIR coefficients. Only the numbers are shipped, not the program (https://github.com/victoriyaforsythe/PyIRI). Forsythe et al. (2023), Space Weather | MIT (`licenses/PyIRI-MIT.txt`) | |
| GeoNames city list | City names and positions for the location in the SSTV and Propagation windows; shortened from the full list (https://www.geonames.org, through the npm package all-the-cities, MIT) | CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) | |
| marked | Shows the User Guide in Settings > Help | MIT | `npm-bundled-notices.txt` |
| LAME MP3 encoder (lamejs) | MP3 recording | LGPL-3.0 | `LGPL-3.0.txt`, `GPL-3.0.txt` |
| RNNoise (@shiguredo/rnnoise-wasm) | Smart AI filter | BSD-3-Clause (RNNoise), Apache-2.0 (WebAssembly build) | `RNNoise-BSD-3-Clause.txt`, `Apache-2.0.txt` |
| DeepFilterNet 3 (@lofcz/deepfilternet-web) | Super AI filter, model weights included | MIT OR Apache-2.0 | `DeepFilterNet-MIT.txt`, `Apache-2.0.txt` |
| mbelib 1.3.0 (TypeScript port) | IMBE (P25 Phase 1, YSF VW) and original AMBE 3600x2400 (D-Star) voice; AMBE+2 is **not** included | ISC | `mbelib-ISC.txt` |
| DSD and DSD-FME | Framing, interleave and scrambler tables | ISC | `DSD-ISC.txt` |
| EiBi shortwave schedule code tables | SW Schedule names | Free to use and redistribute (Eike Bierwirth) | |

Notes:
- lamejs is loaded as its own worker file (`mp3EncoderWorker`), so it stays a separate, replaceable part as the LGPL asks.
- DSD has a few files under GPL-2.0 only (the D-Star radio header decoder, `descramble.h`, `fcs.h`). SDRME_SDR does not
  use them: its D-Star decoder reads the header from the slow data and uses the standard CRC-CCITT. Its AMBE interleave
  table comes from DSD's ISC-licensed `dstar_const.h`.

## Shipped in the desktop installers (Windows / Linux)

| Part | Used for | Licence | Source / notes |
|---|---|---|---|
| Electron 45 | Desktop window (Chromium, FFmpeg) | MIT (Chromium: BSD-3-Clause and others) | Electron adds `LICENSE.electron.txt` and `LICENSES.chromium.html` to the install folder |
| Express (and bundled server dependencies) | Local loopback HTTP server (`server.mjs`) | MIT / ISC / BSD-3-Clause | `npm-server-notices.txt` (generated by `scripts/gen-licenses.ts`) |
| dotenv | Environment loader bundled into `server.mjs` | BSD-2-Clause | `npm-server-notices.txt` |
| Python 3 runtime | Runs the frozen SDR bridge | PSF-2.0 | Copied to `resources\bridge\_internal\licenses\` at build time |
| NumPy | Bridge DSP | BSD-3-Clause (OpenBLAS BSD-3-Clause; GCC runtime GPL-3.0 with Runtime Library Exception) | Its `*.dist-info` licence files ship with the bridge |
| websockets | Bridge connection | BSD-3-Clause | `*.dist-info` ships with the bridge |
| pySerial | CAT control | BSD-3-Clause | `*.dist-info` ships with the bridge |
| PyInstaller bootloader | Starts the frozen bridge on Linux (Windows uses the official PSF-signed Python 3.12 embeddable runtime) | GPL-2.0 with bootloader exception | The exception allows any licence for the packed program |
| codec2 1.2.0 (libcodec2.dll) | FreeDV 700D / 700E / 1600; M17 voice (Codec 2 3200 / 1600) | LGPL-2.1 | https://github.com/drowe67/codec2 commit `06d4c11e`; separate DLL, replaceable |
| RADE (librade.dll) with Opus 1.6.1 | FreeDV RADE V1 / V2 | BSD-2-Clause (RADE), BSD-3-Clause (Opus) | https://github.com/freedv/rade_c commit `28d4483a` |
| RADE text decoder (rade_text.py port) | RADE callsigns | BSD-2-Clause | freedv-gui `src/rade_text.cpp` |
| Dream DRM receiver (libsdrmedrm.dll) | Built-in DRM decoder, in its own process of the bridge | GPL-2.0-or-later | https://github.com/Drm-tools/dream commit `17871660`; changes and build script: `bridge/drm/build_drm_lib.sh`, `bridge/drm/src/`. Its Journaline decoder (non-commercial licence) is left out |
| inside libsdrmedrm.dll: FFTW 3.3.10 | Fourier transforms of the DRM decoder | GPL-2.0-or-later | https://www.fftw.org; the same script downloads and links it |
| ft8_lib (libftx.dll) | FT8 / FT4 panel: built-in FT8 / FT4 decoder | MIT | https://github.com/kgoba/ft8_lib commit `9fec6ca3`; wrapper `bridge/wsjtx/ftx_wrapper.c`, rebuild with `bridge/wsjtx/build_ftx_lib.sh` |
| SoapySDR and SoapyRemote (libsoapyremote.dll) | Network SDR: SoapyRemote client | BSL-1.0 | https://github.com/pothosware/SoapySDR commit `1cf5a539` and https://github.com/pothosware/SoapyRemote commit `bd10a2e4`; changes in `bridge/soapysdr/src/`, rebuild with `bridge/soapysdr/build_soapy_remote.sh` |
| libairspyhf 1.8.1 (airspyhf.dll) | Airspy HF+ / HF+ Discovery | BSD-3-Clause | https://github.com/airspy/airspyhf commit `eebf116c`; rebuild with `bridge/airspy/build_airspy.sh` |
| libairspy 1.0.12 (airspy.dll) | Airspy R2 / Mini | BSD-3-Clause, MIT | https://github.com/airspy/airspyone_host commit `bd15be38` (before the 2025-06-11 licence change of later versions); same script |
| inside airspyhf.dll and airspy.dll: libusb 1.0.27 | USB | LGPL-2.1 | https://github.com/libusb/libusb/releases/tag/v1.0.27; the same script relinks the DLLs |
| Hamlib 4.7.2 (rigctld.exe, libhamlib-4.dll) | Follow my radio: control of a real radio; its own process | LGPL-2.1-or-later (library), GPL-2.0-or-later (rigctld program) | https://github.com/Hamlib/Hamlib/releases/tag/4.7.2, unchanged; the source is on the same page; `bridge/hamlib/build_hamlib.sh` downloads or rebuilds it |
| Hamlib's Windows runtime files (libusb-1.0.dll, libgcc_s_seh-1.dll, libwinpthread-1.dll) | Needed by Hamlib on Windows | LGPL-2.1-or-later (libusb 1.0.24), GPL-3.0 with GCC Runtime Library Exception (libgcc), MIT and BSD-3-Clause (winpthreads) | From the same Hamlib release. Sources: https://github.com/libusb/libusb/releases/tag/v1.0.24, https://gcc.gnu.org/, https://www.mingw-w64.org/ |
| RTL-SDR Blog driver (rtlsdr.dll) | RTL-SDR Blog V3 / V4 | GPL-2.0-or-later | https://github.com/rtlsdrblog/rtl-sdr-blog, the release the installer build downloaded |

**Linux AppImage / .deb (v0.2.83-alpha)** ("Linux build: system libraries from Ubuntu 22.04" in Settings > Licences) ship the same parts built for Linux (`libcodec2.so`,
`librade.so`, `libsdrmedrm.so`, `libftx.so`, `libsoapyremote.so`, `libairspyhf.so`, `libairspy.so`, from the same commits, and `rigctld`, built from the source of the same Hamlib version) plus:

| Part | Used for | Licence | Source |
|---|---|---|---|
| RTL-SDR Blog driver (librtlsdr.so, commit 81c394d) | RTL-SDR Blog V3 / V4 | GPL-2.0-or-later | https://github.com/rtlsdrblog/rtl-sdr-blog at `81c394da3c97542734d16899d8b34c2fb62d76ba`; `bridge/rtlsdr/build_rtlsdr_linux.sh` rebuilds it |
| libusb 1.0 (Ubuntu 22.04) | USB for the RTL-SDR and Airspy drivers | LGPL-2.1-or-later | Ubuntu `libusb-1.0` source package |
| libudev (Ubuntu 22.04) | used by libusb | LGPL-2.1-or-later | Ubuntu `systemd` source package |
| libcap (Ubuntu 22.04) | used by libudev | BSD-3-Clause | Ubuntu `libcap2` source package |
| libgcc_s, libstdc++ (Ubuntu 22.04) | C / C++ runtime | GPL-3.0 with GCC Runtime Library Exception | Ubuntu `gcc-12` source package |

Full texts: `GPL-3.0.txt`, `GPL-2.0.txt`, `LGPL-2.1.txt`, `LGPL-3.0.txt`, `Apache-2.0.txt`, `RADE-BSD-2-Clause.txt`,
`Opus-BSD-3-Clause.txt`, `RADE-text-BSD-2-Clause.txt`, `ft8_lib-MIT.txt`, `BSL-1.0.txt`, `libairspyhf-BSD-3-Clause.txt`, `libairspy-BSD-MIT.txt`, `GCC-Runtime-Library-Exception.txt`, `winpthreads-MIT-BSD-3-Clause.txt` in [licenses/](licenses/). The bridge folder also keeps
`nrsc5\LICENSE-nrsc5.txt` + `GPL-3.0.txt` and `freedv\LICENSE-*.txt` and `drm\LICENSE-*.txt` and `wsjtx\LICENSE-ft8_lib.txt` and `soapysdr\LICENSE-soapysdr.txt` and `airspy\LICENSE-*.txt` and the texts for Hamlib in `hamlib\` next to the libraries.

## Installed, downloaded or accessed online by you (not shipped)

| Part | Used for | Licence | Notes |
|---|---|---|---|
| SDRplay API 3.x | RSP1A driver | Proprietary freeware (SDRplay) | You install it from sdrplay.com |
| ETSI TETRA speech codec (EN 300 395-2) | TETRA voice | ETSI licence terms | Built on your PC from ETSI's zip (**Help > Install TETRA codec**). Git-ignored and never in the installer. Do not share the built codec |
| External AMBE+2 vocoder (mbelib / mbelib-neo, user-supplied) | Optional AMBE+2 voice (DMR, YSF DN/V-D1, NXDN, P25 Phase 2) | ISC (code); DVSI US patent 8,359,197 B2 until May 2028 | Not shipped. Users supply their own compiled `libmbe` DLL / `.so` (or build locally via **Help > External AMBE+2 Vocoder...**) if permitted by local law |
| nrsc5 (libnrsc5, user-supplied) | Optional HD Radio decoder (FM and AM / MW IBOC) | GPL-3.0-or-later | Not shipped. Users supply their own compiled `libnrsc5` DLL / `.so` (or build locally with `bridge/nrsc5/build_nrsc5.sh`) via **Help > External HD Radio (nrsc5)...** or the WFM / AM HD panel. HD Radio / HDC belong to Xperi |
| FDK AAC 2.0.3 (libfdk-aac, user-supplied) | AAC and xHE-AAC sound of DRM stations | Fraunhofer FDK AAC licence (no patent licence) | Not shipped. Each user builds it from the published source code (**Help > AAC for DRM Radio...**, `bridge/aac_codec/build_aac_codec.py`) or selects their own library. Git-ignored and never in the installer. Do not share it together with SDRME_SDR |
| OpenStreetMap tiles | Background maps Dark and Streets for ADS-B Radar, HFDL Global Map & Aircraft data link | OpenStreetMap ODbL (map data), OSM Foundation tile usage policy | Loaded live online (not shipped) from tile.openstreetmap.org. Attribution: *© OpenStreetMap contributors*. The app shows the tiles with dark colours (Dark) or darkened (Streets). [Tile usage policy](https://operations.osmfoundation.org/policies/tiles/); [report a map error](https://www.openstreetmap.org/fixthemap) |
| OpenTopoMap tiles | Background map Terrain for ADS-B Radar, HFDL Global Map & Aircraft data link, when chosen | CC-BY-SA 3.0 (map data: OpenStreetMap ODbL, SRTM) | Loaded live online (not shipped). Attribution: *Map data: © OpenStreetMap contributors, SRTM \| Map style: © [OpenTopoMap](https://opentopomap.org/about) ([CC-BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/))*. The app shows the tiles darkened |
| NASA GIBS satellite imagery | Background map Satellite (Blue Marble) for ADS-B Radar, HFDL Global Map & Aircraft data link, when chosen | NASA open data ([data use guidance](https://www.earthdata.nasa.gov/learn/use-data/data-use-policy)), with acknowledgement | Loaded live online (not shipped). We acknowledge the use of imagery provided by services from NASA's Global Imagery Browse Services (GIBS), part of NASA's Earth Science Data and Information System (ESDIS). NASA does not endorse this app |
| Google Earth (Pro and web) | Shows the ADS-B aircraft live when the user clicks **Open live in Google Earth** or **Live on the web**; the KML files point to two symbols on Google's server | Proprietary, [Google Earth terms](https://www.google.com/help/terms_maps/) | Not shipped and not needed: a separate program that the user installs, or the website earth.google.com. The app sends nothing to Google by itself. With **Live on the web**, the website in the user's browser reads the aircraft from the app, without the position of the station. Google Earth itself loads its maps and the symbols |
| ADSBdb, HexDB and adsb.lol | Public aircraft metadata, photo & route lookup (ADS-B / HFDL / ACARS / VDL2) | Public aviation lookup APIs | Queried live on demand; cached locally in memory |
| Wikidata and Wikimedia Commons | Ship details & photos for ship numbers (MMSI) in the DSC log | Wikidata: CC0 1.0. Photos: the licence shown with each one (mostly Creative Commons) | Queried live when you click a ship number; the photo's author and licence are shown with it. The MarineTraffic and VesselFinder buttons only open their web pages; no data is read from them. Not affiliated |
| NOAA Space Weather Prediction Center | Solar flux, Kp index and forecast, X-ray flares and NOAA scales in the Propagation window | Public domain (US government data) | Loaded live from services.swpc.noaa.gov while the window is open or its alert is on. NOAA does not endorse this app |
| HamQSL.com solar data (N0NBH) | Band conditions by day and night in the Propagation window | Free online service, with credit; no formal licence | Loaded live from hamqsl.com, at most once per hour as the author asks. By Paul L. Herrman, N0NBH. Not affiliated |
| KiwiSDR public list and receivers | KiwiSDR web receivers as a signal source | Online service; each receiver belongs to its owner, who sets the rules | The app connects only to the receiver you choose, after **Connect**. The list is the public data file of the map of public KiwiSDRs, <http://rx.linkfanel.net/> (Dyatlov map maker by Pierre Ynard), which is made from the list on kiwisdr.com. No licence or terms of use for this data were found (checked 2026-12-28), so it is not shipped with the app: your own copy is loaded when you open the drop-down and kept 30 minutes. The owner sees your IP address and frequency. The client in the bridge was written for SDRME_SDR; it contains no code of the projects below (see *Used as references only*). KiwiSDR is a project of its own; not affiliated |
| retlector.eu TLE satellite feed | Active satellite TLEs (SSTV Doppler correction) | Public TLE data feed | Fetched on demand; cached locally for 6 hours |
| PSK Reporter and WSPRnet | Opt-in FT8 / FT4 / WSPR reception spot reporting | Public amateur-radio reception networks (see each service's terms) | Disabled by default. Uploads to `report.pskreporter.info:4739` (IPFIX/UDP) and `https://wsprnet.org/post` (HTTP) |
| WSJT-X 2.x (jt9, wsprd) | FT8 / FT4 panel: JT65, JT9, JT4, Q65, FST4, FST4W, WSPR (optional; also FT8 / FT4 when chosen) | GPL-3.0 | Not included: install WSJT-X from https://wsjt.sourceforge.io/wsjtx.html; SDRME_SDR runs its `jt9` / `wsprd` as separate programs. The GridTracker link writes the WSJT-X compatible UDP message format from scratch. WSJT-X is by Joe Taylor, K1JT, and the WSJT Development Group; SDRME_SDR is not affiliated with it |
| faster-whisper, CTranslate2, SentencePiece | Voice Transcription engine | MIT, MIT, Apache-2.0 | `pip install -r bridge/requirements-stt.txt` |
| Whisper speech models | Voice Transcription | MIT (OpenAI) | Downloaded on first use |
| Argos Translate models | Offline translation | Varies per language pair | Downloaded on first use; each package states its licence |
| Web fonts: Inter, IBM Plex Sans, Roboto, JetBrains Mono | UI fonts | SIL Open Font License 1.1 | Loaded from Google Fonts when online |
| Dream DRM receiver (program) | External DRM decoder fed by Wide USB | GPL-2.0-or-later | A separate program; the built-in DRM decoder does not need it |

## Used as references only (no code in SDRME_SDR)

| Project | Checked against | Licence |
|---|---|---|
| OP25, SDRTrunk, MMDVMHost, gr-ysf, DSDcc, JMBE, mbelib-neo | P25 Phase 2 scrambler and ISCH, YSF FICH CRC and interleave, vocoder phase constants | GPL-2.0-or-later / GPL-3.0 |
| M17 specification and libm17 | M17 sync words, randomizer, puncturing, interleaver, Golay, CRC and callsign coding (decoder written from the specification rev 2.1.0; tables and test vectors checked against libm17 1.4.5, https://github.com/M17-Project/libm17) | GFDL-1.3 (specification text), GPL-2.0-or-later (libm17) |
| osmo-tetra | TETRA codec block format and the small portability fixes applied when the ETSI codec is built on your PC | AGPL-3.0 |
| KiwiSDR server (Beagle_SDR_GPS) and kiwiclient | KiwiSDR connection: messages, their order and data formats (https://github.com/jks-prv/Beagle_SDR_GPS, https://github.com/jks-prv/kiwiclient). The client in the Hardware Bridge is its own program; no code copied | Server: mix of LGPL-2.0-or-later, GPL and MIT; kiwiclient: GPL-2.0-or-later |
| Dyatlov map maker | Format of the KiwiSDR list file (https://github.com/priyom/dyatlov); no code copied | GPL-3.0-or-later |
| openHPSDR Protocol 1 description, Hermes Lite 2 wiki and gateware | Hermes Lite 2 / HPSDR connection: packets, settings, gain and filter board (https://github.com/softerhardware/Hermes-Lite2). The driver in the Hardware Bridge is written from the description; no code copied | Several, see the project |
| hl2_tcp, hpsdrconnector, piHPSDR, Quisk, AetherSDR | Cross-checks for the same connection: order of the packets, I/Q order, filter board bits; no code copied | MPL-2.0 (hl2_tcp), Apache-2.0 (hpsdrconnector), GPL-3.0 (piHPSDR, AetherSDR), GPL (Quisk) |
| acarsdec and dumpvdl2 | VHF ACARS and VDL Mode 2: test recording, message texts to compare with, protocol constants (receivers written from the published standards; no code copied) | LGPL-2.0 (acarsdec), GPL-3.0 (dumpvdl2) |
| dumphfdl and liquid-dsp | Cross-checks for ARINC 635 HFDL framing, scrambler, constellation and PDU field conventions (clean-room implementation; no code copied) | GPL-3.0 (dumphfdl), MIT (liquid-dsp) |

Protocol tables (sync words, interleave orders, CRC polynomials) come from the published standards and were
cross-checked against these projects. No code from these GPL / AGPL reference projects is copied into SDRME_SDR; the Hardware Bridge itself is GPL-3.0-or-later.

## Patents and trademarks

- **AMBE, AMBE+2, IMBE**: voice coding methods of Digital Voice Systems, Inc. (DVSI). The decoder code (mbelib) is free;
  the patents are a separate matter. Status as listed on Google Patents (checked 2026-12-16):

  | Codec | Used by | Patent | Status (Google Patents label) |
  |---|---|---|---|
  | IMBE | P25 Phase 1, YSF VW | US 5,226,084 and later full-rate filings | Expired (5,226,084 in 2010) |
  | Voiced phase regeneration | Built-in `mbelib.ts` Natural tone | US 5,701,390 | Expired Feb 2015 |
  | AMBE (original, 3600x2400) | D-Star | US 5,664,051, 5,754,974, 6,199,037, 6,912,496 | Expired (2014, 2015, about 2017-2018, 2022) |
  | AMBE+2 (half-rate, 3600x2450) | DMR, YSF DN/V-D1, NXDN, P25 Phase 2 | [US 8,359,197 B2](https://patents.google.com/patent/US8359197B2/en) "Half-rate vocoder" | **Active in the US until 2028-05-20** (adjusted expiration) — **not shipped in SDRME_SDR** |
  | AMBE+2 | same | EP1465158B1 (Europe) | Expired March 2024 |
  | Transcoding | P25 interoperability | [US 7,634,399 B2](https://patents.google.com/patent/US7634399B2/en) | Expired |

  Google Patents notes that its status is an assumption, not a legal conclusion; continuations, fees and term
  adjustments can change real dates. So the only listed active patent is AMBE+2 in the US, until May 2028. You are
  responsible for following the patent law where you use the software.
- **AAC, xHE-AAC** (sound of DRM radio): covered by patents of several companies, licensed by pools such as Via Licensing
  Alliance. SDRME_SDR does **not** ship an AAC decoder. The FDK AAC licence says that it gives no patent rights. You are
  responsible for following the patent law where you use it.
- **M17, FreeDV**: use Codec 2 and RADE, open-source codecs designed to be free of patent licensing (M17 voice is
  decoded by the same libcodec2 that ships for FreeDV).
- **HD Radio / HDC**: HD Radio is a trademark of Xperi, which owns the HDC codec. nrsc5 decodes HDC without a licence
  from Xperi; SDRME_SDR does not ship precompiled `libnrsc5` binaries. Users may supply their own build for personal listening; selling an HD Radio receiver needs Xperi's licence.
- **TETRA codec**: ETSI's; see above.
- **MP3**: the MP3 patents have expired.

## Source code of the GPL and LGPL parts

These parts come from other projects, which publish their source code at no charge:
- **nrsc5** (optional user-supplied HD Radio): https://github.com/theori-io/nrsc5 (`bridge/nrsc5/build_nrsc5.sh`, `bridge/nrsc5/nrsc5.py` wrapper). Not bundled in SDRME_SDR.
- **RTL-SDR Blog driver**: https://github.com/rtlsdrblog/rtl-sdr-blog/releases (Linux: commit
  `81c394da3c97542734d16899d8b34c2fb62d76ba`).
- **Dream** (DRM): https://github.com/Drm-tools/dream, commit `17871660bf17cb3ff9c1f00a12454e85800e98cf`, with **FFTW** 3.3.10
  (https://www.fftw.org/fftw-3.3.10.tar.gz). Our changes: `bridge/drm/`.
- **codec2** (FreeDV, M17): https://github.com/drowe67/codec2, commit `06d4c11e`.
- **lamejs** (MP3): https://github.com/shijinyu/lamejs (`@breezystack/lamejs 1.2.7`, fork of `zhuker/lamejs`, based on LAME).
- **Linux system libraries**: the Ubuntu 22.04 (jammy) source packages named above (`apt-get source <package>`).

**SDRME_SDR's bridge**, the program that loads these libraries (all except lamejs), is published with every build script
named on this page: https://github.com/luisnjusa/SDRME_SDR-Releases/tree/main/bridge. Each release tag there, from v0.2.98-alpha on, has the source of that version.

The rest of SDRME_SDR — the React/TypeScript screens, browser DSP decoders, and local server — is a separate program
provided free for personal use while its source code remains private. It contains no third-party GPL code (its bundled
npm packages are permissive MIT/ISC/BSD/Apache, plus `lamejs` LGPL-3.0 in its own replaceable Web Worker) and talks to
the GPL-3.0 bridge only over local loopback WebSocket / HTTP connections.
Questions about licences or source code: https://github.com/luisnjusa/SDRME_SDR-Releases/issues.

## Keeping this list current

When a dependency is added or a bundled library changes: update `src/data/thirdPartyCredits.ts` and this file, run
`npm run gen:licenses` for npm packages, add any new licence text to `licenses/`, and run `npm run test:credits`.
