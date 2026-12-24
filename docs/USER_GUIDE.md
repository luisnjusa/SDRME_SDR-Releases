# SDRMe Spectrum — Beginner's User Manual

Welcome to **SDRMe Spectrum** (`SDRME_SDR`, version **0.2.100-alpha**)!

Whether this is your very first Software Defined Radio (SDR) or you have been listening to the airwaves for years, this manual walks you through everything in plain, everyday language. You can read it right inside the app (**Settings > Help** or press **F1**), view it on GitHub, or click **Print / Save PDF** at the top of the Help screen to keep a printable copy by your desk.

> **What is an SDR?** Instead of a traditional radio with fixed knobs and a single tiny dial, an SDR plugs a small USB radio receiver into your computer. Your computer draws a live picture of all the radio signals around you at once — so you can literally *see* stations on screen and click on them to listen.

---

## Welcome & Before You Start

To listen to live radio signals, you need three simple things:

1. **A supported USB radio receiver + antenna**:
   - **SDRplay RSP1A**, **RSP1B**, **RSPdx / RSPdx-R2**, **RSP2 / RSP2pro**, or **RSPduo** — covers almost everything from longwave AM up through shortwave, FM, aircraft, and UHF (`1 kHz – 2 GHz`).
   - **RTL-SDR Blog V3 or V4** — compact, affordable USB dongle (`500 kHz – 1.766 GHz`; the V4 tunes shortwave and AM natively, while the V3 switches to Direct Sampling automatically below `24 MHz`).
   - **Icom IC-R8600** is not supported yet. It is being researched for a later version (see **Settings > Roadmap**).
   - **RX888 MkII** is not supported yet, by USB or over the network. It is a possible later addition (see **Settings > Roadmap**).
   - *(No radio plugged in yet? You can still explore the whole app right now using the built-in **RF Simulator** under **Settings > RF Simulator**, or by playing back an **I/Q WAV** recording.)*
2. **One-time driver setup** (Windows):
   - **SDRplay radios**: install the free [SDRplay API](https://www.sdrplay.com/api/) (v3.07 or newer). If you already use SDRuno, SDRconnect, or SDR-Console, you already have it.
   - **RTL-SDR Blog V3 / V4**: run [Zadig](https://zadig.akeo.ie/) once to attach the **WinUSB** driver to `Bulk-In, Interface (Interface 0)`.
3. **Speakers or headphones** connected to your computer.

> **Tip:** Always attach your antenna to the radio *before* plugging the radio into USB, and plug directly into a USB port on your PC rather than an unpowered USB hub.

### Minimum & Recommended PC Requirements

| Component | Minimum | Recommended |
|---|---|---|
| **Operating System** | Windows 10 or Windows 11 (64-bit / x64) | Windows 10 / 11 (64-bit) |
| **Processor (CPU)** | Dual-core 64-bit (Intel Core i3 / AMD Ryzen 3 or equivalent) — smooth for 250 kHz–2 MHz spans & single-receiver decoding | Quad-core 64-bit (Intel Core i5 / AMD Ryzen 5 or newer) — for 4–10 MHz spans, multiple receivers, **DeepFilter 3**, or offline **Whisper** transcription |
| **Memory (RAM)** | 4 GB RAM | 8 GB RAM or more (recommended for Whisper transcription & 128k FFT) |
| **Graphics (GPU)** | Any GPU / integrated graphics supporting **WebGL2** | Hardware-accelerated WebGL2 GPU (Intel UHD, AMD Radeon, NVIDIA GeForce) for 60 FPS waterfall & 3D spectrum |
| **Storage** | ~600 MB free disk space | 1 GB+ free space (extra room for optional neural/Whisper models and MP3 / I/Q WAV / video recordings) |
| **USB & Audio** | 1 available USB 2.0/3.0 port + speakers or headphones | Direct motherboard USB port (avoid unpowered hubs) |

### Using Linux (64-bit PC AppImage & `.deb`)
SDRMe Spectrum is also available for 64-bit Linux PCs (`amd64` / `x86_64`) on the GitHub Releases page:
- **Ubuntu, Debian & Mint**: install with `sudo apt install ./SDRME_SDR-<version>-linux-amd64.deb` (adds a desktop menu entry).
- **Other distributions**: download `SDRME_SDR-<version>-linux-x86_64.AppImage`, make it executable (`chmod +x`), and launch it *(on Ubuntu 24.04 it may need `libfuse2t64`; if it closes immediately, start with `--no-sandbox`)*.
- **Drivers**: install the **SDRplay API for Linux** from [sdrplay.com/api](https://www.sdrplay.com/api/) for RSP1A/RSPdx, or add the one-time USB rule for an RTL-SDR or an Airspy (no Zadig needed on Linux; for an Airspy see *Using an Airspy* below). Settings and logs live in `~/.config/SDRME_SDR`.

---

## Your First 60 Seconds

![Four simple steps to hear your first signal in SDRMe Spectrum](guide/quick-start-flow.svg)

Follow these steps the first time you open the app:

1. **Plug in your radio** (with its antenna attached).
2. In the top-left **Signal Source** box, choose **SDR Live** (leave **Hardware** on **Auto**) and click **Connect**.
3. Listen: the sound starts **by itself** as soon as the radio is connected, and stops when you click **Disconnect**. To silence it for a moment, press **M** (mute).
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

1. **Top Bar** — Hides or shows the left panel (**Ctrl+B**), opens your **Frequency Manager** (saved stations) and **SW Schedule** (shortwave broadcast directory), opens **Settings**, and turns audio **Start / Stop**.
2. **Left Control Rack** — Collapsible drawers for connecting your radio (**Signal Source**), picking modes and filters (**Demodulator**), cleaning up static (**Noise Filter**), selecting speakers (**Audio Output**), recording (**Audio / Baseband Recorder**), and connecting external ham apps (**CAT Control**). Click **Collapse all** / **Expand all** at the top to tidy up in one click.
3. **Radio Faceplate** — The heart of everyday listening: giant frequency digits, Back/History/Forward (`Ctrl+Z`), **Direct** frequency entry, **Bookmark**, **Mode pills**, the **FT8/FT4** button, rotary **Tune** and **AF** volume knobs, live **S-Meter**, **Step** size bar, and 20 **Band** preset buttons.
4. **Live Spectrum & Waterfall** — The live view of the airwaves, with **Zoom**, **Floor**, **Range**, and **Auto** sliders neatly tucked along the right edge.
5. **Bottom Decoders & Scopes** — Live text panels (**FT8 / FT4**, **CW Morse**, **POCSAG Pagers**, **M17**, **Voice Transcription**) and **Audio Spectrum & Oscilloscope**. Everything stays pinned cleanly inside your monitor without main-page scrolling — and you can click **Pop out** on any text panel to open it in its own window and drag it to any monitor.

---

## Tuning Around & Finding Stations

You never have to fight with tiny buttons — SDRMe Spectrum gives you six natural ways to move around the dial:

![Close-up of the radio faceplate showing the frequency digits, history controls, mode buttons, knobs, S-Meter, Step bar, and 2-row Band presets](guide/snap-vfo-faceplate.png)

- **Click on the spectrum or waterfall** — Point at any bright signal and click. The radio jumps right there.
- **Scroll on any frequency digit** — Hover over any digit in the big frequency display and roll your mouse wheel up or down (or click the top half / bottom half of a digit) to step by that exact digit.
  - **Pro tip:** **Right-click** any digit to neatly round the frequency off to that digit (for example, right-clicking the `4` in `14.233.400` snaps cleanly to `14.233.000`).
- **Turn the Tune knob or press Arrow keys** — Drag or scroll on the rotary **TUNE** knob, or press **Left / Right** arrows on your keyboard. Use the **STEP** row (`10 Hz` up to `100 kHz`) to choose how big each click is.
- **Type a frequency directly** — Click **Direct** (or press **F**), type a number like `98.1` (MHz) or `7132k` (kHz), and press **Enter**.
- **Jump with the 20 Band buttons** — The **BAND** area gives you two tidy rows ordered from lowest to highest frequency (`LW`, `MW`, `160m`, `80m`, `60m`, `40m`, `30m`, `20m`, `17m`, `15m` on Row 1; `12m`, `11m`, `10m`, `6m`, `FM-BC`, `Air`, `2m`, `1.25m`, `70cm`, `7/800` on Row 2).
  - **Per-band memory:** Every band remembers the last station and mode you listened to there! Leave `20m` to check `FM-BC`, click `20m` again, and you return right where you left off. The picture modes **SSTV** and **WEFAX** are not remembered for a band; you get the mode from before.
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

## Reading the Spectrum & Waterfall

If you have never seen a waterfall display before, it is actually super intuitive:

![Visual guide showing how AM, SSB voice, CW Morse, FT8, and FM signals look on the spectrum and waterfall](guide/waterfall-reading.svg)

- **Top half (Spectrum)** — A live graph of radio strength from left (lower frequency) to right (higher frequency). Tall spikes are strong signals; the flat bumpy line along the bottom is background radio noise.
- **Bottom half (Waterfall)** — The exact same signals recorded over time, scrolling downward like a waterfall. Bright warm colors (yellow, orange, red) mean strong energy; dark blue means quiet air.
- **Yellow line & shaded box (VFO & Filter Passband)** — Shows exactly where you are tuned and how wide your listening "ear" is. **Drag the shaded edges left or right** directly on the spectrum to squeeze out an annoying neighboring station!
- **Right edge of the left panel** — Drag it to make the left panel wider or narrower. Double-click it for the default width.
- **Line between spectrum and waterfall** — Drag it up or down to make one bigger and the other smaller. Double-click it for the default size. The app remembers your choice.
- **Right-edge sliders (`Zoom`, `Floor`, `Range`, `Auto`)**:
  - **Auto** — Click this anytime the colors look too dark or too washed out; it adjusts **Floor** and **Range** automatically.
  - **Zoom** (or hold **Ctrl + mouse wheel** over the spectrum) — Magnifies a narrow slice of the band all the way down to `500 Hz` wide so you can separate closely packed Morse or FT8 signals.
  - **Shift + drag** (or drag the frequency ruler) — Slides your zoomed view left and right without retuning.
- **Toolbar extras**: **Palette** picks your favorite waterfall colors (or click **Edit** to make your own), **Peak** draws a yellow peak-hold line showing the strongest recent signals, **3D** turns the spectrum into a tilted 3D landscape, **Time** stamps UTC or Local time markers down the waterfall, and **Marks** shows your saved bookmarks right on the display.

---

## Choosing the Right Mode

Different radio services broadcast voice and data in different ways. Picking the right mode makes garbled sound suddenly snap into crystal-clear speech or music.

![Quick cheat sheet showing which mode to pick for FM, AM, Shortwave, Airband, Ham Voice, FT8, and Digital Radio](guide/modes-cheat-sheet.svg)

Use the illuminated **Mode pills** right underneath the frequency display:

| Pill | Best for | Good to know |
|---|---|---|
| **WFM** | Local FM music & news (`88–108 MHz`) | Decodes stereo sound, station/song text (**RDS**), and digital **HD Radio** (**HD1–HD4** buttons next to the dial light up automatically on HD stations). |
| **AM** | Local AM broadcast (`MW`), international shortwave, and **Airband** (`108–137 MHz`) | Click the bright center spike on the waterfall. Turn on **SW Schedule** to see the broadcaster's name! |
| **NFM** | Local ham repeaters (`2m`, `1.25m`, `70cm`), NOAA weather (`162.4–162.55 MHz`), walkie-talkies (FRS/GMRS), marine & rail | Raise **Squelch** slightly (or press **Auto** under Squelch) so the hiss goes quiet between transmissions. |
| **LSB** | Amateur radio voice on lower shortwave bands (`160m`, `80m`, `40m` — below `10 MHz`) | If voices sound like Donald Duck or Darth Vader, nudge the dial slowly by `100 Hz` or switch between **LSB** and **USB**. |
| **USB** | Amateur radio voice on upper shortwave bands (`20m`–`10m` — `10 MHz` and above), maritime/utility, and digital modes | Also used for **FT8 / FT4 / WSPR** and **DRM** (Wide USB). |
| **CW** | Morse code | Opens the live **CW Decoded Text** panel using the smart **Viterbi** decoder (copies weak and hand-sent Morse cleanly; switch to **Fast** for zero delay). |
| **Digital** | Switches the pill row to digital voice, text & maritime decoders | Includes **FT8/FT4**, **RTTY** (45.45/50/75 Bd, 170/450/850 Hz), **NAVTEX** (518/490/4209.5 kHz, `AUTO/NORM/REV`), **DSC** (MF/HF Maritime ITU-R M.493 with MMSI/Coast Station ID & `AUTO/NORM/REV`), **PSK31**, **P25** (auto C4FM/LSM + trunk following), **DMR**, **YSF**, **NXDN**, **D-STAR**, **M17**, **FreeDV**, **TETRA**, **POCSAG**, and the picture modes **SSTV** and **WEFAX**. Press **‹ Digital** to return. |
| **FT8/FT4** | Worldwide weak-signal amateur radio text modes | One click switches to USB, closes voice/CW panels, temporarily disables noise filters, and opens the **FT8 / FT4 Digital Modes** panel. |

> **Not sure what a signal is?** Tune to it and click **Identify signal** in the left **Demodulator** drawer — the app listens briefly and suggests the matching digital mode with a one-click **Switch** button.

---

## Saving Favorite Stations (Frequency Manager)

Whenever you find a station you want to visit again, click the small **Bookmark** ribbon right next to the **Direct** button (it lights up cyan once saved).

![Frequency Manager floating window showing saved stations, search, sorting, and SDR-Console import/export](guide/snap-freq-manager.png)

- Click the arrow **▾** in the top bar for a quick dropdown, or **Frequency Manager** for the full window. It is a window of its own, so you can drag it to any monitor.
- Every bookmark remembers the **frequency, mode, filter width, and notes**.
- Organize entries across **Memory Banks 1–9**, sort by Frequency, Name, System, or Bank, and tick **Show on spectrum** (or press **Marks** above the spectrum) to pin magenta labels onto your live waterfall.
- **Coming from SDR-Console?** Click **Import SDR-Console** / **Export SDR-Console** at the bottom of the Frequency Manager to bring over your existing `SDR-QuickMemory_*.xml` file with all banks intact.
- **Coming later — memory scanner:** the app cannot scan your saved stations by itself yet. A scanner that steps through a list and stops on active signals is on the wish list (see **Settings > Roadmap**).

---

## Identifying Shortwave Broadcasts (SW Schedule)

Shortwave radio carries international stations from around the world, and they change frequencies throughout the day. SDRMe Spectrum uses the free **EiBi** worldwide schedule to tell you *who* you are hearing right now:

1. Click **SW Schedule** in the top bar and press **Download** (takes 2 seconds).
2. Tune anywhere between `10 kHz` and `30 MHz`: a warm highlighted bar right below the frequency immediately names the **station, language, target area, and transmitter site**.
3. Click the **SW** button in the spectrum toolbar to place live station labels right on top of the active carriers on the waterfall — click any label to tune straight to it!
4. **Custom CSV schedules:** Click **Import file** to load custom EiBi-format CSVs (for example, the included `docs/maritime-dsc-navtex-schedule.csv` with all MF/HF DSC & NAVTEX channels). If a schedule is already loaded, the app prompts you to **Merge (Keep Existing)** or **Replace All** so your EiBi database is never accidentally overwritten.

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
- **One-click Optimize:** Click **Optimize** in **RF Front-End Tools** and the app automatically measures your band and picks the cleanest gain setting with the best signal-to-noise ratio.
- **Seeing an `OVERLOAD` warning?** That just means a very strong nearby transmitter (like a local FM tower) is pushing too much signal into the radio. Turn **LNA State** up a notch (more attenuation) on SDRplay, or lower **Tuner RF Gain** on RTL-SDR, and try turning on the **MW / FM** or **DAB Notch** filters.
- **Bandwidth (`BW`)** — Controls how wide a slice of radio spectrum you see on screen at once (from `250 kHz` up to `10 MHz` on SDRplay, or up to `3 MHz` on RTL-SDR; an Airspy or SpyServer shows its own list). Start at **`2 MHz`** — it gives a wide view while keeping CPU usage super low.
- **Bias-T** — Sends DC power up the coax cable for an external active amplifier/LNA. Leave **Off** unless you specifically own a Bias-T powered amplifier (it always resets safely to Off when disconnecting or restarting).

### Using a Radio on Another Device (Network SDR)

Your radio does not have to be plugged into this PC. It can sit next to the antenna on another device, such as a Raspberry Pi, and send its signal over your home network.

1. On the other device, start the server program for your radio (see the table). Note that device's IP address or name.
2. In the app, open **Signal Source > SDR Live**. If a radio is connected, click **Disconnect** first.
3. Set **Hardware** to **Network SDR** and click the button for your server type.
4. Type the address (for example `192.168.1.50` or `raspberrypi.local`), check the port, and click **Connect**.

| Button | Use it for | Start this on the other device | Usual port |
|---|---|---|---|
| **rtl_tcp** | RTL-SDR dongles | `rtl_tcp -a 0.0.0.0 -p 1234` | `1234` |
| **rsp_tcp** | SDRplay radios | `rsp_tcp -a 0.0.0.0 -p 1234` | `1234` |
| **SpyServer** | Airspy R2, Mini, HF+ and RTL-SDR | Airspy's SpyServer program | `5555` |
| **Soapy** | Other radios, for advanced users | `SoapySDRServer --bind` | `55132` |

- **After a restart, the app remembers the server type, address and port** and connects again by itself.
- **Server switched off?** If the app cannot reach your last radio or server when it opens, it shows one message and **Hardware** goes back to **Select a signal source...**. It does not keep trying. When the server is on again, pick **Network SDR** (the list shows the saved address and port) and click **Connect**.
- **If the network drops**, click **Disconnect** and then **Connect**. The app does not reconnect by itself.
- **Choppy sound?** Use a network cable instead of Wi-Fi, or pick a smaller **Bandwidth**.
- **Soapy works without installing anything else on this PC.** If the server has several radios, the app uses the first one. A few radios, such as the RX888, send a sample format the app cannot read yet.
- **Stay safe:** the app connects to these servers without a password. Keep them on your home network and do not open their ports to the internet.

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

1. Click the **FT8/FT4** pill right underneath the Mode pills on the radio faceplate.
   - The app automatically closes Voice Transcription and CW text, saves and disables all noise filters and squelch, switches to **USB** (`100–3100 Hz`), tunes to **FT8** on your current band (or **40m FT8 — 7.074 MHz** if you were on FM or AM), and opens the **FT8 / FT4 Digital Modes** panel pinned at the bottom.
2. Pick any **Band** button (`160` through `70`) and **Mode** (`FT8`, `FT4`, `WSPR`, etc.).
3. Watch the green progress bar at the bottom right: every 15 seconds (for FT8), newly decoded stations appear in **Band Activity** (green lines are stations calling `CQ`; red lines mention your callsign).
4. **Check the clock indicator** in the status bar: FT8 needs your PC clock within about `±1 second` of UTC. If it turns amber, open Windows *Settings > Time & language > Sync now*.

> **Built-in vs. extra modes:** **FT8** and **FT4** work right out of the box with nothing else installed. If you also have the free **WSJT-X** software installed on your PC, SDRMe Spectrum automatically finds it and unlocks **JT65, JT9, JT4, Q65, FST4, FST4W**, and **WSPR** too!

### Sharing Live Spots (GridTracker 2, PSK Reporter & WSPRnet)

Click **Settings** (gear icon) inside the FT8/FT4 panel to open its 4-column setup strip:

![FT8 / FT4 Settings strip showing Decoder, GridTracker 2 UDP, Online Spot Reporting for PSK Reporter and WSPRnet, and Station & Clock](guide/snap-ft8-settings.png)

- **GridTracker 2 (Live Map & Alerts)** — Enabled by default on UDP port `2237`. Just open GridTracker 2 with *Receive UDP Messages from WSJT-X* ticked, and GridTracker follows your band/mode and plots every decoded station on a world map.
- **PSK Reporter (Opt-in)** — Enter your callsign (**My call**) and 4- or 6-character Maidenhead locator (**Grid**, e.g. `FN20`), optionally add your **Antenna** (e.g. `EFHW 40-10m`), and tick **PSK Reporter (all modes)**. Live spots batch up every ~5 minutes and appear on [pskreporter.info](https://pskreporter.info/pskmap.html) — the status bar shows `PSK N sent`.
- **WSPRnet (Opt-in)** — Tick **WSPRnet (WSPR / FST4W)** to automatically upload live WSPR and FST4W beacon decodes to [wsprnet.org](https://www.wsprnet.org/).
- **Off-air safety:** Playing back an I/Q WAV recording pauses online reporting automatically (`paused (off air)`) so recorded signals are never uploaded to live maps.

---

## Pictures From the Air (SSTV & WEFAX)

Some signals carry pictures instead of sound. **SSTV** is how radio amateurs, and sometimes the space station, send photos. **WEFAX** is how weather offices send charts to ships.

![SSTV window with a finished picture and the Setup row open](guide/snap-sstv-window.png)

### Receiving a picture

1. Click **Digital**, then **SSTV** or **WEFAX**. A window opens on top of the app. Drag it to any place, also to another monitor. Close it with its **X**; pictures are still received and saved. If the window is closed or behind the app, click **SSTV** or **WEFAX** again. In a web browser, allow pop-ups for the page if it asks.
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
2. Type your **Location** in one of three ways. The app remembers it.
   - a grid square: `FN20` or `FN20sm`
   - a major city: `Chicago, IL` or `Paris, France`
   - GPS coordinates: `40.74, -74.17` or `40°44'N 74°10'W`
3. The window shows the **next pass**. Keep **Auto Doppler** ticked: the app follows the frequency change as the satellite flies over, so you can leave the dial alone. Pick another frequency, or tune away, and the satellite is switched off again.

The orbit data (**TLE**) is downloaded by itself when you pick a satellite, and kept, so it also works offline for some days. The row shows its date; **Update TLE** loads the newest.

---

## Digital Voice, Pagers & Voice Transcription

### Digital Voice & Pagers
Click the **Digital** pill under the frequency display to reveal all built-in digital decoders:
- **P25** (Public safety) — Leave modulation on **Auto** (handles both C4FM and LSM simulcast automatically) and leave **Auto-follow CC** on to automatically follow trunked voice calls across Phase 1 and Phase 2 channels.
- **DMR, YSF (Yaesu Fusion), NXDN, D-STAR, M17, FreeDV** — Tune to a digital voice repeater, hotspot, or HF FreeDV channel and listen directly. Callsigns, talkgroups, and IDs appear in the status strip underneath the dial.
- **FreeDV on HF** — Try **14.236 MHz** or **7.174 MHz**, always USB. Leave **FreeDV mode** on **Auto**: it finds RADE V2 (what FreeDV 3.0 stations send), RADE V1, 700D, 700E and 1600. The station's callsign appears in **Heard** after 5 to 10 seconds in RADE V2, or at the end of an over in RADE V1.
- **POCSAG** — Decodes local pager traffic into the scrollable **POCSAG Pages** log.
- **TETRA** — Decodes control channels and calls; to hear clear TETRA voice in the Windows desktop app, run **Help > Install TETRA codec...** once (see below).

### TETRA voice in the desktop app
The TETRA speech codec cannot be included in the installer, so the app builds it on your PC, once:
1. Install a free C compiler. In PowerShell, run `winget install BrechtSanders.WinLibs.POSIX.UCRT`, then close SDRMe Spectrum and start it again.
2. Choose **Help > Install TETRA codec... > Start**. A window downloads and builds the codec and ends with `Self-test OK` and `Done`.
3. If the download fails, open the link shown in the window in your browser, save the zip file to your **Downloads** folder and run step 2 again.
4. Click **Disconnect**, then **Connect**. In TETRA mode the status strip shows `Codec ETSI ready`.

Only calls that are not encrypted can be heard.

### Live Voice Transcription & Offline Translation
Want live closed-captions for voice channels (or offline translation from English, Spanish, French, German, Portuguese, and 20+ other languages)?
1. Click **Transcribe** in the **Receivers** bar and switch on **RX1** (or any extra receiver).
2. Runs **100 % offline** on your own PC using Whisper (requires one-time setup: `pip install faster-whisper` from source, or **Help > Install Voice Transcription...** in the desktop app).
3. Highlights spoken amateur callsigns (like *"Kilo Delta Two Foxtrot Alpha Bravo"* → **`KD2FAB`**), splits long pauses into neat paragraphs, and saves transcripts as `.txt` or `.csv`.

### Text Panels in Their Own Windows
Every text panel (**FT8/FT4**, **Voice Transcription**, **CW Decoded Text**, **POCSAG**, **M17 Log**) includes:
- **`A-` / `A+`** (or **Ctrl + mouse wheel** over the text) to adjust text size from `10 px` to `32 px`.
- **Pop out** to open the panel in its own window. Drag that window to **any monitor**. Click **Back**, or close the window, to return the panel to the app.
- **% slider** (next to **Back**) to make the panel see-through, down to `55 %`. You see the live spectrum and waterfall behind the panel, slightly blurred.

The **Frequency Manager**, the **SW Schedule** and the **SSTV / WEFAX** pictures always open in their own window. If the window is behind the app, click the same button again. Close it with its **X**.

A window always opens over the app. Drag it to the monitor you want. The app remembers its size and transparency, and which panels were popped out. In the desktop app these windows stay in front of the main window. In a web browser, allow pop-ups for the page if it asks.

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

## Making the App Yours (Settings & Themes)

Click **Settings** in the top bar (gear icon) to customize how SDRMe Spectrum looks and works:

![Settings window showing the 6 color themes, UI fonts, and 3D S-Meter styles](guide/snap-settings-appearance.png)

- **Appearance**:
  - **6 Themes** — Dark, Black, Night (red, easy on night vision), Green, Light, and Sepia.
  - **UI Fonts** — Pick the font easiest on your eyes.
  - **6 S-Meter Styles** — Digital LED Bar, Analog Amber, Vintage FT-101, Horizontal Ivory, Horizontal Warm Glow, and Digital Slim Bar.
  - **5 Frequency Display Styles** — Classic Dark, Amber LCD, Light Amber LCD, Teal VFD, and Green LCD.
  - **Spectrum Bevel** — Toggle the recessed radio bezel around the waterfall on or off.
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
- **CAT Control & DRM** — Advanced users can connect logging apps like **N1MM, FLDigi, WSJT-X, or Log4OM** via **CAT Control** (Kenwood TS-2000 over virtual COM ports or Hamlib `rigctld`), or route **Wide USB** audio to **Dream** for DRM shortwave radio.
- **About** — Shows your version, checks for updates, and has buttons for the **Release notes** (what changed in each version), **Downloads** and **Report a problem**. In the desktop app they are also in the **Help** menu.
- **Roadmap** — Open **Settings > Roadmap** to explore an interactive map of every feature in SDRMe Spectrum and what is planned next.

---

## Quick Keyboard & Mouse Shortcuts

| Action | Shortcut |
|---|---|
| Open this User Manual | **F1** |
| Show / hide the Left Control Rack | **Ctrl+B** |
| Go back to previous station & mode (Undo tune) | **Ctrl+Z** |
| Go forward in station history | **Ctrl+Y** or **Ctrl+Shift+Z** |
| Type a frequency directly | **F** (then type e.g. `14.074` + **Enter**) |
| Mute / Unmute audio | **M** (or double-click **AF** knob) |
| Step frequency down / up by current Step | **Left** / **Right** arrow keys |
| Zoom spectrum in / out | **Ctrl + mouse wheel** over spectrum |
| Pan zoomed spectrum left / right | **Shift + drag** (or drag frequency scale) |
| Round frequency cleanly to a digit | **Right-click** that digit on the display |
| Adjust text size in any decoder panel | **Ctrl + mouse wheel** over the text |

---

## Quick Glossary (Radio Terms in Plain English)

- **AGC (Automatic Gain Control)** — Automatically turns down loud stations and boosts quiet ones so your volume stays comfortable.
- **Band** — A slice of radio frequencies grouped by use (e.g., `FM-BC` for music, `Air` for planes, `40m` / `20m` for worldwide ham radio).
- **dB / dBFS** — Decibels, a measurement of signal strength. Closer to `0 dBFS` means stronger (`-40 dBFS` is much stronger than `-95 dBFS`).
- **Grid Square (Maidenhead Locator)** — A 4- or 6-character shorthand for your general area on Earth (like `FN20` or `EM73`), used by hams on FT8, WSPR, and PSK Reporter without sharing your street address.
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
  2. Make sure no other SDR app (SDRuno, SDR-Console, SDR#, WSJT-X direct) is currently using the radio.
  3. On Windows, check that the **SDRplay API** (for any SDRplay RSP) or **Zadig WinUSB** driver (for RTL-SDR) is installed. An Airspy needs neither.
  4. Check **Settings > Technical Log** (desktop app: **Help > Technical Log...**) for plain-language details you can copy if you ask for help.
- **Hardware says "Select a signal source..." and Connect is grey**
  - The app could not reach your last radio when it opened, so it stopped trying. Plug the radio in or switch the server on, click the refresh arrow next to **SDRplay API**, pick your radio under **Hardware**, and click **Connect**.
- **Every station is at the wrong frequency, or HF is empty**
  - If **CONV** shows next to the frequency, the upconverter offset is on. Without a converter, or with it on passthrough, switch **Upconverter offset** to **Off** (**Signal Source > SDR Live**).
- **Network SDR will not connect**
  1. Check that the server program is running on the other device and that both devices are on the same network.
  2. Check the address, the port and the server type.
  3. Make sure a firewall on the other device is not blocking that port, and that no other program is using the server.
- **Voices sound muffled, robotic, or garbled**
  - Double-check you picked the right mode (**LSB** vs **USB** vs **AM** vs **NFM**).
  - On SSB voice, nudge the frequency by `100 Hz` steps until the voice sounds natural.
- **SSTV or WEFAX window stays empty**
  1. Make sure the radio is connected and the frequency comes from the **Tune** list. WEFAX must be tuned **1.9 kHz below** the published frequency; the list does this for you.
  2. Many stations send only at set times. SSTV is busiest on `14.230 MHz` in the daytime.
  3. If you hear a chart but nothing starts, click **Start now**.
- **FT8 / FT4 decodes show nothing**
  1. Confirm the receiver is in **USB** (`100–3100 Hz`) and **Monitor** is green.
  2. Check the **Clock** indicator in the FT8 status bar — sync your Windows clock if it is off by more than `1 second`.
  3. Make sure **Noise Filter (`NR`)**, **Auto Notch**, and **Squelch** are off (clicking the **FT8/FT4** pill does this automatically).

---

## Licence & Getting Help

**SDRMe Spectrum (`SDRME_SDR`)** is free software under the **GNU General Public License v3.0 or later**. The source code of its bridge, the program that connects to the radio, is on [GitHub](https://github.com/luisnjusa/SDRME_SDR-Releases/tree/main/bridge); the rest is not published yet. **Third-party notices** in **Settings > Licences** says where to get the source code of the other GPL parts. Open **Settings > Licences** (desktop app: **Help > Licences and Credits**) to view every open-source library and credit.

**New versions:** the app looks for one at every start and every hour, and shows an **Update** button in the top bar. To look at once, click **Check for Updates** in **Settings > About**.

Questions, ideas, or bug reports? Click **Report a problem** in **Settings > About**, or visit [github.com/luisnjusa/SDRME_SDR-Releases](https://github.com/luisnjusa/SDRME_SDR-Releases). To see what changed in each version, read the [Release Notes](https://github.com/luisnjusa/SDRME_SDR-Releases/blob/main/RELEASE_NOTES.md).

If **SDRMe Spectrum** is useful at your station, you can support ongoing development with a [PayPal donation](https://www.paypal.com/donate/?business=TBENEEKDSCDQE&amount=15&no_recurring=0&item_name=Independent+IT+professional+with+a+love+for+radio+and+telecommunications.+Your+contribution+helps+me+continue+my+work.+Thanks%21&currency_code=USD). Thank you!
