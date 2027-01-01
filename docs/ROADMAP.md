<!--
Changelog (UTC):
- 2027-01-01T23:50:00Z: Generated docs/ROADMAP.md & docs/roadmap-infographic.svg (v0.2.114-alpha) from src/data/roadmapData.ts via npm run gen:roadmap.
-->
# SDRME_SDR — Visual Roadmap & System Infographic

**Current version:** `v0.2.114-alpha` (2027-01-01) · **Progress:** **88 live** / **32 planned** (**73%** across 10 core subsystems)

> **Interactive view inside the app:** Open **Settings → Roadmap** in SDRME_SDR to click any subsystem or sub-function, filter Live vs. Planned, search, inspect where each feature lives, or switch to the zoomable **Infographic Poster** view.

## Visual Infographic Flowchart

![SDRME_SDR System Architecture and Roadmap Infographic](roadmap-infographic.svg)

*[Open full-resolution SVG](roadmap-infographic.svg) · Related docs: [README.md](../README.md) · [RELEASE_NOTES.md](../RELEASE_NOTES.md) · [User Guide](USER_GUIDE.md)*

## Interactive Signal & Milestone Flow (Mermaid)

```mermaid
flowchart TB
  classDef liveNode fill:#0d1a2d,stroke:#22d3ee,stroke-width:2px,color:#f1f5f9;
  classDef dspNode fill:#0d2220,stroke:#34d399,stroke-width:2px,color:#f1f5f9;
  classDef digNode fill:#1a1530,stroke:#a78bfa,stroke-width:2px,color:#f1f5f9;
  classDef appNode fill:#221c10,stroke:#fbbf24,stroke-width:2px,color:#f1f5f9;
  classDef platNode fill:#151933,stroke:#818cf8,stroke-width:2px,color:#f1f5f9;

  subgraph S1["01 · RF FRONT-END"]
    rf_source["<b>Signal Sources & SDR Hardware</b><br/>17 live · +6 planned"]
  end

  subgraph S2["02 · TUNING & SPECTRUM"]
    tuning["<b>VFO, Multi-Receiver & S-Meters</b><br/>12 live · +1 planned"]
    spectrum["<b>FFT Spectrum, Waterfall & 3D</b><br/>6 live · +3 planned"]
  end

  subgraph S3["03 · DEMODULATION & DSP"]
    analog_demod["<b>Analog Demodulators & HD Radio</b><br/>5 live · +2 planned"]
    digital_decoders["<b>Digital Voice & Data Decoders</b><br/>17 live · +7 planned"]
    audio_dsp["<b>Noise Filter, Squelch & Audio Out</b><br/>7 live"]
  end

  subgraph S4["04 · INTELLIGENCE, SCHEDULES & I/O"]
    voice_stt["<b>Voice Transcription & Translation</b><br/>6 live · +2 planned"]
    schedules_mem["<b>Frequency Manager & EiBi Schedule</b><br/>5 live · +2 planned"]
    record_cat["<b>Recording & External CAT Control</b><br/>3 live · +4 planned"]
  end

  subgraph S5["05 · PLATFORM & NEXT HORIZONS"]
    platform_roadmap["<b>Platform, Settings & Satellites</b><br/>10 live · +5 planned"]
  end

  rf_source --> tuning
  rf_source --> spectrum
  rf_source --> record_cat
  tuning --> analog_demod
  tuning --> digital_decoders
  tuning --> voice_stt
  spectrum --> tuning
  analog_demod --> audio_dsp
  digital_decoders --> audio_dsp
  digital_decoders --> voice_stt
  audio_dsp --> voice_stt
  audio_dsp --> record_cat
  voice_stt -.-> platform_roadmap
  schedules_mem -.-> tuning
  schedules_mem -.-> spectrum
  schedules_mem -.-> platform_roadmap
  record_cat -.-> tuning
  record_cat -.-> platform_roadmap

  class rf_source,tuning,spectrum liveNode;
  class analog_demod,audio_dsp dspNode;
  class digital_decoders digNode;
  class voice_stt,schedules_mem,record_cat appNode;
  class platform_roadmap platNode;
```

## Stage-by-Stage Capability & Roadmap Matrix

### Stage 1 · RF Front-End (17/23 Live · 74%)
*Hardware capture, simulator & baseband I/Q input*

#### Signal Sources & SDR Hardware

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **RSP1A Native Bridge** | `v0.1.1` | Left panel → Signal Source → SDR Live | Direct native sdrplay_api.dll / SDRplayAPIService connection with one-click Connect, stream watchdog, and dedicated waterfall FFT thread. |
| ✅ Live | **RTL-SDR Blog V3 / V4** | `v0.2.62` | Left panel → Signal Source → SDR Live → Hardware | Native ctypes rtlsdr.dll / librtlsdr driver + rtl_tcp relay supporting RTL-SDR Blog V4 (built-in 28.8 MHz HF upconverter, 500 kHz – 1.76 GHz) and V3 (auto Q-branch Direct Sampling <24 MHz), exact hardware gain table, Tuner & RTL Digital AGC, PPM calibration, and 4.5 V Bias-T. |
| ✅ Live | **Network SDR Sources (rtl_tcp, rsp_tcp, SpyServer, SoapyRemote)** | `v0.2.95` | Left panel → Signal Source → SDR Live → Hardware → Network SDR | Receive from a radio on another device, such as a Raspberry Pi, by host or IP address and port: rtl_tcp (RTL-SDR), rsp_tcp (SDRplay), SpyServer (Airspy One / HF+ / RTL-SDR) and SoapyRemote (in the installers since v0.2.96). The address is remembered. rtl_tcp confirmed live; the others checked with simulated radios. |
| ✅ Live | **Signal Source in the Top Bar** | `v0.2.108-alpha` | Top bar | The top bar always shows which source is in use (radio, network radio, KiwiSDR, I/Q file) and whether it is live, connecting, failed or off. |
| ✅ Live | **KiwiSDR Web Receivers** | `v0.2.108-alpha` | Left panel → Signal Source → SDR Live → Hardware → KiwiSDR | Listen to HF (usually 0 to 30 MHz) through a public KiwiSDR on the internet, picked from a list, on a world map or by address. Bands outside its range are off, a pop-up says why a connection ended, and each owner's limits are kept. Confirmed with real receivers. |
| ✅ Live | **Airspy HF+ / R2 / Mini (USB)** | `v0.2.98` | Left panel → Signal Source → SDR Live → Hardware | Airspy HF+, HF+ Discovery, R2 and Mini connected by USB, library included: AGC, attenuator and preamp (HF+), linearity / sensitivity gain and Bias-T (R2 / Mini), bandwidth list from the radio, SpyVerter for HF on an R2 / Mini. Checked with simulated radios. |
| ✅ Live | **Upconverter Offset (Ham It Up, SpyVerter)** | `v0.2.98` | Left panel → Signal Source → SDR Live → Upconverter offset | Frequency offset for a converter in the antenna line: 125 MHz (NooElec Ham It Up), 120 MHz (SpyVerter) or any value in MHz. The app shows the frequency on the air; only the radio is tuned to the converted one. Checked with a simulated radio. |
| ✅ Live | **SDRplay RSPdx / RSPdx-R2** | `v0.2.77` | Left panel → Signal Source → SDR Live | Antenna A / B / C, HDR mode below 2 MHz (fixed HDR tuner frequency, spectrum kept on the app's axis), RSPdx LNA tables (19–28 states), Bias-T on port B, MW/FM & DAB notches, and opening the SDRplay radio picked under Hardware. |
| ✅ Live | **SDRplay RSP2 / RSP2pro & RSPduo** | `v0.2.92` | Left panel → Signal Source → SDR Live → Antenna | Antenna A / B / Hi-Z on the RSP2 / RSP2pro, Tuner 1 / Tuner 2 / Hi-Z on the RSPduo (single-tuner mode, tuner swap while streaming), each model's LNA tables, Bias-T on its port and the right notches. |
| ✅ Live | **250 kHz – 10 MHz Spans** | `v0.2.41` | Spectrum toolbar → BW selector | Selectable IF / ADC sample rates from 250 kHz up to 10 MHz (RSP1A) and 250 kHz – 3 MHz (RTL-SDR) with real-time Bridge DSP load and audio buffer monitoring. |
| ✅ Live | **LNA Auto & IF AGC** | `v0.2.60` | Left panel → Signal Source → LNA / IF Gain | Calmed automatic LNA stepping paired with hardware IF AGC, live PowerOverload readback, and per-band gain steps shown in dB. |
| ✅ Live | **Low-IF, LO Plan & I/Q Cancel** | `v0.1.6` | Left panel → Signal Source → Anti-Ghost controls | Low-IF 1.62 / 2.048 MHz modes, selectable HF upconverter LO plans (120/144/168 MHz), Blind Circularity I/Q mirror suppressor, and Shift LO Ghost Test. |
| ✅ Live | **Notches & Bias-T** | `v0.1.7` | Left panel → Signal Source | Hardware MW/AM Broadcast, DAB, and RF notch filters plus Bias-T toggle (always resets off on restart for antenna safety). |
| ✅ Live | **RF Simulator & Digital Lab** | `v0.2.6` | Settings → RF Simulator (Show RF Sim), then Left panel → Signal Source → RF Sim | Synthetic HF/VHF/UHF bands plus test carriers for DMR, YSF, P25, D-Star, NXDN, TETRA, CW, and POCSAG without hardware connected. |
| ✅ Live | **I/Q WAV Baseband Playback** | `v0.1.3` | Left panel → Signal Source → I/Q WAV | Load recorded 16-bit stereo I/Q WAV captures to replay, re-tune, and re-demodulate off-air signals offline. Since v0.2.69: play, pause, stop, rewind / forward by 5, 15, 30 s or a custom step, a seek bar with elapsed / total time, and Loop on / off. |
| ✅ Live | **RF Sensitivity & Selectivity Tools** | `v0.2.64` | Left panel → Signal Source → RF Front-End Tools | Optimize gain (measures every LNA / tuner gain step, keeps the least gain with the best SNR; large button and a pill under the S-meter since v0.2.114), wideband noise blanker on the full-rate stream (threshold down to 2.0x extreme since v0.2.70; in the Noise Filter section since v0.2.72), IF AGC setpoint, ADC bits readout, RTL-SDR narrow tuner filter; steep FIR channel filters for CW / NFM / digital, CW narrow decode filter and I/Q notch before demod. |
| 🟡 Planned | **Combined 1 dB RF Gain Table** | — | Planned · Signal Source | Unified SDRuno-style RF Gain slider in 1 dB steps combining LNA state and IF gain reduction when IF AGC is off. |
| 🟡 Planned | **Icom IC-R8600 (USB I/Q)** | — | Planned · Signal Source | Use the Icom IC-R8600 as a live source over its I/Q OUT USB port, up to 4.48 MHz wide. Researched only; needs a tester with the radio. |
| 🟡 Planned | **RX888 MkII** | — | Planned · Signal Source | Use the RX888 MkII through Network SDR (Soapy) first, then directly over USB 3.0: HF up to about 64 MHz, later VHF / UHF. Researched only; needs a tester with the radio. |
| 🟡 Planned | **Microtelecom Perseus SDR** | — | Planned · Signal Source | 14-bit direct-sampling HF receiver (10 kHz – 30 MHz, 48 kSPS – 2.0 MSPS). Usable today via SoapySDRServer + SoapyPerseus; native USB bridge driver and preselector/attenuator UI planned. |
| 🟡 Planned | **Full RSP Family & HackRF** | — | Planned · RF Front-End | Remaining SDRplay controls (RSP1B LNA table, RSPduo dual-tuner / diversity mode), plus HackRF connected directly by USB. |
| ✅ Live | **Hermes Lite 2 / openHPSDR (network)** | `v0.2.112` | Left panel → Signal Source → SDR Live → Hardware → Hermes Lite 2 / HPSDR | Receive only, over the network cable: found by itself, 192 or 384 kHz up to 38.4 MHz, gain, N2ADR filter board. Tested with a simulated radio only so far, not with a real one. |
| 🟡 Planned | **ADALM-Pluto (up to 6 GHz)** | — | Planned · Signal Source | Future enhancement: the PlutoSDR as a normal radio option, receive only, with tuning up to 6 GHz (the app stops at 2 GHz today). A user with the radio offered a driver and testing. |

### Stage 2 · Tuning & Spectrum (18/22 Live · 82%)
*VFOs, multi-receiver slicing, FFT & 3D waterfall*

#### VFO, Multi-Receiver & S-Meters

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **VFO Faceplate, Knob & Direct** | `v0.2.61` | Top VFO faceplate | Recessed glass frequency digits (scroll or right-click a digit to round), tactile rotary Tune knob, Direct MHz entry, and AF Volume/Mute knob with +12 dB linear boost past 0 dB plus EQ button. |
| ✅ Live | **Up to 6 Parallel Receivers** | `v0.2.35` | Receivers strip → + Add receiver | Run RX1–RX6 simultaneously within spans up to 2 MHz, each with its own colour, frequency, mode, squelch, Solo/Mute, and audio mix. |
| ✅ Live | **Click-to-Tune, Drag Edges & AFC** | `v0.2.39` | Spectrum canvas & Demodulator panel | Single-click tunes VFO (double-click re-centres radio), drag individual USB/LSB/AM passband edges on the FFT, and enable FM AFC frequency tracking. |
| ✅ Live | **Editable RF Band Buttons & Regional Plans** | `v0.2.94` | Top VFO faceplate → Band rows & Settings → Band Buttons | Customizable tactile Band preset buttons under Step (up to 30) with per-band memory, one-click ITU Region 2 / UK-Europe Region 1 (4m, PMR, 9 kHz MW) / Asia-Pacific Region 3 starter plans, and Reset to Default. |
| ✅ Live | **Contour ShuttlePRO v2 / ShuttleXpress Wheel** | `v0.2.94` | Settings → ShuttlePRO | Native USB WebHID tuning wheel support (Desktop app, Chrome, Edge; disabled by default): inner jog wheel, spring-loaded outer shuttle ring (-7..+7), Live Hardware Monitor, 15 programmable buttons, and Reset to Default. |
| ✅ Live | **Frequency History (Ctrl+Z / Ctrl+Y)** | `v0.2.84` | Top VFO faceplate → above Direct / Bookmark | Step back (Ctrl+Z) and forward (Ctrl+Y / Ctrl+Shift+Z) across up to 50 recently tuned stations (frequency, mode, filter, step) with compact Back / History / Forward buttons and a recent-station dropdown above Direct. |
| ✅ Live | **Mode Pills under the VFO** | `v0.2.73` | Top VFO faceplate → under the frequency | One-click pills under the frequency readout: Digital, AM, NFM, WFM, LSB, USB, CW; Digital swaps to the decoders in two groups with a switch, HF (FT8/FT4, RTTY, CW, PSK31, NAVTEX, DSC, ALE, HFDL, DRM, FreeDV, WEFAX, SSTV) and V/U (DMR, YSF, P25, NXDN, D-STAR, M17, TETRA, ADS-B, POCSAG, SSTV), picked by the tuned frequency. Lit amber on the current mode, always in sync with the Demodulator. |
| ✅ Live | **3D Hardware S-Meters (6 Styles)** | `v0.2.61` | Settings → Appearance → S-Meter | Choose Digital LED Bar, Analog Amber, Analog Vintage (FT-101), Analog Horizontal (Ivory & Warm Glow), or Slim Bar — all calibrated to S9 = −54 dBFS. |
| ✅ Live | **Frequency Display Styles (5 Looks)** | `v0.2.71` | Settings → Appearance → Frequency Display | Classic dark window, or a vintage backlit Amber LCD, Light Amber LCD, Green LCD or glowing Teal VFD for the frequency readout; set on its own, so any display mixes with any S-meter. |
| ✅ Live | **Spectrum Bevel** | `v0.2.80` | Settings → Appearance → Spectrum Bevel | Recessed bevel frame with rounded corners around the spectrum and waterfall; paint-only overlay that never resizes the display or blocks clicks; follows the theme; on by default. |
| ✅ Live | **Button Click Sound** | `v0.2.112` | Settings → Appearance → Button Click Sound | Short key click on the buttons of the radio panel, with a volume control; plays on the default device, never in recordings; on by default. |
| ✅ Live | **Station Location & Recordings Folder** | `v0.2.113` | Settings → Station & Folders | One location (city, grid or coordinates) for ADS-B, HFDL, Propagation, satellites and FT8 / FT4, and one folder for all recordings. |
| 🟡 Planned | **Per-RX Routing, Drag & Scan** | — | Planned · Receivers strip | Drag RX2–RX6 markers on the spectrum, route each receiver to its own audio device or L/R channel, record per-RX, and add priority channel scanning. |

#### FFT Spectrum, Waterfall & 3D

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **WebGL2 Waterfall (64k/128k)** | `v0.1.3` | Main display → FFT selector | GPU-accelerated scrolling waterfall with per-row RG32F frequency projection and rolling-overlap 64k/128k FFT slices for razor-sharp zoomed signals. |
| ✅ Live | **Deep Zoom (to 500 Hz) & Auto Floor/Range** | `v0.2.25` | Right vertical display rail | Smooth log-scale zoom slider down to a 500 Hz wide view (v0.2.78; was 64× / 10 kHz), a zoom FFT that gives the zoomed view its own ~2 Hz bins, Ctrl+Wheel gliding zoom, Shift+drag panning, and automatic Floor/Range band tracking on the right vertical rail. v0.2.98: drag the line between spectrum and waterfall to resize them. |
| ✅ Live | **3D Spectrum Surface (WebGL2)** | `v0.2.58` | Spectrum toolbar → 3D toggle + tilt | Toggle 3D mode with adjustable tilt slider to view carriers as colour-mapped ridges receding in time while keeping full click-to-tune and audio safety. |
| ✅ Live | **Signal-Aware Peak Hold** | `v0.2.61` | Spectrum toolbar → Peak / Clr | Tracks the displayed smoothed trace, holds real signals (> 7.5 dB above floor) firmly at their true dB level while relaxing noise-floor jitter, and resets on gain/retune. |
| ✅ Live | **Floating Palette Editor & XML Import** | `v0.2.102` | Spectrum toolbar → Palette / Edit | Built-in palettes plus a floating non-modal Palette Editor (side-by-side live FFT/waterfall preview with no dimmed backdrop), free stop dragging past neighbors, and XML import/export. |
| ✅ Live | **Audio Spectrum & Oscilloscope** | `v0.2.40` | Bottom collapsible strip | Foldable bottom scopes row plotting real-time pre/post noise-filter audio spectrum and demodulated AF waveform. |
| 🟡 Planned | **Overview Strip & IF Mini-Panel** | — | Planned · Display | Full-span overview strip under the waterfall showing the zoomed slice, plus a compact zoomed IF spectrum/waterfall mini-panel. |
| 🟡 Planned | **Spectrum / Waterfall in Its Own Window** | — | Planned · Display | Pop out the spectrum and waterfall to another monitor, and Back. Needs care so that drawing on a large monitor never causes audio gaps. |
| 🟡 Planned | **Signal History Plotter & 3D Orbit** | — | Planned · Display | Dedicated Signal History window plotting 50 ms RSSI/SNR fading curves with CSV export, plus interactive 3D camera yaw orbit and FFT window choices. |

### Stage 3 · Demodulation & DSP (29/38 Live · 76%)
*Analog modes, digital voice/data decoders & audio cleanup*

#### Analog Demodulators & HD Radio

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **AM / USB / LSB Custom Edges** | `v0.2.39` | Left panel → Demodulator → Filter Definitions | Independent Low/High SSB passband edges (e.g. SSTV 1100–2300 Hz), asymmetric AM lower/upper sideband filtering, and customizable filter presets. |
| ✅ Live | **WFM Stereo PLL & RDS / RBDS** | `v0.1.5` | Demodulator → WFM mode | 19/38 kHz pilot PLL stereo decoding, 75/50 µs de-emphasis, and 57 kHz RDS/RBDS decoding for station PS name, RadioText, and PTY. |
| ✅ Live | **HD Radio FM & AM/MW (external nrsc5)** | `v0.2.101` | Top VFO faceplate → HD FM CH / HD AM CH | Optional digital FM and AM/Medium Wave HD Radio decoder using user-supplied libnrsc5 (not bundled since v0.2.103), with lit program buttons (HD1–HD4), live station/song metadata and BER strip, pre-WNB raw I/Q tap (v0.2.102), and smooth analog fallback on marginal signals. |
| ✅ Live | **Wide USB (12 kHz IF for DRM)** | `v0.2.27` | Demodulator → USB → Wide USB / DRM IF | Single-sided 0..BW USB passband outputting a clean 12 kHz IF feed over a virtual audio cable into external Dream DRM software. |
| 🟡 Planned | **Synchronous AM (Carrier PLL)** | — | Planned · Demodulator | Phase-locked carrier regeneration for AM so selectable single-sideband AM rejects adjacent interference without selective fading distortion. |
| ✅ Live | **CTCSS / PL Tone Scanner (NFM)** | `v0.2.102` | Demodulator → NFM mode | Real-time sub-audible CTCSS / PL repeater tone detection and display on VHF/UHF amateur and GMRS NFM channels (optional tone-squelch gate planned). |
| 🟡 Planned | **HD Album Art & Traffic/Weather Maps** | — | Planned · HD Radio | Decode nrsc5 LOT station logos/album art, traffic/weather maps, and seamless analog/digital delay alignment. |

#### Digital Voice & Data Decoders

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **APCO P25 Ph1/Ph2 + LSM Trunking** | `v0.2.9` | Demodulator → P25 mode | C4FM & LSM simulcast CQPSK (7-tap CMA equalizer), TIA-102 TSBK control-channel following, Phase 1 IMBE + Phase 2 TDMA AMBE+2 voice, encrypted/data skip. |
| ✅ Live | **P25 Auto Modulation & Auto-follow CC** | `v0.2.74` | Decoder strip under the VFO → P25 | P25 with nothing to set: Auto tries C4FM and LSM and keeps the better one, Follow CC switches on by itself on a control channel, and the P25 controls sit in the decoder strip under the VFO (works with the left panel folded). |
| ✅ Live | **DMR Tier II & YSF C4FM** | `v0.2.37` | Demodulator → DMR / YSF modes | DMR Auto/TS1/TS2 AMBE+2 voice with simplex carrier gate and ripple-free synthesis; YSF DN/VW + Mode 1 voice with decoded callsigns and flywheel FICH. |
| ✅ Live | **D-Star DV, NXDN & ETSI TETRA** | `v0.2.22` | Demodulator → DSTAR / NXDN / TETRA | D-Star GMSK + slow-data callsigns, NXDN48/96 voice, and TETRA signalling/encryption detection + call following with user-built ETSI ACELP codec. |
| ✅ Live | **CW Morse & POCSAG Pagers** | `v0.2.13` | Demodulator → CW / POCSAG → Message Log | Auto-WPM CW Morse decoder and 512/1200/2400 bit/s auto-polarity POCSAG pager decoder feeding the scrolling Message Log. |
| ✅ Live | **Viterbi CW Decoder (Fast / Viterbi switch)** | `v0.2.82` | Demodulator → CW strip → Decoder: Fast / Viterbi | Probabilistic Morse decoder: a Viterbi search over the Morse code tree keeps every possible reading and prints the most likely letters about 16 dots later. Copies weak, fading and hand-sent CW far better (20 WPM at -3 dB: 1 % errors vs 16 %), learns the fist, re-times new stations, prints no junk in noise. Fast (threshold) decoder kept as an option. |
| ✅ Live | **SSTV & WEFAX Pictures** | `v0.2.96` | Digital pills → SSTV / WEFAX | Pictures line by line in their own window: 20 SSTV modes on HF and FM, and WEFAX weather charts with automatic start, speed, size and stop. Automatic slant with manual correction, weak-signal detector that keeps thin chart lines, auto save to Pictures or a folder per mode, and Doppler correction for FM satellites from orbit data. v0.2.98: SSTV keeps receiving through deep fades, sender ID from CW ID or FSK ID, and a footer with time, frequency, mode and sender on saved pictures. |
| ✅ Live | **Decoder Text: Bigger Text & Own Windows** | `v0.2.79` | Message Log / Voice Transcription header → A- A+ · Pop out | Every decoded-text box (CW, POCSAG, M17 Log, Voice Transcription, future decoder logs) has A- / A+ text size (10-32 px, Ctrl + wheel) and Pop out into its own window, remembered per panel; the docked box never changes height, so the spectrum never moves. |
| ✅ Live | **FT8 / FT4, WSPR & Weak-Signal Modes + GridTracker / PSK Reporter / WSPRnet** | `v0.2.86` | Digital pills → FT8/FT4 | Live Contact Map: a flat map or a globe with who calls whom (v0.2.110-alpha). Receive-only FT8 / FT4 panel pinned cleanly at the bottom (Band Activity, Rx Frequency, band / mode buttons, UTC clock that corrects a wrong PC clock, smooth cycle bar, height set by dragging its border). FT8 / FT4 built in (ft8_lib), with DXpedition (Fox and Hound) and contest messages; JT65, JT9, JT4, Q65, FST4, FST4W, WSPR through an installed WSJT-X (jt9 / wsprd). Sends WSJT-X UDP to GridTracker 2 and optionally uploads live spots to PSK Reporter (IPFIX/UDP) and WSPRnet (HTTP); NTP clock check. |
| ✅ Live | **FreeDV HF Digital Voice (RADE + Codec 2)** | `v0.2.65` | Demodulator → FreeDV mode | FreeDV RADE V2 / V1 and classic 700D / 700E / 1600 on HF: Auto runs RADE V2, RADE V1 and the classic modes side by side, plays the one in sync, shows SNR and the sent callsign. codec2 + rade_c run in their own low-priority process so the radio audio never glitches. |
| ✅ Live | **M17 Digital Voice (Codec 2)** | `v0.2.76` | Demodulator → M17 mode | M17 open ham digital voice (4FSK 4800 sym/s): SRC / DST callsigns, CAN, META text / GNSS, SMS packets in the M17 Log, late entry from the LICH; Codec 2 3200 / 1600 voice decoded in the FreeDV process so the bridge audio never glitches. |
| ✅ Live | **RTTY, NAVTEX, Maritime DSC & PSK31** | `v0.2.89` | Digital pills → RTTY / NAVTEX / DSC / PSK31 | Built-in HF text and maritime decoders with AFC, auto polarity (NORM/REV), and quick-tune frequency preset dropdowns into the shared Message Log. |
| ✅ Live | **ADS-B 1090 MHz Radar & Flight Lookup** | `v0.2.101` | Digital pills → ADS-B | Live 1090 MHz Mode S / Extended Squitter decoder at 2.0 MSPS (auto-tunes and runs LNA/RF gain optimization in v0.2.102), choice of background map (OpenStreetMap dark or streets, terrain, satellite, own address), aircraft in a 3D view to rotate and tilt, live in Google Earth (Pro or web) and as a KML file, custom retention (2m/10m/30m/1h/Custom), and public flight lookup card (photo, registration, model, operator, GPS-verified route, ADS-Bx & FlightAware links). |
| ✅ Live | **2G ALE & HFDL Global Map + KML** | `v0.2.102` | Digital pills → ALE / HFDL | MIL-STD-188-141A 2G ALE decoder (8-FSK 125 Bd, Golay FEC) and ARINC 635 HFDL decoder (1800 Bd BPSK/PSK4/PSK8, verified on live signals) with interactive 16-station Global Map, Tune dropdown, Google Earth KML 2.2 export, and ADS-B-style public flight lookup card. |
| ✅ Live | **Aircraft Messages: VHF ACARS & VDL Mode 2** | `v0.2.114` | Digital pills → ACARS / VDL2 | Built-in decoders for VHF ACARS (131 MHz) and VDL Mode 2 (136 MHz): one channel or every channel inside the SDR bandwidth at once, messages in plain words, red and amber marks on messages that may mean distress, map and 3D view of the aircraft that send a position, live in Google Earth or as a KML file, aircraft card, live or from an I/Q file. |
| ✅ Live | **Signal Identifier (Auto-ID + HF Modes)** | `v0.2.102` | Demodulator → Identify signal | Identifies WFM/NFM/AM/SSB/CW, Link-11, STANAG 4285, HFDL, 2G ALE, WEFAX (including weak charts), CODAR, OTHR, RTTY/SITOR/NAVTEX/DSC/HF 2-FSK, BPSK31, FT8/FT4, and digital voice modes — with off-center HF auto-centering and one-click Switch. |
| 🟡 Planned | **RadioID Lookup & DMR Talker Alias** | — | Planned · Digital Voice | Offline RadioID.net database callsign lookup for DMR/P25/NXDN numeric IDs plus over-the-air DMR Talker Alias decoding. |
| ✅ Live | **Built-in DRM30 (AAC & xHE-AAC)** | `v0.2.111` | Digital pills → DRM | Digital Radio Mondiale on LW, MW and SW: station name, texts, programmes and signal quality from the Dream receiver in its own process; stereo sound with a user-built FDK AAC library (not bundled). |
| 🟡 Planned | **FLEX Pagers** | — | Planned · Planned Modes | US 929–932 MHz FLEX pagers (1600 / 3200 / 6400 bit/s) into the shared Message Log. |
| 🟡 Planned | **AIS Ship Tracking** | — | Planned · Planned Modes | Future enhancement: AIS decoder on VHF 161.975 / 162.025 MHz (9600 bps GMSK) with ship name, position and course. Not the same as DSC (live); it can use the same ship lookup. |
| 🟡 Planned | **Radiosonde Tracking** | — | Planned · Future Backlog | Future enhancement: weather balloons on 400 to 406 MHz (Vaisala RS41, GRAW DFM-17) with live map, altitude and temperature; landing prediction as a later step. |
| 🟡 Planned | **MSK144 Meteor Scatter** | — | Planned · Planned Modes | Future enhancement: MSK144 meteor scatter pings on 6 m / 2 m (FT8/FT4/WSPR live since v0.2.81; RTTY/NAVTEX/DSC/PSK31 live since v0.2.89). |
| 🟡 Planned | **SuperFox (FT8 DXpeditions)** | — | Planned · Planned Modes | Future enhancement: decode the SuperFox signal (1.5 kHz wide, WSJT-X 2.7 and newer) that DXpeditions use to work up to nine stations at once. The older Fox and Hound messages are decoded. |
| 🟡 Planned | **mbelib-neo Bad-Frame & DVSI Dongle** | — | Planned · Vocoders & Codecs | TIA-spec adaptive bad-frame smoothing, BER muting, AMBE tone frames, optional USB-3000/3003 hardware dongle support, and neural MBE enhancement. |

#### Noise Filter, Squelch & Audio Out

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **One-Shot Auto Squelch** | `v0.2.61` | Demodulator & Receivers strip → Squelch Auto | Press Auto to sample the channel noise floor once, lock in the optimal muting dBFS threshold, and keep full manual slider control on RX1–RX6. |
| ✅ Live | **Spectral / Wiener NR** | `v0.2.50` | Left panel → Noise Filter | Classic noise reduction (Light, Voice, DX Max; MMSE-STSA or Wiener) that leaves an even hiss instead of bubbling. NR On / Off in the section title switches the whole section off. |
| ✅ Live | **Audio Equalizer** | `v0.2.100` | Receiver strip → EQ (under Mute) | Equalizer in its own window: Flat, High-pass, Low-pass or a remembered 10-band Custom curve, with an Enable box. Decoders and MP3 recordings get the original sound. |
| ✅ Live | **Smart (RNNoise) & Super (DFN3)** | `v0.2.18` | Left panel → Noise Filter → Smart / Super | In-browser Web Worker AI speech denoisers: lightweight RNNoise (Smart) and DeepFilterNet 3 (Super) with RNNoise safety net for weak HF SSB. |
| ✅ Live | **Noise Blanker & Auto Notch** | `v0.2.50` | Left panel → Noise Filter → NB / WNB / ANF | Impulse Noise Blanker (NB) for ignition/power-line pops, Wideband NB on the full-rate I/Q in the bridge (SDR Live, here since v0.2.72), and adaptive Auto Notch Filter (ANF) to kill heterodynes and carrier tones. |
| ✅ Live | **Pulse Blanker (comb noise)** | `v0.2.100` | Left panel → Noise Filter → PB | Removes the short, repeating pulses of power supplies and power lines, which show as evenly spaced lines. Finds them with the stations taken out, so strong stations do not hide them. Works with every radio and with I/Q WAV recordings. |
| ✅ Live | **Voice Tone & Multi-Device Output** | `v0.2.54` | Left panel → Audio Output & Digital Audio row | Natural vs Classic digital voice phase synthesis, stereo Web Audio worklet playback, and selectable output devices (speakers, headphones, virtual audio cables). |

### Stage 4 · Intelligence, Schedules & I/O (14/22 Live · 64%)
*Local AI transcription, EiBi, memories, recording & CAT*

#### Voice Transcription & Translation

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **Local Whisper STT (GPU / CPU)** | `v0.2.59` | Voice Transcription → Settings | Runs faster-whisper locally on CUDA GPU (float16) or CPU (int8) off the audio path with per-receiver RX1–RX6 mic toggles and real-time RTF speed. |
| ✅ Live | **Offline Translation (20+ Langs)** | `v0.2.60` | Voice Transcription → Settings → Translate to | Translates heard speech offline into English, Portuguese, Portuguese (Brazil), Spanish, French, German, and more via local CTranslate2 Argos models. |
| ✅ Live | **Continuous Text & Pause Paragraphs** | `v0.2.61` | Voice Transcription → Settings | Concatenates consecutive overs into flowing prose, automatically starting a new paragraph after configurable speech pauses (Paragraph pause slider) with adjustable font size and show/hide original text. |
| ✅ Live | **Transcription in Its Own Window** | `v0.2.61` | Voice Transcription header → Pop out | Pop out opens Voice Transcription in its own window, for any monitor. Until v0.2.97 it floated over the FFT (Detach). |
| ✅ Live | **Auto Language Badge & .txt/.csv** | `v0.2.61` | Receivers strip & Voice Transcription header | Displays live detected language badge beside Transcribe, optional ham-radio vocabulary prompt (CQ/QSL/phonetics), and Copy / .txt / .csv export. |
| ✅ Live | **Spoken Callsigns → KD2FAB** | `v0.2.64` | Voice Transcription → Settings → Spoken callsigns | Turns spelled-out NATO / ITU phonetics ("Kilo Delta II Foxtrot Alpha Bravo") into the callsign KD2FAB, only when it forms a valid amateur callsign, and highlights every callsign in the transcript. |
| 🟡 Planned | **Callsign Tags & Speaker Turns** | — | Planned · Voice Transcription | Clickable callsign tags (log / lookup) built on the v0.2.64 callsign converter, plus speaker-turn diarization and neural SSB VAD. |
| 🟡 Planned | **Saved History & Zero-Python Bundle** | — | Planned · Voice Transcription | Persist transcripts and optional per-over audio clips across restarts, plus bundled Whisper runtime for Python-free Windows installs. |

#### Frequency Manager & EiBi Schedule

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **Frequency Manager & Marks** | `v0.2.46` | Top bar → Frequency Manager & Spectrum → Marks | Frequency Manager in its own window with Memory Bank and Band Plan Editor tables that sort by any column, one-click bookmarking beside the VFO, filter-edge recall, and magenta spectrum bookmark markers. |
| ✅ Live | **XML Memory Banks Sync** | `v0.2.55` | Frequency Manager → Import / Export XML | Import and export 9-bank XML memory files preserving memory banks, slots, modes, and filter widths. |
| ✅ Live | **Shortwave Schedule (EiBi)** | `v0.2.61` | Top bar → SW Schedule & EiBi strip | Downloads seasonal EiBi sked CSV, highlights live on-air stations on an amber VFO-strip pill, plots lime SW labels on the FFT, and browses On Air Now. |
| ✅ Live | **HF Propagation Window** | `v0.2.112` | Top bar → Propagation | Shows which short wave bands work now with a face for each band, the next 24 hours, a world map, solar flux, storms and flares from NOAA and HamQSL data, and an optional alert. |
| ✅ Live | **Tabbed Band Plan Editor, Highlights & CSV Import** | `v0.2.102` | Frequency Manager → Band Plan Editor / Import CSV | Dedicated Memory Bank Editor & Band Plan Editor tabs inside Frequency Manager, editable regional band entries with live spectrum band-highlight overlays, and RadioReference / RepeaterBook CSV import. |
| 🟡 Planned | **Memory Scanner & Load Meter** | — | Planned · Frequency Manager | Scan up to 500 memories per list with save / load of lists; each memory holds frequency, 30-character name, mode, squelch, attenuator / gain, antenna (1–3) and a 1–30 s hang time. Includes a processor load indicator for running several receivers. |
| 🟡 Planned | **Propagation Hints, HFCC & DX Cluster** | — | Planned · Schedules & Memories | Bearing/distance day-night propagation hints from EiBi transmitter sites, HFCC/AOKI schedules, and live DX Cluster spots on the spectrum. |

#### Recording & External CAT Control

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **Audio MP3, Baseband WAV & Screen MP4** | `v0.2.32` | Left panel → Recorder | Non-blocking Web Worker 192 kbps MP3 audio recording, 16-bit stereo I/Q WAV capture for later replay, and HD Screen MP4 capture with live audio. |
| ✅ Live | **CAT Control (TS-2000 & rigctld)** | `v0.2.31` | Left panel → CAT Control | Emulates Kenwood TS-2000 over virtual COM pairs (com0com / VSPE) and Hamlib rigctld TCP so N1MM, FLDigi, and WSJT-X track and tune SDRME. |
| ✅ Live | **Follow My Radio** | `v0.2.114` | Left panel → CAT Control → Follow my radio | Keeps a real radio and SDRME on the same frequency and mode, both ways: turn the dial of the radio or tune in SDRME. About 300 radios (Icom, Yaesu, Kenwood, Elecraft, FlexRadio, Xiegu and more) through Hamlib, or a radio shared by flrig, rigctld or wfview. Never transmits. Checked with simulated radios. |
| 🟡 Planned | **Panadapter on the IF Output** | — | Planned · CAT Control | Future enhancement: with the SDR on the radio's IF output, the spectrum shows the frequencies of the radio's dial while the SDR stays on the fixed IF. |
| 🟡 Planned | **Scheduled Recordings** | — | Planned · Recorder | Future enhancement: record a station at a set time, once or repeated, as MP3 audio or baseband I/Q WAV written to disk (I/Q playback with seek is live since v0.2.69). |
| 🟡 Planned | **CAT S-Meter, Passband & Offline CAT** | — | Planned · CAT Control | Report live S-meter and filter width over CAT, mute on PTT, and allow CAT bridge mode during offline I/Q file playback. |
| 🟡 Planned | **VFO Knob (TCI)** | — | Planned · CAT Control | Future enhancement: tune with the VFO Knob over TCI, a network protocol. Off by default and set up by the user; Windows and Linux, with macOS in mind. |

### Stage 5 · Platform & Next Milestones (10/15 Live · 67%)
*Themes, desktop builds, satellites & Phase 2 native app*

#### Platform, Settings & Satellites

| Status | Feature | Since | Where in SDRME | Summary |
|---|---|---|---|---|
| ✅ Live | **Vintage Radio Panel** | `v0.2.114` | Settings → Appearance → Front Panel | A mahogany table radio instead of the spectrum: big dial with a needle to drag, real wood look, band and mode keys, Tuning, Fine Tuning, Volume, Bass and Treble knobs, signal needle, a bulb that glows with the signal, and frequency counter. |
| ✅ Live | **CB Radio Panel** | `v0.2.114` | Settings → Appearance → Front Panel | A CB radio instead of the spectrum: 120 channels from -40 to 80, Fine Tune with a center lamp, volume and RF gain knobs, switches for noise, mode and tone, a lit signal meter, and the frequency with the mouse on the channel number. |
| ✅ Live | **6 Themes, Fonts & Collapsible UI** | `v0.2.61` | Settings → Appearance | Dark, Black, Night (red), Green, Light, and Sepia themes, custom UI fonts, collapsible left panel (Ctrl+B), Expand all / Collapse all for its sections (v0.2.72), and remembered panel states. |
| ✅ Live | **Settings Export / Import JSON** | `v0.2.52` | Settings → Export / Import | One-click JSON backup and restore of all preferences, bookmarks, custom palettes, and receiver state between browser and desktop app. |
| ✅ Live | **In-App User Guide (F1) & Auto Releases** | `v0.2.49` | Settings → Help (F1) | Built-in searchable User Guide (Settings → Help or F1) and automated GitHub Releases building Windows desktop installers on version bumps. |
| ✅ Live | **Licence & Credits** | `v0.2.75` | Settings → Licences | GPL-3.0-or-later bridge licence (LICENSE) and private-source personal-use app licence (LICENSE-APP.txt), every third-party part with its licence and patent notes, full licence texts shipped in the installer (resources/licenses). |
| ✅ Live | **Windows Desktop App (Electron)** | `v0.2.62` | GitHub Releases → SDRME_SDR-Setup.exe | Standalone Windows installer bundling the SDRplay/RTL-SDR/Airspy/Network SDR bridge (`rtlsdr.dll`, `libairspy`, `libairspyhf`, `libsoapyremote`), `codec2` + `rade_c` (FreeDV/M17), and `ft8_lib` (FT8/FT4), plus Help menu setup/info for external TETRA, AMBE+2, HD Radio (`libnrsc5`), and GPU Whisper STT. |
| ✅ Live | **Friendly Error Pop-Up & Technical Log** | `v0.2.63` | Settings → Technical Log & Help menu | Translates raw USB/libusb/Python bridge tracebacks into a plain-language pop-up dialog with step-by-step recovery actions while routing full timestamped diagnostics to sdrme_technical.log (accessible in Settings → Technical Log, Help menu, or on disk). |
| 🟡 Planned | **LAN & Remote Network Access** | — | Planned · Network & Remote Access | Opt-in LAN mode with passcode auth, single-port WebSocket & helper proxying (IQ bridge, Whisper STT, FreeDV, FT8/FT4), optional local HTTPS for AudioWorklet on other PCs/tablets, and multi-client tuner lock / viewer mode. |
| ✅ Live | **Multi-Monitor Pop-Out Windows** | `v0.2.98` | Panel header → Pop out | Pop out opens a panel in its own window for any monitor: decoded text, Voice Transcription, FT8/FT4, SSTV / WEFAX pictures, Frequency Manager and SW Schedule. Windows open where they were last, with the same size and on the same monitor. A slider shows the live spectrum behind them, blurred. |
| 🟡 Planned | **Satellites Tab (TLE, Doppler, LRPT)** | — | Planned · Major Feature | Dedicated Satellites tab with pass lists, polar sky/world map, APRS and Meteor-M LRPT. Orbit data, next pass, automatic Doppler and SSTV pictures already work in the SSTV window (v0.2.96). |
| 🟡 Planned | **Saved Workspace Layouts** | — | Planned · UI & Workspace | One-click workspace presets (Default, DX / Contest, Digital Voice, Signal History, Satellites) restoring panel visibility and positions. |
| ✅ Live | **Linux Desktop App (AppImage / .deb)** | `v0.2.83` | GitHub Releases · SDRME_SDR-<version>-linux-*.AppImage / .deb | Test build for 64-bit PC Linux (amd64 only, no Raspberry Pi / ARM64 yet): an AppImage for any distro and a .deb for Ubuntu / Debian / Mint, built by GitHub Actions on ubuntu-22.04 with the bridge, HD Radio, FreeDV / M17, FT8 / FT4 and RTL-SDR Blog V3 / V4 libraries inside. Next: Linux SDRplay check, TETRA and Voice Transcription set-up, udev rule in the .deb, arm64 for the Raspberry Pi. |
| 🟡 Planned | **macOS Build, Signing & Auto-Update** | — | Planned · Desktop Distribution | macOS dmg build, code-signed Windows installers without SmartScreen prompts, and automatic in-app updates from GitHub Releases. |
| 🟡 Planned | **Phase 2 Native Desktop App** | — | Planned · Phase 2 Architecture | Long-term standalone native GUI (Qt6 / ImGui / Rust) binding directly to sdrplay_api / librtlsdr with zero browser/WebSocket layer. |

## Planned Modes Ladder (Easiest → Hardest)

Roughly from easiest to hardest:

| # | Mode / Feature | Band / Scope | Difficulty | Notes |
|---|---|---|---|---|
| 1 | **RadioID Callsign Lookup** | DMR / P25 / NXDN | Easy | Offline RadioID.net cache showing callsign & name next to numeric SRC IDs. |
| 2 | **DMR Talker Alias** | DMR Tier II | Easy | Decode over-the-air FLCO 4–7 Talker Alias embedded in LC with no database. |
| 3 | **mbelib-neo Bad-Frame Polish** | DMR / P25 / YSF / NXDN | Easy | TIA-spec adaptive smoothing, BER muting & AMBE tone frames for weak signals. |
| 4 | **FLEX Pagers** | 929–932 MHz | Medium | 1600 / 3200 / 6400 bit/s 2- and 4-FSK US paging; shares POCSAG Message Log. |
| 5 | **STANAG 4285 Full Decode** | HF NATO / Utility | Hard | DFE + Viterbi async ITA-2/ASCII (Identify Signal detection is live since v0.2.102). |
| 6 | **MSK144 & deeper FT8** | 6 m / 2 m meteor scatter, HF | Hard | Future enhancement: MSK144 pings and FT8 signal subtraction (FT8/FT4/WSPR live since v0.2.81). |
| 7 | **Satellites Tab** | VHF / UHF / L-Band | Very Hard | Full Satellites pass list, sky/world map, APRS & Meteor-M LRPT. |

## Keeping This Roadmap Updated

`src/data/roadmapData.ts` is the **single source of truth** shared by both the in-app **Settings → Roadmap** view and these published GitHub docs. Whenever a feature ships or a new milestone is added:

1. Update the item in `src/data/roadmapData.ts` (flip `status: 'planned'` → `status: 'live'` and add `since: 'v0.x.y'`, or add a new sub-function).
2. Run `npm run gen:roadmap` to regenerate `docs/roadmap-infographic.svg` and `docs/ROADMAP.md` automatically.
3. Commit the updated `src/data/roadmapData.ts`, `docs/roadmap-infographic.svg`, and `docs/ROADMAP.md` together with `OPEN-ITEMS.md`, `RELEASE_NOTES.md`, `README.md`, `ARCHITECTURE.md`, and `docs/USER_GUIDE.md`.
