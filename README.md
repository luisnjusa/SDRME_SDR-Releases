# SDRMe Spectrum (`SDRME_SDR`) — Public Releases

Welcome to the public download & documentation repository for **SDRMe Spectrum (`SDRME_SDR`)** — a real-time Software Defined Radio (SDR) receiver for **SDRplay RSP1A / RSPdx / RSPdx-R2** and **RTL-SDR Blog V3 / V4** radios.

![SDRMe Spectrum main screen](docs/guide/snap-main-overview.png)

## Download Latest Release

👉 **[Download the latest Windows & Linux installers from the Releases page](https://github.com/luisnjusa/SDRME_SDR-Releases/releases)**

### Windows 10 / 11 (64-bit)
1. Install your radio's USB driver once:
   - **SDRplay RSP1A / RSPdx**: install the free [SDRplay API](https://www.sdrplay.com/api/) (v3.07 or newer).
   - **RTL-SDR Blog V3 / V4**: install the **WinUSB** driver on `Bulk-In, Interface (Interface 0)` using [Zadig](https://zadig.akeo.ie/).
2. Download and run `SDRME_SDR-Setup-<version>-x64.exe` from the [Releases page](https://github.com/luisnjusa/SDRME_SDR-Releases/releases).
3. Launch **SDRME_SDR**, choose **SDR Live**, click **Connect**, then press **Start Audio**.

### Linux (64-bit PC, `x86_64` / `amd64`)
- **Ubuntu, Debian & Mint**: download `SDRME_SDR-<version>-linux-amd64.deb` and install with:
  ```bash
  sudo apt install ./SDRME_SDR-<version>-linux-amd64.deb
  ```
- **Other Linux distributions**: download `SDRME_SDR-<version>-linux-x86_64.AppImage`, make it executable (`chmod +x`), and launch it.

---

## Documentation & Feedback

- 📖 **[Beginner's Illustrated User Manual](docs/USER_GUIDE.md)** — plain-language guide with diagrams, live screen snapshots, shortcuts, glossary, and troubleshooting (also built into the app under **Settings > Help** or **F1**, with **Print / Save PDF**).
- 📝 **[Release Notes](RELEASE_NOTES.md)** — full version history and latest improvements.
- 💬 **[Report a Bug or Share Feedback (Issues)](https://github.com/luisnjusa/SDRME_SDR-Releases/issues)** — let us know how your test build works!

---

## Key Highlights
- **Wideband Live Spectrum & 60 FPS GPU Waterfall** (2D + 3D spectrum, deep zoom down to 500 Hz, custom palettes, Peak Hold, UTC/Local time stamps).
- **20 RF Band Presets** (`LW` through `7/800`) with per-band memory and **`Ctrl+Z` / `Ctrl+Y` frequency history**.
- **All-Mode Reception**: AM, NFM, WFM (Stereo + RDS + **HD Radio**), LSB, USB, CW (**Viterbi Morse decoder**), **FreeDV**, **M17**, **P25 Phase 1 & 2** (with auto C4FM/LSM & trunk following), **DMR**, **YSF**, **NXDN**, **D-STAR**, **TETRA**, and **POCSAG**.
- **Built-in FT8 / FT4 & Weak-Signal Modes (Receive Only)** with **GridTracker 2** UDP, opt-in **PSK Reporter** and **WSPRnet** spot reporting, and automatic noise-filter bypass/restore.
- **Voice Cleaning & Offline Transcription**: adaptive Noise Filter, **Smart (RNNoise)** & **Super (DeepFilterNet 3)** AI voice filters, Noise Blankers, Auto/I-Q Notch, and local offline Whisper **Voice Transcription & Translation**.
- **Multi-Receiver, Recording & Station Tools**: up to 6 simultaneous receivers, **EiBi Shortwave Schedule**, **Frequency Manager** (with SDR-Console import/export), Audio MP3, Screen MP4, I/Q WAV playback, and **CAT Control**.
