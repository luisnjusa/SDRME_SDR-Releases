# SDRMe Spectrum — Beginner's User Manual

Welcome to **SDRMe Spectrum** (`SDRME_SDR`, version **0.2.114-alpha**)!

Whether this is your very first Software Defined Radio (SDR) or you have been listening to the airwaves for years, this manual walks you through everything in plain, everyday language. You can read it right inside the app (**Settings > Help** or press **F1**), view it on GitHub, or click **Print / Save PDF** at the top of the Help screen to keep a printable copy by your desk.

> **What is an SDR?** Instead of a traditional radio with fixed knobs and a single tiny dial, an SDR plugs a small USB radio receiver into your computer. Your computer draws a live picture of all the radio signals around you at once — so you can literally *see* stations on screen and click on them to listen.

---

## Welcome & Before You Start

To listen to live radio signals, you need three simple things:

1. **A supported USB or network radio receiver + antenna**:
   - **SDRplay RSP1A**, **RSP1B**, **RSPdx / RSPdx-R2**, **RSP2 / RSP2pro**, or **RSPduo** — covers almost everything from longwave AM up through shortwave, FM, aircraft, and UHF (`1 kHz – 2 GHz`).
   - **RTL-SDR Blog V3 or V4** — compact, affordable USB dongle (`500 kHz – 1.766 GHz`; the V4 tunes shortwave and AM natively, while the V3 switches to Direct Sampling automatically below `24 MHz`).
   - **Airspy HF+, HF+ Discovery, R2, or Mini** — connected directly by USB (libraries included; see *Using an Airspy* below).
   - **Network SDR** — connect over your home network to `rtl_tcp`, `rsp_tcp`, **SpyServer**, or **SoapyRemote** (see *Using a Radio on Another Device* below).
   - **Hermes Lite 2** — connected with a network cable, receive only (v0.2.112-alpha, not tested with a real radio yet; see *Using a Hermes Lite 2* below).
   - **Not supported natively yet (researched / planned):** **Icom IC-R8600**, **RX888 MkII**, and **Microtelecom Perseus SDR** (Perseus works today via `SoapySDRServer` + `SoapyPerseus`; see **Settings > Roadmap**).
   - **No radio? KiwiSDR web receivers** — listen to shortwave over the internet through receivers that other people share (see *Listening Through a KiwiSDR* below).
   - *(No radio plugged in yet? You can still explore the whole app right now using the built-in **RF Simulator** under **Settings > RF Simulator**, or by playing back an **I/Q WAV** recording.)*
2. **One-time driver setup** (Windows):
   - **SDRplay radios**: install the free [SDRplay API](https://www.sdrplay.com/api/) (v3.07 or newer). If you already use SDRuno or SDRconnect, you already have it.
   - **RTL-SDR Blog V3 / V4**: run [Zadig](https://zadig.akeo.ie/) once to attach the **WinUSB** driver to `Bulk-In, Interface (Interface 0)`.
3. **Speakers or headphones** connected to your computer.

> **Tip:** Always attach your antenna to the radio *before* plugging the radio into USB, and plug directly into a USB port on your PC rather than an unpowered USB hub.

### Which computers are supported

| Your computer | Works? |
|---|---|
| **Windows 10 or 11, 64-bit** (Intel or AMD) | Yes |
| **Linux, 64-bit** (Intel or AMD): Ubuntu 22.04, Debian 12, Linux Mint 21 or newer, and other distributions with glibc 2.35 or newer | Yes |
| **Windows 7, 8 or 8.1** | No. The app does not start there |
| **32-bit Windows or Linux** | No |
| **Raspberry Pi and other ARM computers with Linux** | No. A Raspberry Pi can still send the signal of a radio to the app on your PC (**Network SDR**) |
| **Windows on ARM** (for example Snapdragon laptops) | Not tested |
| **macOS** | No installer yet |

**Processor:** any 64-bit Intel or AMD processor with SSE3 is enough, which is nearly every PC since about 2006. New processors lose nothing: the app uses their faster instructions (AVX2, AVX-512) by itself. A PC from before about 2010 may only manage a small **Bandwidth**, and the AI noise filters may not run on it. v0.2.107-alpha and older need a processor with SSE4.2 (about 2009 or newer).

### Minimum & Recommended PC Requirements

| Component | Minimum | Recommended |
|---|---|---|
| **Operating System** | Windows 10 (64-bit), or 64-bit Linux from the table above | Windows 11, or a current Linux (64-bit) |
| **Processor (CPU)** | Dual-core 64-bit with SSE3. An Intel Core i3 / AMD Ryzen 3 or equivalent is smooth for 250 kHz–2 MHz spans & single-receiver decoding | Quad-core 64-bit (Intel Core i5 / AMD Ryzen 5 or newer) — for 4–10 MHz spans, multiple receivers, **DeepFilter 3**, or offline **Whisper** transcription |
| **Memory (RAM)** | 4 GB RAM | 8 GB RAM or more (recommended for Whisper transcription & 128k FFT) |
| **Graphics (GPU)** | Any GPU / integrated graphics supporting **WebGL2** | Hardware-accelerated WebGL2 GPU (Intel UHD, AMD Radeon, NVIDIA GeForce) for 60 FPS waterfall & 3D spectrum |
| **Storage** | ~600 MB free disk space | 1 GB+ free space (extra room for optional neural/Whisper models and MP3 / I/Q WAV / video recordings) |
| **USB & Audio** | 1 available USB 2.0/3.0 port + speakers or headphones | Direct motherboard USB port (avoid unpowered hubs) |

### Using Linux (64-bit PC AppImage & `.deb`)
SDRMe Spectrum is also available for 64-bit Linux PCs (`amd64` / `x86_64`) on the GitHub Releases page. See *Which computers are supported* above. On an old PC, choose a small **Bandwidth** if the sound stutters.

- **Ubuntu, Debian & Mint**: install with `sudo apt install ./SDRME_SDR-<version>-linux-amd64.deb` (adds a desktop menu entry).
- **Other distributions**: download `SDRME_SDR-<version>-x86_64.AppImage`, make it executable (`chmod +x`), and launch it *(on Ubuntu 24.04 it may need `libfuse2t64`; if it closes immediately, start with `--no-sandbox`)*.
- **Drivers**: install the **SDRplay API for Linux** from [sdrplay.com/api](https://www.sdrplay.com/api/) for RSP1A/RSPdx, or add the one-time USB rule for an RTL-SDR or an Airspy (no Zadig needed on Linux; for an Airspy see *Using an Airspy* below). Settings and logs live in `~/.config/SDRME_SDR`.

---

## Your First 60 Seconds

![Four simple steps to hear your first signal in SDRMe Spectrum](guide/quick-start-flow.svg)

Follow these steps the first time you open the app:

1. **Plug in your radio** (with its antenna attached).
2. In the top-left **Signal Source** box, choose **SDR Live** (leave **Hardware** on **Auto**) and click **Connect**.
3. Listen: the sound starts **by itself** as soon as the radio is connected, and stops when you click **Disconnect**. To silence it for a moment, press **M** (mute). After **Disconnect**, the button shows **Releasing radio...** for a moment. You can connect again when it says **Connect**.
4. Click the **FM-BC** button under **Band** on the radio faceplate to jump to local FM broadcast radio — then click any tall bright peak on the colorful graph to hear a station immediately!

If you do not hear anything yet, check two quick things:
- Look at the **AF** volume knob next to the S-Meter and make sure it is not muted (**M** toggles mute).
- Check the **Audio Output Device** drop-down in the left column under **Audio Output** to make sure your speakers or headphones are selected.

---

## Meet the Screen

SDRMe Spectrum is laid out like a modern tabletop radio receiver, with five main zones:

![Annotated map of the five main areas of the SDRMe Spectrum screen](guide/screen-tour.svg)

Here is how the live screen looks in action:

![SDRMe Spectrum main screen showing the left control rack, radio faceplate, live spectrum, waterfall, and audio scopes](guide/snap-main-overview.png)

1. **Top Bar** — Always shows the **signal source** in use and its state (green: live, amber: connecting, red: failed, grey: off; point at it for the full name), hides or shows the left panel (**Ctrl+B**), opens your **Frequency Manager** (saved stations) and **SW Schedule** (shortwave broadcast directory), opens the **Recording ▾** menu (MP3 / Baseband WAV / Screen MP4), **Propagation** (which short wave bands work now), **Donate**, and **Settings**. Sound starts and stops automatically with your radio connection.
2. **Left Control Rack** — Collapsible drawers for connecting your radio (**Signal Source**), picking modes and filters (**Demodulator**), cleaning up static (**Noise Filter**), selecting speakers (**Audio Output**), recording (**Audio / Baseband Recorder**), and connecting external ham apps (**CAT Control**). **Expand All / Collapse All** stays pinned at the top of the left panel as you scroll so you can tidy up in one click anytime.
3. **Radio Faceplate** — The heart of everyday listening: giant frequency digits, Back/History/Forward (`Ctrl+Z`), **Direct** frequency entry, **Bookmark**, **Mode pills** (click **Digital** for the digital decoders, in the groups **HF** and **V/U**), rotary **Tune** and **AF** volume knobs (**EQ** below Mute), live **S-Meter**, **Step** size bar, and 20 editable **Band** preset buttons.
4. **Live Spectrum & Waterfall** — The live view of the airwaves, with **Zoom**, **Floor**, **Range**, and **Auto** sliders neatly tucked along the right edge.
5. **Bottom Decoders & Scopes** — Live text panels (**FT8 / FT4**, **CW Morse**, **RTTY**, **NAVTEX**, **DSC**, **PSK31**, **2G ALE**, **POCSAG Pagers**, **M17**, **Voice Transcription**) and **Audio Spectrum & Oscilloscope**. Everything stays pinned cleanly inside your monitor without main-page scrolling — and you can click **Pop out** on any text or map panel (**ADS-B**, **HFDL**) to open it in its own window and drag it to any monitor.

---

## Tuning Around & Finding Stations

You never have to fight with tiny buttons — SDRMe Spectrum gives you six natural ways to move around the dial:

![Close-up of the radio faceplate showing the frequency digits, history controls, mode buttons, knobs, S-Meter, Step bar, and 2-row Band presets](guide/snap-vfo-faceplate.png)

- **Click on the spectrum or waterfall** — Point at any bright signal and click. The radio jumps right there.
- **Scroll on any frequency digit** — Hover over any digit in the big frequency display and roll your mouse wheel up or down (or click the top half / bottom half of a digit) to step by that exact digit.
  - **Pro tip:** **Right-click** any digit to neatly round the frequency off to that digit (for example, right-clicking the `4` in `14.233.400` snaps cleanly to `14.233.000`).
- **Turn the Tune knob or press Arrow keys** — Drag or scroll on the rotary **TUNE** knob, or press **Left / Right** arrows on your keyboard. Use the **STEP** row (`10 Hz` up to `100 kHz`, including `6.25 kHz` for PMR/dPMR and `8.33 kHz` for airband) to choose how big each click is.
- **Type a frequency directly** — Click **Direct** (or press **F**), type a number like `98.1` (MHz) or `7132k` (kHz), and press **Enter**.
- **Jump with the 20 Band buttons** — The **BAND** area gives you two tidy rows ordered from lowest to highest frequency (`LW`, `MW`, `160m`, `80m`, `60m`, `40m`, `30m`, `20m`, `17m`, `15m` on Row 1; `12m`, `11m`, `10m`, `6m`, `FM-BC`, `Air`, `2m`, `1.25m`, `70cm`, `7/800` on Row 2).
  - **Per-band memory:** Every band remembers the last station and analog mode (AM, NFM, WFM, LSB, USB, CW) you listened to there! Leave `20m` to check `FM-BC`, click `20m` again, and you return right where you left off. Digital modes such as **NAVTEX**, **WEFAX** or **DMR** are not remembered for a band; you get the analog station and mode from before, or the band's default.
  - **Reset a band:** Click the already-lit (amber) band button a second time to snap back to that band's default starting frequency.
  - **Customize your Band buttons:** Click the small pencil icon right next to **Band** (or open **Settings > Band Buttons**) to edit button labels, frequency ranges, default modes, and steps — or load a regional starter plan (**US / ITU Region 2**, **UK / Europe Region 1** with 4m & 9 kHz MW, or **Asia-Pacific Region 3**) and **Reset to Default** anytime.
- **Go back with `Ctrl+Z` (Frequency History)** — Just like undo in a word processor! Press **Ctrl+Z** (or click the small **Back** arrow above **Direct**) to jump back to your previous station, mode, and filter. Press **Ctrl+Y** (or **Ctrl+Shift+Z**) to go forward again, or click the small **Clock** button to pick from your last 50 stations.

### Volume, +12 dB Linear Boost & Mute

- Roll your mouse wheel or drag up/down on the small **AF** knob right next to the **TUNE** knob (hold **Shift** for coarser jumps).
- **0 dB unity & red boost zone (up to +12 dB):** The bold **0 dB** tick marks 100% unity gain. Turning past **0 dB** switches the arc, pointer line, and readout to **red** and applies up to **+12.0 dB (4×)** of pure linear gain (no compressor or limiter), making it safe and clean when feeding weak signals into external digital-mode apps like **FLDIGI** or **WSJT-X**.
- Click the **AF** button underneath, **double-click** the knob, or press **M** on your keyboard to mute and unmute instantly.

### Equalizer

Click **EQ** under the **AF** button. The equalizer opens in its own window. Tick **Enable** and pick a preset:

- **Flat** — No change.
- **High-pass** — Removes hum and rumble below the cutoff you set.
- **Low-pass** — Removes hiss above the cutoff you set.
- **Custom** — 10 sliders for your own sound. They are remembered. Double-click a slider to set it back to 0.

If you boost a band, the overall sound gets a little quieter so that it cannot distort. Turn **AF** up to make up for it. The equalizer does not affect decoders or MP3 recordings. Turn it off when another program, such as WSJT-X, listens through a virtual audio cable.

---

## The Vintage Radio

Open **Settings > Appearance**, click the picture **Vintage** under **Front Panel**, and the whole window becomes an old table radio with a big dial. There is no spectrum: you tune with your hands and your ears. It is the same receiver, so the radio, filters and noise settings you chose before stay in use. **Modern View** at the bottom right brings the normal screen back.

The vintage radio works only on the bands and modes it shows. If your station has a place on the dial, it stays. If not, the radio opens on the last station you heard on it, or, the first time, on the band closest to where you were.

![The vintage radio panel: mahogany cabinet, dial with eight bands, keys, knobs and signal needle](guide/snap-vintage-radio.png)

- **Dial** — Drag the red needle left and right; the sound follows as it moves. When you let go, the radio takes the nearest channel. You can also click where the needle should go. The mouse never changes the band: that is what the band keys are for. The dial prints **KC** for kHz and **MC** for MHz, as old sets did. The city names are only decoration.
- **Tuning** and **Fine Tuning** — Drag around the knob, use the mouse wheel, or press the arrow keys: **Up / Down** for **Tuning**, **Left / Right** for **Fine Tuning**. The knobs stop at the ends of the band. Hold **Shift** to go 10 times faster. Drag the needle to get close, then use **Fine Tuning** for USB, LSB and CW.
- **Band keys** — **LW** to **VHF**. Each key goes back to the station and mode you last had in that band.
- **Mode keys** — **AM**, **FM**, **USB**, **LSB**, **CW**. **FM** is wide for broadcast stations and narrow on the other bands.
- **Volume** — Wheel, or drag up and down. Double-click it or press **M** to mute.
- **Bass** and **Treble** — The same way; a double-click sets the knob back to the middle. They work only on the vintage radio. If you boost one, the overall sound gets a little quieter so that it cannot distort.
- **Frequency counter** — Click **FREQUENCY** to cover it and find stations by the dial alone. Click again to see it.
- **Lamp** — A small light bulb behind glass. It glows brighter when the signal is stronger, and always a little while a radio is connected. When it is dark, click it to connect.
- **Controls** — Shows or hides the normal left panel beside the radio: signal source, gain, filters, noise reduction and the rest. **Ctrl+B** does the same. Volume and mode are the same on both sides. Digital modes work only in the normal view.
- **Other windows** — The Frequency Manager, the Shortwave Schedule, the FT8 / FT4 window and the HFDL map are closed while you use the vintage radio and come back with **Modern View**.
- **I/Q recordings** — They play only in the normal view. A recording that was playing is paused and stays loaded: go back with **Modern View**, click **I/Q WAV** and press play.
- **With [Follow my radio](#use-sdrme-with-your-own-radio-follow-my-radio)** — The needle moves with the dial of your real radio. If your radio goes to a frequency that is not on the dial, the vintage radio stays on its station and shows **Radio is outside this dial**. Nothing is sent to your radio. It follows again when your radio is back on one of the bands. **Open Modern View** takes you to the frequency of your radio.

Nothing can tune the vintage radio off its dial. **Ctrl+Z** goes back to the last station that the dial has, and a program that asks for another frequency gets a no. The app opens with the panel you used last.

---

## The CB Radio

Open **Settings > Appearance** and click the picture **CB Radio** under **Front Panel**. The window becomes a CB radio with channels instead of frequencies. It is the same receiver, and it only receives: the microphone socket is decoration. **MODERN VIEW** on the radio brings the normal screen back.

![The CB radio panel: brushed metal front with signal meter, switches, chrome knobs and the channel number in red digits](guide/snap-cb-radio.png)

| Channels | Frequencies |
|---|---|
| **-40** to **-1** | 26.515 to 26.955 MHz, the 40 channels below |
| **1** to **40** | 26.965 to 27.405 MHz, the normal CB channels |
| **41** to **80** | 27.415 to 27.855 MHz, the 40 channels above |

There is no channel 0: after -1 comes 1. As on every CB radio, channels 23, 24 and 25 are not in order of frequency. The first time the radio opens on channel 19 in AM, later on the channel you last had.

- **Channel** — The large knob on the right. Drag around it, use the mouse wheel, or press **Up / Down**. Hold **Shift** to go 10 channels at a time. It stops at -40 and 80.
- **Channel number** — Put the mouse on it to see the exact frequency, with Fine Tune included. When it says **OFF**, click it to connect the radio.
- **FINE TUNE** — For stations that are not exactly on the channel, and to make voices on USB and LSB sound right. Left is lower and right is higher, up to 5 kHz to each side. The small green lamp above the knob is on when it is exactly at the center. Wheel, drag, or **Left / Right**; a double-click goes back to the center.
- **VOLUME** — Drag it right or up for louder, left or down for softer, or use the mouse wheel. **M** mutes. The squelch is in the left panel: click **CONTROLS**.
- **RF GAIN** — The gain of your radio, more to the right. Drag it or use the mouse wheel. With an SDRplay or RTL-SDR, a double-click runs **Optimize gain**: for 5 to 30 seconds it tries every step and keeps the best one. The line below the radio shows the progress and the result; a second double-click stops it. On an Airspy HF+ a double-click switches on the automatic gain. Web receivers have no gain control, so the knob does nothing there.
- **DIMMER** — Brightness of the meter and the channel number.
- **NOISE** — **ANL** is the noise reduction, **NB/ANL** adds the noise blanker against crackling, **OFF** switches all noise filters off.
- **MODE** — **FM**, **AM**, **USB**, **LSB**.
- **TONE** — **HI** is brighter, **LOW** is softer, **NOR** leaves the sound as it is. It works only on the CB radio.
- **Meter** and **RX** — The signal strength, and a lamp that is on while the squelch lets the sound through.
- **CONTROLS** — Shows or hides the normal left panel beside the radio. **Ctrl+B** does the same.

The same rules as on the vintage radio apply: nothing tunes it away from its channels, windows that can tune are closed until you go back, and I/Q recordings and digital modes work only in the normal view. With [Follow my radio](#use-sdrme-with-your-own-radio-follow-my-radio) the channel follows your real radio. If your radio goes somewhere else, the CB radio stays on its channel, says so, and sends nothing to your radio.

---

## Reading the Spectrum & Waterfall

If you have never seen a waterfall display before, it is actually super intuitive:

![Visual guide showing how AM, SSB voice, CW Morse, FT8, and FM signals look on the spectrum and waterfall](guide/waterfall-reading.svg)

- **Top half (Spectrum)** — A live graph of radio strength from left (lower frequency) to right (higher frequency). Tall spikes are strong signals; the flat bumpy line along the bottom is background radio noise.
- **Bottom half (Waterfall)** — The exact same signals recorded over time, scrolling downward like a waterfall. Bright warm colors (yellow, orange, red) mean strong energy; dark blue means quiet air.
- **Yellow line & shaded box (VFO & Filter Passband)** — Shows exactly where you are tuned and how wide your listening "ear" is. **Drag the shaded edges left or right** directly on the spectrum to squeeze out an annoying neighboring station!
- **Right edge of the left panel** — Drag it to make the left panel wider or narrower. Double-click it for the default width.
- **Line between spectrum and waterfall** — Drag it up or down to make one bigger and the other smaller. Double-click it for the default size. The app remembers your choice.
- **Line between the waterfall and the FT8 / FT4 panel** — Drag it up for longer decode lists, or down for a bigger spectrum. Double-click it for the default size. The app remembers your choice. For more room, fold **Audio Spectrum & Oscilloscope** or use **Pop out**.
- **Right-edge sliders (`Zoom`, `Floor`, `Range`, `Auto`)**:
  - **Auto** — Click this anytime the colors look too dark or too washed out; it adjusts **Floor** and **Range** automatically.
  - **Zoom** (or hold **Ctrl + mouse wheel** over the spectrum) — Magnifies a narrow slice of the band all the way down to `500 Hz` wide so you can separate closely packed Morse or FT8 signals.
  - **Shift + drag** (or drag the frequency ruler) — Slides your zoomed view left and right without retuning.
- **Toolbar extras**: **Palette** picks your favorite waterfall colors (click **Edit** to open the floating, non-modal **Palette Editor** alongside the live spectrum and waterfall — drag any gradient stop freely past its neighbors to preview changes immediately), **Peak** draws a yellow peak-hold line showing the strongest recent signals, **3D** turns the spectrum into a tilted 3D landscape, **Time** stamps UTC or Local time markers down the waterfall, and **Marks** shows your saved bookmarks right on the display.

---

## Choosing the Right Mode

Different radio services broadcast voice and data in different ways. Picking the right mode makes garbled sound suddenly snap into crystal-clear speech or music.

![Quick cheat sheet showing which mode to pick for FM, AM, Shortwave, Airband, Ham Voice, FT8, and Digital Radio](guide/modes-cheat-sheet.svg)

Use the illuminated **Mode pills** right underneath the frequency display:

| Pill | Best for | Good to know |
|---|---|---|
| **WFM** | Local FM music & news (`88–108 MHz`) | Decodes stereo sound, station/song text (**RDS**), and optional digital **HD Radio** (**HD1–HD4** buttons; requires external `libnrsc5`, see [Installing External Codecs](#installing-external-codecs-ambe2-hd-radio--tetra)). |
| **AM** | Local AM broadcast (`MW`), international shortwave, and **Airband** (`108–137 MHz`) | Click the bright center spike on the waterfall. On AM/MW stations broadcasting IBOC digital sidebands, **HD AM CH** buttons (`HD1`–`HD4`) appear (requires optional external `libnrsc5`, see [Installing External Codecs](#installing-external-codecs-ambe2-hd-radio--tetra)). Turn on **SW Schedule** to see shortwave broadcaster names! |
| **NFM** | Local ham repeaters (`2m`, `1.25m`, `70cm`), NOAA weather (`162.4–162.55 MHz`), walkie-talkies (FRS/GMRS), marine & rail | Quick passband presets (`6.25`–`25 kHz`), automatic **CTCSS / PL tone scanner** display on VHF/UHF ham and GMRS channels, and **Auto** squelch so hiss goes quiet between transmissions. |
| **LSB** | Amateur radio voice on lower shortwave bands (`160m`, `80m`, `40m` — below `10 MHz`) | If voices sound like Donald Duck or Darth Vader, nudge the dial slowly by `100 Hz` or switch between **LSB** and **USB**. |
| **USB** | Amateur radio voice on upper shortwave bands (`20m`–`10m` — `10 MHz` and above), maritime/utility, and digital modes | Also used for **FT8 / FT4 / WSPR** and for **DRM** with the external Dream program (Wide USB). The app also has its own **DRM** mode under **Digital**. |
| **CW** | Morse code | Opens the live **CW Decoded Text** panel using the smart **Viterbi** decoder (copies weak and hand-sent Morse cleanly; switch to **Fast** for zero delay). |
| **Digital** | Switches the pill row to digital voice, text, maritime & aviation decoders | Two groups, **HF** and **V/U** (see below). Includes **FT8/FT4**, **RTTY** (45.45/50/75 Bd, 170/450/850 Hz), **NAVTEX** (518/490/4209.5 kHz, `AUTO/NORM/REV`), **DSC** (MF/HF Maritime ITU-R M.493 with MMSI/Coast Station ID & `AUTO/NORM/REV`), **PSK31**, **ALE** (2G HF link log), **HFDL** (HF aircraft data link + Global Map + KML export + flight lookup), **ADS-B** (1090 MHz radar + flight lookup), **ACARS** and **VDL2** (aircraft messages + map), **P25** (auto C4FM/LSM + trunk following), **DMR**, **YSF**, **NXDN**, **D-STAR**, **M17**, **FreeDV**, **TETRA**, **POCSAG**, digital broadcast radio (**DRM**), and the picture modes **SSTV** and **WEFAX**. Press **‹ Digital** to return. |
| **FT8/FT4** | Worldwide weak-signal amateur radio text modes (inside **Digital > HF**) | One click switches to USB, closes voice/CW panels, temporarily disables noise filters, and opens the **FT8 / FT4 Digital Modes** panel. |

### Digital modes: HF and V/U

After you click **Digital**, the slide switch under it selects one of two groups:

- **HF** (below 30 MHz): **FT8/FT4**, **RTTY**, **CW**, **PSK31**, **NAVTEX**, **DSC**, **ALE**, **HFDL**, **DRM**, **FreeDV**, **WEFAX**, **SSTV**.
- **V/U** (30 MHz and above): **DMR**, **YSF**, **P25**, **NXDN**, **D-STAR**, **M17**, **TETRA**, **ADS-B**, **ACARS**, **VDL2**, **POCSAG**, **SSTV**.

![The Digital mode pills: the HF group on 7.132 MHz and the V/U group on 145.8 MHz](guide/snap-digital-hf-vu.png)

The group changes by itself when you tune across 30 MHz. Click the switch to see the other group; it stays until you tune across 30 MHz again. The switch only shows other buttons, it never changes the mode. **SSTV** is in both groups, because satellites send pictures on the 2 m band. While **FT8/FT4** is on, the **HF** group stays, also on 6 m and 2 m.

> **Frequency lists:** When you pick a frequency in the list of a digital mode (**NAVTEX**, **DSC**, **ALE**, **HFDL**, **SSTV**, **WEFAX**), the radio tunes to it and the spectrum and waterfall center on it.

> **Not sure what a signal is?** Tune to it and click **Identify signal** in the left **Demodulator** drawer — the app listens briefly and suggests the matching mode (including **Link-11**, **STANAG 4285**, **HFDL**, **2G ALE**, **WEFAX**, **CODAR**, **OTHR**, and **HF FSK**) with a one-click **Switch** button.

---

## Saving Favorite Stations (Frequency Manager)

Whenever you find a station you want to visit again, click the small **Bookmark** ribbon right next to the **Direct** button (it lights up cyan once saved).

![Frequency Manager floating window showing saved stations in a table with sortable columns, search, and XML/CSV import/export](guide/snap-freq-manager.png)

- Click **Frequency Manager** in the top bar. It is a window of its own, so you can drag it to any monitor. It opens where you left it, with the same size.
- Your stations are in a **table**, one line each. **Click a row to tune** to it. **Click a column title to sort** by Bank, Name, Frequency, Mode, Filter or Notes, and click it again to reverse the order. The arrow shows which column is in use. If a text is cut off, point at it to read all of it.
- The **pencil** at the end of a row edits it, the **bin** deletes it (after a second click on **Delete**).
- Switch between two dedicated tabs at the top: **Memory Bank Editor** (your saved stations) and **Band Plan Editor** (edit band entries and toggle **highlight on spectrum** overlays so bands shade directly across the live FFT). The band plan is the same kind of table: click a title to sort, a row to tune, and the **eye** to show or hide a band on the spectrum.
- Every bookmark remembers the **frequency, mode, filter width, and notes**.
- Organize entries across **Memory Banks 1–9** and tick **Show on spectrum** (or press **Marks** above the spectrum) to pin magenta labels onto your live waterfall.
- **Import CSV (RadioReference & RepeaterBook):** Load CSV exports straight from RadioReference or RepeaterBook into any memory bank in one click.
- **Backup / share your stations:** Click **Import XML** / **Export XML** at the bottom of the Frequency Manager to import or save a 9-bank XML memories file (`SDRME_memories.xml`) with all banks intact. All SDRMe exports and recordings use the `SDRME_` filename prefix.
- **Coming later — memory scanner:** the app cannot scan your saved stations by itself yet. A scanner that steps through a list and stops on active signals is on the wish list (see **Settings > Roadmap**).

---

## Your Location and Your Recordings Folder

Open **Settings > Station & Folders**. You need to do this only once.

![Settings, Station and Folders](guide/snap-station-folders.png)

**Station location (QTH):** type a **city** (`Paris, France`), a **grid** (`FN31pr`) or **coordinates** (`41.88, -87.63`) and click **Save**. The line below shows the place that was found. These windows use it:

- **ADS-B**, **HFDL** and **ACARS / VDL2**: centre of the map, distance and direction. Coordinates or a 6-character grid give the best distances.
- **Propagation**: which bands work where you are.
- **SSTV** and **WEFAX**: frequency correction of satellites.
- **FT8 / FT4**: your **Grid**. If you use a short grid of 4 characters, it stays short.

You can also change the location in one of those windows. It is the same location, so it changes everywhere. **Remove** forgets it. It stays on your computer; only the FT8 / FT4 grid is sent out, and only if you switch on spot reports.

**Recordings folder:** the box shows the current folder on your computer. At first that is your Downloads folder, for example `C:\Users\YourName\Downloads`. Click **Always save here** to keep it, or **Choose folder...** for another one. From then on, **MP3**, **I/Q WAV** and **Screen MP4** recordings are saved there by themselves, and a short message shows the file. **Open folder** shows them; in the desktop app **File > Open recordings folder** does the same.

- Until then, the desktop app asks where to save each recording, and a browser puts it with your other downloads. **Use default** goes back to this.
- If the folder cannot be used, for example because a USB drive is unplugged, the recording is not lost: it is offered as a download.

---

## Identifying Shortwave Broadcasts (SW Schedule)

Shortwave radio carries international stations from around the world, and they change frequencies throughout the day. SDRMe Spectrum uses the free **EiBi** worldwide schedule to tell you *who* you are hearing right now:

1. Click **SW Schedule** in the top bar and press **Download** (takes 2 seconds).
2. Tune anywhere between `10 kHz` and `30 MHz`: a warm highlighted bar right below the frequency immediately names the **station, language, target area, and transmitter site**.
3. Click the **SW** button in the spectrum toolbar to place live station labels right on top of the active carriers on the waterfall — click any label to tune straight to it!
4. **Custom CSV schedules:** Click **Import file** to load custom EiBi-format CSVs (for example, the included `docs/maritime-dsc-navtex-schedule.csv` with all MF/HF DSC & NAVTEX channels). If a schedule is already loaded, the app prompts you to **Merge (Keep Existing)** or **Replace All** so your EiBi database is never accidentally overwritten.
   - **Updating the maritime file:** **Merge** keeps rows that are already loaded, also old ones with wrong times. Click **Download** again first, then import the new file and choose **Merge**.

---

## Which Short Wave Bands Work Now (Propagation)

Short wave comes back to earth from a mirror high in the sky, and the sun changes that mirror all day long. Click **Propagation** in the top bar to see what works right now:

![Propagation window](guide/snap-propagation.png)

1. The first time, type your **city** and press **OK**. A Maidenhead grid or coordinates work too. If you already set your location in **Settings > Station & Folders** or in another window, it is used by itself. Your place stays on your computer.
2. Look at the **faces**: green smiles (**Good**), yellow is **So-so**, orange is **Weak**, and grey is **Asleep**: that band is quiet now.
3. Click **Listen on ...**, or any face, to tune to that band.
4. The line at the bottom tells you which band gets good **next**, and at what time.

In the picture, a line that comes down reaches somebody: **Near** is up to about 1000 km (600 miles), **Far away** is about 3000 km (1900 miles) and more. A grey line into space means that nobody hears it there.

**Details** shows more, still in pictures:

- **Sun power**, **Magnetic storm** and **Solar flare**: three dials. Green is good for short wave.
- **The next 24 hours**: every band, hour by hour, for far or near stations. Point at a box to read it.
- **The world right now**: the lighter the blue, the higher the bands that work there. The dark side is night.
- **Storm forecast, 3 days**, and the ratings of **HamQSL** as a second opinion.
- **Tell me when a big solar flare or a magnetic storm comes**: shows a message in the app (off until you switch it on). The app then asks for new data every 5 minutes.
- **Show this window when the app starts** (off until you switch it on).

**Good to know:** this is an estimate from the season, the time, your place and the sun. Your antenna and the noise at your home count too, and nobody can promise a band. Without internet the window still works with the values that are normal for the season; without a place it shows the HamQSL ratings for the whole world. While you listen through a **KiwiSDR**, the bands are those at that receiver when its position is known.

---

## Cleaning Up Noisy Signals

Radio airwaves always have some static, hiss, or electrical hum. Open **Noise Filter** in the left column whenever a voice sounds noisy:

![Noise Filter panel showing Filter Strength presets, AI Voice Filter, Impulse Noise Blanker, Auto Notch, and I/Q Notch](guide/snap-noise-filter.png)

- **Noise Filter (`Off` / `Light` / `Voice` / `DX Max`)** — Reduces steady background hiss on AM, FM, and SSB voice. **Light** or **Voice** (around 45–60 %) is the sweet spot for natural sound. What remains is an even, quiet hiss; a higher setting makes it quieter.
- **`NR Active` / `NR Off` (in the section title)** — The master switch. **Off** turns off everything in this section: noise reduction, neural voice filter, noise blankers and notches. **On** starts noise reduction alone; turn the others on again as you need them. The **N** key does the same.
- **AI Voice Filter (`Smart` / `Super`)** — Turn **NR** on first, then try **Smart** (RNNoise) or **Super** (DeepFilterNet 3). These local AI filters run right on your PC and can pull human speech out of heavy HF static. DeepFilter 3 leaves a quiet, even hiss, so the volume stays steady between words. **Voice Lift** slowly raises weak voices; set it to 0 to turn it off. If the status line says `CPU overload`, the PC could not keep up and you hear 2 seconds without the filter. *(Voice only — turn off for music or digital modes.)*
- **Impulse Noise Blanker (`NB`) & Wideband NB (`WNB`)** — Zaps sharp rhythmic clicks and pops from power lines, appliances, or car ignitions. **WNB** runs directly in the radio bridge across the whole band.
- **Pulse Blanker (`PB`)** — For evenly spaced thin lines over the whole waterfall, which come from power supplies and power lines. It removes the whistles and hiss they make, also next to strong stations. Start at `3.0x`; lower removes more. The lines stay visible on the waterfall, so judge it by ear. It also works on I/Q WAV recordings, but not in WFM. For a single steady whistle, use a notch instead.
- **Auto Notch (`ANF`) & I/Q Notch (`IQN`)** — Automatically hunts down and silences steady high-pitched whistle/heterodyne tones without hurting the voice.
- **Squelch** (in the **Demodulator** drawer) — Keeps your speakers quiet on FM/AM until a real station starts talking. Press **Auto** once on a quiet channel and the app sets the squelch level for you automatically.

> **Good to know:** Noise filters and notch filters are awesome for *voice*, but they can wipe out ultra-weak digital modes like FT8 and WSPR. SDRMe Spectrum automatically turns all filters and squelch **off** when you click **FT8/FT4** — and restores your exact previous settings when you close **FT8/FT4**!

---

## Radio Gain & Hardware Controls

When connected to a real radio under **Signal Source > SDR Live**, you will see gain controls tailored to your hardware:

- **Starting out (recommended):** Leave **IF AGC** and **LNA Auto** turned **On** (for SDRplay), or **Tuner AGC** **On** (for RTL-SDR). The app manages signal levels for you automatically.
- **One-click Optimize gain:** Click the large **Optimize gain** button in **RF Front-End Tools**, or the small **Optimize Gain** button under the S-meter (it also works with the left panel closed). The app tries each gain step, measures the noise, and keeps the cleanest one. It takes 5 to 30 seconds and the sound jumps in level meanwhile. The button glows amber while it measures; click it again to stop and get your old gain back. Run it once per band or antenna.
- **After Optimize gain**, **LNA Auto** (SDRplay) or **Tuner AGC** (RTL-SDR) is off, so the chosen gain stays. Turn it on again if you want the app to manage the gain. Optimize gain is for SDRplay and RTL-SDR radios; with other sources the button is grey, and pointing at it tells you why.
- **Seeing an `OVERLOAD` warning?** That just means a very strong nearby transmitter (like a local FM tower) is pushing too much signal into the radio. Turn **LNA State** up a notch (more attenuation) on SDRplay, or lower **Tuner RF Gain** on RTL-SDR, and try turning on the **MW / FM** or **DAB Notch** filters.
- **Bandwidth (`BW`)** — Controls how wide a slice of radio spectrum you see on screen at once (from `250 kHz` up to `10 MHz` on SDRplay, or up to `3 MHz` on RTL-SDR; an Airspy, Hermes Lite 2, SpyServer or KiwiSDR shows its own list). Start at **`2 MHz`** — it gives a wide view while keeping CPU usage super low.
- **Bias-T** — Sends DC power up the coax cable for an external active amplifier/LNA. Leave **Off** unless you specifically own a Bias-T powered amplifier (it always resets safely to Off when disconnecting or restarting).

### Using a Radio on Another Device (Network SDR)

Your radio does not have to be plugged into this PC. It can sit next to the antenna on another device, such as a Raspberry Pi, and send its signal over your home network.

1. On the other device, start the server program for your radio (see the table). Note that device's IP address or name.
2. In the app, open **Signal Source > SDR Live**. If a radio is connected, click **Disconnect** first.
3. Set **Hardware** to **Network SDR** and click the button for your server type.
4. Type the address (for example `192.168.1.50` or `raspberrypi.local`), check the port, and click **Connect**. An address with the port in it, such as `192.168.1.50:1234`, works too.

Leave **Advanced: bridge address** below **Connect** as it is. It is not for the address of your server.

| Button | Use it for | Start this on the other device | Usual port |
|---|---|---|---|
| **rtl_tcp** | RTL-SDR dongles | `rtl_tcp -a 0.0.0.0 -p 1234` | `1234` |
| **rsp_tcp** | SDRplay radios | `rsp_tcp -a 0.0.0.0 -p 1234` | `1234` |
| **SpyServer** | Airspy R2, Mini, HF+ and RTL-SDR | Airspy's SpyServer program | `5555` |
| **Soapy** | Other radios, for advanced users | `SoapySDRServer --bind` | `55132` |

- **After a restart, the app remembers the server type, address and port** and connects again by itself, if this server was the last radio that connected.
- **Server switched off?** If the app cannot reach your last radio or server when it opens, it shows one message and **Hardware** goes back to **Select a signal source...**. It does not keep trying. When the server is on again, pick **Network SDR** (the list shows the saved address and port) and click **Connect**.
- **If the network drops**, click **Disconnect** and then **Connect**. The app does not reconnect by itself.
- **Choppy sound?** Use a network cable instead of Wi-Fi, or pick a smaller **Bandwidth**.
- **Soapy works without installing anything else on this PC.** If the server has several radios, the app uses the first one. A few radios, such as the RX888, send a sample format the app cannot read yet.
- **Stay safe:** the app connects to these servers without a password. Keep them on your home network and do not open their ports to the internet.

### Listening Through a KiwiSDR (No Radio Needed)

A KiwiSDR is a shortwave receiver that its owner shares on the internet. Most of them cover `0` to `30 MHz`, and you will find them in many countries.

1. Open **Signal Source > SDR Live** and set **Hardware** to **KiwiSDR (public web receivers)**.
2. Click **Choose a KiwiSDR...**. The list of public receivers loads by itself.
3. Pick a receiver. The search box finds names, places and antennas. The star keeps a receiver at the top of the list. Or click **MAP** and connect from a world map.
4. The app asks that receiver how many channels are free. Click **Connect**.
5. Click **Disconnect** when you are done, so that somebody else can use the channel.

- **On the map:** green dots have free channels, amber ones are full, grey ones cannot be used. Scroll to zoom, drag to move, click a dot, then **Connect**. The window closes when the receiver is connected. If it cannot connect, a message says why; close it and choose another dot. Dots that are close together are listed at the right. Each dot is where its owner says the receiver is; a receiver without a position is only in the list.
- **Know an address already?** Type it, for example `kiwi.example.com:8073`. You do not need the list for that.
- **Start frequency:** if you were on a frequency that the KiwiSDR cannot receive, the app starts on `10 MHz` in AM, where time signal stations send. Tune from there or click a band.
- **Grey band buttons** are bands that this KiwiSDR does not cover.
- **Greyed out in the list** means offline, password needed, or **browsers only**: the owner does not allow programs such as this one.
- **What you can hear:** AM, SSB, CW and narrow data modes such as NAVTEX, RTTY, FT8 and WEFAX. WFM, HD Radio and extra receivers do not work, because a KiwiSDR sends only about 12 kHz at a time.
- **The waterfall is slower and coarser** than with your own radio. It comes from the KiwiSDR.
- **Privacy:** the owner sees your internet (IP) address and the frequency you listen to. Your name or callsign is sent only if you type it.
- **Connection ended?** Owners may limit the time or the number of listeners. A message says why. The app does not connect again by itself: choose another KiwiSDR or try again later.
- **FT8 / WSPR spot reports pause** with a KiwiSDR, because the signal was not heard at your station.
- **Whose receivers are these?** Each one belongs to its owner. SDRME_SDR is not affiliated with KiwiSDR. The list comes from the map of public KiwiSDRs (`rx.linkfanel.net`). Credits: **Settings > Licences**.

### Using an Airspy (HF+, HF+ Discovery, R2, Mini)

1. Close any other program that uses the radio, such as SDR# or SpyServer.
2. Plug the Airspy into a USB port of this PC. No extra driver download is needed for the app.
3. In **Signal Source > SDR Live**, click the refresh arrow next to **SDRplay API**. Pick your Airspy under **Hardware** and click **Connect**.

| Radio | What it receives | Gain controls |
|---|---|---|
| **HF+ / HF+ Discovery** | Up to `31 MHz`, and `60` to `260 MHz` | **AGC** (leave it on to start). With AGC off, set the **Attenuator** yourself. **Preamp** helps weak signals. |
| **R2 / Mini** | `24` to `1750 MHz` | **RF Gain** from 0 to 21. **Linearity** is best with strong stations nearby, **Sensitivity** for weak signals. |

- **Bandwidth** shows the widths your radio has. They differ by model and firmware.
- **Shortwave on an R2 or Mini needs a SpyVerter.** Connect it, switch **Upconverter offset** on, click **SpyVerter**, and switch **Bias-T** on. The SpyVerter gets its power from the radio through Bias-T.
- **Bias-T is off each time the app starts**, to protect other antennas and equipment. Switch it on again when you use the SpyVerter.
- **Using a SpyServer with a SpyVerter?** Set the offset in one place only: in the server's own settings or in the app, not both.
- **Linux only, once:** copy these lines into a terminal, then unplug the radio and plug it in again.

```
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="03eb", ATTR{idProduct}=="800c", MODE="0660", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTR{idVendor}=="1d50", ATTR{idProduct}=="60a1", MODE="0660", GROUP="plugdev", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/52-sdrme-airspy.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

### Using a Hermes Lite 2

This part is new and was tested with a simulated radio only. The app only receives. It never makes the radio transmit.

1. Connect the radio to your router with a network cable and switch it on. The PC must be on the same network.
2. Close any other program that uses the radio. Only one at a time can use it.
3. In **Signal Source > SDR Live**, set **Hardware** to **Hermes Lite 2 / HPSDR (network)**.
4. Leave the address box empty and click **Connect**. The app looks for the radio by itself.

- **Not found?** Wait 10 seconds after switching the radio on and try again. If Windows asks whether SDRME_SDR may use the network, allow it. Switch a VPN off. You can also type the radio's IP address, which your router shows in its device list.
- **What it receives:** up to `38.4 MHz`, so shortwave and `10 m`, but not FM radio or VHF.
- **Bandwidth:** `384 kHz` or `192 kHz`.
- **RF Gain:** start at `20 dB`. If **ADC OVERLOAD** shows, lower it. For weak signals on the higher bands, raise it.
- **Filter board:** leave it on. It only matters with an N2ADR filter board, whose filters then follow the frequency.
- **"network lost"** means that parts of the signal did not arrive. Use a network cable instead of Wi-Fi.
- **Other HPSDR radios**, such as Hermes and older ANAN models, may work the same way. They have an **Attenuator** instead of the gain: raise it when the radio is overloaded. An ANAN G2 does not work.

### Using an Upconverter (Ham It Up, SpyVerter)

An upconverter is a small box between the antenna and the radio. It moves shortwave up to a frequency that the radio can receive. The app can do the sum for you, so you always see the real frequency.

1. Connect the antenna to the converter and the converter to the radio. Set the converter to **upconvert**, not passthrough.
2. In **Signal Source > SDR Live**, below **Hardware**, switch **Upconverter offset** to **On**.
3. Click **Ham It Up** (125 MHz) or **SpyVerter** (120 MHz). For another converter, type its offset in MHz and press **Enter**.
4. Tune as usual. For `7.150 MHz` the panel says *Radio tuned to 132.150000 MHz*.

- **CONV** next to the frequency reminds you that the offset is on.
- **To receive VHF or UHF again**, set the converter to passthrough and switch the offset **Off**.
- **Stations a little off?** Tune to a station you know, such as WWV on `10.000 MHz`. If it shows 850 Hz too high, make the offset 850 Hz larger: `125.00085`. If it shows too low, make it smaller.
- **Use a positive number for an upconverter**, even if another program asks for a minus sign. Negative numbers are for downconverters.
- **RTL-SDR**: leave **Direct Sampling** on **Auto** or **Off**.

### Choosing the Antenna Input (SDRplay radios with more than one)

Some SDRplay radios have several antenna sockets. After you click **Connect**, an **Antenna** row appears under **Signal Source > SDR Live** (just above the IF AGC / Notch / Bias-T buttons). Click the socket your antenna is plugged into; the button that lights up is the one the radio is really using, and your choice is remembered next time.

| Radio | Buttons | What they are |
|---|---|---|
| **RSPdx / RSPdx-R2** | **A**, **B**, **C** | A and B: SMA sockets, `1 kHz – 2 GHz`. C: BNC socket, `1 kHz – 200 MHz` (a note appears if you tune higher). **Bias-T** powers socket B. |
| **RSP2 / RSP2pro** | **A**, **B**, **Hi-Z** | A and B: 50 ohm SMA sockets for the whole range. **Hi-Z**: the high-impedance input for long wires on HF (`1 kHz – 30 MHz`, used below `60 MHz`). **Bias-T** powers socket B. No DAB notch on this radio. |
| **RSPduo** | **Tuner 1**, **Tuner 2**, **Hi-Z** | Tuner 1 and Tuner 2: the two 50 ohm SMA sockets (one tuner at a time). **Hi-Z**: Tuner 1's high-impedance input for long wires on HF (`1 kHz – 30 MHz`). **Bias-T** powers Tuner 2. |

The RSP1A and RSP1B have one antenna socket, so no **Antenna** row is shown. Tip: if the band suddenly goes quiet after switching, check that the antenna really is in the socket you picked.

---

## FT8, FT4, WSPR & Weak-Signal Modes

**FT8**, **FT4**, and **WSPR** let you pick up amateur radio stations thousands of miles away — even when the signals are too weak for human ears to hear. SDRMe Spectrum is **receive-only** (it never transmits).

![FT8 / FT4 Digital Modes panel pinned cleanly under the waterfall with live PSK Reporter and GridTracker status](guide/snap-ft8-panel.png)

### Getting started in 1 click

1. Click **Digital**, then **FT8/FT4** inside the Digital mode pill row on the radio faceplate.
   - The app automatically closes Voice Transcription and CW text, saves and disables all noise filters and squelch, switches to **USB** (`100–3100 Hz`), tunes to **FT8** on your current band (or **40m FT8 — 7.074 MHz** if you were on FM or AM), and opens the **FT8 / FT4 Digital Modes** panel pinned at the bottom.
2. Pick any **Band** button (`160` through `70`) and **Mode** (`FT8`, `FT4`, `WSPR`, etc.).
3. Watch the green progress bar at the bottom right as it fills smoothly: every 15 seconds (for FT8), newly decoded stations appear in **Band Activity** (green lines are stations calling `CQ`; red lines mention your callsign).
4. **Check the clock indicator** in the status bar: FT8 needs the time within about `±1 second` of UTC. The app compares your PC clock with internet time servers. If the PC clock is wrong by 0.3 seconds or more, an amber line tells you and the panel corrects its own time, so FT8 still works.
   - The clock of your PC is not changed, so set it too: on Windows open *Settings > Time & language > Date & time > Sync now*; on Linux switch on automatic date and time.
   - To check at once, open the panel **Settings** and click **Sync** next to the **NTP** box. **Correct a wrong PC clock** switches the correction on or off.
   - The check needs the internet. Without it, the PC clock counts.

> **Built-in vs. extra modes:** **FT8** and **FT4** work right out of the box with nothing else installed. If you also have the free **WSJT-X** software installed on your PC, SDRMe Spectrum automatically finds it and unlocks **JT65, JT9, JT4, Q65, FST4, FST4W**, and **WSPR** too!

> **DXpeditions (Fox and Hound):** a rare station can answer two callers in one message, such as `K1ABC RR73; W9XYZ <KH1/KH7Z> -08`: the contact with `K1ABC` is complete, and `W9XYZ` gets the report `-08` from `KH1/KH7Z`. `<...>` means the rare station's callsign was not heard in full yet. DXpeditions often use their own frequency instead of the band button's, so tune to the one they announce, in **USB**. The newer **SuperFox** signal is not decoded yet.
>
> **Contests:** in ARRL Field Day, RTTY Roundup and EU VHF contests the messages carry the contest exchange. `W9XYZ K1ABC R 17B EMA` means 17 transmitters, class B, section EMA; `TU; W9XYZ K1ABC 579 MA` means report 579 from Massachusetts, and `TU;` thanks the station before.

### Sharing Live Spots (GridTracker 2, PSK Reporter & WSPRnet)

Click **Settings** (gear icon) inside the FT8/FT4 panel to open its 4-column setup strip:

![FT8 / FT4 Settings strip showing Decoder, GridTracker 2 UDP, Online Spot Reporting for PSK Reporter and WSPRnet, and Station & Clock](guide/snap-ft8-settings.png)

- **GridTracker 2 (Live Map & Alerts)** — Enabled by default on UDP port `2237`. Just open GridTracker 2 with *Receive UDP Messages from WSJT-X* ticked, and GridTracker follows your band/mode and plots every decoded station on a world map.
- **PSK Reporter (Opt-in)** — Enter your callsign (**My call**) and 4- or 6-character Maidenhead locator (**Grid**, e.g. `FN31`), optionally add your **Antenna** (e.g. `EFHW 40-10m`), and tick **PSK Reporter (all modes)**. Live spots batch up every ~5 minutes and appear on [pskreporter.info](https://pskreporter.info/pskmap.html) — the status bar shows `PSK N sent`.
- **WSPRnet (Opt-in)** — Tick **WSPRnet (WSPR / FST4W)** to automatically upload live WSPR and FST4W beacon decodes to [wsprnet.org](https://www.wsprnet.org/).
- **Off-air safety:** Playing back an I/Q WAV recording pauses online reporting automatically (`paused (off air)`) so recorded signals are never uploaded to live maps.

---

## Pictures From the Air (SSTV & WEFAX)

Some signals carry pictures instead of sound. **SSTV** is how radio amateurs, and sometimes the space station, send photos. **WEFAX** is how weather offices send charts to ships.

![SSTV window with a finished picture and the Setup row open](guide/snap-sstv-window.png)

### Receiving a picture

1. Click **Digital**, then **SSTV** or **WEFAX** (WEFAX is in the **HF** group). A window opens on top of the app. Drag it to any place, also to another monitor. Close it with its **X**; pictures are still received and saved. If the window is closed or behind the app, click **SSTV** or **WEFAX** again. In a web browser, allow pop-ups for the page if it asks.
2. Pick a frequency in the **Tune** list. For SSTV it has the known HF, VHF and UHF frequencies, then the satellites. Good starting points: **20 m 14.230 USB** (or **11 m 27.700 USB**) for SSTV and the station nearest to you for WEFAX.
3. Wait. When a picture starts, it appears **line by line**. The mode, speed and size are found for you, even if you tune in late.
4. When it is finished it is **saved by itself** in your **Pictures** folder, under **SSTV** or **WEFAX**. **Folder** opens it.

### When the signal fades

Short-wave signals come and go. If the signal fades during an SSTV picture, just wait: the app shows **signal faded**, keeps going to the end of the picture and continues in the right place when the signal returns. The faded part looks like noise. To give up a picture earlier, click **Stop**.

### Who sent the picture?

Many SSTV stations send their call sign right after the picture, in Morse code (**CW ID**) or as a short data burst (**FSK ID**). The app listens for up to 30 seconds and fills in **Sender** below the picture. If nothing was sent, you can type it yourself and click **Save**.

Saved SSTV pictures get a line at the bottom with the time, frequency, mode and sender, for example `2026-12-22 19:00:01 UTC - 27.7000 MHz - Robot 36 - 26CT154`. To save pictures without it, untick **Footer on saved pictures** in **Setup**.

> **Good to know:** All noise filters, noise blankers, notches and squelch switch **off** in these modes, because they damage pictures. Your settings come back when you pick another mode. The **Passband** of USB, LSB and AM goes back to its default filter.

![WEFAX window while a chart is being received](guide/snap-wefax-window.png)

### If the picture leans to one side

This is called *slant*. The app corrects it by itself while receiving. To do it by hand:

- Move the **Slant** slider, or type a number next to it.
- Or click **Straighten**, then click the **top** and the **bottom** of a line that should be vertical.
- **Left edge**: click the place where the picture should begin.
- **Auto** goes back to the automatic value. **Save** updates the saved file.

### Choosing folders and other settings

Click **Setup** in the window. SSTV and WEFAX each have their **own folder**: type a path, or click **Browse**. **Default** goes back to the Pictures folder. You can also turn off automatic saving, or set the **Detector** to **Weak signal** for faint stations (**Auto** does this when needed).

On a noisy weather chart, **Weak signal** gives clean paper and keeps the thin lines; **Sharp** shows every detail, but with speckles. You can switch while you look at a chart: it is drawn again from the stored signal. Click **Save** if you want to keep the new version.

If a WEFAX chart does not start by itself, click **Start now**. **Stop** ends a picture early.

### Pictures from satellites

1. In the SSTV window, open the **Tune** list and pick a satellite below the frequencies, such as **ISS (ARISS) 145.800**. The radio tunes to it, and **Auto Doppler** and **Location** switch on. Most satellites send pictures only during announced events.
   - Not in the list? Pick **Other satellite**, type a part of its name or its **NORAD ID**, choose it from the suggestions, and tune to its frequency.
2. Type your **Location** in one of three ways and press **Set**. It is the same location as in **Settings > Station & Folders**, so you may have it already.
   - a grid square: `FN31` or `FN31pr`
   - a major city: `Chicago, IL` or `Paris, France`
   - GPS coordinates: `41.88, -87.63` or `41°53'N 87°38'W`
3. The window shows the **next pass**. Keep **Auto Doppler** ticked: the app follows the frequency change as the satellite flies over, so you can leave the dial alone. Pick another frequency, or tune away, and the satellite is switched off again.

The orbit data (**TLE**) is downloaded by itself when you pick a satellite, and kept, so it also works offline for some days. The row shows its date; **Update TLE** loads the newest.

---

## Aircraft Tracking (ADS-B 1090 MHz, HFDL, ACARS & VDL2) & 2G ALE

SDRMe Spectrum includes built-in aviation and HF link decoders that run right in the app:

### ADS-B 1090 MHz Radar
1. Click **Digital > ADS-B**. The app automatically tunes to **`1090.000 MHz`** at **2.0 MSPS** Zero-IF and runs LNA / RF gain optimization for clean Mode S reception (supported on SDRplay and RTL-SDR).
2. The floating radar window plots live aircraft over a map with range rings, trails, and altitude colors. Set lost-aircraft retention (**Keep**) to **2m**, **10m**, **30m**, **1h**, or a **Custom** duration. The flights stay in the list for that time after they were last heard, also when you close the window or the app. **Clear** empties the list.
3. Click any aircraft in the table or on the map to open its public flight card showing **photo**, **ICAO hex**, **registration**, **aircraft type**, **owner/airline**, GPS-verified **origin → destination route**, and links to **ADS-B Exchange** and **FlightAware**.
   To make the text of the list bigger or smaller, click **A+** or **A-** next to **List**, or turn the mouse wheel over the list while you hold **Ctrl**.

### Aircraft in 3D
Click **3D** in the title row to see the aircraft in the air above the map, as in Google Earth; **Radar** goes back to the range rings. The app remembers your choice.

| To do this | Use |
|---|---|
| Move over the map | Drag with the left mouse button |
| Rotate and tilt | Drag with the right mouse button, or hold **Shift** and drag. Sideways rotates, up looks towards the horizon |
| Zoom | Mouse wheel, or **+** and **-** |
| Tilt without the mouse | The two arrow buttons |
| Turn north up again | The red arrow; it always points north |
| Back to your station | The target button |
| See the whole earth | The globe button |

- **Height:** each aircraft has a line down to the place below it. Aircraft are drawn 3 times higher than real, so that differences are easy to see. The **↕** button changes this to 10 times or to the real height (1×).
- **Tracks:** the colored line behind an aircraft is the way it flew in the last 10 minutes. Click an aircraft to select it, as on the radar: its track turns white, with a curtain down to the ground.
- **Pictures:** from far away you see NASA pictures of the earth (they come with the app, no internet needed), from close by the background map that you chose. The moon button shows where it is night now. The ground is flat: mountains have no height.
- **More room:** click **List** to hide the aircraft list.

If the message *This map service does not allow its map in the 3D view* appears, choose another map in the list, or use the radar view. This can happen with an own map address.

### Aircraft in Google Earth
Click **Google Earth** in the title row of the ADS-B window:
- **Open live in Google Earth** starts Google Earth and shows the aircraft in 3D at their real height, with their tracks, updated every 2 seconds. Keep the ADS-B window open while you watch. This needs the free program **Google Earth Pro** on the same computer; if it is missing, the app shows the link to it. Google offers the program for download until 25 June 2027.
- **Save KML file** saves all aircraft with a known position and their tracks, as they are now. Google Earth Pro and many other map programs open this file, and you can import it at earth.google.com.
- **Live on the web** does the same at earth.google.com in Chrome or Edge on the same computer, without installing anything, updated every 5 seconds. It saves a small file, *SDRMe ADS-B live web.kml*. Open it at earth.google.com as a local KML file, and click **Allow** if the browser asks about this device. Keep the ADS-B window open while you watch; it shows when Google Earth is reading the aircraft. If the website asks to save changes to the file, click **Cancel**: it is not needed. This file and the data for the website do not contain the position of your station, but the aircraft show roughly in which region you are.

The heights are those the aircraft send, measured by air pressure, so an aircraft on a runway can float a little above the ground or be hidden below it. **The saved KML file and the live view in Google Earth Pro also show the position of your station.** Remember this before you give a file to someone else.

### Choosing the Background Map
The list in the title row of the ADS-B radar, the HFDL map and the ACARS / VDL2 window sets the map behind the aircraft, also in the ADS-B 3D view. All use the same choice, and the app remembers it. The maps need an internet connection.
- **Dark (OpenStreetMap)** — the standard map.
- **Streets (OpenStreetMap)** — roads and towns in their usual colors, slightly darkened so that labels stay readable.
- **Terrain (OpenTopoMap)** — mountains and height lines.
- **Satellite (NASA)** — a picture of the whole Earth. Good for large areas; it gets blurry at short range.
- **Own map…** — for another map service or a map server in your own network. Enter its tile address, with `{z}`, `{x}` and `{y}` where the zoom level and the position go, for example `https://example.com/{z}/{x}/{y}.png`. If the service gave you a key, it is part of this address. Enter its credit text too, and use only services whose terms allow it.

Found an error on an OpenStreetMap map? Anyone can [report it](https://www.openstreetmap.org/fixthemap).

**Google Maps** is not in the list: Google allows its maps only with a personal key and a billing account.

### HFDL (ARINC 635) Global Map & Flight Lookup
1. Click **Digital > HFDL** to open the interactive **HFDL Global Map** window.
2. Pick a channel from the **Tune** dropdown (or click any frequency pill in the **Stations** tab) — reception starts automatically in USB (`1800 Bd` BPSK / PSK4 / PSK8). The badge flips from **HUNTING** to **SYNC** on valid CRC frames.
3. All **16 ARINC ground stations** are shown on the map (highlighting heard stations and HF radio link arcs to aircraft). Click **Export KML** anytime to save tracks, trails, ground stations, and links for **Google Earth** (`.kml`).
4. Click any aircraft in the list or on the map to load the same **public flight lookup card** used in ADS-B (photo, ICAO hex, registration, model, operator, route, and `ADS-Bx` / `FlightAware` links — resolved by ICAO hex, tail registration, or callsign).
5. **A+** and **A-** in the title row, or the mouse wheel over the list while you hold **Ctrl**, change the text size of the lists and the flight card.

### Aircraft Messages: ACARS and VDL2
Airliners and their airlines exchange short text messages: positions, weather requests, gate times, maintenance reports. **ACARS** is the older system around 131 MHz, **VDL2** the newer and busier one around 136 MHz.

1. Click **Digital > ACARS** or **Digital > VDL2**. The radio tunes to the main channel (**131.550 MHz** or **136.975 MHz**) and the **Aircraft data link** window opens. An antenna for the air band helps a lot, best outdoors.
2. Choose what to receive:
   - **One channel** stays on one channel. Pick it in the list next to it.
   - **All channels** receives every channel of the chosen system inside the bandwidth of your SDR at the same time: with 2 MHz that is 10 ACARS or all 8 VDL2 channels. The middle of the spectrum moves so that as many as possible fit in. If **Center for more channels** appears, click it.
   - **ACARS + VDL2** receives the channels of both systems together. This button only appears when your SDR is set to a bandwidth that is wide enough, about 6 MHz or more; with 10 MHz all 20 channels fit in.
3. Each small button shows a channel and how many messages it received (with **ACARS + VDL2**, **A** and **V** in front tell which system it is). A bright green dot means that something was received just now. Click one to tune to it and listen.
4. The newest message is on top. The list shows the full text of every message. Click a message to see what it means and its details. Long messages are joined from their parts. ACARS and VDL2 each have their own messages, aircraft, alerts and map; when you change the mode, the other one keeps its list. **Clear** empties only what you see. With **ACARS + VDL2** everything is shown together.
5. **+ Channel** adds a channel of the chosen system that is missing in the list, for example one used only in your country.

![The Aircraft data link window with made-up test messages: a marked message, the channels and the map](guide/snap-acars-vdl2.png)

**Marked messages:** a red row means a distress or urgency call (MAYDAY, PAN PAN, squawk 7700 or 7500, an emergency report to air traffic control). An amber row has words that often go with a problem, such as medical, smoke, fire, diversion or engine failure. The light in the title row blinks until you click **Clear alerts**; the messages stay. **Alerts only** shows just these. A mark is only a hint: the app looks for words, so it can be wrong in both directions, and real emergencies are mostly handled by voice.

**Map:** only some messages carry a position, so expect fewer aircraft than with ADS-B. An aircraft leaves the map one hour after its last position. Drag to move, turn the wheel to zoom, **Fit** shows everything again. Click an aircraft for its card with photo, type and operator. Set your **Station** location: it is shown on the map, and wrong positions far away are left out.

**3D and Google Earth:** click **3D** to see the aircraft in the air above the map, and **Google Earth** to watch them live in Google Earth or to save a KML file. Both work as in the ADS-B window, see [Aircraft in 3D](#aircraft-in-3d) and [Aircraft in Google Earth](#aircraft-in-google-earth). Many messages carry no height: the aircraft then keeps its last known one, and without any height it is shown on the ground. The aircraft move in steps, because positions can be minutes apart; in Google Earth, click an aircraft to see the time of its last position.

**Link frames** also shows acknowledgements and the messages that ground stations and aircraft use to set up the link.

**Few or no messages?**
- Channels differ by country. In North America try ACARS on 130.025, 130.450, 131.125, 131.550 and 131.725 MHz, in Europe on 131.525, 131.725 and 131.825 MHz. VDL2 on 136.975 MHz is used nearly everywhere.
- Many airlines have moved to VDL2, so ACARS can be quiet for minutes.
- A yellow note about **overload** means that near aircraft are too strong. Lower the RF gain by hand and switch the AGC of the radio off.
- You can also play an I/Q recording of these channels (see **I/Q WAV**).

These messages are not meant for the public. In some countries you may not pass on what you receive.

### 2G ALE (MIL-STD-188-141A)
Select **Digital > ALE** and pick a channel from the preset dropdown (or tune any HF ALE channel in USB). Decoded `TO`, `TIS`, `TWAS`, `TWS` soundings, `CMD`, and `AMD` text messages appear in the shared Message Log.

---

## Digital Voice, Pagers & Voice Transcription

### Digital Voice & Pagers
Click the **Digital** pill under the frequency display to reveal the built-in digital decoders. The voice and pager modes are in the **V/U** group, **FreeDV** and **DRM** in the **HF** group:
- **P25** (Public safety) — Leave modulation on **Auto** (handles both C4FM and LSM simulcast automatically) and leave **Auto-follow CC** on to automatically follow trunked voice calls across Phase 1 and Phase 2 channels.
- **D-STAR, M17, FreeDV, P25 Phase 1 & YSF VW** — Built-in voice decoding works out of the box (expired or open, patent-free codecs). Callsigns, talkgroups, and IDs appear in the status strip underneath the dial.
- **FreeDV on HF** — Try **14.236 MHz** or **7.174 MHz**, always USB. Leave **FreeDV mode** on **Auto**: it finds RADE V2 (what FreeDV 3.0 stations send), RADE V1, 700D, 700E and 1600. The station's callsign appears in **Heard** after 5 to 10 seconds in RADE V2, or at the end of an over in RADE V1.
- **POCSAG** — Decodes local pager traffic into the scrollable **POCSAG Pages** log.
- **TETRA** — Decodes control channels and calls. With **Follow calls** on (button under the TETRA mode), the receiver goes to the frequency a call uses and comes back when it ends. Encrypted calls cannot be heard or followed: the frequency stays where you put it and the strip shows `(encrypted)`. Switch **Follow calls** off to never leave your frequency; the choice is remembered. To hear clear TETRA voice, click **Setup / Install…** in the TETRA banner (or see [TETRA voice in the desktop app](#tetra-voice-in-the-desktop-app) below).
- **DMR, YSF (DN / V-D1), NXDN & P25 Phase 2** — Sync, metadata, and trunk following work built-in; AMBE+2 voice uses an optional external user-supplied `mbelib` library. Click **Setup / Install…** in the mode banner or see [Installing External Codecs](#installing-external-codecs-ambe2-hd-radio--tetra).

### TETRA voice in the desktop app
See [Installing External Codecs (AMBE+2, HD Radio & TETRA)](#installing-external-codecs-ambe2-hd-radio--tetra) below for the full step-by-step instructions covering **TETRA**, **AMBE+2**, and **HD Radio (`libnrsc5`)** — or click **Setup / Install…** right in the amber banner when you select the mode.

### DRM Digital Radio

DRM (Digital Radio Mondiale) is digital broadcasting on long, medium and short wave. On the waterfall a DRM station is a flat, even block, usually 9 or 10 kHz wide, without the bright line of an AM station in the middle.

1. Tune to the published frequency of the station. The VFO belongs in the **middle** of the block.
2. Press **Digital**, then **DRM**. After a few seconds the DRM panel (left side, under the mode buttons) shows the name of the station.
3. The first time, click **Install the AAC codec...** in the panel. See [AAC for DRM Radio](#aac-for-drm-radio).

- **Centre on the station** appears when the VFO is not in the middle. Click it to tune exactly.
- **The five lights** show how far decoding gets: Time, Frame, FAC (channel information), SDC (station information) and Audio. Green is good.
- **Name but no sound?** The signal is too weak. Sound usually needs an SNR of about 15 dB, and some stations need more. Try another antenna, less local noise or another time of day.
- **Several programmes?** Buttons with their names appear in the panel.
- **Only one receiver** in one window can decode DRM at a time.

### Live Voice Transcription & Offline Translation
Want live closed-captions for voice channels (or offline translation from English, Spanish, French, German, Portuguese, and 20+ other languages)?
1. Click **Transcribe** in the **Receivers** bar and switch on **RX1** (or any extra receiver).
2. Runs **100 % offline** on your own PC using Whisper (requires one-time setup: `pip install faster-whisper` from source, or **Help > Install Voice Transcription...** in the desktop app).
3. Highlights spoken amateur callsigns (like *"Kilo Delta Two Foxtrot Alpha Bravo"* → **`KD2FAB`**), splits long pauses into neat paragraphs, and saves transcripts as `.txt` or `.csv`.
4. On noise or in a pause, the speech model can invent text. The app removes the known inventions, such as subtitle credits and endless repeats. This filter is new and still being tested. If you still see odd lines, raise **Voice detect** by 2 or 3 dB, use the squelch, or pick the spoken language instead of **Auto**.
5. **Translation unavailable** under a line means that the line could not be translated. You see the original text.

### Reading DSC Calls
1. Click **Digital**, then **DSC**, and pick a frequency in the **Tune** box next to the log's title. 8414.5 kHz is often busy. Leave the polarity on **AUTO**.
2. Each call gets one entry. **FROM** is the station that calls and **TO** the one it calls. **SHIP** and **COAST** come from the number (MMSI) itself, as does the country.
3. **ECC OK** means the call passed its check. With **ECC ERR**, some numbers can be wrong. `~~` marks digits that were lost.
4. Click a ship number to see its details and a photo. They come from Wikidata and Wikimedia Commons, which do not have every ship. **VesselFinder** opens the ship's page in your browser. **MarineTraffic** does too when the ship's IMO number is known; otherwise the button copies the ship number and opens the map, and you paste it in the search box there. This needs internet.

| Shown | Meaning |
|---|---|
| **FMT** | Kind of call: `SEL` one station, `GROUP`, `ALL SHIPS`, `AREA`, `DISTRESS`, `AUTO` phone call |
| **CAT** | Priority: `RTN` routine, `SAF` safety, `URG` urgency, `DISTRESS` |
| **TC1 / TC2** | What the call is for. `TEST` is a routine equipment test; `NOINF` means no information |
| **EOS** | `REQ` asks for an answer, `ACK` is the answer, `EOS` needs none |
| **SYMB** | The received symbols, as sent |

### Reading NAVTEX Bulletins
1. Click **Digital**, then **NAVTEX**, and pick a frequency in the **Tune** box next to the log's title. Leave the polarity on **AUTO**.
2. Wait for **NAVTEX SYNC**. Text appears while a station sends a message. Stations send at fixed times, so an empty log often means that nobody is sending now.
3. **SYNC with no text** is normal: the station sends an idle pattern between messages.
4. Text lines follow each other without blank lines, whatever line ends the station sends. A blank line is a new paragraph. The first two lines after tuning in can still have one.
5. A `*` is a character that was lost to fading or noise. A complete bulletin also gets its own entry with the station and subject.

### Text & Map Panels in Their Own Windows
Every text panel (**FT8/FT4**, **Voice Transcription**, **CW Decoded Text**, **RTTY**, **NAVTEX**, **DSC**, **PSK31**, **2G ALE**, **POCSAG**, **M17 Log**) includes:
- **`A-` / `A+`** (or **Ctrl + mouse wheel** over the text) to adjust text size from `10 px` to `32 px`.
- **Pop out** to open the panel in its own window. Drag that window to **any monitor**. Click **Back**, or close the window, to return the panel to the app.
- **% slider** (next to **Back**) to make the panel see-through, down to `55 %`. You see the live spectrum and waterfall behind the panel, slightly blurred.

The **Frequency Manager**, **SW Schedule**, **SSTV / WEFAX** pictures, **ADS-B 1090 MHz Radar**, **Aircraft data link** (ACARS / VDL2), and **HFDL Global Map** also open in their own window (or pop out to any monitor). If a window is behind the app, click the same button again. Close it with its **X**.

The first time, a window opens over the app. Drag it to the monitor you want. The app remembers its place, monitor, size and transparency, also after you close the window or the app, and which panels were popped out. If that monitor is not connected, the window opens on the main one. In the desktop app these windows stay in front of the main window. In a web browser, allow pop-ups for the page if it asks. Chrome and Edge also ask once if the page may manage windows on all your displays, after you moved a window to another monitor: click **Allow**, otherwise the windows come back on the monitor of the browser.

The **main window** of the desktop app opens where you closed it: same size, same place, same monitor, and maximised if it was. If that monitor is not connected, it opens on the main one.

### Live Contact Map for FT8 / FT4
Click **Map** in the title row of the **FT8 / FT4** panel. A window opens and shows the stations you receive and who calls whom.
- **Flat** or **Globe**: drag to move or turn, use the mouse wheel to zoom. **Spin** turns the globe slowly.
- **Lines** go from the station that sends to the station it calls. Light blue = calling, blue = report, green = completed, red = your own callsign. A yellow ring is a station that calls **CQ**.
- **Dots**: a full dot is a station that sent its grid, so its place is exact. An open dot is a station without a grid: the app knows only its country or call area from the callsign, and puts it near the middle.
- **Point at a station** to see its country, grid, last message and, if you entered your grid in the panel's **Settings**, distance and direction.
- **Night** shows where it is night now, with the city lights. **Borders** and **Calls** switch the borders and callsigns on and off. **To me** draws a line from every station you hear to your grid.
- **Keep** sets how long stations stay on the map (2 to 60 minutes). The map shows the band and mode you are tuned to: another band or mode clears it. Band, mode and frequency are at the top right.

The map needs no internet. GridTracker gets the same data as before.

### What's New After an Upgrade
At the first start of a new version, the app shows what changed in **every version since the one you had**, with a short summary of each. Click **Details** to read all about one version, and **Continue** to close it. It appears once. To see it again, open **Settings > About > What's new** (desktop app: also **Help > What's New**).

Windows of panels open after you close the messages of the start.

The **spectrum and waterfall** always stay in the main window for now. Their own window is a possible later addition (see **Settings > Roadmap**).

---

## Listening to Multiple Channels & Recording

### Up to 6 Receivers at Once
In the **Receivers** strip above the spectrum, click **+ Add receiver** to listen to up to 6 different signals simultaneously inside your current span (great for monitoring multiple repeaters or weather/airband channels at once):
- Click any **RX** button (`RX1`–`RX6`) to choose which receiver the big dial and knobs control.
- Use **M** (Mute) and **S** (Solo) on each receiver to control what you hear.

### Recording & Playback
Open **Audio / Baseband Recorder** in the left column:
- **Audio MP3** — Saves what you hear as a lightweight `.mp3` file (encodes in the background with no audio stutter).
- **Screen MP4** — Captures the live waterfall, S-Meter, and sound together as a shareable `.mp4` video (choose Low 720p, Medium, or High 1080p).
- **Baseband WAV (I/Q)** — Records the *entire* chunk of radio spectrum so you can replay it later as if you were back on the air, retuning to different stations and even decoding FT8 off-air! Load saved files under **Signal Source > I/Q WAV** and use Play, Pause, Skip (`5s / 15s / 30s`), Seek, and Loop.

---

## Use SDRMe With Your Own Radio (Follow My Radio)

Do you have a ham radio or receiver that a computer can control? Then SDRMe can be its big spectrum display (a *panadapter*). Turn the dial of your radio and SDRMe follows. Click a signal in SDRMe and your radio goes there. The mode follows too.

About 300 radios work: Icom, Yaesu, Kenwood, Elecraft, FlexRadio, Xiegu and many more. There is nothing extra to install.

1. Plug in your radio's USB or CAT cable and switch the radio on.
2. In SDRMe, connect your SDR as usual.
3. In the left panel open **CAT Control**. Under **Follow my radio** pick the **Maker**, the **Radio** and the **Radio's COM port**.
4. Press **Off** so that it reads **On**. A green dot and your radio's frequency mean that it works. SDRMe goes to your radio's frequency first; your radio is not moved.

This part is new and was tested with simulated radios only. If you try it with a real one, please tell us how it works: [Report a problem](https://github.com/luisnjusa/SDRME_SDR-Releases/issues).

**Good to know**

- **SDRMe never makes your radio transmit.** While you transmit, it waits.
- **Protect your SDR.** If it shares an antenna with a transmitter, use a T/R switch or a receiver protector. The full power of a transmitter destroys an SDR.
- **The CAT On / Off button at the top is for something else**: it lets programs such as N1MM or WSJT-X control SDRMe. You can use both together.
- **Is the SDR connected to your radio's IF output?** That does not work yet. Give the SDR its own antenna, a splitter, or the radio's receive antenna output.

### Which COM Port Goes Where?

**CAT Control** has two places for COM ports. They work in opposite directions.

| | **Radio's COM port** (Follow my radio) | **COM ports for programs** (Programs control SDRMe) |
|---|---|---|
| For | A real radio | Other software on your PC, such as N1MM, WSJT-X or a logger |
| Who leads | SDRMe and the radio follow each other | The program tunes SDRMe, which acts as a Kenwood TS-2000, and follows it |
| Which port | The one of the radio's USB or CAT cable | One end of a virtual pair made with com0com or VSPE. Pick the **other end** in the program |
| Switch it on with | **On / Off** next to *Follow my radio* | **CAT On / Off** at the top |
| Nothing to connect? | Leave it empty | Add no port |

*Open, waiting for a program · 0 cmds* means that SDRMe is ready, but no program has sent anything yet. If it stays like that, check that the program uses the other end of the pair, not the port shown in SDRMe. Never use the same port in both places. You can use both at once, for example a real radio above and N1MM below.

### If It Does Not Connect

**If the dot is red**, the text below it says what to check. The usual reasons:

| What you see | What to do |
|---|---|
| The port is in use | Close the other program that controls the radio. Or keep it: if it is flrig, rigctld or wfview, pick **Another program** as the maker |
| The radio does not answer | Check the model, and set **Speed** to the same number as in your radio's menu. Some radios have two COM ports; try the other one |
| An Icom does not answer | Its CI-V address may have been changed in the menu: type it under **Advanced > CI-V address** |
| Linux: SDRMe may not use the port | Run `sudo usermod -aG dialout $USER` once, then log out and in |

Under **Advanced** you can also let only one side lead, or follow the frequency without the mode.

---

## Making the App Yours (Settings & Themes)

Click **Settings** in the top bar (gear icon) to customize how SDRMe Spectrum looks and works:

![Settings window, Appearance: color themes, the three front panels as pictures, and fonts](guide/snap-settings-appearance.png)

- **Appearance**:
  - **6 Themes** — Dark, Black, Night (red, easy on night vision), Green, Light, and Sepia.
  - **Front Panel** — Click a picture to choose the front of the app: **Modern** (the normal screen), **Vintage** (the [vintage radio](#the-vintage-radio)) or **CB Radio** (the [CB radio](#the-cb-radio)). Put the mouse on a picture to read what it is.
  - **UI Fonts** — Pick the font easiest on your eyes.
  - **6 S-Meter Styles** — Digital LED Bar, Analog Amber, Vintage FT-101, Horizontal Ivory, Horizontal Warm Glow, and Digital Slim Bar.
  - **5 Frequency Display Styles** — Classic Dark, Amber LCD, Light Amber LCD, Teal VFD, and Green LCD.
  - **Spectrum Bevel** — Toggle the recessed radio bezel around the waterfall on or off.
  - **Button Click Sound** — A short click when you press a button of the radio panel, like on a real radio, with an on / off switch and a **volume** control. On by default. Menus, links, dialogs and panel windows are silent. It plays on the default speakers of your computer, and is never part of a recording or of the radio's sound.
- **Band Buttons (Band Plan Editor)** — Open **Settings > Band Buttons** (or click the small pencil icon beside **Band** on the faceplate) to customize every Band preset button:
  - Edit each button's **Label**, **Description**, **Start / Default / End MHz**, **Mode**, and **Tuning Step**, reorder or sort by frequency, or add/remove buttons (up to 30).
  - Switch quickly with built-in regional starter plans: **US / Americas (ITU Region 2 Default)**, **UK / Europe (ITU Region 1 — includes 4m 70 MHz, PMR 446, and 9 kHz MW)**, or **Asia-Pacific (ITU Region 3)**.
  - Click **Reset to Default** anytime to restore the original factory band buttons if you ever want to start fresh. Your custom band plan is also included automatically in **Settings > Export / Import**.
- **ShuttlePRO (Contour Design ShuttlePRO v2 / ShuttleXpress USB Wheel)** — Native direct USB WebHID support (works in the **SDRME_SDR Desktop app**, **Chrome**, and **Edge**; **disabled by default** so it uses zero resources unless you turn it on):
  1. **Enable & Connect:** Plug your ShuttlePRO v2, ShuttlePRO v1, or ShuttleXpress into USB, open **Settings > ShuttlePRO**, toggle **Enable ShuttlePRO** on, and click **Connect USB Device** once to authorize it.
  2. **Automatic Reconnect:** After pairing once, SDRMe Spectrum automatically reconnects every time you launch the app or plug the wheel back in. Toggle **Enable ShuttlePRO** off anytime to disable it completely.
  3. **Controls:**
     - **Inner Jog Wheel:** Crisp detent-by-detent tuning using your current VFO **Step** (adjustable `1×` / `2×` / `5×` / `10×` multiplier and optional reverse direction).
     - **Outer Spring Shuttle Ring (`-7` to `+7`):** Twist and hold to scan smoothly up or down the band at 7 speeds (`Slow` / `Normal` / `Fast` curve); release to spring back to center and stop immediately.
     - **15 Programmable Buttons:** Pre-mapped to Band ±, Mode ±, Step ±, AGC, NR, NB, AF Gain ±, History Back/Forward, Mute, and Identify Signal — customize every button in **Settings > ShuttlePRO** or click **Reset to Default**.
  4. **Tip if Contour's driver utility is installed:** Contour's background tray app may send keyboard shortcuts at the same time SDRMe Spectrum reads the USB wheel directly. To prevent duplicate inputs, either **pause/quit Contour's tray app** while running SDRMe Spectrum, or create a blank/do-nothing application profile for `SDRME_SDR` inside Contour's utility.
- **What the app remembers** — Almost everything! Your last frequency, mode, custom band buttons, per-band memories, frequency history, ShuttlePRO settings, bookmarks, color palettes, theme, S-Meter, Noise Filter, gains, and FT8 settings come right back next time you open the app. *(Bias-T and Mute always reset safely off.)*
- **Export / Import Settings** — Copy your entire setup (bookmarks, palettes, custom bands, ShuttlePRO mappings, preferences) between the browser version, the desktop app, or another PC in one `.json` file.
- **Follow my radio** — Keep a real radio and SDRMe on the same frequency: see [Use SDRMe With Your Own Radio](#use-sdrme-with-your-own-radio-follow-my-radio).
- **CAT Control & DRM** — (Not sure which COM port goes where? See [the table](#which-com-port-goes-where).) Advanced users can connect logging apps like **N1MM, FLDigi, WSJT-X, or Log4OM** via **CAT Control** (Kenwood TS-2000 over virtual COM ports or Hamlib `rigctld`), or route **Wide USB** audio to the **Dream** program. For DRM radio in the app itself see [DRM Digital Radio](#drm-digital-radio).
- **About** — Shows your version, checks for updates, and has buttons for the **Release notes** (what changed in each version), **Downloads** and **Report a problem**. In the desktop app they are also in the **Help** menu.
- **Roadmap** — Open **Settings > Roadmap** to explore an interactive map of every feature in SDRMe Spectrum and what is planned next.

---

## Quick Keyboard & Mouse Shortcuts

| Action | Shortcut |
|---|---|
| Open this User Manual | **F1** |
| Full screen on or off (desktop app) | **F11** |
| Close the open window or menu, or leave full screen (desktop app) | **Esc** |
| Show / hide the Left Control Rack | **Ctrl+B** |
| Go back to previous station & mode (Undo tune) | **Ctrl+Z** |
| Go forward in station history | **Ctrl+Y** or **Ctrl+Shift+Z** |
| Type a frequency directly | **F** (then type e.g. `14.074` + **Enter**) |
| Mute / Unmute audio | **M** (or double-click **AF** knob) |
| Step frequency down / up by current Step | **Left** / **Right** arrow keys |
| Vintage radio: turn **Tuning** / **Fine Tuning** | **Up** / **Down** and **Left** / **Right** arrow keys (**Shift**: 10 times faster) |
| CB radio: change the **channel** / turn **Fine Tune** | **Up** / **Down** and **Left** / **Right** arrow keys (**Shift**: 10 times faster) |
| Zoom spectrum in / out | **Ctrl + mouse wheel** over spectrum |
| Pan zoomed spectrum left / right | **Shift + drag** (or drag frequency scale) |
| Round frequency cleanly to a digit | **Right-click** that digit on the display |
| Adjust text size in any decoder panel | **Ctrl + mouse wheel** over the text |

---

## Quick Glossary (Radio Terms in Plain English)

- **AGC (Automatic Gain Control)** — Automatically turns down loud stations and boosts quiet ones so your volume stays comfortable.
- **Band** — A slice of radio frequencies grouped by use (e.g., `FM-BC` for music, `Air` for planes, `40m` / `20m` for worldwide ham radio).
- **dB / dBFS** — Decibels, a measurement of signal strength. Closer to `0 dBFS` means stronger (`-40 dBFS` is much stronger than `-95 dBFS`).
- **Grid Square (Maidenhead Locator)** — A 4- or 6-character shorthand for your general area on Earth (like `FN31` or `EM73`), used by hams on FT8, WSPR, and PSK Reporter without sharing your street address.
- **I/Q Recording** — A raw recording of a whole chunk of radio spectrum, allowing you to tune around inside the recording later as if it were live.
- **LSB / USB (Single Sideband)** — Efficient voice modes used on shortwave ham radio (`LSB` below 10 MHz, `USB` at 10 MHz and above).
- **Passband (Filter Width)** — The shaded window around your tuned frequency. Narrower cuts out nearby interference; wider sounds fuller and richer.
- **S-Meter** — The classic radio signal-strength gauge (`S1` = barely audible, `S9` = strong, `+20` / `+40` = booming local station).
- **Slant** — A picture that leans because the clocks of sender and receiver differ slightly. The app straightens it.
- **Squelch** — An automatic mute switch that stays silent on empty static and opens only when a real signal breaks through.
- **VFO** — Short for *Variable Frequency Oscillator* — simply your main tuning dial!
- **Waterfall** — The colorful scrolling history below the spectrum graph where signals leave bright vertical trails.

---

## Troubleshooting — When Something Isn't Working

- **No sound at all**
  1. Make sure the radio is connected (**Signal Source** has a **Disconnect** button). Reception starts by itself with **Connect**. If you use the app in a web browser and see **Click anywhere for sound** at the top right, click once: browsers hold the sound back until then.
  2. Check that the **AF** volume knob is turned up and not showing **MUTE**.
  3. Under **Demodulator**, slide **Squelch** all the way left to **Off** (`-120 dB`) to make sure it is not muting a weak station.
  4. Under **Audio Output**, verify your headphones or speakers are selected.
- **Installer says "Error opening file for writing: ...\uninstallerIcon.ico"** (Windows, v0.2.90-alpha and older)
  1. Press **Abort**. This happens when **Only for me** is picked but the folder is changed to one that needs administrator rights, such as `C:\Program Files`.
  2. Run the installer again and either keep the default folder (`AppData\Local\Programs\SDRME_SDR`) or choose **Anyone who uses this computer** on the first page (Windows asks for administrator rights).
  3. From v0.2.91-alpha the installer checks the folder first and shows a page asking you to go **Back** and pick another folder, before anything is copied.
- **Radio will not connect (`SDR Live`)**
  1. Unplug the radio, wait 3 seconds, and plug it directly into a PC USB port.
  2. Make sure no other SDR app (SDRuno, SDR#, WSJT-X direct) is currently using the radio.
  3. On Windows, check that the **SDRplay API** (for any SDRplay RSP) or **Zadig WinUSB** driver (for RTL-SDR) is installed. An Airspy needs neither.
  4. Check **Settings > Technical Log** (desktop app: **Help > Technical Log...**) for plain-language details you can copy if you ask for help. The file is `%LOCALAPPDATA%\SDRME_SDR\logs\sdrme_technical.log` on Windows and `~/.config/SDRME_SDR/logs/sdrme_technical.log` on Linux.
- **Which radio does the app connect to when it opens?**
  - The one that connected last. If you only pick another radio in the **Hardware** list, without a successful **Connect**, the next start goes back to the radio that worked. A KiwiSDR always waits for your click on **Connect**.
- **Hardware says "Select a signal source..." and Connect is grey**
  - The app could not reach your last radio when it opened, so it stopped trying. Plug the radio in or switch the server on, click the refresh arrow next to **SDRplay API**, pick your radio under **Hardware**, and click **Connect**.
- **Every station is at the wrong frequency, or HF is empty**
  - If **CONV** shows next to the frequency, the upconverter offset is on. Without a converter, or with it on passthrough, switch **Upconverter offset** to **Off** (**Signal Source > SDR Live**).
- **Network SDR will not connect**
  1. Check that the server program is running on the other device and that both devices are on the same network.
  2. Check the address, the port and the server type.
  3. Make sure a firewall on the other device is not blocking that port, and that no other program is using the server.
  4. "Connection refused" with **rtl_tcp**: start it with `-a 0.0.0.0`. Without that it accepts only programs on its own device.
  5. A name such as `raspberrypi.local` is not found: type the IP address instead.
  6. "Port 8765 on this PC is in use": close every other copy of SDRME_SDR, or restart this PC.
- **"No SDRME_SDR bridge at the address under Advanced"**
  - Open **Advanced: bridge address** below **Connect** and click **Use the normal address again**. Then set **Hardware** to **Network SDR** and type your server's address there.
- **A KiwiSDR does not connect or stops**
  - Read the message: it says if the receiver is full, limits the time, or does not allow programs. Then choose another one from the list. The app cannot change what an owner allows.
- **The KiwiSDR list could not be loaded**
  - Check your internet connection and click **Try again**. The list comes from the website of the KiwiSDR map, which may be offline for a while. You can still type a receiver's address.
- **"Behind the kiwisdr.com proxy, which does not accept apps"**
  - Addresses that end in `proxy.kiwisdr.com` work in a web browser only. Choose another receiver.
- **Voices sound muffled, robotic, or garbled**
  - Double-check you picked the right mode (**LSB** vs **USB** vs **AM** vs **NFM**).
  - On SSB voice, nudge the frequency by `100 Hz` steps until the voice sounds natural.
- **P25 Phase 2, DMR, YSF or NXDN voices are too quiet**
  - Versions `0.2.103` to `0.2.107` played these voices too softly. Update the app; you do not need to build the AMBE+2 codec again.
  - If only one talker is quiet, turn **AF** up. Some radios send weak audio.
- **SSTV or WEFAX window stays empty**
  1. Make sure the radio is connected and the frequency comes from the **Tune** list. WEFAX must be tuned **1.9 kHz below** the published frequency; the list does this for you.
  2. Many stations send only at set times. SSTV is busiest on `14.230 MHz` in the daytime.
  3. If you hear a chart but nothing starts, click **Start now**.
- **FT8 / FT4 decodes show nothing**
  1. Confirm the receiver is in **USB** (`100–3100 Hz`) and **Monitor** is green.
  2. Check the **Clock** indicator in the FT8 status bar — sync your Windows clock if it is off by more than `1 second`.
  3. Make sure **Noise Filter (`NR`)**, **Auto Notch**, and **Squelch** are off (clicking the **FT8/FT4** pill does this automatically).

---

## Installing External Codecs (AMBE+2, HD Radio & TETRA)

For licensing and patent reasons, SDRMe Spectrum does **not** bundle **AMBE+2**, **HD Radio (`libnrsc5`)**, the **ETSI TETRA** speech codec, or **AAC** for DRM radio. Whenever you select one of those modes without its codec installed, an amber/rose banner appears directly below the frequency display with a **Setup / Install…** button that opens the guided **External Codecs Setup** dialog (also available under **Settings > Licences > External Codecs Setup…**). It works in both the desktop app and `npm run dev`.

When a build finishes, the codec turns on by itself in a few seconds. You do not need to disconnect your radio, and you can close **External Codecs Setup** while it builds. Only the terminal window must stay open.

**Linux:** if the app says that no terminal window could be opened, open a terminal yourself and run the command it shows. The build is the same.

### AMBE+2 Vocoder (DMR, YSF, NXDN, P25 Phase 2)

Due to DVSI's US patent **US 8,359,197 B2** (listed as active in the US until **20 May 2028**), **SDRMe Spectrum does not ship an AMBE+2 voice decoder**.

- **What always works built-in:** RF demodulation, sync, Color Code, Timeslot, Talkgroup, Source ID, Callsign, RAN, P25 Phase 2 trunk following, **P25 Phase 1 (IMBE)** voice, **D-Star (original AMBE 3600x2400)** voice, **YSF Voice FR (VW)** voice, **M17 (Codec 2)** voice, and **FreeDV (Codec 2 / RADE)** voice.
- **Option 1 — Guided 1-click build (Windows / Linux / macOS, if permitted in your jurisdiction):**
  1. Click **Setup / Install…** in the `DMR` / `YSF` / `NXDN` / `P25` banner → **AMBE+2** tab. (Desktop app shortcut: **Help > External AMBE+2 Vocoder...**.)
  2. If Step 1 (**Free C Compiler**) is not ready yet, click **Install Free C Compiler** on Windows (installs **WinLibs GCC** automatically in ~1–2 min with no reboot), or on Linux (a terminal window opens; type your Linux password there). On macOS, copy the one-line command shown. *(If WinGet is unavailable on Windows, use the **Download WinLibs…** link shown in Step 1, extract it, and click **Check again** — or click **Browse…** to point directly at `gcc.exe` inside its `bin` folder.)*
  3. Click **Build AMBE+2** — it compiles `libmbe` locally (~1–2 min) and reloads automatically in the bridge when finished.
  - *(Manual option: expand **Advanced / Manual commands** in the dialog if you prefer `winget install BrechtSanders.WinLibs.POSIX.UCRT`.)*
- **Option 2 — Use an existing compiled library:**
  - Obtain or compile [`mbelib`](https://github.com/szechyjs/mbelib) (or `mbelib-neo`) yourself into a **64-bit** `libmbe.dll` / `libmbe.so`, then click **Select DLL…** (Linux / macOS: **Select library…**) in **External Codecs Setup** (or click **Open folder** / **Copy path** to drop it into `%LOCALAPPDATA%\SDRME_SDR\ambe2_codec\bin` on Windows, `~/.config/SDRME_SDR/ambe2_codec/bin` on Linux).
  - Or switch **Digital Audio** to **Raw** to route discriminator audio to external software.

### HD Radio (FM & AM/MW — `libnrsc5`)

**HD Radio** and the **HDC** audio codec are owned by **Xperi**. Because `nrsc5` (GPL-3.0-or-later) decodes HDC without an Xperi licence, SDRMe Spectrum does not bundle precompiled `libnrsc5` binaries. Analog FM and AM reception always work built-in.

1. Switch on **HD ON** in `WFM` or `AM` and click **Setup / Install…** in the rose banner → **HD Radio (`libnrsc5`)** tab.
2. *(Windows, one time)* If **Windows Build Tools (MSYS2)** is not detected yet, click **Install Build Tools (MSYS2)** — installs like a normal Windows program (**no reboot, no BIOS virtualization, no Linux password**).
   *(Linux, one time)* If **Free Build Tools** is not ready yet, click **Install Build Tools**. A terminal window opens; type your Linux password there.
3. Click **Build HD Radio** — it builds `libnrsc5.dll` (`libnrsc5.so` on Linux) in a window that shows the progress. **The first build takes about 3–6 minutes on Windows (MSYS2)**, 5–15 minutes with the WSL fallback, and about 1–5 minutes on Linux. Please be patient and **do not close the window** until it says `Done!` — it reloads automatically when finished, and you only ever need to do this once.
   - *(Already have a compiled `libnrsc5.dll` / `libnrsc5.so`? Click **Select DLL…** (Linux / macOS: **Select library…**) instead.)*
   - Desktop menu shortcut: **Help > External HD Radio (nrsc5)...**.
   - Expand **Advanced / Manual commands** inside the dialog if you prefer to run the commands yourself.

### TETRA Voice (ETSI EN 300 395-2)

ETSI's reference speech codec licence does not allow redistribution, so it is built once on your own PC. Control channels, slot maps, call tracking, and encryption detection work built-in; only clear (unencrypted) calls can be heard.

1. Click **Setup / Install…** in the `TETRA` banner → **TETRA** tab (desktop menu shortcut: **Help > Install TETRA codec...**).
2. If Step 1 (**Free C Compiler**) is not ready yet, click **Install Free C Compiler** on Windows (installs **WinLibs GCC** automatically in ~1–2 min with no reboot), or on Linux (a terminal window opens; type your Linux password there). On macOS, copy the one-line command shown. *(If WinGet is unavailable on Windows, use the **Download WinLibs…** link shown in Step 1.)*
3. Click **Build TETRA**.
   - If the automatic download fails, download the [ETSI EN 300 395-2 zip](https://www.etsi.org/deliver/etsi_en/300300_300399/30039502/01.03.01_60/en_30039502v010301p0.zip) in your browser, save it to your **Downloads** folder, and click **Build TETRA** again.
4. Once the terminal prints `Self-test OK`, TETRA voice turns on by itself in a few seconds and your radio stays connected. The TETRA strip updates to `Codec ETSI ready`.
   - *(Manual option: expand **Advanced / Manual download & compiler command** in the dialog if you prefer `winget install BrechtSanders.WinLibs.POSIX.UCRT`.)*

---

### AAC for DRM Radio

DRM stations send their sound as AAC or xHE-AAC. Both are covered by patents, so the decoder library is built once on your own PC from the published source code (FDK AAC). Its licence gives no patent rights; in some countries using it may need a licence from the patent holders. Names, texts and signal quality work without it.

1. Click **Install the AAC codec...** in the DRM panel, or **Help > AAC for DRM Radio...** in the desktop app.
2. If step 1 is not green, click **Install Free C Compiler** and wait until it is.
3. Click **Build AAC** and leave the window that opens until it says **Done!** (one to two minutes). The sound turns on by itself.

You already have a 64-bit `libfdk-aac`? Open **Advanced** and select it there.

## Licence & Getting Help

The **SDRME_SDR Hardware Bridge** (`bridge/`) is free software under the **GNU General Public License v3.0 or later** (`LICENSE`), with its full source code on [GitHub](https://github.com/luisnjusa/SDRME_SDR-Releases/tree/main/bridge). The **SDRMe Spectrum app** (UI, browser decoders, and local server) is a separate program provided free for personal use while its source code remains private (`LICENSE-APP.txt`); it contains no third-party GPL code and communicates with the bridge only over local loopback connections.

None of **ETSI TETRA**, **AMBE+2** (`3600x2450`), **AAC / xHE-AAC** (DRM radio), or precompiled **HD Radio (`libnrsc5`)** are shipped in SDRME_SDR. You may supply your own external `libmbe` DLL / `.so` (**Help > External AMBE+2 Vocoder...**) or `libnrsc5` DLL / `.so` (**Help > External HD Radio (nrsc5)...**, or build it with `bridge/nrsc5/build_nrsc5.sh`) and select it from the matching panel. Map backgrounds on the ADS-B Radar and HFDL Global Map come from **OpenStreetMap** (`© OpenStreetMap contributors`), **OpenTopoMap** (`CC-BY-SA`) or **NASA GIBS**, as you choose. **Third-party notices** in **Settings > Licences** (desktop app: **Help > Licences and Credits**) lists every open-source library, online data service, map attribution, and patent note.

**Is a codec installed?** The notice at the start shows a green **OK** or a red **Missing** for each one. To see this later, open **Setup / Install Codecs...** from the banner of a digital mode, or the codec entries in the **Help** menu of the desktop app.

**New versions:** the app looks for one at every start and every hour, and shows an **Update** button in the top bar. To look at once, click **Check for Updates** in **Settings > About**. It offers the file for your system: the installer on Windows, the `.deb` (Ubuntu, Debian, Mint) or the AppImage (other distributions) on Linux.

Questions, ideas, or bug reports? Click **Report a problem** in **Settings > About**, or visit [github.com/luisnjusa/SDRME_SDR-Releases](https://github.com/luisnjusa/SDRME_SDR-Releases). To see what changed in each version, read the [Release Notes](https://github.com/luisnjusa/SDRME_SDR-Releases/blob/main/RELEASE_NOTES.md).

If **SDRMe Spectrum** is useful at your station, you can support ongoing development. Click **Donate** in the top bar or in **Settings > About** (desktop app: also **Help > Support / Donate...**). A small window opens with the ways to donate, such as **Donate with PayPal**, which opens the PayPal page in your browser; **Maybe later** closes it. The window never opens by itself. Donations are voluntary: they are not a purchase or a licence fee. Thank you!
