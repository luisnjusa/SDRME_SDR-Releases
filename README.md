<p align="center">
  <a href="https://www.paypal.com/donate/?business=TBENEEKDSCDQE&amp;amount=15&amp;no_recurring=0&amp;item_name=Independent+IT+professional+with+a+love+for+radio+and+telecommunications.+Your+contribution+helps+me+continue+my+work.+Thanks%21&amp;currency_code=USD">
    <img src="https://img.shields.io/badge/Support%20SDRMe%20Spectrum-Donate%20via%20PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate via PayPal" />
  </a>
</p>

<p align="center">
  <img src="docs/guide/hero-banner.svg" alt="SDRMe Spectrum — Real-Time Software Defined Radio Receiver" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/luisnjusa/SDRME_SDR-Releases/releases">
    <img src="https://img.shields.io/badge/Download-Latest%20Release%20(v0.2.101--alpha)-0284c7?style=for-the-badge&logo=github" alt="Download Latest Release" />
  </a>
  <a href="docs/USER_GUIDE.md">
    <img src="https://img.shields.io/badge/Read-Beginner's%20User%20Manual-059669?style=for-the-badge&logo=readthedocs&logoColor=white" alt="Beginner's User Manual" />
  </a>
  <a href="https://github.com/luisnjusa/SDRME_SDR-Releases/issues">
    <img src="https://img.shields.io/badge/Feedback-Report%20a%20Bug-d97706?style=for-the-badge&logo=github" alt="Report a Bug" />
  </a>
  <a href="https://github.com/luisnjusa/SDRME_SDR-Releases/discussions">
    <img src="https://img.shields.io/badge/Community-Discussions-7c3aed?style=for-the-badge&logo=github" alt="Community Discussions" />
  </a>
  <a href="https://www.paypal.com/donate/?business=TBENEEKDSCDQE&amp;amount=15&amp;no_recurring=0&amp;item_name=Independent+IT+professional+with+a+love+for+radio+and+telecommunications.+Your+contribution+helps+me+continue+my+work.+Thanks%21&amp;currency_code=USD">
    <img src="https://img.shields.io/badge/Donate-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate with PayPal" />
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Windows-10%20%2F%2011%20(x64)-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows 10/11 x64" />
  <img src="https://img.shields.io/badge/SDRplay-RSP1A%20%7C%20RSP2%20%7C%20RSPdx%20%7C%20RSPduo-1e40af?style=flat-square" alt="SDRplay RSP1A, RSP2, RSPdx and RSPduo" />
  <img src="https://img.shields.io/badge/RTL--SDR-Blog%20V3%20%7C%20V4-047857?style=flat-square" alt="RTL-SDR Blog V3 and V4" />
</p>

---

**SDRMe Spectrum (`SDRME_SDR`)** turns your **SDRplay RSP1A / RSPdx**, **RTL-SDR Blog V3 / V4** or **Airspy HF+ / R2 / Mini** into a full-featured tabletop communications receiver — with a 60 FPS GPU waterfall, 20 one-click RF bands, `Ctrl+Z` frequency history, built-in **FT8 / FT4 / WSPR** (+ GridTracker 2, PSK Reporter & WSPRnet), **HD Radio**, **P25 / DMR / YSF / M17 / FreeDV** digital voice, AI noise filters, and offline Whisper voice transcription.

<p align="center">
  <img src="docs/guide/snap-main-overview.png" alt="SDRMe Spectrum Main Screen" width="96%" />
</p>

---

## Download & Quick Install

Grab the latest standalone desktop installer from the **[Releases page](https://github.com/luisnjusa/SDRME_SDR-Releases/releases)** (no Python or Node.js required):

| Platform | Download | How to Install |
|---|---|---|
| **Windows 10 / 11 (64-bit)** | `SDRME_SDR-Setup-0.2.101-alpha-x64.exe` | Run the installer (click *More info → Run anyway* if SmartScreen prompts). |

### Minimum & Recommended PC Requirements

| Component | Minimum | Recommended |
|---|---|---|
| **OS** | Windows 10 / 11 (64-bit) | Windows 10 / 11 (64-bit) |
| **CPU** | Dual-core 64-bit (Core i3 / Ryzen 3) | Quad-core 64-bit (Core i5 / Ryzen 5+) for wide spans, multi-RX, DeepFilter 3 & Whisper |
| **RAM** | 4 GB | 8 GB+ |
| **Graphics** | WebGL2-capable GPU / integrated graphics | Hardware-accelerated WebGL2 GPU (60 FPS waterfall & 3D spectrum) |
| **Storage** | ~600 MB free | 1 GB+ free (for optional neural/Whisper models & recordings) |
| **USB & Audio** | 1 USB 2.0/3.0 port + speakers/headphones | Direct motherboard USB port (avoid unpowered hubs) |

<details>
<summary><strong>One-time radio USB driver checklist (click to expand)</strong></summary>

- **Windows — SDRplay RSP1A / RSP2 / RSPdx / RSPduo**: Install the free [SDRplay API](https://www.sdrplay.com/api/) (v3.07 or newer). If you already use SDRuno, SDRconnect, or SDR-Console, you already have it.
- **Windows — RTL-SDR Blog V3 / V4**: Install the **WinUSB** driver on `Bulk-In, Interface (Interface 0)` using [Zadig](https://zadig.akeo.ie/).

</details>

<details>
<summary><strong>Choosing the Antenna Input on multi-port SDRplay radios (RSP2 / RSP2pro, RSPdx / RSPdx-R2, RSPduo)</strong></summary>

After clicking **Connect** under **Signal Source → SDR Live**, an **Antenna** row appears automatically above the IF AGC / Notch / Bias-T buttons (not shown on single-port RSP1A/RSP1B). Click the socket your antenna is plugged into — your choice is remembered:

| Radio | Antenna Buttons | Notes |
|---|---|---|
| **RSPdx / RSPdx-R2** | **A**, **B**, **C** | `A`/`B`: SMA (`1 kHz – 2 GHz`), `C`: BNC (`1 kHz – 200 MHz`). Bias-T powers **B**. |
| **RSP2 / RSP2pro** | **A**, **B**, **Hi-Z** | `A`/`B`: 50 Ω SMA, **Hi-Z**: high-impedance HF wire input (`1 kHz – 30 MHz`, below `60 MHz`). Bias-T powers **B**. |
| **RSPduo** | **Tuner 1**, **Tuner 2**, **Hi-Z** | Two 50 Ω SMA tuners (one at a time) + Tuner 1 **Hi-Z** (`1 kHz – 30 MHz`). Bias-T powers **Tuner 2**. |

</details>

---

## Visual Tour

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/guide/snap-vfo-faceplate.png" alt="Radio Faceplate" width="100%" />
      <p align="center"><strong>Tabletop Radio Faceplate</strong><br/>Big frequency digits, <code>Ctrl+Z</code> history, Mode &amp; FT8 pills, Tune/AF knobs, 3D S-Meter, and 20 RF Band presets with per-band memory.</p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/guide/snap-ft8-panel.png" alt="FT8 / FT4 Digital Modes" width="100%" />
      <p align="center"><strong>Built-In FT8 / FT4 / WSPR (Receive Only)</strong><br/>One-click engage clears filters &amp; tunes the band, plots live in GridTracker 2, and optionally reports spots to PSK Reporter &amp; WSPRnet.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/guide/snap-freq-manager.png" alt="Frequency Manager" width="100%" />
      <p align="center"><strong>Frequency Manager &amp; Banks 1–9</strong><br/>Station manager in its own window with spectrum markers and full SDR-Console XML import/export.</p>
    </td>
    <td width="50%" valign="top">
      <img src="docs/guide/snap-settings-appearance.png" alt="Themes and S-Meters" width="100%" />
      <p align="center"><strong>6 Themes, 6 S-Meters &amp; 5 VFO Styles</strong><br/>Dark, Black, Night (red), Green, Light &amp; Sepia themes, realistic 3D analog/LED S-meters, and Amber/Teal/Green VFO styles.</p>
    </td>
  </tr>
</table>

---

## Highlights at a Glance

- **Spectrum & Waterfall** — 60 FPS WebGL2 GPU waterfall, **3D Spectrum** view, deep zoom down to `500 Hz`, Peak Hold, custom palettes, and UTC/Local time stamps.
- **All-Mode Reception** — AM (**+ AM/MW HD Radio**), NFM, WFM (Stereo + RDS + **FM HD Radio HD1–HD8**), LSB, USB, **ADS-B 1090 MHz Aircraft Radar**, **Viterbi CW Morse**, **RTTY**, **NAVTEX**, **Maritime DSC (ITU-R M.493)**, **PSK31**, **FreeDV**, **M17**, **P25 Phase 1 & 2** (auto C4FM/LSM + trunk following), **DMR**, **YSF**, **NXDN**, **D-STAR**, **TETRA**, and **POCSAG**.
- **Pictures: SSTV & WEFAX** — 20 SSTV modes and HF weather charts, drawn line by line, straightened and saved automatically, with a weak-signal detector that keeps thin chart lines, and Doppler correction for FM satellites.
- **Multi-Monitor** — Open decoded text, FT8/FT4, transcription, pictures, the Frequency Manager and the shortwave schedule in their own windows, on any monitor, with a see-through slider.
- **Airspy & Upconverters** — Airspy HF+ / R2 / Mini on USB, and a frequency offset for the Ham It Up and SpyVerter. *(Airspy is tested with simulated radios only so far; reports are welcome.)*
- **Network SDR** — Use a radio on another device, such as a Raspberry Pi, through `rtl_tcp`, `rsp_tcp`, SpyServer or SoapyRemote.
- **FT8 / FT4 / WSPR** — Built-in FT8/FT4 decoder (+ JT65, JT9, JT4, Q65, FST4, FST4W & WSPR with WSJT-X installed), **GridTracker 2** UDP, opt-in **PSK Reporter** & **WSPRnet**, and automatic filter bypass/restore.
- **Audio Cleanup & AI** — Adaptive Noise Filter, **Smart (RNNoise)** & **Super (DeepFilterNet 3)** AI voice filters, Impulse & Wideband Noise Blankers, Auto/I-Q Notch, and offline Whisper **Voice Transcription & Translation**.
- **Station Tools** — Up to **6 simultaneous receivers**, **EiBi Shortwave Schedule** (names stations live on screen), Audio MP3, Screen MP4, I/Q WAV recording/playback, and **CAT Control** (Kenwood TS-2000 & Hamlib `rigctld`).

---

## Documentation & Feedback

- 📖 **[Beginner's Illustrated User Manual](docs/USER_GUIDE.md)** — plain-language guide with custom SVG diagrams, screenshots, keyboard shortcuts, glossary, and troubleshooting *(also built into the app under **Settings > Help** or **F1**, with **Print / Save PDF**)*.
- 📝 **[Release Notes](RELEASE_NOTES.md)** — full changelog for every version.
- 🗺️ **[Roadmap](docs/ROADMAP.md)** — what works today and what is planned.
- ⚖️ **[Licence (GPL-3.0)](LICENSE)** and **[third-party notices](THIRD_PARTY_NOTICES.md)** — every part the app uses, with the [full licence texts](licenses/).
- 🔧 **[Bridge source code](bridge/README.md)** — the program that connects the app to your radio, with its build steps (GPL-3.0).
- 💬 **[Community Discussions](https://github.com/luisnjusa/SDRME_SDR-Releases/discussions)** — general feedback, questions, setup tips, and reception reports.
- 🐛 **[Report a Bug](https://github.com/luisnjusa/SDRME_SDR-Releases/issues/new?template=bug_report.md)** or 💡 **[Request a Feature](https://github.com/luisnjusa/SDRME_SDR-Releases/issues/new?template=feature_request.md)** — feedback from testing is always welcome!

---

## Support the Project

Independent IT professional with a love for radio and telecommunications. If **SDRMe Spectrum** is useful at your station, your contribution helps me continue building and improving it. Thank you!

<p>
  <a href="https://www.paypal.com/donate/?business=TBENEEKDSCDQE&amp;amount=15&amp;no_recurring=0&amp;item_name=Independent+IT+professional+with+a+love+for+radio+and+telecommunications.+Your+contribution+helps+me+continue+my+work.+Thanks%21&amp;currency_code=USD">
    <img src="https://img.shields.io/badge/Support%20SDRMe%20Spectrum-Donate%20via%20PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate via PayPal" />
  </a>
</p>
