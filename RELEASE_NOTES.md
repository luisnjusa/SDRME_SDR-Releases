<!--
Changelog (UTC):
- 2026-12-07T21:13:00Z: Created initial RELEASE_NOTES.md for SDRME_SDR v0.1.0-alpha
- 2026-12-07T21:42:00Z: Added v0.1.1-alpha notes for native sdrplay_api.dll auto-connect and audio output device selector
- 2026-12-07T22:30:00Z: Added v0.1.2-alpha notes for WebGL2 GPU waterfall, 250 kHz–10 MHz RSP1A spans, 1x..64x zoom/pan, and Auto Floor/Range
- 2026-12-07T23:04:00Z: Added v0.1.3-alpha notes for 64k/128k zoomed SPC2 high-definition waterfall, 192 kbps MP3 audio recorder, and stereo I/Q baseband WAV recorder
- 2026-12-08T00:08:00Z: Added v0.1.4-alpha notes for RSP1A Low-IF mode, selectable HF upconverter LO Plan (Auto/120/144/168 MHz), Blind Circularity I/Q Mirror Canceller, ADC Overload detection, and Shift LO Ghost Test
- 2026-12-08T00:54:00Z: Added v0.1.5-alpha notes for WFM mode-switch audio stall fix, true Broadcast FM Stereo (19/38 kHz PLL), 57 kHz RDS/RBDS decoder, stereo Web Audio & MP3 recording, and Low-IF I/Q guard
- 2026-12-08T01:24:00Z: Added v0.1.6-alpha notes for VHF/FM Broadcast anti-ghost controls (Low-IF 2.048 MHz, live SDRplay PowerOverload & GainChange EventCallback, -30 dBfs AGC setpoint, band-safe LNA clamping, VHF LO indicator, and FM IMD guard)
- 2026-12-08T01:42:00Z: Added v0.1.7-alpha notes fixing periodic waterfall clear on non-2 MHz bandwidths and isolating per-category SDRplay API v3 updates
- 2026-12-08T04:32:00Z: Added v0.2.0-alpha notes for CW Morse, DMR Tier II, Yaesu Fusion C4FM (YSF), APCO P25 Phase 1, and ETSI TETRA demodulators/decoders plus FT8/WSPR Band Plan presets
- 2026-12-08T05:16:00Z: Added v0.2.1-alpha notes for built-in standalone AMBE+2, IMBE, and TETRA ACELP speech playback across DMR, YSF C4FM, P25, and TETRA
- 2026-12-08T10:50:00Z: Added v0.2.2-alpha notes for APCO P25 Trunked Control Channel Following (TSBK/IDEN_UP/Phase 1+2 filtering/encrypted & data muting) and LSM Simulcast CQPSK demodulator
- 2026-12-08T11:05:00Z: Added v0.2.3-alpha notes fixing TIA-102.BAAA BCH(63,16,23) NID polynomial (0xcd930bdd3b2b), adding full 11-bit Berlekamp-Massey error correction, MFID 0x00 guard, and live CC heartbeat readout
- 2026-12-08T12:25:00Z: Added v0.2.4-alpha notes for end-to-end live-RF digital decoding fixes across APCO P25 LSM/C4FM/IMBE, DMR Tier II/BPTC/AMBE+2, YSF C4FM FICH, ETSI TETRA BSCH/AFC, and weak-signal CW
- 2026-12-08T23:16:00Z: Added v0.2.5-alpha notes for TETRA ETSI BSCH/AACH/MCCH control-slot muting, P25 LSM 9-symbol RRC + 7-tap CMA simulcast multipath equalizer, DMR 9-symbol RRC + inverted-polarity recovery, and live RF Sync/FEC/AFC diagnostics readout
- 2026-12-09T01:50:00Z: Added v0.2.6-alpha notes for real mbelib AMBE+2 / IMBE digital voice (DMR, YSF, P25), D-Star DV receiver, and voice-frame diagnostics
- 2026-12-09T03:40:00Z: Added v0.2.7-alpha notes for the ETSI TETRA speech codec loader
- 2026-12-09T03:55:00Z: Added v0.2.8-alpha notes for the digital voice NaN silence fix
- 2026-12-09T05:10:00Z: Added v0.2.9-alpha notes for P25 Phase 2 TDMA voice and trunk following
- 2026-12-09T06:00:00Z: Added v0.2.10-alpha notes for the signal identifier (Identify signal / Auto-ID on tune)
- 2026-12-09T06:20:00Z: Added v0.2.11-alpha notes for NXDN48 / NXDN96 voice
- 2026-12-09T06:40:00Z: Added v0.2.12-alpha notes for the MP3 save freeze fix (Web Worker encoder)
- 2026-12-09T07:30:00Z: Added v0.2.13-alpha notes for POCSAG decoding and the scrolling message log (POCSAG and CW)
- 2026-12-09T07:50:00Z: Added v0.2.14-alpha notes for the simplex DMR carrier gate and a user's live test results
- 2026-12-09T08:10:00Z: v0.2.14-alpha: added YSF V/D Mode 1 voice and the results of replaying a user's recordings
- 2026-12-09T08:40:00Z: Added v0.2.15-alpha notes for the digital voice audio quality fixes
- 2026-12-09T09:10:00Z: Added v0.2.16-alpha notes for YSF callsign decoding
- 2026-12-09T09:30:00Z: Docs-only refresh note (no code change)
- 2026-12-09T18:40:00Z: Added v0.2.17-alpha notes for the Smart (RNNoise) and Super (DeepFilterNet 3) AI voice filters
- 2026-12-09T19:05:00Z: Added v0.2.18-alpha notes for the Super filter fade fix (RNNoise safety net)
- 2026-12-09T19:40:00Z: Added v0.2.19-alpha notes for the rotary main tuning knob
- 2026-12-09T22:50:00Z: Added v0.2.20-alpha notes for the Windows desktop icon
- 2026-12-09T23:05:00Z: Added v0.2.21-alpha notes for the less robotic vocoder synthesis
- 2026-12-10T01:30:00Z: Added v0.2.22-alpha notes for TETRA signalling, encryption detection and call following
- 2026-12-10T01:40:00Z: Added v0.2.23-alpha notes for weak-signal C4FM / YSF decoding
- 2026-12-10T03:20:00Z: Added v0.2.24-alpha notes for the display tidy-up and palette editor
- 2026-12-10T02:55:00Z: Added v0.2.25-alpha notes for continuous zoom
- 2026-12-10T03:30:00Z: Added v0.2.26-alpha notes for Wide USB for DRM (Dream)
- 2026-12-10T04:00:00Z: Added v0.2.27-alpha notes for the Wide USB fix (USB only, SDR Console style)
- 2026-12-10T05:00:00Z: Added v0.2.28-alpha notes for the bridge decimator fix (signals 250 kHz away leaking into the audio)
- 2026-12-10T05:30:00Z: Added v0.2.29-alpha notes for CAT control (N1MM, WSJT-X)
- 2026-12-10T06:00:00Z: Added v0.2.30-alpha notes for the pyserial / wrong-Python fix
- 2026-12-10T06:40:00Z: Added v0.2.31-alpha notes for the CAT port freeze fix and port labels
- 2026-12-10T17:30:00Z: Noted that v0.2.31-alpha is the first release on `main` (PR #1 merged) and that CAT was verified with FLDigi and N1MM
- 2026-12-10T18:30:00Z: Added v0.2.32-alpha notes (click-to-tune fix, AFC, Auto squelch, time display, MP4 screen recording, last session restored)
- 2026-12-10T18:40:00Z: Added v0.2.33-alpha notes (AFC moves the VFO, SSB opposite-sideband fix, large FFT clock)
- 2026-12-10T19:15:00Z: Added v0.2.34-alpha notes (trace colours follow the palette)
- 2026-12-10T19:40:00Z: Added v0.2.35-alpha notes (up to 6 receivers at once)
- 2026-12-10T20:30:00Z: Added v0.2.36-alpha notes (Windows installer)
- 2026-12-10T21:05:00Z: v0.2.36-alpha: Backup / Restore settings
- 2026-12-10T22:00:00Z: Added v0.2.37-alpha notes (DMR / digital voice background ripple fix)
- 2026-12-10T23:00:00Z: Added v0.2.38-alpha notes (section titles as 3D pills)
- 2026-12-10T23:30:00Z: v0.2.38-alpha: root package-lock.json untracked again
- 2026-12-10T23:10:00Z: Added v0.2.39-alpha notes (was v0.2.38 before merging with the section pills) (adjustable USB / LSB low and high filter edges, issue #7)
- 2026-12-11T06:00:00Z: Added v0.2.42-alpha notes (HD Radio decoding with the bundled nrsc5 decoder)
- 2026-12-11T06:55:00Z: v0.2.42-alpha: SIG console error fixed
- 2026-12-11T06:40:00Z: v0.2.42-alpha: A user's first live test (HD works live); AFC paused while HD runs
- 2026-12-11T05:30:00Z: Added v0.2.41-alpha notes (audio stopping at 10 MHz bandwidth, issue #11)
- 2026-12-11T06:20:00Z: v0.2.41-alpha: short gaps after a user's first test (audio-thread speaker buffer, more bridge headroom)
- 2026-12-11T05:00:00Z: Added v0.2.40-alpha notes (Frequency Manager, collapsible audio scopes)
- 2026-12-11T05:40:00Z: v0.2.40-alpha: larger Frequency Manager text, sorting, bookmark markers on the spectrum
- 2026-12-11T18:30:00Z: Added v0.2.43-alpha notes (Settings, Light theme and fonts, version / About, HD buttons by the frequency, hide the left panel; issues #16, #17, #18, #21)
- 2026-12-11T19:00:00Z: Added v0.2.44-alpha notes (AF volume knob and Mute next to Tune; issue #22)
- 2026-12-11T19:30:00Z: Added v0.2.45-alpha notes (the top frequency display tunes the selected receiver; issue #25)
- 2026-12-11T19:40:00Z: v0.2.45-alpha: S-meter follows the selected receiver when it is the only one heard
- 2026-12-11T20:00:00Z: Added v0.2.46-alpha notes (top menu cleanup; issue #19)
- 2026-12-11T20:30:00Z: Added v0.2.47-alpha notes (User Guide; issue #20)
- 2026-12-12T00:40:00Z: Added v0.2.48-alpha notes (right-click a digit to round the frequency)
- 2026-12-12T01:00:00Z: Added v0.2.49-alpha notes (automatic GitHub Releases)
- 2026-12-12T02:50:00Z: Added v0.2.50-alpha notes (Noise Filter and other settings remembered between sessions)
- 2026-12-12T03:30:00Z: v0.2.50-alpha: ham band buttons under Step
- 2026-12-12T03:45:00Z: Added v0.2.51-alpha notes (last frequency restored on start)
- 2026-12-12T04:20:00Z: Added v0.2.52-alpha notes (settings Export / Import)
- 2026-12-12T05:00:00Z: Added v0.2.53-alpha notes (User Guide caught up)
- 2026-12-12T06:30:00Z: Added v0.2.54-alpha notes (less robotic digital voice: regenerated voice phase, Voice tone switch)
- 2026-12-13T02:40:00Z: Docs only, no release: added docs/SDR_CONSOLE_COMPARISON.md and its ideas in OPEN-ITEMS (no app change)
- 2026-12-13T03:30:00Z: Added v0.2.55-alpha notes (SDR-Console memories import / export, memory banks)
- 2026-12-13T03:15:00Z: Added v0.2.56-alpha notes for the Shortwave Schedule (EiBi import, broadcast identification on the tuned frequency, spectrum labels)
- 2026-12-13T04:35:00Z: CI only, no release: the Desktop installer workflow skips the artifact upload on release runs and no longer fails when the artifact storage quota is full
- 2026-12-13T05:10:00Z: CI only, no release: PR installer builds are kept as downloadable artifacts for 7 days instead of 30
- 2026-12-13T20:20:00Z: v0.2.57-alpha notes: louder analog audio
- 2026-12-13T19:40:00Z: Added v0.2.57-alpha notes: LNA no longer stuck with IF AGC, LNA Auto, LNA steps in dB (issue #43)
- 2026-12-13T19:50:00Z: Added v0.2.58-alpha notes for the 3D spectrum surface (issue #44)
- 2026-12-13T20:30:00Z: v0.2.58-alpha: 3D audio safety
- 2026-12-13T21:30:00Z: Added v0.2.59-alpha notes (Voice Transcription with local Whisper)
- 2026-12-13T22:57:00Z: Added v0.2.60-alpha notes (less aggressive LNA Auto + IF AGC on branch auto-lna-fix)
- 2026-12-13T23:25:00Z: v0.2.60-alpha (branch auto-lna-fix): added multi-language offline translation (Portuguese, Portuguese Brazil, English, Spanish, French, German, etc.) to Voice Transcription
- 2026-12-13T23:59:00Z: v0.2.60-alpha (branch auto-lna-fix): added Help > Install Voice Transcription (Whisper + NVIDIA GPU)... to Windows desktop installer, bundled requirements-stt.txt, CUDA fallback hint, and cleared non-error logs on manual Stop
- 2026-12-14T05:45:00Z: Added v0.2.61-alpha notes (Voice Transcription continuous text, show/hide original text, adjustable font size, header auto-detected language badge)
- 2026-12-14T06:35:00Z: v0.2.61-alpha: added 3D physical S-Meter styles under Settings > Appearance > S-Meter (LED bargraph, Analog Amber, Analog Vintage FT-101, Slim Bar), authentic radio hardware faceplate styling, and moved Detected language badge beside Transcribe
- 2026-12-14T07:05:00Z: v0.2.61-alpha: changed Squelch Auto (main + extra receivers) from continuous background tracking to a one-shot push button that detects and locks the muting dBFS level on press
- 2026-12-14T17:45:00Z: v0.2.61-alpha: fixed Analog Amber and Vintage FT-101 S-meter top/bottom cropping and added 5th S-Meter style Analog — Horizontal (Edgewise)
- 2026-12-14T18:05:00Z: v0.2.61-alpha: enlarged analog S-meter dials and added Analog — Horizontal (Warm Glow) yellowish vintage backlit variant
- 2026-12-14T18:18:00Z: v0.2.61-alpha: fixed spectrum Peak Hold offset (tracks displayed trace instead of raw FFT noise spikes, holds detected peaks while relaxing noise grass, resets cleanly on toggle/gain/retune)
- 2026-12-14T18:45:00Z: v0.2.61-alpha: added pause-based paragraph breaks & detachable floating/resizable window for Voice Transcription, plus amber highlight pill with larger font for detected EiBi stations
- 2026-12-14T19:20:00Z: v0.2.61-alpha: added interactive clickable Roadmap & System Flowchart under Settings -> Roadmap
- 2026-12-14T21:30:00Z: Added v0.2.62-alpha notes (branch rtl-sdr-support): native RTL-SDR Blog V3 / V4 driver, multi-device selector, dynamic RTL-SDR front-end controls, rtl_tcp relay, and Windows installer bundling
- 2026-12-14T22:25:00Z: Recorded live RTL-SDR Blog V3 verification by a user ahead of merge to main
- 2026-12-14T23:59:00Z: Added v0.2.63-alpha notes (friendly connection error pop-up, persistent technical log in Settings/Help & on disk, and published visual Roadmap Infographic)
- 2026-12-14T23:55:00Z: Docs only, no release: added full SDRplay RSP family support (RSP1B, RSPdx, RSPduo, RSP2, RSP1) to OPEN-ITEMS and the roadmap (roadmapData.ts, docs/ROADMAP.md, infographic)
- 2026-12-15T00:27:00Z: Docs only, no release: USER_GUIDE explains that Voice Transcription Continuous text starts a new block when the frequency changes by more than 500 Hz (including P25 trunking voice-channel hops)
- 2026-12-15T22:00:00Z: Added v0.2.64-alpha notes (branch feature/rf-sensitivity-selectivity): RF sensitivity and selectivity (steep FIR channel filters for CW / NFM / digital, CW narrow decode filter, I/Q notch before the detector, wideband noise blanker in the bridge, Optimize gain, IF AGC setpoint, ADC resolution readout, RTL-SDR tuner filter and 2 MSPS on narrow spans)
- 2026-12-15T22:30:00Z: v0.2.64-alpha (same branch): Voice Transcription turns spelled-out phonetic callsigns into callsigns (KD2FAB) and highlights them
- 2026-12-16T02:00:00Z: Added v0.2.65-alpha notes for the FreeDV decoder (RADE V1 / V2, 700D / 700E / 1600)
- 2026-12-16T00:30:00Z: Added v0.2.66-alpha notes (branch fix/video-recorder-low-quality): Screen MP4 Low quality no longer pixelated
- 2026-12-16T04:30:00Z: Added v0.2.67-alpha notes (branch fix/sw-identify-flicker): no screen flicker when SW Schedule identifies a station
- 2026-12-16T04:45:00Z: Added v0.2.68-alpha notes (branch feature/rf-sim-in-settings): RF Sim moved to Settings > RF Simulator
- 2026-12-16T05:00:00Z: Added v0.2.69-alpha notes (branch feature/iq-wav-transport-controls): transport controls for I/Q WAV playback
- 2026-12-16T05:45:00Z: Added v0.2.70-alpha notes (branch feature/wideband-nb-extreme): Wideband NB extreme range down to 2.0x
- 2026-12-16T06:30:00Z: Added v0.2.71-alpha notes (branch feature/vfo-display-styles): frequency display styles
- 2026-12-16T06:45:00Z: Added v0.2.72-alpha notes for the left panel tidy (SDRMe Spectrum name, Expand all / Collapse all, Wideband NB in Noise Filter)
- 2026-12-16T07:30:00Z: Added v0.2.73-alpha notes (branch feature/vfo-mode-pills): mode pills under the VFO
- 2026-12-16T08:00:00Z: Added v0.2.74-alpha notes (branch feature/p25-auto-and-main-controls): P25 Auto modulation, Auto-follow CC, P25 controls under the VFO
- 2026-12-16T15:40:00Z: Added v0.2.75-alpha notes (branch feature/licences-and-credits): licence, third-party notices, Settings > Licences
- 2026-12-16T17:30:00Z: Added v0.2.76-alpha notes (branch feature/m17-decoder): M17 digital voice decoder
- 2026-12-16T18:30:00Z: Added v0.2.77-alpha notes (branch feature/m17-decoder): SDRplay RSPdx / RSPdx-R2 support
- 2026-12-16T18:40:00Z: Added v0.2.78-alpha notes (branch feature/spectrum-deeper-zoom): deep zoom with a zoom FFT
- 2026-12-16T20:30:00Z: Added v0.2.79-alpha notes (branch feature/decoder-text-panels): text size and floating windows for decoder text
- 2026-12-17T06:30:00Z: Added v0.2.82-alpha notes (branch feature/cw-viterbi-decoder): Viterbi CW decoder with a Fast / Viterbi switch
- 2026-12-17T01:05:00Z: Added v0.2.81-alpha notes (branch feature/wsjtx-modes-gridtracker): WSJT-X digital modes (receive only) and the GridTracker 2 link
- 2026-12-16T23:55:00Z: Added v0.2.80-alpha notes (branch feature/spectrum-glass-bevel): bevel around the spectrum
- 2026-12-17T19:40:00Z: v0.2.80-alpha: glass reflection removed on request, bevel only
- 2026-12-16T21:45:00Z: Added v0.2.83-alpha notes (branch feature/linux-appimage-build, merged into v0.2.86-alpha): Linux desktop app (AppImage / .deb)
- 2026-12-18T05:05:00Z: Added v0.2.84-alpha notes (branch feature/rf-band-presets): 2-row RF band preset buttons (20 bands, LW .. 7/800) with per-band memory and frequency navigation history (Ctrl+Z / Ctrl+Y + VFO controls)
- 2026-12-18T18:55:00Z: Added v0.2.85-alpha notes (branch fix/wsjtx-fixed-bottom-layout): FT8/FT4 and all docked panels stay fixed inside the monitor canvas with zero main-page scrolling
- 2026-12-18T19:55:00Z: Added v0.2.86-alpha notes (branch feature/pskreporter-wsprnet + merged feature/linux-appimage-build): opt-in PSK Reporter & WSPRnet spot reporting, auto filter disengage/restore, Beginner's Illustrated User Manual, and Linux AppImage / .deb CI release build
- 2026-12-19T03:15:00Z: Added v0.2.87-alpha notes: PayPal Donate button in top header bar, Settings > About, desktop Help menu, and User Manual
- 2026-12-19T03:55:00Z: Added v0.2.88-alpha notes: dark hardware buttons & AF knob on Light/Sepia themes, and S-Meter aligned flush with Frequency Display top with telemetry readout below meter
- 2026-12-19T23:55:00Z: Added v0.2.89-alpha notes: RTTY/NAVTEX/PSK31 decoders, Bench Instrument UI + 86 px Tune knob, top-bar Recording menu, Signal ID for FT8/FT4/RTTY/NAVTEX/PSK31/CW, in-app update checker, and minimum PC requirements
- 2026-12-20T14:30:00Z: Added v0.2.91-alpha notes (branch fix/installer-program-files-permission): Windows installer checks the chosen folder is writable (fixes "Error opening file for writing: ...\uninstallerIcon.ico")
- 2026-12-20T15:00:00Z: Added v0.2.92-alpha notes (branch feature/rsp2-rspduo-antenna-select): antenna selection for the SDRplay RSP2 / RSP2pro (A / B / Hi-Z) and RSPduo (Tuner 1 / Tuner 2 / Hi-Z)
- 2026-12-20T23:55:00Z: Added v0.2.93-alpha summary notes (high-visibility pulsing update pill, 1h cache, Maritime DSC & SW Schedule Merge) and v0.2.94-alpha notes (Signal Identifier accuracy + HF off-center 2-FSK auto-centering, Master AF Gain +12 dB pure linear boost with 0 dB / red zone, Band Plan / Preset Buttons Editor with regional starters & Reset to Default, and Contour Design ShuttlePRO v2 / ShuttleXpress native WebHID support)
- 2026-12-21T23:20:00Z: Docs only (no release, no code change): memory scanner added to the future ideas (OPEN-ITEMS.md, roadmap)
- 2026-12-22T00:45:00Z: Docs only (no release, no code change): Icom IC-R8600 research added (docs/research/IC-R8600.md, OPEN-ITEMS.md, roadmap)
- 2026-12-22T02:10:00Z: Added the missing v0.2.95-alpha notes (Network SDR sources); documentation only, no new release
- 2026-12-22T03:00:00Z: Not released yet (branch feature/network-sdr-reconnect): notes for the next release
- 2026-12-22T04:10:00Z: Not released yet (branch feature/sstv-wefax): SSTV and WEFAX notes for the next release
- 2026-12-22T06:10:00Z: v0.2.96-alpha notes completed from the two "next version" sections (SSTV / WEFAX, Network SDR fixes)
- 2026-12-22T07:00:00Z: Not released yet (branch fix/wefax-erased-lines): WEFAX weak-signal detector keeps thin lines
- 2026-12-22T07:06:00Z: v0.2.97-alpha release: the notes above got their version
- 2026-12-22T20:45:00Z: Not released yet (branch feature/upconverter-offset): upconverter offset (NooElec Ham It Up, SpyVerter)
- 2026-12-22T07:29:00Z: Not released yet (branch fix/public-repo-links): app links go to the public releases repository; added the missing v0.2.90-alpha notes
- 2026-12-22T21:45:00Z: Not released yet (branch feature/combined-test-build): the notes for Airspy, upconverter offset and public links are one section
- 2026-12-22T22:40:00Z: Not released yet (branch feature/combined-test-build): reception without a start button, SSTV sender ID, footer, Tune list and location
- 2026-12-22T23:10:00Z: Not released yet (branch feature/combined-test-build): SSTV pictures survive deep fades; new check `npm run test:sstv-fading`
- 2026-12-22T23:15:00Z: Not released yet (branch feature/combined-test-build): draggable line between spectrum and waterfall
- 2026-12-22T23:50:00Z: Not released yet (branch feature/combined-test-build): Pop out opens panels in their own windows for other monitors; resizable left panel
- 2026-12-23T00:10:00Z: Not released yet (branch feature/combined-test-build): band buttons no longer bring back SSTV / WEFAX by themselves; S-meter text stays in place
- 2026-12-23T00:30:00Z: Not released yet (branch feature/combined-test-build): Detach / Dock removed, Pop out / Back is the one way to take a panel out; see-through slider on popped-out windows (desktop app)
- 2026-12-23T00:45:00Z: Not released yet (branch feature/combined-test-build): `npm run desktop` runs the desktop app straight from the checkout
- 2026-12-23T01:00:00Z: Not released yet (branch feature/combined-test-build): the transparency slider also works in a web browser and on Linux: the live spectrum and waterfall show behind the panel
- 2026-12-23T01:20:00Z: Not released yet (branch feature/combined-test-build): the button on windows that already float (SSTV / WEFAX, Frequency Manager, SW Schedule) says Own window; the Hardware list shows the remembered Network SDR address
- 2026-12-23T02:00:00Z: Not released yet (branch feature/combined-test-build): the SSTV / WEFAX picture window is always a real window; it opens by itself on top of the app and has no Own window / Back button
- 2026-12-23T02:20:00Z: Not released yet (branch feature/combined-test-build): the spectrum behind see-through panels is blurred again, the same in a browser and in the desktop app
- 2026-12-23T02:50:00Z: Not released yet (branch feature/combined-test-build): every click on SSTV or WEFAX shows the picture window (in a browser it stayed hidden behind the app, or did not come back after it was closed); no pop-up blocked message at the start
- 2026-12-23T03:40:00Z: Released as v0.2.98-alpha. Frequency Manager and SW Schedule always open as a window of their own; panel windows always open over the app and keep only their size
- 2026-12-23T02:57:00Z: Not released yet (branch fix/licence-source-notices): licence notices
- 2026-12-23T05:20:00Z: Docs only (no release, no code change): RX888 MkII research added (docs/research/RX888.md, OPEN-ITEMS.md, roadmap)
- 2026-12-23T06:12:00Z: Docs only (no release, no code change): spectrum / waterfall in its own window added as a future enhancement (OPEN-ITEMS.md, roadmap)
- 2026-12-23T19:17:00Z: Not released yet (branch fix/freedv-rade-v2-auto): FreeDV Auto decodes RADE V2, with callsigns
- 2026-12-23T19:27:00Z: Released as v0.2.99-alpha: the notes above got their version
- 2026-12-23T19:52:00Z: Next version (branch fix/update-notice-delay, not released yet): the update notice appears sooner
- 2026-12-24T05:30:00Z: Next version (branch fix/nr-bubbling-and-master-off, not released yet): noise reduction without bubbling, NR On / Off turns off the whole section
- 2026-12-24T06:00:00Z: Next version (branch fix/nr-bubbling-and-master-off, not released yet): audio equalizer
- 2026-12-24T06:50:00Z: Next version (branch fix/nr-bubbling-and-master-off, not released yet): DeepFilter 3 volume jumps fixed
- 2026-12-24T07:00:00Z: Next version (branch feature/station-free-noise-blanker, not released yet): Pulse Blanker against comb noise
- 2026-12-24T07:30:00Z: Released as v0.2.100-alpha: the notes above got their version
- 2026-12-26T05:35:00Z: Released as v0.2.101-alpha: ADS-B 1090 MHz Radar, AM/MW HD Radio, SSTV ID & auto-save improvements, NAVTEX/DSC/WEFAX presets, NFM/WFM passband presets, and 6.25/8.33 kHz tuning steps (issue #15)
- 2026-12-26T20:45:00Z: Prepared v0.2.102-alpha notes: 2G ALE & HFDL decoders with Global Map, KML export & public flight lookup, expanded HF Signal Identifier, tabbed Frequency Manager & Band Plan Editor with CSV import (issue #14), NFM CTCSS/PL tone scanner (issue #17), floating Palette Editor, ADS-B auto-tune & gain optimization, HD Radio pre-WNB I/Q tap, sticky Expand/Collapse bar, 4-column mode grids, and SDRME_ filename prefix
- 2026-12-27T07:20:00Z: v0.2.103-alpha (branch fix/licensing-and-disclosures, not released yet): clean-room ARINC 635 HFDL RRC filter & K=7 Viterbi, removed built-in AMBE+2 decoder & added external user-supplied mbelib loader, moved HD Radio (libnrsc5) to external user-supplied model, switched ADS-B/HFDL maps to CARTO Dark Matter, added LICENSE-APP.txt & package metadata split, fixed exact @breezystack/lamejs source URL, first-run external-codecs/licensing notice modal, bundled server npm notices, and online data-service disclosures
- 2026-12-28T03:24:00Z: Repository only (no version change): Git ignores an unpacked ETSI TETRA source folder and the downloaded RTL-SDR Windows DLLs
- 2026-12-28T03:39:00Z: Next version (branch feature/codec-auto-reload, not released yet): codecs built while the radio is connected load by themselves
- 2026-12-28T03:42:00Z: Next version (branch feature/codec-auto-reload, not released yet): band buttons open an analog mode; frequencies picked in a mode's list are centered
- 2026-12-28T04:04:00Z: Next version (branch fix/navtex-sitor-b-sync, not released yet): NAVTEX decodes real transmissions; the Tune box of the text logs stays in place
- 2026-12-28T04:11:00Z: Next version (branch fix/navtex-sitor-b-sync, not released yet): corrected the NAVTEX times of Boston, New Orleans and San Francisco in the maritime schedule file (issue #16)
- 2026-12-28T04:53:00Z: Docs only (no release, no code change): KiwiSDR web receivers added to the future ideas (OPEN-ITEMS.md, roadmap)
- 2026-12-28T05:20:00Z: Released as v0.2.107-alpha (PRs 94, 95 and 96): the "next version" notes are now the v0.2.107-alpha section
- 2026-12-28T06:40:00Z: Next version (branch fix/dsc-time-diversity-decoding, not released yet): DSC decoder timing, error repair and message layout
- 2026-12-28T07:10:00Z: Next version (branch fix/dsc-time-diversity-decoding, not released yet): ship lookup by MMSI in the DSC log (Wikidata + Wikimedia Commons)
- 2026-12-28T07:30:00Z: CI only (no version change): pull requests get a one-minute check instead of two full installer builds; test installers are built on request
- 2026-12-28T19:10:00Z: Next version (branch fix/p25-dmr-voice-level, not released yet): external AMBE+2 voice back to its normal volume
- 2026-12-28T19:29:00Z: Next version (branch receive-kiwiSDR, not released yet): KiwiSDR web receivers as a signal source
- 2026-12-28T19:56:00Z: KiwiSDR: works with real receivers; licence review
- 2026-12-28T20:22:00Z: Next version: signal source shown in the top bar
- 2026-12-28T20:08:00Z: KiwiSDR: map of the receivers, drawn by the app
- 2026-12-28T21:40:00Z: Next version (branch fix/network-sdr-address-and-stale-bridge): Network SDR address with a port or prefix, bridge address under Advanced, bridge left over after a crash
- 2026-12-28T22:32:00Z: Next version (branch fix/network-sdr-address-and-stale-bridge): supported computers listed in README, User Guide and the Release text
- 2026-12-28T22:38:00Z: Docs and comments only (branch fix/network-sdr-address-and-stale-bridge): personal references and local station details removed from all files
- 2026-12-28T22:09:00Z: Next version (branch fix/network-sdr-address-and-stale-bridge): External Codecs Setup no longer stays on "Building" after a finished build while a radio is connected (its 3 s check was restarted by every render).
- 2026-12-28T21:58:00Z: Next version (branch fix/network-sdr-address-and-stale-bridge): external codec setup works on Linux (one-click build tools, visible build windows), a second Connect no longer stops both starts, the log names a crashed or hanging bridge
- 2026-12-29T00:40:00Z: Released as v0.2.108-alpha (PRs 98 to 102): the "next version" notes are now the v0.2.108-alpha section
- 2026-12-29T01:40:00Z: Next version (branch fix/tetra-follow-random-retune, not released yet): TETRA Follow calls no longer jumps to random frequencies on encrypted networks (public issue 18; `npm run test:tetra-follow`)
- 2026-12-29T02:15:00Z: Released as v0.2.109-alpha (PR 104): version numbers
- 2026-12-29T05:10:00Z: Docs and comments only: neutral wording about how the project is maintained
- 2026-12-29T06:30:00Z: Next version (branch feature/window-position-map-sources, not released yet): the desktop app remembers its window (size, position, maximised); choice of background map for the ADS-B radar and the HFDL map, without the CARTO maps that now need a key (public issue 19; `npm run test:window-state`, `npm run test:map-sources`)
- 2026-12-29T07:10:00Z: Next version (branch feature/window-position-map-sources, not released yet): panel windows that are open when the app closes come back at the same place and monitor
- 2026-12-29T07:40:00Z: Next version (branch feature/window-position-map-sources, not released yet): What's new after an upgrade (`npm run test:release-notes`); panel windows open after the notices of the start
- 2026-12-29T09:00:00Z: Next version (branch feature/window-position-map-sources, not released yet): Live Contact Map for FT8 / FT4, a flat map or a globe (`npm run test:contact-map`)
- 2026-12-29T10:00:00Z: Next version (branch feature/window-position-map-sources, not released yet): Live Contact Map: the globe follows the window size; band, mode and frequency on the map
- 2026-12-29T11:00:00Z: Next version (branch feature/window-position-map-sources, not released yet): Live Contact Map: another band or mode clears the map
- 2026-12-29T07:45:00Z: Released as v0.2.110-alpha (PR 106): version numbers; the "next version" texts now name the version
- 2026-12-29T08:15:00Z: Docs only (no release, no code change): smooth FT8 / FT4 cycle bar added to the future ideas (OPEN-ITEMS.md, roadmap)
- 2026-12-29T18:10:00Z: Docs only (no release, no code change): VFO Knob support added to the future ideas (OPEN-ITEMS.md, roadmap)
- 2026-12-29T19:30:00Z: Next version (branch feature/ft8-fox-messages-smooth-bar, not released yet): FT8 shows DXpedition (Fox) messages, the cycle bar glides; SuperFox added to the future ideas
- 2026-12-29T19:45:00Z: Next version (branch feature/ft8-fox-messages-smooth-bar, not released yet): the built-in FT8 / FT4 decoder shows Field Day, RTTY Roundup and EU VHF contest messages
- 2026-12-29T19:00:00Z: Next version (branch feature/adsb-globe-google-earth, not released yet): ADS-B aircraft in a 3D view and live in Google Earth, KML file, 10 minute tracks (`npm run test:adsb-earth`)
- 2026-12-29T20:00:00Z: Next version (branch feature/ft8-fox-messages-smooth-bar, not released yet): FT8 / FT4 corrects a wrong PC clock for its own time, with a message and a Sync button
- 2026-12-29T20:30:00Z: Next version (branch feature/ft8-panel-resize, not released yet): the border between the spectrum and the FT8 / FT4 panel can be dragged; the status row and the cycle bar keep their place
- 2026-12-29T20:52:00Z: Docs only (no release, no code change): ADALM-Pluto support added to the future ideas (OPEN-ITEMS.md, roadmap)
- 2026-12-29T17:00:00Z: Next version (branch fix/linux-update-download, not released yet): the update notice offers the .deb and AppImage on Linux instead of the Windows installer
- 2026-12-29T21:10:00Z: Next version (branch feature/donate-window, not released yet): Donate opens a window with a short text and the ways to donate, instead of PayPal directly
- 2026-12-29T23:45:00Z: Next version (branch feature/drm-decoder, not released yet): built-in DRM (Digital Radio Mondiale) decoder with AAC and xHE-AAC (`npm run test:drm-decoder`)
- 2026-12-30T02:00:00Z: Next version (branch feature/digital-hf-vu-groups, not released yet): the Digital mode pills are in two groups, HF and V/U, picked by the tuned frequency (`npm run test:mode-pills`)
- 2026-12-30T02:30:00Z: Released as v0.2.111-alpha (PRs 108 to 116): version numbers; the "next version" texts now name the version
- 2026-12-30T03:00:00Z: Next version (branch feature/hf-propagation-window, not released yet): Propagation window, which short wave bands work now (`npm run test:propagation`)
- 2026-12-30T05:30:00Z: Next version (branch feature/frequency-manager-table, not released yet): Frequency Manager as sortable tables, one button without the drop-down, panel windows open where they were last (`npm run test:freq-table`)
- 2026-12-30T05:50:00Z: Next version (same branch): click sound on the buttons of the radio panel, with a switch and a volume control in Settings > Appearance (`npm run test:click-sound`)
- 2026-12-30T05:45:00Z: Next version (branch feature/hermes-lite-2, not released yet): Hermes Lite 2 and other openHPSDR Protocol 1 radios on the network, receive only (`npm run test:hpsdr`)
- 2026-12-30T06:35:00Z: Next version (branch test/all-open-changes, not released yet): NAVTEX prints one new line per line end, no blank line after every text line (`npm run test:text-decoders`)
- 2026-12-30T06:50:00Z: Released as v0.2.112-alpha (PRs 118, 119, 120 and the NAVTEX line spacing): version numbers; the "next version" texts now name the version
- 2026-12-30T16:30:00Z: Next version (branch fix/startup-source-last-connected, not released yet): a start connects to the radio that connected last, not to one that was only picked in the list (`npm run test:network-sdr`)
- 2026-12-30T17:45:00Z: Next version (same branch): the codec notice at the start shows OK or Missing for each external codec and fits its text to the screen
- 2026-12-30T18:50:00Z: Next version (same branch): Voice Transcription leaves out invented subtitle credits and stops endless repeats (`python scripts/test_stt_translate.py`)
- 2026-12-30T19:40:00Z: Next version (same branch): Disconnect releases the radio in order, and Connect stays off until the radio is free (`npm run test:bridge-stop`)
- 2026-12-30T19:45:00Z: Next version (same branch): text size control for the aircraft list of the ADS-B window
- 2026-12-30T19:50:00Z: Next version (same branch): the same text size control in the HFDL Global Map window
- 2026-12-30T19:55:00Z: Next version (same branch): the ADS-B flight list is kept for the chosen time, also after a restart (`npm run test:adsb-flights`)
- 2026-12-30T21:00:00Z: Next version (same branch): Settings > Station & Folders: one station location for all windows, and a recordings folder (`npm run test:station-folders`)
- 2026-12-30T21:30:00Z: Next version (same branch): the current recordings folder is always shown with its full path; the text of the technical log does not name the Windows user (`server/homePath.ts`)
- 2026-12-30T22:30:00Z: Next version (same branch): Esc leaves full screen in the desktop app, long file names wrap in the Recording menu, results of the test on Windows
- 2026-12-30T22:45:00Z: Released as v0.2.113-alpha (PR 122): version numbers; the "next version" texts now name the version
- 2026-12-31T02:30:00Z: Next version (branch feature/acars-vdl2, not released yet): VHF ACARS and VDL Mode 2 aircraft data link with distress highlights and a map (`npm run test:datalink`)
- 2026-12-31T04:30:00Z: Next version (branch feature/vintage-radio-panel, not released yet): vintage radio panel, a mahogany radio with a big dial instead of the spectrum (`npm run test:vintage`)
- 2027-01-01T20:00:00Z: Next version (branch feature/follow-my-radio, not released yet): Follow my radio, a real radio and SDRMe on the same frequency and mode, both ways, for about 300 radios (`npm run test:radio-link`)
- 2027-01-01T20:30:00Z: Next version (branch feature/follow-my-radio, not released yet): large Optimize gain button, and an Optimize pill under the S-meter (issue #125, `npm run test:optimize-gain`)
- 2027-01-01T20:45:00Z: Next version (branch feature/follow-my-radio, not released yet): vintage radio: opens on a station its dial has, no I/Q recordings, band names on the dial, a bulb that glows with the signal, waits while the real radio is outside the dial, nothing tunes it off the dial, arrow keys for both tuning knobs (issue #128, `npm run test:vintage`)
- 2027-01-01T22:00:00Z: Next version (branch feature/cb-radio-panel, not released yet): CB radio panel, channels -40 to 80, and pictures to choose the front panel in Settings > Appearance (`npm run test:cb`)
- 2027-01-01T22:50:00Z: Docs only (no code change): radiosonde (weather balloon) decoder and tracking on 400 to 406 MHz added to the future ideas (OPEN-ITEMS.md, roadmap)
- 2027-01-01T23:10:00Z: Released as v0.2.114-alpha (PRs 123, 124, 127 and 129): version numbers; the "next version" texts now name the version
-->
# Release Notes — SDRME_SDR

## v0.2.114-alpha (2027-01-01) — Follow Your Real Radio, Vintage and CB Radio Panels, Aircraft Messages (ACARS & VDL2)

- **New: Follow my radio.** SDRMe and your real radio stay on the same frequency and mode. Turn the dial of the radio and SDRMe follows; click a signal in SDRMe and the radio goes there. Made for everyone who uses an SDR as a panadapter. Open **CAT Control**, pick maker, radio and COM port under **Follow my radio**, and switch it on.
- **For about 300 radios with CAT control**: Icom, Yaesu, Kenwood, Elecraft, FlexRadio, Xiegu and many others. Nothing extra to install. It also works with a radio that flrig, rigctld or wfview already controls.
- **It never makes your radio transmit**, and when it connects, SDRMe goes to the radio's frequency and not the other way round. It is checked with simulated radios, not yet with a real one, so tell us how your radio does.
- **CAT Control warns** when you pick the USB port of a real radio for a program such as N1MM or WSJT-X. That list needs virtual port pairs. The two places for COM ports are now named **Radio's COM port** and **COM ports for programs**, each with a short explanation, and the User Guide has a table of which port goes where.
- **Help**: links from one section of the guide to another now jump there; before, a click did nothing.
- **Optimize gain is easy to find.** A large button in **RF Front-End Tools** with an explanation below it, and a small **Optimize Gain** button under the S-meter that works with the left panel closed. Both glow amber and fill up while the app measures; click again to stop. The result names the LNA step that was set, and says when **LNA Auto** or **Tuner AGC** was switched off.
- **Fixed:** the Optimize gain button could stay on Stop when the connection to the radio ended during a measurement.
- **New: read the messages between aircraft and the ground.** **Digital > V/U** has two new buttons: **ACARS** (131.550 MHz and others) and **VDL2** (136.975 MHz and others). A click tunes to the main channel and opens the **Aircraft data link** window with the messages in plain words.
- **3D view and Google Earth for ACARS and VDL2.** The aircraft that send a position can be seen in 3D, live in Google Earth (Pro or web), and saved as a KML file, as in the ADS-B window.
- **One channel or all at once.** **One channel** stays on the channel you pick. **All channels** receives every channel of the chosen system inside the bandwidth of your SDR at the same time: 10 ACARS or 8 VDL2 channels with 2 MHz. With a wide SDR, **ACARS + VDL2** receives both together, all 20 channels with 10 MHz. You can add your own channels.
- **Messages that may mean trouble are marked.** Red for MAYDAY, PAN PAN, squawk 7700 or 7500 and emergency reports to air traffic control; amber for words such as medical, smoke, fire, diversion or engine failure. A light in the title row shows that there are new ones.
- **Map.** Some messages carry a position. Those aircraft appear on a map with their track and altitude, with the same map choice as ADS-B. A click shows the aircraft card with photo, type and operator.
- **Works with I/Q recordings too**, from about 50 kHz of bandwidth.
- **The V/U group of the Digital buttons** has 2 rows of 6 now, like HF.
- **New: a vintage radio.** **Settings > Appearance > Front Panel** turns the whole window into an old table radio: polished mahogany, brass, a big lit dial set deep into the cabinet and knobs to turn, with no spectrum. It is the same receiver behind a different front, so your radio, filters and noise settings stay as they are.
- **Tune as on an old set.** Drag the needle and it glides with the mouse while the sound follows; let it go and the radio takes the nearest channel. Or turn **Tuning** and **Fine Tuning** with the mouse or the wheel. The keys choose one of eight bands from long wave to VHF, and go back to the station and mode you last had there.
- **AM, FM, USB, LSB and CW keys, Volume, Bass and Treble knobs, a signal needle and a frequency counter.** Click **FREQUENCY** to cover the counter and tune by the dial alone. **Controls** (Ctrl+B) puts the left panel with source, gain, filters and noise reduction beside the radio. **Modern View** brings the normal panel back.
- **The vintage radio always opens on a station it can show.** Your station stays if it is on the dial. Otherwise you get the last station you heard on the vintage radio, or the closest band the first time. Digital modes and I/Q recordings work only in Modern View; a recording that was playing is paused.
- **Band names on the dial.** LW, MW, SW1 to SW4, FM and VHF, the same as on the keys.
- **A light bulb that glows with the signal** instead of the red lamp. Click it to connect when it is dark.
- **Follow my radio with the vintage radio.** If your real radio goes to a frequency that is not on the dial, the vintage radio waits on its station, says so, and follows again when your radio is back. It never moves your radio in the meantime.
- **Nothing tunes the vintage radio off its dial.** Windows that can tune, such as the Frequency Manager, close while you use it and come back with **Modern View**. **Ctrl+Z** passes over stations that are not on the dial.
- **Arrow keys on the vintage radio.** **Up / Down** turn **Tuning**, **Left / Right** turn **Fine Tuning**. Hold **Shift** to go 10 times faster.
- **New: a CB radio.** **Settings > Appearance > Front Panel > CB Radio** turns the window into a CB radio with a brushed metal front, chrome knobs and a lit signal meter. It is the same receiver behind a different front, and it only receives.
- **120 channels on a 3-digit display.** **1 to 40** are the normal CB channels, **-40 to -1** the 40 channels below (26.515 to 26.955 MHz) and **41 to 80** the 40 above (27.415 to 27.855 MHz). Put the mouse on the channel number to see the exact frequency.
- **Fine Tune** moves up to 5 kHz to each side of the channel: left is lower, right is higher. A small green lamp shows the center, and a double-click goes back to it.
- **Volume, RF gain (double-click runs Optimize gain) and dimmer knobs, and switches for noise, mode (FM, AM, USB, LSB) and tone.** **Up / Down** arrows change the channel, **Left / Right** arrows turn **Fine Tune**.
- **Choose the front panel by its picture.** **Settings > Appearance** shows Modern, Vintage and CB Radio as pictures to click. Put the mouse on one to read what it is.

## v0.2.113-alpha (2026-12-30) — Your Location and Recordings Folder in Settings, Clean Disconnect & the Right Radio at Start

- **New: your location in one place.** **Settings > Station & Folders** has your station location (QTH): a city, a grid or coordinates. ADS-B, HFDL, Propagation, the satellites of SSTV and WEFAX, and FT8 / FT4 all use it. If you change it in one of those windows, it changes everywhere. A location you already typed is taken over.
- **New: a folder for your recordings.** Choose it in **Settings > Station & Folders**. MP3, I/Q WAV and Screen MP4 recordings are then saved there without a question each time, and a short message shows where. **File > Open recordings folder** opens it. Without a folder, everything works as before.
- **The Technical Log no longer has your Windows user name in its text,** so you can share it when you report a problem.
- **Esc leaves full screen** in the desktop app, and a short message tells you so when full screen starts. If a window or a menu is open, **Esc** closes that first.
- **Fixed: a long file name ran out of the Recording menu.**
- **Set QTH in the ADS-B window takes city names too**, with suggestions while you type.
- **Fixed: the app could look for the wrong radio when it opened.** If you had picked another radio under **Hardware**, for example the new **Hermes Lite 2**, without connecting to it, the next start looked for that one and showed "Radio Not Found on the Network". The app now opens with the radio that connected last, and it connects by itself only to a radio that has worked before.
- **Clear codec status at the start.** The notice about external codecs now shows a green **OK** or a red **Missing** for AMBE+2, TETRA, HD Radio and AAC. When all four are installed, it says so and leaves out the install steps.
- **Fixed: that notice was too tall for some screens.** It is wider now, and its text gets smaller on a low screen, so you see all of it at once.
- **Fixed: the ADS-B flight list was erased too early.** It now stays for the time you picked (**Keep 10m**, **Keep 30m**, ...), also when you close the window, disconnect the radio or close the app. **Clear** still empties it at once.
- **Bigger text in the ADS-B and HFDL aircraft lists.** **A- / A+** in the title row, or **Ctrl + mouse wheel** over the list, sets the text size of the list and of the aircraft card. The app remembers it for each window. The standard size is a little bigger than before.
- **Fixed: an error message when you clicked Connect soon after Disconnect.** The radio needs a moment until it is free. The button now shows **Releasing radio...** and turns back into **Connect** when the radio is ready. A message appears only for a real problem.
- **The radio is released properly** when you click **Disconnect** or close the app. Before, the program that runs the radio was ended by force.
- **Fixed: Voice Transcription wrote text nobody said.** On noise or in a pause, the speech model can write the credit of a subtitle maker, for example "Υπότιτλοι AUTHORWAVE", which the translation turned into "Tradução e Sincronia:". These credits are now removed, and speech next to them stays. This filter needs more testing: please tell us if you still see such lines.
- **Fixed: endless letters or words in a transcript or a translation.** When the translator gets stuck on a line, you see the original text with a short note.

## v0.2.112-alpha (2026-12-30) — Which Short Wave Bands Work Now, Frequency Manager as a Table & Hermes Lite 2

- **New: which short wave bands work now?** Click **Propagation** in the top bar. A picture shows how far your signals reach, and every band from 160 to 10 m has a face: green smiles, grey sleeps. **Listen on ...** tunes to the best band. Type your city once; it stays on your computer.
- **Details in pictures.** The next 24 hours for every band, a world map with day and night, dials for the sun, magnetic storms and solar flares, a storm forecast for 3 days, and the HamQSL ratings as a second opinion.
- **Optional alert** for big solar flares and magnetic storms. Switch it on under **Propagation > Details**.
- **Frequency Manager like a spreadsheet.** Your saved stations are now a table with one line per station and the columns Bank, Name, Frequency, Mode, Filter and Notes. Click a column title to sort by it, and click it again to reverse the order. The **Band Plan Editor** is the same kind of table. Both remember the order.
- **One Frequency Manager instead of two.** The small arrow next to **Frequency Manager** is gone. It opened a second, almost equal list. The button opens the window.
- **Panel windows open where you left them.** The Frequency Manager, SW Schedule, decoder panels, maps and other panel windows now remember their place and size also after you close them, on any monitor. Before, only windows that were still open when the app closed kept their place.
- **Buttons click.** The buttons of the radio panel make a short click, like on a real radio. **Settings > Appearance > Button Click Sound** has a volume control and turns it off. It plays on the default speakers of the computer and is never in a recording.
- **New: Hermes Lite 2, receive only, not yet tested with a real radio.** Set **Hardware** to **Hermes Lite 2 / HPSDR (network)** and click **Connect**. The app finds the radio on your network, without a driver. It shows 192 or 384 kHz of spectrum up to 38.4 MHz, with a gain slider, an overload warning and support for the N2ADR filter board.
- **Receive only.** The app never makes the radio transmit.
- **Other openHPSDR radios** with Protocol 1, such as Hermes and older ANAN models, may work with the same option. Radios with Protocol 2 only (ANAN G2) do not.
- **Hermes Lite 2 owners: please tell us how it works.** So far it was tested only with a simulated radio.
- **Fixed: blank lines in the NAVTEX log.** Some stations end their lines in a different way, and the log then showed an empty line after every line of text. Each line end is now one new line; blank lines between paragraphs stay.

## v0.2.111-alpha (2026-12-30) — DRM Digital Radio, ADS-B in 3D, Google Earth & More FT8 Messages

- **New: DRM digital radio.** Pick **DRM** under **Digital** and tune to a DRM station on long, medium or short wave, with the VFO in the middle of its block. The DRM panel shows the name of the station, its texts, the language and the signal quality. Both sound formats, AAC and xHE-AAC, are supported.
- **DRM sound needs one install.** AAC is covered by patents, so the decoder library is not included. Click **Install the AAC codec...** in the DRM panel, or **Help > AAC for DRM Radio...**, and follow the two steps. It takes one or two minutes, and the sound then turns on by itself.
- **Good to know about DRM:** a weak station often shows its name but plays only part of the time. One receiver can decode DRM at a time.
- **Digital mode buttons in two groups.** **Digital** now shows two rows of larger text instead of three crowded ones, with an **HF - V/U** slide switch under it, like on a real radio. The group follows the frequency: below 30 MHz **HF**, from 30 MHz **V/U**. You can also switch by hand. **SSTV** is in both groups.
- **New: aircraft in 3D.** Click **3D** in the title row of the ADS-B window. The view flies from space down to your station and shows the aircraft at their height, with a line to the ground and their tracks. Drag to move, drag with the right mouse button (or **Shift**) to rotate and tilt, and use the mouse wheel to zoom. The aircraft you click also gets a curtain below its track. Heights are drawn 3 times higher than real, so that differences are easy to see; the **↕** button changes this to 1 or 10 times.
- **New: aircraft live in Google Earth.** **Google Earth > Open live in Google Earth** shows the aircraft in 3D at their real height, updated every 2 seconds. It needs the free program Google Earth Pro on the same computer.
- **New: aircraft live at earth.google.com.** **Google Earth > Live on the web** saves a small file that you open on the website of Google Earth, in Chrome or Edge on the same computer. The website then asks for the aircraft every 5 seconds, and nothing has to be installed. The position of your station is not in it.
- **New: save aircraft as a KML file.** **Google Earth > Save KML file** saves all aircraft with their tracks, for Google Earth and other map programs. The file also has the position of your station.
- **Longer aircraft tracks.** They now show the last 10 minutes instead of less than one minute, with the height of each point.
- **More room for the map.** **List** hides the aircraft list, in the radar and in the 3D view.
- **Fixed: buttons of the ADS-B window could be cut off in a narrow window.** They now go to a second row.
- **Fixed: FT8 messages of DXpeditions were missing.** In Fox and Hound mode a DXpedition often answers two stations in one message, such as `K1ABC RR73; W9XYZ <KH1/KH7Z> -08`. The built-in decoder received these messages but did not show them. Now they are in the lists, on the Live Contact Map and in GridTracker. With WSJT-X installed and **Engine: Auto** they were shown before too. **SuperFox**, the newer DXpedition signal, is still not decoded; it is on the list of future ideas.
- **Fixed: contest messages in FT8 / FT4 were missing.** The built-in decoder now also shows the messages of ARRL Field Day, ARRL RTTY Roundup and EU VHF contests, for example `TU; W9XYZ K1ABC R 579 MA`. They also appear on the Live Contact Map and, if you switched them on, in the reports to PSK Reporter.
- **Improved: the FT8 / FT4 cycle bar glides.** The green bar that counts the 15 seconds (FT4: 7.5) moves smoothly instead of in small steps.
- **New: FT8 / FT4 with a wrong PC clock.** When the clock of the PC is off by 0.3 seconds or more, the FT8 / FT4 panel tells you and corrects its own time, so decoding goes on. The clock of the PC itself is not changed. The new **Sync** button next to the time server address in the panel settings checks the time at once. In a small window the panel now scrolls when its settings are open, instead of covering the audio display.
- **New: resize the FT8 / FT4 panel at its top border.** Drag the line between the waterfall and the panel up or down. Double-click it for the default size. The small handle below the lists is gone.
- **Fixed: the bottom row of the FT8 / FT4 panel moved.** The green bar and the texts now keep their place when the state changes between **Receiving** and **Decoding**.
- **Fixed (Linux): the update notice offered the Windows installer.** **Settings > About** now offers the files for your system: the `.deb` (Ubuntu, Debian, Mint) and the AppImage (other distributions) on Linux, the installer on Windows. On other systems the button opens the download page. Versions up to v0.2.110-alpha still show the Windows file on Linux, so download this version once from the [Releases page](https://github.com/luisnjusa/SDRME_SDR-Releases/releases).
- **Changed: Donate opens a small window first.** It has a short text and a **Donate with PayPal** button; **Maybe later** closes it. It opens only when you click **Donate** in the top bar or in **Settings > About**, or **Help > Support / Donate...** in the desktop app, never by itself. Donations stay voluntary: they are not a purchase or a licence fee.

## v0.2.110-alpha (2026-12-29) — Live Contact Map, Window Position, Map Choice & What's New

- **New: Live Contact Map for FT8 / FT4.** Click **Map** in the FT8 / FT4 panel to see the stations you receive and who calls whom, live, on a flat world map or a **Globe** with real NASA pictures, day and night side and city lights. Lines move from the sender to the receiver, and a ring shows a station that calls CQ. The band, mode and frequency are shown on the map, and another band or mode clears it. Point at a station for its country, grid, distance and last message. It works without internet, and GridTracker still gets all data.
- **The desktop app opens where you left it.** The main window comes back with the same size, on the same place and monitor, and maximised if it was (public issue 19, Windows and Linux). If that monitor is no longer connected, the window opens on the main one. The first start is maximised, as before.
- **Panel windows come back too.** A window made with **Pop out** that is open when you close the app opens again at the same place, on the same monitor. If that monitor is no longer connected, it opens on the main one. A window that you open yourself still opens over the app. In Chrome or Edge, click **Allow** when the browser asks if the page may manage windows on all your displays.
- **New: What's new after an upgrade.** At the first start of a new version the app lists every version since the one you had, with a short summary of each. **Details** shows the full text. Open it again with **Settings > About > What's new** or, in the desktop app, **Help > What's New**.
- **Fixed: panel windows covered the Important Notice at the start.** They now open after you close it.
- **Choose the background map** of the ADS-B radar and the HFDL map with the list in their title row: **Dark**, **Streets** (both OpenStreetMap), **Terrain** (OpenTopoMap) or **Satellite** (NASA, made for large areas). Both maps use the same choice, and it is remembered.
- **Own map.** Pick **Own map...** and enter the tile address of another map service or of a server in your own network. Google Maps is not in the list, because Google allows its maps only with a personal key and a billing account.
- **Fixed: "API KEY REQUIRED" on the maps.** Since 25 September 2026 the map service used until now (CARTO) shows only this text without a personal key. The standard map is now a dark OpenStreetMap, which needs none.
- **Licences:** **Settings > Licences** lists OpenStreetMap, OpenTopoMap and NASA GIBS. The credit of the chosen map is always shown on it.

## v0.2.109-alpha (2026-12-29) — TETRA Follow Calls Fix

- **TETRA: no more jumps to random frequencies.** On an encrypted TETRA network, **Follow calls** could retune the radio to a frequency that has nothing to do with the network, again and again (public issue 18, Windows and Linux). An encrypted call also hides which channel it uses, and the app read those hidden bits as a frequency. Now it stays on your frequency and shows the call as encrypted. Calls that are not encrypted are still followed.
- **Extra checks before following a TETRA call.** The network's main carrier must be known, the new frequency must lie within 20 MHz of it, and calls handed to another cell are not followed.
- **The Follow calls switch is remembered.** Before, it was on again at every start. Frequencies visited by Follow calls no longer fill the frequency history.

## v0.2.108-alpha (2026-12-29) — KiwiSDR Web Receivers, DSC Ship Lookup, Voice Volume & Linux Fixes

- **New: KiwiSDR web receivers as a signal source.** Listen to HF (usually 0 to 30 MHz) through receivers that other people share on the internet, without a radio of your own. Set **Hardware** to **KiwiSDR (public web receivers)**, pick one from the drop-down and click **Connect**. The list has a search box and favourites, and shows how many channels are free. It loads by itself when you open it, from the public data file of the map of public KiwiSDRs. Receivers behind the proxy of kiwisdr.com are left out, because that proxy does not accept apps.
- **Map of the receivers.** **MAP** next to the drop-down opens a window that shows the KiwiSDRs on a world map: green has free channels, amber is full, grey cannot be used. Zoom, search, click a dot and click **Connect**. The window closes when the receiver is connected. If the connection fails, a message says why and you can choose another one on the map. The app draws the map itself, so no map website is contacted. Receivers whose owner gave no position are only in the drop-down.
- **The owner's limits are kept.** Bands that a KiwiSDR does not cover are switched off. When a connection ends (all channels in use, time limit, programs not allowed, switched off), a message says why and offers **Choose another Kiwi**. The app never reconnects by itself. The owner sees your IP address and the frequency you listen to.
- **What fits:** the I/Q of a KiwiSDR is about 12 kHz wide, enough for AM, SSB, CW and narrow HF data modes, not for WFM, HD Radio or extra receivers. Spot reports pause, because the signal was not heard at your station. If your last frequency is outside the range of the KiwiSDR, the app starts on 10 MHz in AM.
- **Licences:** **Settings > Licences** lists the KiwiSDR projects that were used as references. No code of theirs is in the app, and the receiver list is not shipped with it.
- **The signal source is shown in the top bar.** It is always in view: which radio, network radio, KiwiSDR or I/Q file is in use, and whether it is live, connecting, failed or off. The box has a fixed width, so nothing moves when the text changes. The address of a network radio is not shown there, so it does not end up in screenshots.
- **Fixed: Network SDR failed when the address had a port or a prefix.** `192.168.1.50:1234`, `rtl_tcp://...` and `sdr://...` now work as typed. Before, they failed with every kind of server.
- **Changed: the `ws://` box next to Connect moved to "Advanced: bridge address".** It looked like the place for the address of an `rtl_tcp` or SpyServer server, but that goes under **Hardware > Network SDR**. If something else is typed in it, the message now says so and one click restores it.
- **Fixed (Linux): a crash could block the next connection.** The bridge kept running without the app and held the network server and port 8765. It now ends with the app. If another program uses that port, a message says so instead of connecting to the wrong one.
- **Improved: Network SDR messages.** The first step fits the reason, for example a server started without `-a 0.0.0.0`, a name that is not found, or another kind of server at that address.
- **Supported computers are now listed clearly** in the User Guide (Help) and the README: 64-bit Windows 10 / 11, and 64-bit Intel / AMD Linux (Ubuntu 22.04, Debian 12, Mint 21 or newer), with nearly any processor since about 2006. Windows 7 / 8, 32-bit systems and ARM Linux such as a Raspberry Pi are not supported. **Nothing gets slower on a new PC:** the app still uses the fast instructions of a modern processor.
- **Fixed (Linux): no connection at all on PCs with an older processor.** The bridge stopped at once, with "Bridge exited before opening port 8765" or "Illegal instruction", for every radio and network server. The number library numpy in the app needed instructions (SSE4.2, POPCNT) that processors from before about 2009 do not have. The app now contains the last numpy version without that limit, and every build is checked for it. On such a PC choose a small bandwidth: 2 MHz may be too much for it. The Windows installer gets the same version.
- **Fixed: two connection attempts at once stopped each other.** When a second connection started while the first was still waiting for an answer, each stopped the other and both failed with "Bridge exited before opening port 8765". The newer one now wins. If the bridge really crashes or hangs, the message and **Settings > Technical Log** say so, with the place where it happened.
- **New: `rtl_tcp=192.168.1.50:1234` works in the Network SDR address box.** That is the text `rtl_tcp` prints when it starts.
- **Linux: External Codecs Setup does everything with buttons.** Step 1 installs the free build tools in a terminal window (Ubuntu, Debian, Mint; also Fedora, openSUSE and Arch, not tested there). Then **Build AMBE+2**, **Build HD Radio** and **Build TETRA** each open a window that shows what happens. If no terminal program is found, the app shows the one command to run.
- **Fixed (Linux): HD Radio could not be built.** The list of packages the app gave was not enough. The build is also shorter now: under a minute on a fast PC.
- **Fixed (Linux): Help > Install TETRA codec, External AMBE+2 Vocoder and External HD Radio** open External Codecs Setup. Before, they gave instructions for Windows and built without a window.
- **Fixed: External Codecs Setup kept showing "Building" after the build had finished** when a radio was connected.
- **Fixed: a build that cannot start says why.** The app waited without a message before.
- **Fixed: weak voice on P25 Phase 2, DMR, YSF (DN, V/D Mode 1) and NXDN.** Since v0.2.103-alpha these modes use the external AMBE+2 library, and the bridge passed its sound on about 17 dB too low. The automatic voice level made up for only part of it, so speech was typically 4 to 9 dB weaker, and quiet speech up to 12 dB. The bridge now uses the level the library is designed for. With a recorded P25 Phase 2 call the volume is within 0.5 dB of the old built-in decoder. No codec rebuild is needed. P25 Phase 1, D-Star and YSF VW were not affected.
- **Fixed: a near-silent moment could turn the voice down.** The bridge sometimes played an almost silent 20 ms piece at full volume (14 times in 41 seconds of that recording), a click that also made the automatic level lower the speech after it.
- **New: ship details and photo in the DSC log.** Click a ship number to see its name, type, flag, size, IMO number and call sign, with a photo and its credit, when Wikidata has them. Not every ship is listed there. **VesselFinder** opens the ship's page in your browser. **MarineTraffic** does too when the ship's IMO number is known; otherwise the button copies the ship number and opens the map, and you paste it in the search box there. It needs internet; nothing is sent until you click.
- **Fixed: DSC showed wrong ship numbers and failed good calls.** Every number in a DSC call is sent twice. The decoder looked for the second copy in the wrong place, so a "repair" could put in a number from elsewhere in the call (ship `352002373` became `022002373`) and the check (ECC) failed. It now follows ITU-R M.493 and combines both copies. In generated calls with fading and noise (10 dB, slow fades) it reads 60 of 60 calls; before it read 18. **Identify signal** uses the same decoder.
- **Improved: DSC entries.** Digits lost in both copies show as `~~` and the rest of the number stays visible, instead of **Unknown**; `TC1 undefined` is gone. Each entry has the UTC time, and distress, relay, position and frequency details when the call carries them.
- **Fixed: DSC names.** The names of US Coast Guard stations (Point Reyes, Kodiak and Guam were mixed up) and of the **Payphone** and **Fax/Data** call types are corrected, and the country list is complete.

## v0.2.107-alpha (2026-12-28) — NAVTEX Decoding Fixed, Codecs Load by Themselves & Analog Band Buttons

- **Improved: a newly built codec turns on by itself.** When **TETRA**, **AMBE+2** or **HD Radio** finishes building, the running bridge loads it within a few seconds and the radio stays connected. TETRA needed **Disconnect** and **Connect** before. It also works when you close **External Codecs Setup** during the build, start the build from the desktop **Help** menu, or copy a finished library into the codec folder.
- **Improved: the "not installed" banner clears without a radio.** When you return to the app after a build, it checks the codec folders again.
- **Changed: Band buttons open an analog mode.** A band no longer comes back in a digital mode (NAVTEX, WEFAX, ALE, DMR and so on) that was used there before. It opens on the last analog frequency and mode you used there, or on the band's default.
- **Improved: frequencies picked in a list are centered.** Picking a frequency for **NAVTEX**, **DSC**, **ALE**, **HFDL**, **SSTV** or **WEFAX** now puts it in the middle of the spectrum and waterfall. Before, the display stayed where it was when the frequency was already on screen.
- **Fixed: NAVTEX did not decode real transmissions.** The decoder looked for the wrong sync word and for the repeated character in the wrong place, so real bulletins came out as letters such as `S` and `*`. It now follows ITU-R M.625: it locks in about a second in either polarity, also in the middle of a bulletin, and repairs short fades with the second copy of each character. Between messages it shows **SYNC** and prints nothing. **Identify signal** uses the same decoder.
- **Fixed: the Tune box moved when HUNT / SYNC changed.** In the NAVTEX, DSC, 2G ALE and HFDL logs the **Tune** box is now right after the title, and the status comes after it.
- **Fixed: wrong NAVTEX times in the maritime schedule file (issue #16).** In `docs/maritime-dsc-navtex-schedule.csv`, Boston now starts at 00:50, New Orleans at 01:00 and San Francisco at 00:20 UTC, then every four hours, as listed by the US National Weather Service. If you imported the old file, **Merge** alone keeps its wrong times: in **SW Schedule**, download the EiBi schedule again, then import the new file and choose **Merge**.

## v0.2.106-alpha (2026-12-28) — External Codecs Setup Fixes & Compact Spectrum Rail

- **Fixed: Electron JavaScript error when clicking Open folder / Select DLL in External Codecs Setup.** The desktop app now wires Electron's native `shell.openPath()` and `dialog.showOpenDialog()` directly into the local server instead of spawning `explorer` or `powershell.exe` without an error handler (which could raise an uncaught *"A JavaScript error occurred in the main process"* dialog on Windows 11). All remaining background `spawn()` helpers also resolve full `%SystemRoot%` paths and attach `.on('error')` listeners, and any pick/open error is shown cleanly inside the modal.
- **Fixed: Missing "Check again" label on Windows & improved compiler / WinGet detection.** The Step 1 **Check again** button now always shows its text label on Windows (AMBE+2, HD Radio, and TETRA tabs) and reports a helpful message if clicked while no compiler is found. Added a **Browse…** button to pick `gcc.exe` manually, direct `%LOCALAPPDATA%\Microsoft\WindowsApps\winget.exe` detection on Windows 10/11, and automatic detection of double-nested WinLibs extractions (`C:\mingw64\mingw64\bin\gcc.exe`, `C:\winlibs\bin\gcc.exe`, and `Downloads`/`Desktop` extractions).
- **Improved: Visible codec folder path & Copy path button.** The exact folder path (`%LOCALAPPDATA%\SDRME_SDR\ambe2_codec\bin` / `nrsc5`) is now shown right next to **Select DLL…** and **Open folder** with a one-click **Copy path** button so users who already have a 64-bit `libmbe.dll` or `libnrsc5.dll` know immediately where to place it.
- **Fixed: Bottom-right spectrum controls clipped on shorter or scaled displays.** Lowered `VerticalSlider`'s minimum track height and tightened the right-edge **Auto / Zoom / Floor / Range** rail spacing (`min-h-0`, `overflow-hidden`, `shrink-0` labels/readouts) so the entire spectrum control rail fits cleanly on 1366×768 and 150%-scaled Windows 11 laptop screens.

## v0.2.105-alpha (2026-12-27) — Small-Screen First-Run Modal Fix & AppImageHub Polish

- **Fixed: First-run External Codecs & Licensing notice clipped on shorter screens.** Made `Ambe2NoticeModal` flex-constrained to `max-h-[92vh]` with a scrollable body and fixed (`shrink-0`) header & footer so the title, close `X` button, *Do not show this again* checkbox, and **Continue** button are always visible on 720p/768p laptops and scaled displays.
- **Improved: AppImageHub-compliant Linux AppImage filename.** Dropped redundant `-linux-` from the AppImage filename (`SDRME_SDR-0.2.105-alpha-x86_64.AppImage`).

## v0.2.104-alpha (2026-12-27) — Windows Antivirus-Friendly Packaging & Portable Zip

- **Changed (Windows): Official PSF-signed Python 3.12 Embeddable runtime replaces PyInstaller.** `desktop/build_bridge.py` now bundles the official `python-3.12.10-embed-amd64.zip` runtime (digitally signed by the Python Software Foundation) with `numpy`, `websockets`, `pyserial`, and the bridge scripts/DLLs directly — removing the unsigned PyInstaller bootloader that commonly triggers Windows Defender / Edge `"Virus detected"` false positives. Linux/macOS continue using PyInstaller.
- **New (Windows): Portable `.zip` package alongside the `.exe` installer.** Every Windows build now also publishes `SDRME_SDR-0.2.104-alpha-win-x64-portable.zip` (unzip and run, no installer required) with matching `.sha256` checksum.
- **Improved: Lower NSIS packing entropy & Windows metadata.** Switched `electron-builder` compression to `normal` (less aggressive packing than max LZMA) and added Windows `legalTrademarks` metadata. Zero change to end-user setup or saved settings.

## v0.2.103-alpha (2026-12-27) — Licensing Compliance, Clean-Room HFDL & External Codecs (AMBE+2, HD Radio)

- **Changed (Breaking for AMBE+2 voice): Built-in AMBE+2 (`3600x2450`) voice decoding removed.** Due to DVSI US patent **US 8,359,197 B2** (listed as active in the US until **20 May 2028**), SDRME_SDR no longer ships AMBE+2 decoding code or tables. All **DMR, YSF, NXDN, and P25 Phase 2** sync, Color Code, Timeslot, Talkgroup, Source ID, Callsign, RAN, and trunk following continue working built-in, as do **P25 Phase 1 (IMBE)**, **D-Star (original AMBE)**, **YSF VW (IMBE)**, **M17 (Codec 2)**, and **FreeDV (Codec 2 / RADE)** voice.
- **Changed (Breaking for bundled HD Radio): Precompiled `libnrsc5` removed and moved to external user-supplied model.** Because HD Radio and the HDC codec belong to Xperi (`nrsc5` decodes HDC without an Xperi licence), SDRME_SDR no longer commits or bundles `libnrsc5.dll` / `libnrsc5.so`. The pure-Python ctypes wrapper (`bridge/nrsc5/nrsc5.py`) and build script (`bridge/nrsc5/build_nrsc5.sh`) remain so users can supply their own compiled `libnrsc5` library with live reload via **Select libnrsc5 DLL…** / **Open folder** in the `WFM` / `AM` HD Radio panel or **Help > External HD Radio (nrsc5)...**.
- **New: External user-supplied AMBE+2 vocoder loader (`mbelib` / `mbelib-neo`).** If permitted by patent law in your jurisdiction, load your own compiled `libmbe.dll` / `libmbe.so` over the local bridge (`bridge/ambe2_codec.py`), build it locally via **Help > External AMBE+2 Vocoder...** (`bridge/ambe2_codec/build_ambe2_codec.py`), or click **Select mbelib DLL…** / **Open folder** directly in the `DMR`, `YSF`, `NXDN`, or `P25` panels (Raw discriminator audio remains available).
- **New: First-run upgrade & licensing notice modal.** Appears on startup with a **Do not show this again** checkbox explaining the AMBE+2 and HD Radio (`libnrsc5`) changes, what continues working built-in, and one-click actions for **Select mbelib DLL…** and **View Licences**.
- **Improved: Larger, easier-to-read fonts & honest setup timing.** Enlarged typography across the first-run notice modal, the **External Codecs Setup** wizard, and **Settings > Help** (default bumped to `15px` with a saved **`A−` / `A+`** text-size control up to `22px`), and updated all HD Radio (`libnrsc5`) setup messages and terminal banners to clearly tell users how long first-time builds take and to be patient until the window prints `Done!`.
- **Fixed: False "Build failed" after HD Radio (`libnrsc5`) succeeded, and much faster Windows MSYS2 build.** Fixed a bug in `POST /api/nrsc5/build` where piping the build script into `bash -s` left stdin at EOF, causing the trailing `read -r -p "Press Enter to close..."` to exit `1` and trigger the `ERR` trap right after `[nrsc5] Done! Installed to: ...` (fixed across MSYS2, WSL, and native Linux/macOS by writing the script to `/tmp/sdrme-build-nrsc5.sh`). Also switched the Windows MSYS2 build from `MINGW64` compiling FFTW/libusb from source to `UCRT64` using prebuilt static `libfftw3f.a` and `libusb-1.0.a` (still statically linked into a self-contained `libnrsc5.dll` with only Windows system DLL dependencies), cutting first-time builds from ~15–25 minutes down to ~3–6 minutes. Also fixed a reload bug where enabling HD Radio before installing `libnrsc5` was dropped by the bridge — decoding now starts automatically as soon as `libnrsc5` finishes building and reloads (no manual Off→On toggle needed).
- **Improved: External Codecs Setup wizard polish (Windows, Linux & macOS).** Added friendly compiler labels with wrapped non-clipping paths, disabled **Build AMBE+2** / **Build TETRA** until Step 1 (C compiler) is ready (with `"Complete Step 1 above first."`), added graceful non-WinGet download links (`winlibs.com` / `msys2.org`) and a PowerShell `winget` check, added inline copyable Linux/macOS compiler setup commands with a **Check again** button, updated the HD Radio Advanced manual hint to `UCRT64`, highlighted TETRA Step 3 once built on disk, and unified visible terminal launching on Linux/macOS across all three codec builders (`AMBE+2`, `HD Radio`, and `TETRA`).
- **New: Prominent missing-codec banners & guided 1-click External Codecs Setup wizard.** Selecting **DMR / YSF / NXDN / P25** (without external `mbelib`), **TETRA** (without user-built ETSI codec), or **WFM / AM HD Radio** (without external `libnrsc5`) now displays a clear amber/rose status bar right under the frequency display (even when the left panel is collapsed) with a **Setup / Install…** button opening the tabbed **External Codecs Setup** wizard (`AMBE+2`, `HD Radio (libnrsc5)`, `TETRA (ETSI)`). On Windows it prefers **MSYS2** (`POST /api/codecs/install-msys2`, no WSL, no reboot, no Linux password; WSL stays as an automatic fallback if already installed) and auto-detects WinLibs/MSYS2 compilers with `-static-libgcc`; on Linux it opens a visible terminal and checks missing build packages clearly. Includes 1-click builders for all three codecs (`POST /api/ambe2/build`, `POST /api/nrsc5/build`, `POST /api/tetra/build`), auto-polling & bridge hot-reload, and collapsed **Advanced** CLI commands. Also accessible from **Settings > Licences** and the first-run notice modal, and documented together in **Settings > Help** (`docs/USER_GUIDE.md`).
- **Changed: Switched ADS-B & HFDL basemaps from Esri ArcGIS Online to CARTO Dark Matter.** Removes the ArcGIS Online Terms of Use dependency and uses single-layer `basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png` with `© OpenStreetMap contributors © CARTO` attribution (free for non-commercial use; OpenStreetMap ODbL).
- **Improved: Clean-room ARINC 635 HFDL physical layer.** Replaced the HFDL matched filter and K=7 Viterbi decoder with clean-room textbook ARINC 635 implementations (closed-form RRC matched filter + 64-state K=7 soft-decision Viterbi with zero-terminated traceback). `dumphfdl` (GPL-3.0) and `liquid-dsp` (MIT) are listed as references only with no code copied.
- **Improved: Package metadata, notices & exact LGPL source URL.** Added `LICENSE-APP.txt` (private-source free-for-personal-use app terms, distinct from the GPL-3.0-or-later bridge `LICENSE`), linked it in **Settings > Licences** (`App Licence` / `Bridge Licence (GPL-3.0)`), set `"license": "SEE LICENSE IN THIRD_PARTY_NOTICES.md"` in `package.json` and `desktop/stage.mjs`, shipped both `LICENSE-BRIDGE-GPL-3.0.txt` and `LICENSE-APP.txt` in `desktop/electron-builder.yml`, corrected the `@breezystack/lamejs 1.2.7` LGPL-3.0 source URL to `https://github.com/shijinyu/lamejs`, added bundled desktop server npm notices (`licenses/npm-server-notices.txt`), added online data-service disclosures (`ADSBdb`, `HexDB`, `adsb.lol`, `retlector.eu`, opt-in `PSK Reporter` / `WSPRnet`), recorded the fetched RTL-SDR Blog release tag in `RELEASE_TAG.txt` for GPL-2.0 traceability, updated `bridge/nrsc5/README.md` (and removed obsolete `nrsc5-library.yml`), removed unused npm deps (`@google/genai`, `motion`) and the AMBE+2 demo bit-packing formula in `buildDemoAmbeD`, and added `US 5,701,390` (expired Feb 2015) to patent notes.
- **Clarified: Bridge vs. app licence split & voluntary donations.** Updated `Settings > Licences`, `Settings > About`, `THIRD_PARTY_NOTICES.md`, desktop About dialog, `README.md`, and `docs/USER_GUIDE.md` to state consistently that the **SDRME_SDR Hardware Bridge** is free software under **GPL-3.0-or-later** (source published on `SDRME_SDR-Releases`) while the **SDRMe Spectrum app** is a separate program provided free for personal use with its source kept private (no third-party GPL code), and noted that optional PayPal donations are voluntary hobby support only.

## v0.2.102-alpha (2026-12-26) — 2G ALE, HFDL Global Map & Flight Lookup, Tabbed Band Plan Editor, CTCSS Tone Scan & HF Signal ID

- **New: HFDL (ARINC 635) HF aircraft data-link decoder, Global Map, Google Earth KML export & Flight Lookup.** Select **Digital > HFDL** to decode 1800 Bd BPSK / PSK4 / PSK8 bursts (verified on live off-air traffic with coherent A1 frequency/phase acquisition, `libfec`-compatible K=7 Viterbi, `liquid-dsp` 15-bit descrambler, linear-phase FIR anti-aliasing, and ARINC 618 ACARS STX/ETX parsing). Includes an interactive Esri Dark Gray global map with all 16 ARINC ground stations, clickable station frequency pills, a popup **Tune** frequency dropdown, live `SYNC`/`HUNTING` badge, **Export KML** (Google Earth KML 2.2), and the same clickable **public flight lookup card** as ADS-B (photo, ICAO hex, registration, aircraft model, operator, GPS-verified route, and `ADS-Bx` / `FlightAware` links — resolves by ICAO, tail registration, or callsign).
- **New: 2G ALE (MIL-STD-188-141A) HF decoder.** Select **Digital > ALE** to decode 125 Bd 8-FSK links with Golay `(24,12,8)` FEC (`TO`, `TIS`, `TWAS`, `TWS`, `CMD`, and `AMD` text) into the shared Message Log, complete with quick-tune frequency presets.
- **Expanded HF Signal Identifier.** **Identify signal** now detects **Link-11** (CLEW/SLEW), **STANAG 4285** (`106.67 ms` frame fingerprint), **HFDL**, **2G ALE**, **WEFAX** (including weak mostly-white charts), **CODAR**, **OTHR**, and **HF FSK** (SITOR/NAVTEX/RTTY) with one-click **Switch**.
- **New: Tabbed Frequency Manager (Memory Bank Editor & Band Plan Editor) + CSV Import (issue #14).** Saved memories and the editable Band Plan now live in separate tabs so large memory lists never push Band Plan out of view. Includes live **spectrum band-highlight overlays**, **RadioReference** and **RepeaterBook** CSV import, and fixes a React hook-order crash when opening the Frequency Manager.
- **New: NFM CTCSS / PL Tone Scanner (issue #17).** Automatically detects and displays sub-audible CTCSS / PL repeater tones in real time on VHF/UHF amateur and GMRS NFM channels.
- **Improved: Floating Non-Modal Palette Editor.** Clicking **Edit** now opens a floating side-by-side window with no dimmed backdrop so you can preview changes live on the spectrum and waterfall, and gradient position stops can now slide freely past neighboring stops.
- **Improved: ADS-B 1090 MHz Auto-Tune & RF Front-End Optimization.** Selecting **Digital > ADS-B** now automatically tunes to `1090.000 MHz` at 2.0 MSPS Zero-IF and runs LNA / RF gain optimization for the best reception.
- **Fix: HD Radio Pre-WNB I/Q Tap.** The bridge now taps raw I/Q ahead of the Wideband Noise Blanker so leaving WNB enabled can never degrade AM or FM HD Radio BER.
- **UI & Naming Polish:** Pinned **Expand All / Collapse All** as a sticky header at the top of the left panel; aligned both Analog and Digital mode keycap grids to 4 columns with zero horizontal clipping; and standardized the `SDRME_` filename prefix across all recordings, exports, and generated files.

## v0.2.101-alpha (2026-12-26) — ADS-B 1090 MHz Radar, AM/MW HD Radio, SSTV & Maritime Presets

- **New: built-in ADS-B 1090 MHz aircraft radar & Mode S decoder.** Select **ADS-B** under **Digital** to decode 1090 MHz Mode S / Extended Squitter transponders live at 2.0 MSPS (supported on SDRplay and RTL-SDR). Opens an interactive radar window with an Esri Dark Gray map, range rings, custom aircraft retention (**2m / 10m / 30m / 1h / Custom**), and a clickable flight info card showing aircraft registration, operator, photo, GPS-verified route, and links to ADS-B Exchange and FlightAware.
- **New: AM / Medium Wave HD Radio (NRSC-5 IBOC AM).** Tuning an AM broadcast station with HD Radio sidebands now activates **HD AM CH** buttons (`HD1`–`HD4`) via the bundled `nrsc5` decoder, with **BER** telemetry in the HD status strip and automatic fallback to analog AM on marginal signals so reception stays smooth instead of choppy.
- **New: 6.25 kHz and 8.33 kHz tuning steps** added to the VFO **STEP** bar for PMR446, dPMR, and 8.33 kHz airband channel spacing (fixes issue #15).
- **New: passband preset grids for NFM and WFM.** NFM now offers quick 3×2 passband buttons (`6.25, 8.33, 10, 12.5, 15, 25 kHz`) and WFM offers `100, 120, 150, 192, 220, 240 kHz`.
- **Improved: SSTV sender ID and auto-save defaults.** Auto-save and picture footer are now enabled by default, saved PNG filenames include the detected sender callsign (and automatically rename if the callsign is decoded after the picture completes), and CW/FSK sender IDs sent *before* the VIS start tone or on weak/off-frequency signals are now captured.
- **New: NAVTEX, DSC, and expanded WEFAX frequency preset dropdowns.** Added quick-tune frequency preset selectors for **NAVTEX** (including `8424 kHz` Olympia Radio / SVO) and **DSC** in both the mode control panel and the message log header, plus additional **WEFAX** stations (Sydney NS VCO, Athens SVJ4, and Rome IMB).

## v0.2.100-alpha (2026-12-24) — Cleaner Audio: Pulse Blanker, Equalizer and Noise Reduction Without Bubbling

- **Fixed: the update notice could come late.** The app kept its last answer for an hour, also after a restart. It now asks again at every start (at most once in 5 minutes) and every hour while it runs. **Settings > About > Check for Updates** always asks at once.
- **Improved: noise reduction without the bubbling sound.** The background is now an even, quiet hiss at every strength. Weak voices come through a little clearer. It adds 10 ms of delay.
- **Fixed: DeepFilter 3 made the volume jump up and down.** The background is now a quiet, even hiss instead of switching between silence and noise. **Voice Lift** moves slowly and holds between words, also with the Smart filter.
- **Fixed: the S-Meter moved when the volume went above 0 dB.** It now stays in place. It is a little narrower to make room for the volume and equalizer buttons.
- **New: Pulse Blanker against comb noise.** Power supplies and power lines can put evenly spaced lines over a whole band. **Pulse Blanker** in the Noise Filter section takes out the pulses behind them, also next to strong stations, where the other blankers miss them. It works with every radio and with I/Q WAV recordings. The spectrum still shows the lines. It is off by default.
- **New: audio equalizer.** Click **EQ** under the mute button. It opens in its own window with **Flat**, **High-pass**, **Low-pass** and **Custom** (10 bands, remembered) and an **Enable** box. It changes what you hear, not what the decoders and MP3 recordings get.
- **Changed: NR On / Off turns off the whole Noise Filter section.** Off now also switches off the neural voice filter, all noise blankers, Auto Notch and I/Q Notch. On turns on noise reduction alone. The **N** key does the same.

## v0.2.99-alpha (2026-12-23) — FreeDV Decodes the New RADE V2 Stations

- **Fixed: FreeDV on Auto stayed silent on new stations.** FreeDV 3.0 transmits only **RADE V2**, and Auto did not listen for it. Auto now listens for RADE V2, RADE V1, 700D, 700E and 1600.
- **New: callsigns from RADE V2.** They appear in **Heard** about 5 to 10 seconds into an over, later on weak signals. Long callsigns such as VE3/W1AW/MM take longer.
- **FreeDV RADE goes first**: the older modes could lock on a RADE signal for a few seconds. A RADE decoder in sync now always wins.
- **FreeDV tested** with generated signals and with recordings of a live RADE V2 station.
- **Licence notices corrected.** They linked to a page that users cannot open. They now say where to get the source code of the GPL and LGPL parts, such as the HD Radio decoder and the RTL-SDR driver.
- **The bridge's source code is public.** The program that connects the app to your radio is now on [GitHub](https://github.com/luisnjusa/SDRME_SDR-Releases/tree/main/bridge), with its build steps. **Settings > Licences** has a button for it. The rest of the app's source code is not published yet.

## v0.2.98-alpha (2026-12-23) — Panels on Other Monitors, Airspy, Upconverter Offset, SSTV Sender ID and Fading, No More Start Button

### Display

- **New: panels on other monitors.** Click **Pop out** to open a panel in its own window and drag it to any monitor. It works for decoded text, Voice Transcription and FT8 / FT4. **Back** returns the panel. A window always opens over the app and keeps its size. It replaces **Detach** and has the same controls. A slider makes it see-through: the live spectrum shows behind the panel, slightly blurred.
- **Changed: SSTV and WEFAX pictures open in a real window by themselves.** It appears on top of the app. Drag it to any monitor. If it is closed or behind the app, click **SSTV** or **WEFAX** again.
- **Changed: Frequency Manager and SW Schedule open in a real window too.** Click the button again to bring the window to the front. Close it with its **X**.
- **New: resizable left panel.** Drag its right edge. Double-click it for the default width.
- **Network SDR in the Hardware list shows the last address and port**, so you can pick it again after the server was switched off.
- **Fixed: a band button could switch to SSTV by itself.** A band remembered SSTV or WEFAX after one short use. It now keeps the mode from before, and old entries are removed.
- **Fixed: the text under the S-meter moved.** S level, dBFS, SNR and squelch now stay in place.
- **New: resize the spectrum and waterfall.** Drag the line between them. Double-click it for the default size. The size is remembered. (Idea from podpadstudios, issue #7.)

### Reception and SSTV

- **Changed: reception starts by itself.** The **START RX / STOP RX** button is gone. Sound starts when the radio connects and stops with **Disconnect**. Use **Mute** (M) for silence.
- **Fixed: SSTV pictures no longer stop when the signal fades.** A fade could end the picture and start a second one from the middle. Now a picture that began with its start signal runs to its full length, and goes on in the right place when the signal comes back. The faded part shows as noise.
- **Fixed: noise strip** at the bottom of pictures that were cut short.
- **New: SSTV sender ID.** After a picture the app reads the station's CW ID (Morse) or FSK ID and shows it as **Sender**. You can also type it.
- **New: footer on saved SSTV pictures**: time - frequency - mode - sender ID. It can be switched off under **Setup**.
- **Changed: one Tune list for SSTV**, with HF, VHF and UHF frequencies (27.700 USB on 11 m is new) and then the satellites. **Other satellite** takes a name or a NORAD ID.
- **Changed: Auto Doppler and Location work only when a satellite is selected.** The location can be a grid, a major city or GPS coordinates, and is remembered.
- **Tested** with generated signals only, fades of up to 45 s included; not yet off the air.

### Airspy receivers

- **New: Airspy HF+, HF+ Discovery, R2 and Mini on USB**, on Windows and Linux. The libraries are included. Pick the radio under **Signal Source > SDR Live > Hardware**. The bandwidth list comes from the radio.
  - HF+: AGC with low / high threshold, attenuator, preamp. R2 / Mini: gain 0 to 21 for linearity or sensitivity, Bias-T.
  - **SpyVerter** on an R2 / Mini: switch **Upconverter offset** on, click **SpyVerter**, and switch **Bias-T** on.
- **Fixed: SpyServer** offered bandwidths the server does not have, and could set the wrong gain step. The bandwidth list now comes from the server.
- **Fixed: noise skirts beside strong signals** on narrow bandwidths, when the radio's data blocks did not divide evenly.
- **Fixed: Bias-T really goes off on Disconnect** (Airspy and RTL-SDR). The bridge could be stopped before it switched the power off.
- **Tested** with simulated Airspy radios only. If you have one, please tell us how it works.

### Upconverter offset

- **New: offset for upconverters** such as the NooElec Ham It Up (125 MHz) and SpyVerter (120 MHz), under **Signal Source > SDR Live**, below **Hardware**. The app keeps showing the frequency on the air and tunes the radio to the converted one. Bookmarks, bands, extra receivers, recordings and CAT need no change.
- Any offset in MHz with up to 6 decimals, so the converter's oscillator error can be corrected. Negative values are for downconverters.
- **CONV** in the frequency display shows that the offset is on. Off by default; saved with the session.
- **Known limits**: tuning stays between 1 kHz and 2 GHz; converters that invert the spectrum are not supported.
- **Tested** with a simulated radio only; not yet with a real converter.

### Public links

- **Fixed: links that opened a "404" page.** **GitHub**, **Release notes**, **Downloads** and **Report a problem** in **Settings > About** now open the public [SDRME_SDR-Releases](https://github.com/luisnjusa/SDRME_SDR-Releases) page. So do the links in **Help**, **Licences** and **Roadmap**, and in the desktop **Help** menu.
- **New in the desktop Help menu**: **Release Notes** and **Report a Problem**.
- **About** now says that the app works with SDRplay, RTL-SDR, Airspy and network radios, not only the RSP1A.
- **User Guide**: new steps for *TETRA voice in the desktop app*.

## v0.2.97-alpha (2026-12-22) — WEFAX Charts Keep Their Thin Lines

- **Fixed: lines missing on WEFAX charts.** The weak-signal detector erased thin steep lines, such as country borders and isobars. The new one follows the lines of the drawing in every direction, so they stay, and the paper stays clean without the speckle of *Sharp*. Static crashes disturb the chart less.
- **Known limits**: on very weak or strongly fading signals some thin lines still fade, and small text can be hard to read. Then compare with **Setup > Detector > Sharp**; the chart on screen is drawn again from the stored signal.
- **Tested** with generated charts only; not yet with a chart off the air.

## v0.2.96-alpha (2026-12-22) — SSTV & WEFAX Pictures, Network SDR Fixes

- **New: SSTV pictures.** Pick **Digital > SSTV**. 20 modes are recognised by themselves, on HF and on FM. Pictures appear line by line in a floating window.
- **New: WEFAX weather charts.** Pick **Digital > WEFAX** and a station in the **Tune** list. Speed, size, start and stop are automatic, and weak charts get their own detector.
- **Noise filters, noise blankers, notches and squelch switch off** in both modes and come back afterwards. USB, LSB and AM then start with their default passband filter.
- **Slant is corrected automatically**, with a slider, a number box and a two-click **Straighten** tool to do it by hand.
- **Mode buttons have more room**: the digital modes are in three rows, with more space below the frequency display. The spectrum no longer moves when you switch between the two button groups.
- **Pictures are saved automatically** in `Pictures\SSTV` and `Pictures\WEFAX`, or in a folder you choose for each mode.
- **SSTV from FM satellites**: pick one in the satellite list; the Doppler shift is corrected from orbit data (**Update TLE** loads the newest), and the window shows the next pass for your location.
- **Tested** with generated signals and by a user; a real satellite pass is not confirmed yet.

**Network SDR and start-up**

- **Fixed: connection error coming back at every start.** When the last radio or network server cannot be reached as the app opens, the app now tries once, shows one message and goes back to **Select a signal source...**. It does not try that source again until you pick it and click **Connect**.
- **Fixed: Network SDR address forgotten.** The server type, address and port now come back after a restart.
- **New: SoapyRemote works in the installed app** on Windows and Linux. You do not need to install SoapySDR on the PC. Radios other than SDRplay get the gain, AGC and PPM controls.
- **Fixed: wrong frequency scale with some network radios.** When a SpyServer or SoapyRemote radio cannot deliver the bandwidth you asked for, the spectrum now uses the rate it really delivers.
- **Clearer message** when a network server does not answer: it names the server type, address and reason.

## v0.2.95-alpha (2026-12-21) — Network SDR Sources

- **New: receive from a radio on another device.** Under **Signal Source > SDR Live**, set **Hardware** to **Network SDR**, choose the protocol, type the host name or IP address and the port, and click **Connect**. Works with a radio on a Raspberry Pi, for example.
  - **rtl_tcp** (RTL-SDR, port 1234) and **rsp_tcp** (SDRplay, port 1234): these were command-line options of the bridge before; now they are in the app.
  - **SpyServer** (port 5555): new built-in client for Airspy One, Airspy HF+ and RTL-SDR servers.
  - **SoapyRemote** (port 55132): only when running from source with SoapySDR installed; the installers do not include SoapySDR.
- **Fixed:** the `rtl_tcp` and `rsp_tcp` streams no longer lose their place when a network read ends in the middle of a sample.
- **Known limits:** the protocol, host and port are not remembered after a restart, and there is no automatic reconnect when the network drops. The app sends no password or encryption to these servers, so keep them on your home network.
- **Tested** against a simulated SpyServer only (`python scripts/test_network_sdr_bridge.py`); a live check with real servers is still to do.

## v0.2.94-alpha (2026-12-20) — Signal Identifier Accuracy, +12 dB Linear AF Gain, Band Buttons Editor & Contour ShuttlePRO v2

- **Fixed: Signal Identifier Accuracy & Off-Center HF Auto-Centering (Issue #4):**
  - Eliminated false digital locks (`RTTY`, `NAVTEX`, `FT8`, `CW`) on **Broadcast FM (WFM)**, **NFM**, **AM**, **USB/LSB voice**, unmodulated carriers, and empty band noise (including quiet FT8 dial frequencies).
  - Added wideband WFM PSD measurement (~120–200 kHz), fine-PSD twin-tone & passband containment gating, Mode-B FEC/framing checks, mid-bulletin NAVTEX parity self-sync, CW sustained OOK depth gating, and grid-quantized FT8/FT4 tracking.
  - Added **two-stage HF auto-centering** for signals tuned off-center inside a USB/LSB passband (+1.5 to +2.5 kHz): plaintext RTTY (including `75/850 REV` and `50/850`), NAVTEX, Maritime DSC, BPSK31, and CW now lock on the first scan and automatically retune the VFO on **Switch**, while encrypted/utility twin-tone FSK (120–1100 Hz shift, e.g. 850 Hz NATO/utility FSK) is classified as **HF 2-FSK** instead of Analog USB/LSB voice.
- **New: Master AF Gain +12 dB Pure Linear Boost (Safe for FLDIGI / External Digital Apps):**
  - Extended master AF volume past `0 dB` (100% unity) up to **+12.0 dB (4.0×)** using pure linear gain with **no compressor or limiter**, keeping external digital-mode decoders like **FLDIGI** and **WSJT-X** clean and distortion-free on weak signals.
  - Both the faceplate **AF** knob (bold `0dB` tick at `+45°`) and the left-panel **AF Gain** slider clearly mark `0 dB` and turn **red** (arc, ticks, pointer line, and `+dB` readout in 0.5 dB steps) whenever operating in the overdrive boost zone; gain persists across restarts.
- **New: Editable Band Preset Buttons + Regional Starter Plans & Reset to Default (Issue #2):**
  - Open **Settings → Band Buttons** (or click the small **pencil icon** right beside **Band** on the faceplate) to edit every main-panel Band preset button (label, description, Start/Default/End MHz, default mode, and tuning step), reorder or sort by frequency, and add/remove up to 30 buttons.
  - Includes one-click regional starter plans: **US / Americas (ITU Region 2 Default)**, **UK / Europe (ITU Region 1 — includes 4m 70 MHz, PMR 446, and 9 kHz MW)**, and **Asia-Pacific (ITU Region 3)**, plus an inline-confirmed **Reset to Default** button. Persists in `sdrme.bandPresets.v1` and is carried automatically by **Settings → Export / Import**.
- **New: Contour Design ShuttlePRO v2 / ShuttlePRO v1 / ShuttleXpress USB Wheel (Issue #3):**
  - Direct **WebHID** support (`VID 0x0B33`) in both the **SDRME_SDR Desktop app** (Electron main-process WebHID permissions scoped strictly to the local app origin and Contour VID) and **Chrome / Edge** — **disabled by default** so users without a wheel incur zero overhead.
  - Open **Settings → ShuttlePRO** to enable, pair once (auto-reconnects on future launches/replugs), tune with the **inner Jog Wheel** (`1× / 2× / 5× / 10×` step multiplier, optional reverse) and spring-loaded **outer Shuttle Ring (`-7` to `+7`, Slow / Normal / Fast)**, watch the **Live Hardware Monitor**, remap all **15 buttons** (Band ±, Mode ±, Step ±, AGC, NR, NB, AF Gain ±, History Back/Forward, Mute, Identify Signal), or click **Reset to Default**. Includes built-in step-by-step setup instructions and Contour tray-app conflict guidance.

## v0.2.93-alpha (2026-12-20) — High-Visibility Update Pill, Maritime DSC & SW Schedule Merge

- **High-Visibility Update Notification Pill:** Larger top-bar update badge with a pulsing beacon dot and glowing amber halo, plus a faster **1-hour** update check cache against `SDRME_SDR-Releases`.
- **Maritime DSC, NAVTEX & SW Schedule Merge:** ITU-R M.493 MF/HF DSC decoder + Identify Signal integration, NAVTEX `AUTO / NORM / REV` polarity control, and SW Schedule **Merge / Replace** CSV import (with bundled Maritime DSC/NAVTEX schedule). First released in `v0.2.90-alpha`.
- **Includes** RSP2 / RSP2pro / RSPduo multi-port antenna selection (`v0.2.92-alpha`) and the Windows installer folder write-permission check (`v0.2.91-alpha`).

## v0.2.92-alpha (2026-12-20) — Antenna Ports for the SDRplay RSP2 / RSP2pro and RSPduo

- **New: RSP2 / RSP2pro antenna A / B / Hi-Z.** Once connected, **Signal Source > SDR Live** shows an **Antenna** row with **A**, **B** and **Hi-Z**, in the same place as the RSPdx's A / B / C. A and B are the 50 ohm SMA inputs; **Hi-Z** is the high-impedance input for long-wire HF antennas (1 kHz to 30 MHz; the radio uses it below 60 MHz and a note appears if you tune above that). Before, the RSP2 always used antenna A and was handled as an RSP1A.
- **New: RSPduo Tuner 1 / Tuner 2 / Hi-Z.** The RSPduo now opens in single-tuner mode (before, it was left in whatever mode the SDRplay service reported, so it might not open at all) and the **Antenna** row picks **Tuner 1** (50 ohm), **Tuner 2** (50 ohm) or **Hi-Z** (Tuner 1's high-impedance input). Changing between Tuner 1 and Tuner 2 swaps the active tuner while streaming (SDRplay's `SwapRspDuoActiveTuner`; if the service refuses, the radio is re-opened on the other tuner).
- **Per-model front end.** LNA State, LNA Auto and Optimize gain use each model's own table from the SDRplay API specification (RSP2: 9 / 6 / 6 states by band; RSPduo: 7 / 10 / 10 / 9; Hi-Z: 5 states). **Bias-T** is labelled for the port it powers (**Ant B** on the RSP2, **Tuner 2** on the RSPduo). **MW/FM Notch** and **DAB Notch** go to the right registers; the RSP2 has no DAB notch, so that button is hidden, and on the RSPduo's Hi-Z input the MW/FM notch also switches on its AM notch.
- The port choice is remembered with the session and in Settings Export / Import (RSP2: **A** by default, RSPduo: **Tuner 1**). The RSP1A, RSP1B and RSPdx are unchanged.
- **Not yet tested on a real RSP2 or RSPduo**: checked against a simulated SDRplay API (`npm run test:rsp2-duo`). The RSPduo's dual-tuner (diversity) mode is still a future item.

## v0.2.91-alpha (2026-12-20) — Windows Installer: No More "Error opening file for writing"

- **Fixed**: installing with **Only for me** into a folder that needs administrator rights (for example `C:\Program Files\SDRME_SDR`) stopped half-way with *Error opening file for writing: ...\uninstallerIcon.ico*. Root cause: "Only for me" runs the installer without administrator rights, but the folder could still be changed to Program Files, and `uninstallerIcon.ico` is simply the first file the installer copies there.
- **New**: right after the folder page the installer now tries to write a test file into the chosen folder. If Windows refuses, a page explains why with **Next** disabled: press **Back** and keep the default folder (`%LOCALAPPDATA%\Programs\SDRME_SDR`), pick another folder in your user profile, or go back to the first page and choose **Anyone who uses this computer** to install into Program Files with administrator rights. Nothing is copied until the folder works.
- Installs that already worked (default folder, or **Anyone who uses this computer**) see no change; in-app updates skip the check.

## v0.2.90-alpha (2026-12-20) — Maritime DSC, Better NAVTEX & SW Schedule Merge

- **New: Maritime DSC decoder.** Pick **Digital > DSC** to read the digital calls ships and coast stations send on MF and HF (ITU-R M.493, 100 baud, 170 Hz shift). It shows the type of call, its priority and the MMSI numbers, and checks each message for errors. Channels: 2187.5, 4207.5, 6312, 8414.5, 12577 and 16804.5 kHz. **Identify signal** recognises DSC too.
- **Better NAVTEX.** The decoder can start in the middle of a bulletin, follows small tuning errors (up to 45 Hz) and copes with weaker signals. **AUTO / NORM / REV** sets the polarity, also for DSC.
- **SW Schedule: merge or replace.** When you import a CSV file and a schedule is already loaded, the app asks whether to **merge** it or **replace** the old one. A ready-made schedule with the maritime DSC and NAVTEX channels is in `docs/maritime-dsc-navtex-schedule.csv`.

## v0.2.89-alpha (2026-12-19) — RTTY / NAVTEX / PSK31, Bench Instrument UI, Signal ID & In-App Update Checker

- **New Narrowband Text Decoders (`RTTY`, `NAVTEX`, `PSK31`)**:
  - **RTTY**: 2-FSK Baudot ITA2 decoder with selectable **45.45 / 50 / 75 baud**, **170 / 450 / 850 Hz shift**, Normal / REV polarity, Unshift-On-Space (UOS), Automatic Threshold Correction (ATC), gentle AFC, auto-adjusting passband width, and dashed Mark/Space tone guides on the FFT.
  - **NAVTEX / SITOR-B**: 100 baud, 170 Hz shift ITU-R M.625 / CCIR 476-4 Mode B FEC decoder with automatic Normal/Inverted polarity detection, DX/RX time-diversity error correction, live text stream, and structured `ZCZC ... NNNN` bulletin logging (518 / 490 / 4209.5 kHz).
  - **PSK31**: 31.25 baud BPSK31 Varicode decoder with Gardner symbol timing recovery, ±50 Hz differential AFC, and phase-coherence squelch.
- **Identify Signal expanded to HF/MF**: now identifies **FT8**, **FT4**, **RTTY** (with exact baud/shift/polarity), **NAVTEX**, **PSK31**, and **CW** alongside VHF/UHF digital voice modes, with one-click switching.
- **Bench Instrument UI & Hardware Controls**:
  - Neutral matte gunmetal/charcoal default chassis, machined rack headers with amber indicators, tactile **`START RX` / `STOP RX`** power keycap, larger **86 px** mechanical Tune knob, silkscreened **`HD FM CH`** bezel around `HD1–HD4`, prominent full-width **Hardware** selector, **2 × 7 Digital mode pills** (with `FT8/FT4` inside the Digital group), and a new **Recording ▾** menu on the top bar (Audio MP3, I/Q WAV, Screen Video).
- **Coherent Mode & Filter Behavior**:
  - Switching into **CW**, **RTTY**, **NAVTEX**, or **PSK31** automatically saves and disengages noise filters / AI NR / NB / WNB / Notch / Squelch and restores them when returning to voice modes.
  - Voice Transcription is now restricted to voice modes and automatically closes (along with FT8/FT4) when switching to non-voice text modes.
- **In-App Update Checker**: checks public `SDRME_SDR-Releases` automatically every 12 hours (plus **Settings → About → Check for Updates** and **Help → Check for Updates…**) and shows a top-bar update badge when a newer version is available.
- **Documentation**: added Minimum & Recommended PC Requirements to the Beginner's User Manual and Releases page.

## v0.2.88-alpha (2026-12-19) — Light & Sepia Hardware Contrast + S-Meter Alignment

- **Dark hardware controls on Light & Sepia themes**: faceplate keycaps (Mode & FT8/FT4 pills, RF Band presets, Step tray, Direct/Bookmark/History buttons, Settings) and the AF volume knob now use dark anodized charcoal styling matching the Tune dial, with crisp high-contrast labels and backlit amber/cyan active states.
- **S-Meter top alignment**: aligned the top edge of the S-Meter bezel flush with the top edge of the Frequency Display window, and moved the `S-level · dBFS · SNR · SQL` telemetry readout cleanly below the meter across all 6 S-Meter styles.
- **Desktop builds**: fresh Windows (`x64`) and 64-bit Linux (`AppImage` + `.deb`) installers built via GitHub Actions.

## v0.2.87-alpha (2026-12-19) — Support / Donate Button

- **Top bar**: added a compact **♡ Donate** pill beside **Frequency Manager** and **SW Schedule** opening the PayPal donation page in the default browser.
- **Settings & Help menu**: added a **Support SDRMe Spectrum** card with a **Donate via PayPal** button under **Settings → About**, a **Help → Support / Donate (PayPal)** item in the desktop app menu, and a support link in the in-app User Manual.
- **Desktop builds**: fresh Windows (`x64`) and 64-bit Linux (`AppImage` + `.deb`) installers built via GitHub Actions.

## v0.2.86-alpha (2026-12-18) — PSK Reporter & WSPRnet, Auto Filter Bypass, Beginner's User Manual & Linux Desktop Build

The **FT8 / FT4 Digital Modes** panel can now upload live reception reports directly to **PSK Reporter** and **WSPRnet**, automatically clears and restores noise filters and squelch, ships a completely rewritten **Beginner's Illustrated User Manual** with **Print / Save PDF**, and merges the **Linux desktop app (AppImage / `.deb`)** build into `main` so releases publish for both Windows and 64-bit Linux.

- **PSK Reporter (`report.pskreporter.info:4739`, IPFIX over UDP)**:
  - Opt-in toggle (**PSK Reporter (all modes)**, off by default) under **FT8 / FT4 Digital Modes → Settings → Online spot reporting**, plus an optional **Antenna** field (e.g. `EFHW 40-10m`).
  - Uploads live decoded spots across **FT8, FT4, JT65, JT9, JT4, Q65, FST4, FST4W, and WSPR** in spec-compliant RFC 5101 IPFIX UDP datagrams (Philip Gladstone PEN `30351`, 4-byte aligned sets, separate sender templates with/without Maidenhead grid, MTU-safe packet splitting).
  - Deduplicates per callsign/band/mode over 5-minute windows, excludes self-spots and `RR73` non-grids, batches uploads (~20–28 s for the first burst, then randomized ~5-minute intervals), and refreshes templates on startup and hourly.
- **WSPRnet (`https://wsprnet.org/post`, HTTP GET)**:
  - Opt-in toggle (**WSPRnet (WSPR / FST4W)**, off by default) uploads live **WSPR-2** (`mode=2`) and **FST4W** (`120s→3`, `300s→5`, `900s→16`, `1800s→30`) decodes asynchronously in the background using the standard `WSPRNet.cpp` query format.
- **Safety & live status**:
  - Both reporters require a valid **My call** and 4- or 6-character **Grid** (under **Station and clock**) and strictly ignore off-air I/Q WAV playback and manual re-decodes so recordings are never pushed to live propagation maps.
  - Compact live status pills appear in the panel's status bar (`PSK N sent · M queued`, `WSPRnet N sent`, `paused (off air)`, or `set call & grid`) with hover tooltips showing packet counts, last upload UTC time, or any network error.
- **Auto-disengage & restore filters on FT8/FT4**: engaging the **FT8/FT4** pill automatically saves and disengages all filters that damp or erase weak tones — **Noise Filter (`NR`)**, **AI Voice Filter**, **Impulse Noise Blanker (`NB`)**, bridge **Wideband NB (`WNB`)**, **Auto Notch (`ANF`)**, **I/Q Notch (`IQN`)**, and **Squelch** (opened to off) — and automatically restores your exact previous filter and squelch settings when you close the FT8/FT4 panel (saved in `sdrme.wsjtx.savedFilters` so restore even survives a reload). If you manually re-enable a filter while FT8/FT4 is open, the panel shows which filter is active with a one-click **Disable filters** button.
- **Beginner's Illustrated User Manual & Print / Save PDF** (`docs/USER_GUIDE.md`, `docs/guide/*`, `src/components/UserGuide.tsx`): rewrote the in-app **Settings > Help** (`F1`) manual in friendly, plain language for first-time SDR users, illustrated with 4 custom SVG diagrams (First 60 Seconds flow, Screen Map, Waterfall Signal Guide, Modes Cheat Sheet) and 7 live `v0.2.86-alpha` screen snapshots (all bundled offline inside the app via Vite), plus a **Print / Save PDF** button (clean white-paper multi-page print view) and a **Download Offline Copy** button (single self-contained `.html` with all diagrams and screenshots embedded).
- **Linux Desktop App (`AppImage` + `.deb`) merged**: merged PR #66 (`feature/linux-appimage-build`, originally tracked as v0.2.83-alpha below) into `main` — GitHub Actions now builds `SDRME_SDR-0.2.86-alpha-linux-x86_64.AppImage` and `SDRME_SDR-0.2.86-alpha-linux-amd64.deb` alongside the Windows installer.
- **Tests & packaging**: added `bridge/wsjtx/spot_reporters.py` (bundled in `desktop/build_bridge.py`) and offline verification checks in `scripts/test_wsjtx.py` and `scripts/test-wsjtx.ts` (`npm run test:wsjtx`).

## v0.2.85-alpha (2026-12-18) — FT8/FT4 Mode Pill & Fixed-Canvas Layout (No Main-Page Scrolling)

Opening **Voice Transcription**, **CW Decoded Text**, or **POCSAG / M17** while **FT8 / FT4 Digital Modes** was active used to push FT8/FT4 partially below the bottom of the screen and add a main-page scrollbar. Everything docked now stays cleanly inside the monitor viewport, and the **FT8/FT4** switch now sits right where you pick modes.

- **FT8/FT4 pill under Mode pills & one-click engage**: moved **FT8/FT4** out of the top bar into a matching illuminated pill button (`radio-keycap mode-pill`, lit amber when active) directly under the **Digital / AM / NFM / WFM / LSB / USB / CW** row on the VFO faceplate. Clicking it to engage FT8/FT4 automatically closes **Voice Transcription** and **CW Decoded Text** if open, switches RX1 to **USB** (100–3100 Hz filter), and tunes to **FT8** on the current band (if that band has an FT8 dial frequency) or falls back to **40m FT8 (7.074 MHz)** from non-FT8 bands like FM-BC or MW.
- **No main-page scrolling**: removed `overflow-y-auto` and the rigid `360 px` spectrum floor from the main viewport column when FT8/FT4 is open (`lg:overflow-hidden`).
- **FT8/FT4 fixed at the bottom**: `SpectrumWaterfall` now uses a compact `120 px` canvas minimum (`156 px` including toolbar) when space is shared, and docked **FT8 / FT4**, **Voice Transcription**, and **CW / POCSAG / M17** panels smoothly shrink only their internal scrollable text boxes (down to `48 px`) when multiple panels are open together — keeping all headers, band/mode buttons, dial, UTC clock, cycle bar, and Audio Scopes 100 % visible inside the monitor canvas.
- **Regression tests**: extended `scripts/test-wsjtx.ts` (`npm run test:wsjtx`) to guard both the VFO `FT8/FT4` pill and the no-scroll fixed-canvas layout alongside `npm run test:mode-pills` and `npm run test:text-panels`.

## v0.2.84-alpha (2026-12-18) — 2-Row RF Band Presets, Band Memory & Frequency History (`Ctrl+Z`)

The main VFO faceplate's **Band** area now holds 20 RF band presets across 2 compact rows with per-band memory, and you can step back and forward through your recently tuned frequencies and modes with `Ctrl+Z` / `Ctrl+Y` or right from the VFO faceplate.

- **20 RF bands in 2 rows of 10** (strictly ordered low-to-high frequency, non-overlapping):
  - **Row 1 (LF / MF / HF)**: `LW` (148.5–520 kHz, AM), `MW` (522–1710 kHz, AM, 5 kHz step), `160m` (LSB), `80m` (LSB), `60m` (USB), `40m` (LSB), `30m` (CW), `20m` (USB), `17m` (USB), `15m` (USB).
  - **Row 2 (Upper HF / VHF / UHF)**: `12m` (USB), `11m` (CB, USB), `10m` (USB), `6m` (USB), `FM-BC` (87.5–108 MHz, WFM, 100 kHz step), `Air` (108–137 MHz, AM, 25 kHz step), `2m` (NFM), `1.25m` (222–225 MHz US 220 MHz ham, NFM), `70cm` (NFM), `7/800` (758–869 MHz Public Safety, NFM, 12.5 kHz step).
- **Per-band memory**: tuning inside any band remembers your last frequency, mode, passband filter and step for that band (`sdrme.bandMemory.v1`, persisted across restarts and carried by Settings > Export / Import). Switching away and back returns to where you left off (and hovering a button shows the remembered frequency).
- **Click active band to reset**: clicking the amber-lit button of the band you are already in resets RX1 back to that band's default frequency, mode and step.
- **Frequency navigation history (`Ctrl+Z` / `Ctrl+Y`)**:
  - Press **`Ctrl+Z`** to step back to the previous frequency, mode, bandwidth, passband filter and step; press **`Ctrl+Y`** (or **`Ctrl+Shift+Z`**) to step forward again. (Ignored while typing in text inputs.)
  - Compact **Back / History / Forward** keycaps sit right above **Direct** and **Bookmark** (in the existing `22 px` row, with zero layout growth); clicking the clock icon opens a dropdown of up to 50 recent stations to jump straight back to any one.
  - Smart settle debouncing (1.2 s) keeps smooth knob/waterfall tuning from spamming history while discrete jumps (band buttons, bookmarks) commit immediately; temporary P25 trunking hops and AFC micro-nudges are ignored. Persisted in `sdrme.freqHistory.v1` and carried by Settings > Export / Import.
- **Compact faceplate fit**: `h-[26px]` keycaps with `10 px` monospace labels keep both band rows neatly aligned under the **Step** bar without pushing the spectrum down.
- New tests: `npm run test:rf-bands` (91 checks) and `npm run test:freq-history` (27 checks).
- Version numbering: `v0.2.83-alpha` was reserved by PR #66 (Linux build, merged into `v0.2.86-alpha`).

## v0.2.83-alpha (PR #66, merged into v0.2.86-alpha) — Linux Desktop App (AppImage and .deb, Test Build)

A user asked how to make a Linux version. This is the first step of that plan: every pull request and release now also builds the desktop app for 64-bit PC Linux.

- **Two Linux downloads**: `SDRME_SDR-<version>-linux-x86_64.AppImage` (one file, runs on most distributions: `chmod +x`, then double-click) and `SDRME_SDR-<version>-linux-amd64.deb` for Ubuntu, Debian and Mint (`sudo apt install ./SDRME_SDR-<version>-linux-amd64.deb`, adds a menu entry). Both have `.sha256` checksums next to them on the Release.
- **Everything built in**: the same Python bridge as Windows, plus the Linux builds of the HD Radio decoder (nrsc5), FreeDV / M17 (codec2 + RADE), FT8 / FT4 (ft8_lib) and the RTL-SDR Blog V3 / V4 driver. The RTL-SDR driver detaches the TV driver by itself; install the dongle's udev rule once (README *Linux desktop app*). The SDRplay API for Linux is a separate download from SDRplay, as on Windows.
- **Built on Ubuntu 22.04** by GitHub Actions, so it runs on Ubuntu 22.04 or newer, Debian 12 or newer, Linux Mint 21 or newer and similar. **64-bit PC (amd64 / x86_64) only**: there is no ARM64 build yet, so it does not run on a Raspberry Pi or other ARM boards (planned, see OPEN-ITEMS.md).
- **Not done yet**: the SDRplay API check at start, the TETRA codec and Voice Transcription set-up dialogs still show Windows steps, and the .deb does not yet install the RTL-SDR udev rule. These are the next step. The Windows installer is unchanged.
- For developers: `bash bridge/rtlsdr/build_rtlsdr_linux.sh` builds the RTL-SDR Blog `librtlsdr.so`; the README's *Linux desktop app* section has the full local build.
## v0.2.82-alpha (2026-12-17) — Viterbi CW Decoder

A user's CW box filled with junk like "?HUI S E EE5I ISSE" on weak and hand-sent signals. This version adds a second, smarter Morse decoder and makes it the default.

- **Viterbi CW decoder**: instead of deciding each dot, dash and gap on its own with fixed thresholds, it reads Morse as a chain of probabilities. It keeps the best reading for every possible letter at once (a Viterbi search over the Morse code tree, with timing spreads that allow for hand-sent CW) and prints the most likely letters about 16 dots later (about 1 s at 20 WPM). Written from scratch for SDRME_SDR (the Viterbi algorithm is a public 1967 method), so no new credits are needed.
- **What it does better** (measured with `npm run test:cw-viterbi`, character errors, SNR in 2.5 kHz): weak signals (20 WPM at -3 dB: 1 % vs 16 % for the old decoder; at -6 dB 6 % vs 34 %), fading (Rayleigh 0.2 Hz at 10 dB: 6 % vs 25 %; 0.5 Hz at 6 dB: 19 % vs 59 %), hand-sent CW with 20 % timing jitter (16 to 23 % vs 49 to 53 %), speed changes (14 to 28 WPM: 0.5 % vs 9 %), and about a third of the junk letters in plain noise (7 vs 20 over four noise runs).
- **It adapts**: it learns the sender's dash length and letter / word gaps, follows fading, times a new station before printing it (the first letters are then decoded again at the right speed), and prints nothing while there is no clear signal.
- **Decoder: Fast / Viterbi** switch in the CW strip (under *Narrow decode filter*): Viterbi is the default; **Fast** is the old decoder (letters at once, lowest CPU), kept for comparison and slow PCs. Switching keeps the log. Saved with the session; applies to all receivers in CW.
- The extra CPU is about 0.2 % of one core (the CW demodulator itself is about 3 %).
- New test: `npm run test:cw-viterbi` (synthetic comparison), `npm run test:cw-viterbi -- <iq.wav> [vfoOffsetHz] [bandwidthHz]` (both decoders on a recording).
- Version numbering: v0.2.80 and v0.2.81 are taken by open pull requests (Linux build, spectrum glass, FT8 / FT4), so this is v0.2.82; kept at merge (v0.2.80 spectrum bevel and v0.2.81 FT8 / FT4 merged first, 2026-12-17).

## v0.2.81-alpha (2026-12-17) — FT8 / FT4 and Other Weak-Signal Modes (Receive Only), GridTracker 2

A user asked for the WSJT-X modes, receive only, with GridTracker 2 following the mode and plotting the map as it does with WSJT-X. (v0.2.80 is taken by two open PRs; the number may change at merge.)

- **FT8 / FT4 panel**: **FT8/FT4** in the top bar opens it under the spectrum (Detach floats it). **Band Activity** and **Rx Frequency** lists (`UTC dB DT Freq Message`; CQ green, your call red, period separators), band buttons 160 m to 70 cm, mode buttons, the dial readout (`14.074 000`), a UTC clock, a cycle bar, **T/R**, **Sub**, **Rx Hz**, **Depth**, **Monitor**, **Decode**, **Erase**, **CQ only**. Text size, transparency, Copy and Save like every other decoder box. No transmit controls.
- **Band and mode buttons** tune RX1 to the WSJT-X default dial frequency (its frequency list; 60 m FT8 5.357 MHz) in **USB** with a 100 to 3100 Hz passband (can be turned off in the panel's settings). A warning with **Set USB** appears if the mode is not USB or noise reduction is on.
- **Modes**: **FT8** and **FT4** with the bundled **ft8_lib** (MIT, `libftx.dll`, no install). **JT65** (A-C), **JT9**, **JT4** (A-G), **Q65** (A-E; 15, 30, 60, 120, 300 s), **FST4** (15 s to 30 min), **FST4W** and **WSPR** with WSJT-X's own `jt9` / `wsprd` when WSJT-X 2.x is installed (found by itself in the usual folders or set in the settings). With WSJT-X installed, **Auto** also uses `jt9` for FT8 / FT4 (deeper, with subtraction). **MSK144** is not available (WSJT-X decodes it only inside its GUI).
- **Name**: the button and panel are called **FT8/FT4** and **FT8 / FT4 Digital Modes** (better not to use another program's name). WSJT-X is named only where it is a fact: the optional WSJT-X programs (`jt9`, `wsprd`), the credits, and the WSJT-X compatible UDP format.
- **GridTracker 2 / JTAlert**: the decoder sends WSJT-X compatible UDP messages (schema 2, id `SDRME_SDR`) to **127.0.0.1:2237**: Heartbeat every 15 s, Status (dial frequency, mode, your call and grid) on every change, Decode for each line, WSPRDecode for WSPR / FST4W, Clear on Erase, Close on exit; it answers GridTracker's Replay. Host, port, multicast group, TTL and id can be changed.
- **Timing**: decodes are cut on UTC period boundaries from the time each audio block arrived (smoothed). The PC clock is checked against NTP every 10 minutes and the offset shown; FT8 needs about ±1 s. I/Q recordings decode "off air" using the start time in the file name, at any playback speed, and **SDRME's I/Q recordings now carry that time** (`SDRME_14074000Hz_250kSPS_IQ_20261217_143000.250Z.wav`), so recordings made from now on decode in the panel.
- **Own process**: `bridge/wsjtx_server.py` (ws://127.0.0.1:8768, below-normal priority; desktop `sdrme-bridge.exe wsjtx-server`), started by the app when the panel opens, so a busy decode never touches the radio audio or the spectrum.
- **No flicker**: the panel sits under the spectrum; the docked lists have a fixed height, and while it is open the main column scrolls instead of squeezing the spectrum (it keeps at least 360 px).
- **Screen MP4 fix** (the bottom of a recording came out smudged): if the window changed size during a recording, Chromium changed the H.264 picture size mid-file and players smeared or blacked out the bottom rows. The recorder now draws the window into a canvas of fixed size (the first frame's) and records that; a resized window is scaled in with black bars. `npm run test:screen-rec`.
- **Licences**: ft8_lib added to Settings > Licences, THIRD_PARTY_NOTICES.md and `licenses/ft8_lib-MIT.txt`; WSJT-X listed as optional, installed by you (GPL-3.0, not shipped).
- **New tests**: `npm run test:wsjtx` (Python: synthetic FT8 / FT4 signals at -20 dB, DT -1 to +2 s, hash calls, every jt9 mode and wsprd, the UDP messages byte by byte against GridTracker's reader, the WebSocket server end to end; TypeScript: band / dial table, resampler, period slicing, file timing, settings); `npm run make:wsjtx-test` writes a 47 s I/Q WAV with three FT8 periods at 14.074 MHz.
- **Tested here**: both test suites, `npm run test:text-panels`, `npm run test:credits`, `npm run lint`, `npm run build`, and the test I/Q WAV played in a headless browser (two periods, six decodes, UDP messages sent). Not yet tried on air or with GridTracker 2 on Windows.

## v0.2.80-alpha (2026-12-16) — Bevel Around the Spectrum

A user asked for a cosmetic bevel around the FFT area, so it looks like it sits behind a glass panel, then (2026-12-17) asked to drop the glass reflection and keep only the bevel.

- **Bevel** around the spectrum and waterfall: a recessed frame with soft rounded corners, a thin bevel lip and an inner shadow. A first version also had a glass gloss and reflection; a user asked to keep only the bevel, so they were removed.
- **Follows the theme**: the frame takes the toolbar colour of the current theme; Light and Sepia get a lighter bevel.
- **Never in the way**: it is one overlay drawn on top of the display. It does not change the size of the spectrum or waterfall (so nothing moves or flickers) and every click, drag, double-click and scroll goes straight through to the spectrum.
- **On / off**: **Settings > Appearance > Spectrum Bevel** (on by default). Remembered, and carried by Settings Export / Import.
- **New test**: `npm run test:spectrum-glass` (17 checks): default and saved values, paint-only CSS, `pointer-events: none`, light-theme and off rules, no reflection layers, and where the overlay sits.
- **Tested here**: `npm run test:spectrum-glass`, `npm run test:vfo-styles`, `npm run lint`, `npm run build`; in a headless browser on RF Sim 40 m with the glass on and off in Dark, Light, Sepia and Night: the element under the mouse at the top, bottom and corner of the display is still the spectrum or waterfall canvas. Not yet checked live.

## v0.2.79-alpha (2026-12-16) — Bigger Text and Floating Windows for Decoder Text

A user asked for a font size control on the CW text and on every other box that shows decoded signals or transcriptions, and for a way to detach those boxes into floating windows.

- **Text size on every decoded-text box**: **CW Decoded Text**, **POCSAG Pages**, **Voice Transcription**, and any decoder log built on the same panel (including the **M17 Log**) now have **A− / A+** in the header: 10 to 32 px (1 px steps up to 16 px, 2 px above). Click the size between the buttons to reset it; **Ctrl + mouse wheel** over the text also works. Time and address lines scale with the text.
- **Detach / Dock**: **Detach** floats the box in its own window over the spectrum, like the Frequency Manager: drag the header to move it, drag any edge or corner to resize it, fold it with its title pill, **Dock** puts it back above the spectrum.
- **Transparency on every floating box**: the opacity slider that only Voice Transcription had (55 to 100 %, default 92 %) is now in the header of every floating decoder box, so the CW, POCSAG and M17 windows can show the spectrum behind them too (a user asked for this to be consistent). It follows the colour theme, so light themes stay light.
- **Remembered per panel**: text size, docked height, docked / floating, transparency and the floating position and size are kept for each panel separately (so CW can float in big letters while POCSAG stays docked), and go with **Settings > Export**. Voice Transcription keeps its existing window position.
- **No flicker**: changing the text size never changes the docked box's height, so the spectrum and waterfall do not move. Only Detach / Dock (like folding) changes the space above the spectrum, once, on your click.
- **One shared component**: `src/components/FloatingTextPanel.tsx` (text size, Detach, transparency, floating drag / resize, Ctrl + wheel) and `src/utils/textPanelPrefs.ts` (limits and stored values). `MessageLog` uses them, so every future decoder log gets them automatically; Voice Transcription now uses the same pieces instead of its own copy.
- **New test**: `npm run test:text-panels` (50 checks), including a check that every decoded-text box in the app uses the shared controls and that a docked box's height does not depend on the text size.
- **Tested here**: `npm run test:text-panels`, `npm run test:stt`, `npm run lint`, `npm run build`; in a headless browser: CW docked at 12 and 20 px (box height and spectrum position unchanged), Detach, drag, corner resize, Ctrl + wheel, reload (CW came back floating at the same place and size), POCSAG with its own separate settings, Voice Transcription A− / A+, the transparency slider on the floating CW window (92 % → 60 %, remembered) and on Voice Transcription. Not yet tried live.

## v0.2.78-alpha (2026-12-16) — Deep Zoom With Its Own FFT

A user asked whether the FFT zoom can go further. It stopped at 64× and never let the view get narrower than 10 kHz (on a 250 kHz span that is only 25×). Zooming further with the same FFT would only have stretched the bins, so a deep zoom now gets its own, finer FFT.

- **Zoom limit is now a 500 Hz wide view** (was 64× and 10 kHz): up to **500×** on a 250 kHz span, **4,000×** at 2 MHz, **20,000×** at 10 MHz. The slider, Ctrl + wheel and the span label under the rail all follow it (the label reads in Hz below 1 kHz, the frequency axis gets more decimals).
- **Zoom FFT**: when the view is so narrow that the normal FFT has only a few wide bins across it, the app mixes the I/Q down to the middle of the view, low-pass filters and decimates it (two Kaiser FIR stages, 85 dB stopband, so strong signals outside the view do not fold in), and runs a 256 to 8192-point Blackman-Harris FFT on the slow stream. Bins go down to about **2 Hz** (from 15 Hz for a 250 kSPS recording, 30 Hz for SDR Live at 2 MHz / 64k). Signal levels match the normal FFT (same window and dBFS scale).
- **Where it works**: I/Q recordings and the simulator (the whole span) and **SDR Live** (the bridge's 250 kSPS stream around the VFO, so about ±100 kHz around the VFO; pan further and the normal SPC2 FFT is shown). Nothing changed in the bridge.
- **Readout**: the bin width next to the FFT size buttons turns **amber** and shows the zoom FFT's bins while it runs (fixed width, so nothing moves).
- **The limit is physics, not code**: a bin of B Hz needs 1/B seconds of signal. The window is capped at 0.5 s (about 2 Hz bins), so the deepest zoom reacts about half a second slower, and a 500 Hz view has around 200 real bins. Going finer would make the waterfall slower still.
- **No flicker**: after a retune or a big zoom-out the zoom FFT needs up to 0.5 s to fill; meanwhile the normal FFT stays on screen, and while you zoom in the previous zoom FFT keeps showing until the new one is ready, so the display never goes blank or alternates. The waterfall's 32-bit GPU maths was reworked (view minus row start first) so a 500 Hz view of a 10 MHz span keeps per-pixel precision instead of stepping. The waterfall keeps each row's slice, so after zooming back out the rows taken at a deep zoom show as a narrow strip (as SDR Live already did).
- **CPU**: nothing until you zoom in that far; then about 12 ms per second on a 250 kSPS stream and 30 to 50 ms per second on a 2 MSPS stream (browser, measured here).
- **Also fixed**: SDR Live's SPC2 frames used a fixed 1e-4 tolerance (1 kHz at 10 MHz) to notice that the slice had moved; it is now half a bin, so a deep-zoom view is never blended with the previous one after tuning.
- **Code**: `src/dsp/zoomFft.ts` (`planZoomFft`, `ZoomFft`, `ZoomFftView`), App tick step 0 (`zoomFftRef`, `liveViewWindowRef`, `zoomRbwHz`), `SpectrumWaterfall.tsx` (`MIN_VIEW_SPAN_HZ`, `maxZoomForSpan`, props `liveViewWindowRef` / `zoomFftRbwHz`), shader changes in `GpuWaterfallEngine.ts` and `Spectrum3DEngine.ts`, `formatFreqAxis` in `utils/colormaps.ts`.
- **New test**: `npm run test:zoom-fft` (13 checks: two tones 6 Hz apart split, positions, alias rejection of a blocker 70 dB up, bridge stream panned 20 kHz off the VFO, fall-back cases, level match, CPU).
- **Tested here**: `npm run test:zoom-fft`, `npm run lint`, `npm run build`, and a user's 6825 kHz recording in a headless browser at 16×, 88× and 500× (2D and 3D), zooming in and out. Not yet tried on SDR Live.

## v0.2.77-alpha (2026-12-16) — SDRplay RSPdx / RSPdx-R2

A tester has two RSPdx. Before this the bridge would open an RSPdx but drive it like an RSP1A (only 10 of its LNA steps, no antenna choice, Bias-T and notches written to the RSP1A fields, so they did nothing).

- **Antenna A / B / C** under SDR Live (C is the BNC port, up to 200 MHz). Remembered with the session.
- **HDR mode** below 2 MHz: the tuner sits on the nearest SDRplay HDR frequency (135 kHz to 1.9 MHz), the HDR filter width follows the span (0.2 to 1.7 MHz), Zero-IF; you tune inside the span. The spectrum and the receivers stay on the right frequencies (the bridge mixes from the tuner frequency and shifts the spectrum back). Switches off above 2 MHz, and the radio starts without HDR if the SDRplay service refuses it.
- **RSPdx LNA tables**: 19 to 28 states per band (22 in HDR) from the SDRplay API specification v3.15; the slider, its dB labels, LNA Auto and Optimize gain use them.
- **Bias-T (Ant B)**, **MW/FM** and **DAB notches** go to the RSPdx's own settings with the right update calls.
- **Several SDRplay radios**: the radio picked under **Hardware** is opened (by serial number, then by list position); before, the bridge always took an RSP1A / RSP1B if there was one, else the first radio.
- RSPdx-R2 is handled the same way. The RSP1A is unchanged.
- **Test**: `npm run test:rspdx` (a simulated SDRplay service with an RSP1A and two RSPdx). Not yet tried on a real RSPdx.
- **Code**: `bridge/rsp1a_ws_bridge.py` (`RSPDX_LNA_GR_DB`, `rspdx_hdr_plan`, `NativeSdrplayDriver` antenna / HDR / extension-1 updates, `display_center_freq` in `WidebandDspProcessor`), `src/utils/rsp1aLna.ts`, `src/components/ControlRack.tsx`, `src/dsp/rsp1aBridgeClient.ts`, `scripts/test_rspdx_bridge.py`.

## v0.2.76-alpha (2026-12-16) — M17 Digital Voice

A user asked for M17, the open ham digital voice mode (2 m / 70 cm). SDRME_SDR now decodes it by itself, voice included.

- **M17 mode**: new **M17** button in the Demodulator's digital row and in the **Digital** mode pills (after NXDN). Default filter 12.5 kHz (8 to 16 kHz). Also available on receivers 2 to 6.
- **What it shows**: caller (**SRC**) and destination (**DST**, `@ALL` broadcast, `#` hashed addresses) callsigns, **CAN**, stream type (voice, voice + data, data), encryption, and the META field: the station's **text message**, **GNSS position** or extended callsign. The strip has a diagnostic line (`Sync · LSF · Stream · Pkt · lost · FEC · AFC · Codec 2 3200`).
- **M17 Log**: one entry per transmission with the callsigns, type, CAN, length, lost frames and the text / position; **packet mode** SMS messages are logged too. Copy, Save (`m17-log`) and Clear.
- **Voice**: Codec 2 3200 (and 1600 in voice + data streams), decoded by codec2 1.2.0 inside the existing FreeDV decoder process (new `codec2` frame message on its WebSocket), so the RSP1A bridge is untouched and nothing new needs installing. Encrypted streams are muted.
- **Late entry**: tuning in mid-call gets the callsigns from the LICH within about 240 ms and starts the voice as soon as the stream type is known.
- **Signal identifier**: recognises M17 (LSF / stream / packet sync words) and offers *Switch to M17*.
- **Digital Voice Lab**: M17 test carrier on 145.605 MHz (voice SP5WWP → M17-M17 C, CAN 3, META text "SDRME RF sim", then an SMS packet).
- **Tools**: `npm run make:m17-iq` (writes an M17 I/Q WAV for I/Q WAV playback), `npm run test:m17-replay -- <iq.wav> [offsetHz] [--wav speech.wav] [--c2out frames.c2]` (decode a recording), `npm run test:m17` (31 checks).
- **Credits**: the M17 specification and libm17 (GPL-2.0-or-later) were used as references only; Settings > Licences and THIRD_PARTY_NOTICES.md list them, and the codec2 entry now mentions M17.
- **Code**: `src/dsp/m17.ts` (decoder and test transmitter), `src/dsp/m17Codec2Client.ts`, `src/data/m17DemoVoice.ts`, `bridge/freedv/freedv_libs.py` (`Codec2Speech`), `bridge/freedv_server.py`, `scripts/test-m17.ts`, `scripts/replay-m17.ts`, `scripts/make-m17-iq.ts`.
- **Not yet**: tested only on synthetic signals so far (no live M17 station heard yet); encrypted voice, M17 over IP and BERT measurements are not decoded.

## v0.2.75-alpha (2026-12-16) — Licence and Credits

SDRME_SDR is shared for free. Every third-party part was checked and listed with its licence, and the app now has a licence of its own.

- **Licence**: SDRME_SDR is free software under the **GNU GPL v3.0 or later** (`LICENSE`). Before this it had no licence at all, which legally meant nobody else could copy or change it, and that did not fit the GPL parts already in the installer.
- **THIRD_PARTY_NOTICES.md**: every part the app builds in, the installer ships, you install or download yourself, or that was only used as a reference, with its licence, a plain-English summary of what sharing requires, and the patent notes (AMBE / IMBE: DVSI; HD Radio / HDC: Xperi; TETRA codec: ETSI).
- **licenses/** folder with the full licence texts, now also in the installer under `resources\licenses`. Fixed on the way: the HD Radio library came with only a short GPL notice (now the full GPL-3.0 text), the RTL-SDR driver came with no licence text (now GPL-2.0), and the bridge's Python, numpy, websockets and pyserial licences were not shipped (now they are).
- **Settings > Licences**: the same list in the app, grouped by how each part reaches you, with links to the licence and notices. **About** keeps a short summary and a button to it. Desktop app: **Help > Licences and Credits** and **Help > Open Licence Folder**.
- **Checked and fine**: the D-Star decoder does not use DSD's few GPL-2.0-only files; the TETRA codec is never in the repository or the installer; the SDRplay API is not shipped. Corrected the README line that called all Argos Translate models MIT / CC0 (each model has its own licence).
- **Code**: `src/data/thirdPartyCredits.ts`, `src/components/LicencesPanel.tsx`, `scripts/gen-licenses.ts` (`npm run gen:licenses`), `desktop/build_bridge.py`, `desktop/electron-builder.yml`, `desktop/stage.mjs`, `desktop/main.mjs`.
- **Patent status**: Settings > Licences and THIRD_PARTY_NOTICES.md list the DVSI patents as Google Patents shows them: IMBE (P25 Phase 1) and the original AMBE (D-Star) patents have expired; the AMBE+2 half-rate patent (DMR, YSF, NXDN, P25 Phase 2) is active in the US until 20 May 2028 and expired in Europe in March 2024. M17 and FreeDV use the open Codec 2 / RADE codecs. A reminder to re-check in May 2028 is in OPEN-ITEMS.
- **New test**: `npm run test:credits`.
- This is a factual list of licences, not legal advice.

## v0.2.74-alpha (2026-12-16) — P25 With Nothing to Set

A user asked whether P25 needs C4FM / LSM and Follow CC set by hand, and pointed out that with the left panel folded and P25 picked from the new mode pills, those options could not be seen. Now they are found by themselves and are also right under the frequency.

- **Modulation Auto** (new default): P25 tries **C4FM** and **LSM** (simulcast CQPSK) for about 1.5 s each, scores the frames each one decodes, and keeps the better one (C4FM on a tie; LSM has to be clearly better). It keeps trying both until a signal comes, then stays on its choice through pauses until you retune more than 3 kHz or change mode. **C4FM** and **LSM** still force one. In Auto the modulation in use is underlined, and the Demodulator header reads e.g. *APCO P25 Auto · LSM*.
- **Auto-follow control channel** (new, on by default): once 3 control-channel messages (TSBKs) decode on the VFO frequency, **Follow CC** switches on by itself and the receiver follows the calls (Phase 1 and Phase 2). Switch Follow CC off by hand and it stays off on that control channel until you tune elsewhere. With Auto-follow off, the Follow CC button lights amber when a control channel is found.
- **P25 controls under the VFO**: the decoder strip under the frequency now holds **Auto | C4FM | LSM**, **Follow CC**, **Return CC** (during a call) and **Trunk ▾**, a pop-up with Auto-follow, Mute Encrypted, Skip Data, Hold / Release and the recent calls. They work with the left panel folded or hidden; the left panel has the same controls.
- **Phase 1 / Phase 2**: still nothing to choose. Phase 1 decodes on any P25 frequency; Phase 2 is decoded while following the control channel (which gives the slot and the unscrambling code).
- **No flicker**: the decoder strip (all digital modes) is now always one line, 34 px, instead of wrapping onto a second line when the text was long, so the spectrum and waterfall never move; long text is cut at the right edge (the diagnostics are in the tooltip). The Trunk pop-up floats over the page.
- **Remembered**: modulation and Auto-follow are saved with the session. Follow CC itself always starts off.
- **Identify signal**: *Switch to P25* no longer changes the modulation when it is on Auto.
- **Code**: `src/dsp/p25ModAuto.ts`, `src/utils/p25Controls.ts`, `src/components/P25QuickControls.tsx`; `P25ModulationSetting` in `types/sdr.ts`; `DigitalProtocolSuite.updateP25ModAuto`, `P25Decoder.getQualityCounters` / `getTrunkRole`.
- **New test**: `npm run test:p25-auto` (22 checks). `npm run test:p25 -- <iq.wav> auto` replays a recording with Auto.
- **Tested here**: `npm run test:p25-auto`, `npm run test:mode-pills`, `npm run lint`, `npm run build`; a user's control-channel recording with `test:p25` in auto, c4fm and lsm (all three decode it; Auto locks within about 7 s); the RF Sim P25 trunked control channel in a headless browser (Auto-follow switched on by itself and followed Phase 1 and Phase 2 calls; strip height 34 px throughout). Not yet tried live on air.

## v0.2.73-alpha (2026-12-16) — Mode Pills Under the VFO

A user asked to move the frequency display up and add a row of small pill buttons for the base modes (Digital, AM, NFM, WFM, LSB, USB, CW), with Digital leading to POCSAG, FreeDV, DMR, YSF and the other decoders.

- **Mode pills** under the frequency readout (the readout now sits at the top of the faceplate): **Digital**, **AM**, **NFM**, **WFM**, **LSB**, **USB**, **CW**.
- **Digital** swaps the same row for the decoders: **‹ Digital**, **POCSAG**, **FreeDV**, **DMR**, **YSF**, **P25**, **NXDN**, **D-STAR**, **TETRA**. Pressing Digital only shows the decoders; the mode changes when one is picked. **‹ Digital** goes back to the base modes.
- **Always in sync**: the current mode's pill is lit amber (and Digital while any decoder runs). The pills call the same handler as the Demodulator buttons (`handleChangeMode`), so mode, bandwidth, step and decoder reset behave exactly the same, and the row follows any mode change (Demodulator, Frequency Manager, band buttons, CAT, Identify signal).
- **Extra receivers**: with RX2..RX6 selected the pills show and set that receiver's mode (like its mode list in the Receivers panel); POCSAG and TETRA, which extra receivers cannot run, are greyed out.
- **No flicker**: the pill row has a fixed 20 px height and takes no width of its own, so pressing a pill or swapping rows never moves anything above the spectrum. Adding the row makes the VFO faceplate 13 px taller once (measured: 109 to 122 px on one line, 195 to 208 px when it wraps); it does not change while you use it.
- **Every display style**: the pills are the faceplate's keycaps, fully rounded, outside the readout window, so they look the same with Classic, Amber LCD, Light Amber LCD, Teal VFD and Green LCD, in dark and light themes (screenshots in the PR).
- **Code**: `src/utils/modePills.ts` (rows, lit rule), `VfoDisplay` props `onChangeMode` / `allowedModes`, `.radio-keycap.mode-pill` in `src/index.css`.
- **New test**: `npm run test:mode-pills` (53 checks).
- **Tested here**: `npm run test:mode-pills`, `npm run test:vfo-styles`, `npm run lint`, `npm run build`, and the running app in a headless browser (pill to Demodulator and back, Digital swap, extra receiver, faceplate height). Not yet tried live.

## v0.2.72-alpha (2026-12-16) — Left Panel Tidy: SDRMe Spectrum, Collapse All, Wideband NB in Noise Filter

A user asked for three left-panel changes.

- **App name**: the top bar says **SDRMe Spectrum** instead of *RSP1A Spectrum*, since the app also runs RTL-SDR radios and I/Q recordings. The browser tab title follows. The desktop window title (*SDRME_SDR*), the installer name and every RSP1A hardware label (RSP1A Setup, RSP1A bridge, RSP1A controls) are unchanged.
- **Expand all / Collapse all**: two small buttons at the top of the left panel open or fold every section (Signal Source, Demodulator, Audio Output, CAT Control, Audio / Baseband Recorder, Noise Filter) at once. Header buttons (NR Active, CAT On, SDR Setup) keep working while folded, and the choice is remembered like a single section's. The Audio Spectrum & Oscilloscope row under the waterfall is not part of it, and the buttons sit in the left panel only, so the spectrum and waterfall never move or flicker.
- **Wideband NB moved** from *Signal Source > RF Front-End Tools* into the **Noise Filter** section, between the Impulse Noise Blanker and Auto Notch, labelled *Wideband NB (I/Q, bridge)* with a **WNB On / Off** button. Same setting, same 2.0× to 15× threshold with the v0.2.70 Extreme tag and hint, still SDR Live only; your saved setting carries over.

## v0.2.71-alpha (2026-12-16) — Frequency Display Styles

A user asked for style options on the frequency display, like the S-Meter ones: keep the current look, and add vintage looks taken from photos of backlit radio LCDs and a VFD clock. Only the colours and illumination come from the photos; the content of the readout stays as it is.

- **Settings > Appearance > Frequency Display**, with a live preview of each style:
  - **Classic** (default): the original dark window with white digits.
  - **Amber LCD**: deep orange backlight with dark segments.
  - **Light Amber LCD**: pale amber backlight with black segments.
  - **Teal VFD**: glowing blue-green vacuum fluorescent digits on a dark glass.
  - **Green LCD**: yellow-green backlight with dark segments.
- In the LCD styles the unused leading zeros show as faint "ghost" segments and the digits cast a slight shadow on the backplate; in the VFD style the digits glow. The mode, BW and FS line and "MHz" take the display's colours.
- **Independent of the S-Meter style**: each is saved on its own (`localStorage` key `sdrme.vfoDisplayStyle`), so any display can be paired with any meter. Settings Export / Import carries it like the other `sdrme.*` settings.
- **No layout shift**: the styles change only colours, backgrounds and shadows, never sizes, fonts, padding or border widths, so switching never moves the spectrum or waterfall (no FFT flicker). Measured in the running app: the VFO window is the same 320 x 77 px in every style.
- The same look in every app theme (Dark, Black, Night, Green, Light, Sepia); Classic still follows the theme as before.
- **Code**: `VfoDisplayStyle`, `VFO_DISPLAY_STYLES`, `loadVfoDisplayStyle()` / `saveVfoDisplayStyle()` (`src/utils/appearance.ts`); `VfoDisplay` takes `vfoStyle` and sets `data-vfo-style` on `.radio-vfo-window`, its parts carry `vfo-digit-on / -dim / -off`, `vfo-dot`, `vfo-unit`, `vfo-info`, `vfo-mode` hook classes; the colours are in `src/index.css`. `VfoWindowPreview` draws the Settings previews with the same markup.
- **New test**: `npm run test:vfo-styles` (26 checks: default and fallback, save / load of every style, S-Meter key untouched, CSS present per style, paint-only properties).
- **Tested here**: `npm run test:vfo-styles`, `npm run lint`, `npm run build`, and every style in the running app (headless browser, screenshots in the PR). Not yet tried live.

## v0.2.70-alpha (2026-12-16) — Wideband NB Extreme Range (2.0×)

A user asked whether the Wideband NB could go stronger than 3.0×, down to 2.0× as an extreme setting.

- **Threshold slider** in *Signal Source > RF Front-End Tools* now goes from 15× down to **2.0×** (was 3.0×); the bridge accepts 2.0 to 20 (was 2.5 to 20). Below 3.0× the value turns amber with an **Extreme** tag and a one-line warning.
- **Why a limit**: the blanker compares each sample with the average noise level. Plain receiver noise crosses 3× that level 0.9 % of the time but 2× about 4.4 % of the time, and every crossing blanks about 5 µs, so an uncapped 2.0× zeroed about a third of plain noise and cost ~4 dB on a carrier. Below ~1.45× so much noise crosses that the blanker treats it as a strong signal and switches itself off, so **2.0× is the practical floor**.
- **Cap in the extreme range**: peaks at 3× and above are always blanked, exactly as at 3.0×; the extra, weaker peaks are blanked strongest first only until the blanking would cover about 10 % of the signal. Measured (`npm run test:rf-bridge`): 2.0× on plain noise blanks 9.5 % and costs ~1.1 dB; with sparse strong clicks it is 1.7 dB worse than 3.0× (it blanks noise it doesn't need to); with dense clicks (40 000 / s) it matches 3.0× and both beat 6.0× by ~5 dB. On a user's 6.825 MHz recording 2.0× blanks 9.5 % (3.0×: 5.7 %).
- Status `wb_nb` adds `capped` (batches where the cap applied). Settings 3.0× and up are unchanged.

## v0.2.69-alpha (2026-12-16) — I/Q WAV Transport Controls

A user asked for pause, rewind, forward, play and stop when playing an I/Q baseband recording, with rewind / forward steps of 5, 15, 30 seconds or a custom value.

- **Transport row** under the loaded file in **Signal Source > I/Q WAV**: **Stop** (back to the start), **Rewind**, **Play / Pause**, **Forward** and **Loop**.
- **Skip step**: **5s**, **15s** (default), **30s** or **Custom** (1 to 3600 s, typed in the box next to it). Remembered between sessions (`localStorage` key `sdrme.iqSkipStepSec`). Rewind stops at the start and Forward at the last sample.
- **Seek bar** with the elapsed time on the left and the total length on the right (m:ss, or h:mm:ss for long files). Drag or click it to jump anywhere, also while paused or stopped.
- **Loop** is on by default, as before (the file repeats). With Loop off, playback stops at the end and goes back to the start.
- **Pause freezes the display**: while paused or stopped no new samples go through the DSP, so the spectrum and waterfall hold their last frame (no blank frame, no flicker) and the audio goes quiet. Play carries on from the same sample.
- **No layout shift**: every row of the controls has a fixed height and the position display updates inside its own small component (4 times a second), so the rest of the app and the spectrum do not re-render while a file plays.
- **Code**: `IqWavPlayer` (`src/dsp/iqFileParser.ts`) gained `play()`, `pause()`, `stop()`, `seekSec()`, `skipSec()`, `setLoop()`, `getPositionSec()`, `getState()`; `readBlock()` returns `null` while paused or stopped. New `src/components/IqWavTransport.tsx` and `src/utils/playbackTime.ts`.
- **New test**: `npm run test:iq-transport` (20 checks: play / pause / stop, rewind and forward clamping, seek while stopped, loop on and off at the end, time format, custom step limits).
- **Tested here**: `npm run test:iq-transport`, `npm run lint`, `npm run build`, and the controls in the running app with a synthetic I/Q WAV (headless browser). Not yet tried live.

## v0.2.68-alpha (2026-12-16) — RF Sim moved to Settings

A user asked whether the RF Sim tab needs to stay on Signal Source. It is a test source, so it now lives in Settings.

- **Signal Source** shows **SDR Live** and **I/Q WAV** only. The **RF Sim** tab comes back when **Settings > RF Simulator > Show RF Sim in Signal Source** is on (off by default; remembered as `sdrme.showRfSim`, carried by Export / Import). The tab also has **Use RF Sim now**.
- **Start-up without RF Sim**: where the app used to fall back to the simulator (first start, last source RF Sim, or an I/Q WAV that cannot be reopened), it now starts on **SDR Live, not connected**, at the same frequency. It does not connect by itself in that case; it does once you pick SDR Live or the radio connects, as before.
- Switching the setting off while RF Sim is playing moves to SDR Live (not connected). The signal generator, the Digital Voice Lab presets and every test that uses them (`npm run test:pocsag` etc.) are unchanged.
- The connection-error tip and the Roadmap now point to Settings > RF Simulator (Roadmap item has an *Open RF Simulator settings* button).
- **Tested here**: `npm run lint`, `npm run build`, `npm run test:pocsag`, and a Chromium run of the built app: fresh start shows SDR Live / I/Q WAV only and saves no auto-connect; switching the setting on shows RF Sim and *Use RF Sim now* plays the 40 m test band; switching it off moves to SDR Live; the choice survives a reload.

## v0.2.67-alpha (2026-12-16) — No Flicker on SW Schedule Identify

With SW Schedule *Identify on the VFO* on, the whole screen flickered every time a station was identified; the FFT and waterfall must stay smooth.

- **Cause**: the EiBi line under the VFO changed height with what it showed. The amber station pill (13 px text, v0.2.61-alpha) is a few pixels taller than the dark *No scheduled broadcast* text, long entries could wrap to a second line, and the line disappeared completely outside 10 kHz to 30 MHz. Each change moved everything below it (frames of a user's screen recording show the Receivers row jumping by 2 px back and forth while tuning) and resized the spectrum and waterfall. A resize clears a canvas, and the resize ran one frame after the draw, so each identify showed one blank frame.
- **The EiBi line now has one fixed height** (34 px, single line, long text cut with "…") whatever it shows, and it stays on screen while *Identify on the VFO* is on and a schedule is loaded. Outside the schedule's range it reads *Outside the shortwave schedule range (10 kHz to 30 MHz)* instead of vanishing.
- **Spectrum and waterfall never show a blank frame on a resize** (any cause: the left panel, a window resize, a panel opening): the canvases are resized at the start of the same frame that draws them. The 3D spectrum redraws at once after a resize even when its audio-safety governor is throttling, and the Canvas2D fallback waterfall (no WebGL2) keeps its history instead of starting black.
- **Tested here**: `npm run lint`, `npm run build`. Needs a check on the live receiver (see OPEN-ITEMS).
- Version number: 0.2.67-alpha because 0.2.65-alpha is the FreeDV decoder (PR 52) and 0.2.66-alpha the Screen MP4 Low fix (PR 53).

## v0.2.66-alpha (2026-12-16) — Screen MP4 Low Quality Fix

After PR 51 the video recorder's **Low** setting saved a completely pixelated video.

- **What changed and what didn't**: the screen recorder code (`src/utils/screenRecorder.ts`, the desktop app's capture handler and the Electron version) had not changed since v0.2.32-alpha, so no recent commit (PR 51 or v0.2.60–0.2.63) altered it. The old Low preset (720p, 15 fps, 1.5 Mb/s) was simply too thin: Chromium / Edge's H.264 encoder turns a moving waterfall into blocks at that rate and frame rate, and a busier screen or a browser update is enough to tip it over.
- **Low is now 720p 30 fps 2.5 Mb/s** (still about a third of High). Medium, High and Ultra are unchanged.
- **Bitrate follows the real picture**: if the browser captures a bigger picture than the preset asked for, the recorder asks again for the preset's height and never gives the encoder less than 0.06 bit per pixel of what is really captured.
- **Sharper text**: the captured video is marked as detailed content (`contentHint = 'detail'`), so encoders that honour it keep resolution rather than smearing text.
- **Shows what it records**: while recording and in the *Saved* message, the line under **Screen MP4** shows the size, frame rate, bitrate and codec, e.g. `1280×720 · 30 fps · 2.5 Mb/s · H.264 MP4`.
- **Tested here**: `npm run lint`, `npm run build`; capture size and frame-rate constraints checked in headless Chromium (VP9, since that build has no H.264). Needs a check on Windows with H.264 (see OPEN-ITEMS).
- Version number: 0.2.66-alpha because 0.2.65-alpha is the FreeDV decoder (PR 52).

## v0.2.65-alpha (2026-12-16) — FreeDV Digital Voice (RADE + classic modes)

A user asked whether a decoder for **FreeDV**, the open digital voice mode hams use on HF, could be added, and to add both the classic modes and RADE. Built on top of v0.2.64-alpha (branch `feature/freedv-decoder`, stacked on `feature/rf-sensitivity-selectivity`).

- **New mode FreeDV** (Demodulator > digital row > **FreeDV**; also on receivers 2 to 6): tune the FreeDV signal in USB (the suppressed carrier sits on the VFO, the modem lies 100 to 3000 Hz above it). The app demodulates USB with a fixed 100-3000 Hz passband (no noise filter, notch or squelch, which would damage the OFDM carriers), streams it at 8 kHz to the FreeDV decoder and plays the **decoded speech** instead of the modem hiss. The AI voice filters still work on the decoded speech; Voice Transcription transcribes it.
- **Modes**: **Auto** (default: RADE V1, 700D, 700E and 1600 all run at once and the one in sync plays), **RADE V1** (the current FreeDV default on 20 / 40 m, FARGAN 16 kHz speech), **RADE V2** (newer, selectable only, not in Auto), **700D**, **700E**, **1600**.
- **What you see**: the strip under the frequency shows the mode in sync, SNR, frequency offset and CPU; the FreeDV panel shows the same line, a **Heard** list of callsigns with time and mode, and a tuning hint. The **callsign** the station sends is decoded: RADE V1 end-of-over text and the classic modes' reliable text (700D / 700E / 1600). RADE V2 sends no callsign.
- **Hear signal when not in sync** (off by default): plays the raw modem audio at -12 dB while nothing is decoded, to help tuning.
- **Glitch-free design**: codec2 (classic modes) and rade_c (RADE, a C port with Opus/FARGAN) run in their **own process**, `bridge/freedv_server.py` on 127.0.0.1:8767 at below-normal priority, like the Whisper engine, never inside the RSP1A bridge. The app starts it on first use. Measured on the cloud test machine: RADE V1 alone ~2.5 % of one core, Auto ~3.5 %. If the decoder falls behind more than 1.5 s, old audio is dropped rather than queued.
- **Nothing to install**: the Windows libraries (`bridge/freedv/win64/libcodec2.dll`, `librade.dll`, statically linked, cross-built from codec2 1.2.0 and rade_c 28d4483) are in the repository and bundled into the installer. From source, the only Python packages needed are the bridge's (`websockets`, `numpy`).
- **CAT**: FreeDV reports as USB (Kenwood mode 2); a program setting USB while FreeDV is selected keeps FreeDV.
- **Memories / SDR-Console export**: FreeDV exports as USB 100-3000 Hz.
- **New tests**: `npm run test:freedv` = `scripts/test_freedv.py` (library loads, RADE V1 callsign text 20 / 20 through noise and corrupted frames rejected, every mode decodes in its own mode and in Auto, no false sync on noise or on analog SSB speech, optional off-air file) and `scripts/test-freedv.ts` (synthetic RADE V1 and 700D signals at 250 kSPS with callsign KD2FAB through the real `SdrDemodulator` FREEDV path and the decoder process: sync, the right decoder playing, callsign shown, speech out; the same signal received in LSB does not decode). `scripts/freedv_signal.py` makes FreeDV test signals (audio or I/Q WAV).
- **Tested here**: synthetic signals for all modes, and a **real off-air RADE V1 recording** (rade_c's `FDV_offair.wav`, 326 s): 96-97 % in sync, 314 s of speech, callsigns **VK3TPM** and **VK5KVA** decoded. None of the project's own HF recordings contain FreeDV, so it is **not yet tried on a user's radio**.
- **Licences**: codec2 LGPL-2.1, rade_c BSD-2-Clause, Opus BSD-3-Clause, rade_text port BSD-2 (all in `bridge/freedv/`, see `bridge/freedv/README.md`).

## v0.2.64-alpha (2026-12-15) — RF Sensitivity & Selectivity

Improves the received signal itself, before any audio processing (a user asked what can be done beyond audio filters).

- **Steep channel filters for CW, NFM and every digital mode** (`src/dsp/channelTools.ts`, `demodulator.ts`): CW, NFM, DMR, YSF, P25, D-Star, NXDN, TETRA and POCSAG now use the same steep linear-phase Kaiser FIR as SSB / AM instead of a 4th-order Butterworth. A carrier on the next 12.5 kHz channel was only about 24 dB down (6 dB at the neighbour's near edge); it is now **90 to 100 dB** down. A CW signal 500 Hz away with a 500 Hz filter: **98 dB** down (was ~24 dB). The edge sits where the old -3 dB point was, so the noise bandwidth (weak-signal SNR) is unchanged, and the digital modes get a linear-phase filter. WFM keeps its filter (FM neighbours are already removed in the bridge). A user's DMR recording decodes exactly as before: 1461 AMBE frames, 0 bits corrected, signal quality 84-92 %.
- **CW narrow decode filter** (CW strip, **Narrow decode filter**, on by default): the Morse decoder listens through a 60-160 Hz filter that finds and follows the CW tone inside the passband and narrows with the keying speed. Listening audio is unchanged. On a synthetic 20 WPM signal 80 Hz off the VFO it decodes 94-97 % of the text at **3 dB** SNR in 500 Hz, where the 500 Hz filter alone already fails at 6 dB (about 6 dB more sensitive).
- **I/Q Notch (before demod)** (Noise Filter panel, off by default; AM, USB, LSB): finds up to 3 steady carriers / whistles in the channel and removes them before the AGC and the detector, so a heterodyne no longer pumps the volume or beats with an AM carrier (the AM station's own carrier is protected). Test: an AM station with a 2.3 kHz heterodyne went from 4.9 dB to 37.6 dB clean-to-error; a clean station is left alone. Keep it off for RTTY / FT8 / SSTV.
- **Wideband noise blanker in the bridge** (Signal Source > *RF Front-End Tools* > **Wideband NB**, with **Threshold**; `bridge/rf_tools.py`): blanks impulses on the full-rate stream (2-10 MSPS) before the receivers, HD Radio and the waterfall, where clicks are shortest and tallest. Threshold relative to a median level that strong signals and the impulses themselves do not raise; 1 µs before / 4 µs after each hit; a block with more than 20 % over the threshold is left alone. Test (real bridge DSP, 2 MSPS): 1000 impulses per second cost 8.9 dB of SNR in a 2.8 kHz channel, the blanker recovers all of it (0.1 dB from the impulse-free signal), carrier level unchanged; 0 % blanked on noise, a strong carrier and 20 FM broadcast carriers. Works with the RSP1A and the RTL-SDR.
- **Optimize gain** (RF Front-End Tools > **Optimize**): the bridge steps the front-end gain for ~10 s (RSP1A: every LNA state, IF AGC frozen; RTL-SDR: up to 12 tuner gains, AGC off), measures the band's noise floor, ADC peak and overload at each step, and keeps the **least gain within 0.7 dB of the best SNR** with at least 6 dB ADC headroom. A table shows every step; the message says whether antenna noise dominates, the ADC headroom limits, or an antenna LNA (Bias-T) would help. LNA Auto (RSP1A) / tuner Auto (RTL-SDR) is switched off; IF AGC is restored. **Stop** cancels; retuning more than 250 kHz aborts.
- **IF AGC setpoint** (RSP1A, -50 to -15 dBFS, default -30 as before): lower leaves more headroom for strong stations elsewhere in the span.
- **ADC resolution readout**: RF Front-End Tools shows the converter's bits and rate plus the span's noise floor. RSP1A: 14-bit up to 6 MSPS (spans ≤ 6 MHz, Low-IF 1.62 MHz), 12-bit at 8 MSPS (8 MHz span, IF 2.05M), 8-bit at 10 MHz; an amber note appears below 14 bits.
- **RTL-SDR**: the 250 kHz and 500 kHz spans now sample at 2 MSPS (was 1 MSPS; ~3 dB more dynamic range after decimation) and the tuner's analog filter narrows to 325 / 650 kHz on those spans, so strong signals outside the span stay out of the 8-bit ADC.
- **Voice Transcription: spoken callsigns become callsigns** ("if an actual callsign is recognized, do it"). With **Ham-radio vocabulary** on, Whisper writes callsigns the way they are spelled on the air ("Kilo Delta II Foxtrot Alpha Bravo"). A new setting, **Spoken callsigns → KD2FAB (highlight)** (on by default), turns a run of NATO / ITU phonetics and spoken digits into the callsign, **only when the result is a valid amateur callsign** (ITU-style prefix, 1 or 2 digits, 1 to 4 letter suffix; also `EA8 stroke ...`, `/P` portable, `/M` mobile, `/MM` maritime mobile, `/QRP`, `/7`). Anything else stays as spoken ("Kilo Lima" alone, "Hotel", "golf with Mike", "five nine"). It understands Whisper's variants: *II* for two, *niner*, *Alfa / Alpha*, *Juliet / Juliett*, *Whisky / Whiskey*, *X-ray / X ray / Xray*, *Fox trot*, ITU *Nadazero ... Novenine*, a hesitation like *uh* in the middle, and pieces Whisper already wrote as letters ("KD2 Foxtrot Alpha Bravo"). Callsigns, converted or already written (W1AW), are **highlighted** in amber; hovering a converted one shows what was heard. The filter finds both the callsign and the spoken words; **Copy**, **.txt** and **.csv** carry the callsigns. Turning the setting off shows the text exactly as Whisper wrote it (nothing is lost). New `src/dsp/callsignPhonetics.ts`, test `npm run test:callsigns` (62 checks).
- **New tests**: `npm run test:rf-select` (channel rejection for 9 modes, in-channel level, CW narrow decode at 12 / 6 / 3 / 0 dB, I/Q notch) and `npm run test:rf-bridge` (wideband NB through the real bridge DSP, NB on clean signals, Optimize gain on a simulated receiver, ADC and RTL-SDR tables).
- **Tested here**: all of the above plus `npm run lint`, `npm run build`, and the existing `test:pocsag`, `test:afc`, `test:cw-alias`, `test:ssb-edges`, `test:multirx`, `test:audio-level`, `test:drm`, `test:lna`, `test:wideband`, `test_bridge_decimator.py`, `test:vfo-round`, `test:sdrc-memories`, `test:eibi`. The new panel was checked in Chromium against the real bridge server running on a simulated RSP1A (Optimize gain run to the end, Wideband NB on, no page errors). Not yet tried on the real RSP1A or RTL-SDR. On a user's 6825 kHz CW recording neither filter setting decodes cleanly, so there is no on-air CW result yet.

## v0.2.63-alpha (2026-12-14) — Friendly Connection Errors, Technical Log & Visual Roadmap Infographic

- **User-Friendly Connection Error Pop-Up (`src/components/ConnectionErrorModal.tsx`, `src/utils/friendlyErrors.ts`)**:
  - Raw USB/libusb errors and Python bridge tracebacks (such as `usb_open error -3` / `LIBUSB_ERROR_ACCESS`, missing `rtlsdr.dll`, SDRplay API issues, busy/unplugged radios, or bridge connection drops) are no longer dumped directly inside the Signal Source sidebar.
  - Instead, SDRME_SDR pops up a clear, plain-language dialog explaining what happened and giving a numbered **What to try** checklist (for example, closing another SDR app holding the dongle or installing WinUSB via Zadig), with one-click **Try Again**, **SDR Setup**, and **Technical Log** buttons.
  - The left **Signal Source** panel now displays a calm one-line status with quick **What to do…** and **Technical Log** buttons.
- **Persistent Technical Log (`Settings → Technical Log` & On-Disk Log File)**:
  - All raw bridge stderr/stdout tracebacks, hardware probe failures, server startup info, and WebSocket connection errors are automatically written with UTC timestamps to a rotating log file (`sdrme_technical.log`, rotating to `sdrme_technical.prev.log` at 2 MB):
    - **Windows Desktop App**: `%LOCALAPPDATA%\SDRME_SDR\logs\sdrme_technical.log`
    - **Running from source (`npm run dev`)**: `<repo>\logs\sdrme_technical.log`
  - Accessible directly inside the app via **Settings → Technical Log** (with search filter, Errors & Warnings filter, Copy path, Copy log, Download `.log`, Refresh, and Clear), or from the desktop app menu bar via **Help → Technical Log...** and **Help → Open Log Folder**.
  - Log API routes (`/api/logs`, `/api/logs/append`, `/api/logs/clear`) are strictly restricted to loopback (`127.0.0.1` / `::1`).
- **Published Visual Roadmap & System Infographic (`docs/ROADMAP.md`, `docs/roadmap-infographic.svg`)**:
  - Single-source roadmap data (`src/data/roadmapData.ts`) and deterministic generator (`npm run gen:roadmap`) publish an always-current visual SVG flowchart infographic directly in GitHub (`docs/ROADMAP.md`) and inside **Settings → Roadmap** (with interactive Flow view, Infographic Poster view, and SVG download).

## v0.2.62-alpha (2026-12-14) — RTL-SDR Blog V3 & V4 Native Support

- **Native RTL-SDR Blog V3 & V4 Driver (`bridge/rtlsdr_driver.py`)**:
  - Direct `ctypes` binding to `rtlsdr.dll` / `librtlsdr.so` / `librtlsdr.dylib` — zero extra Python packages needed beyond `websockets` + `numpy`.
  - Automatically detects **RTL-SDR Blog V4** (R828D tuner with built-in 28.8 MHz HF upconverter, tuning **500 kHz – 1.766 GHz** natively in Quadrature mode) and **RTL-SDR Blog V3** (R820T2 tuner, **24 MHz – 1.766 GHz** Quadrature plus automatic **Q-branch Direct Sampling** below 24 MHz for **500 kHz – 24 MHz** HF), as well as generic RTL2832U dongles.
  - Feeds the existing wideband FFT (`SPC2` up to 128k bins), main 250 kSPS DDC (`IQDC`), multi-receiver `IQDX` streams, HD Radio, CAT, and TETRA pipelines using exact integer-multiple sample rates (`250 kHz`, `500 kHz`, `1 MHz`, `1.5 MHz`, `2 MHz`, `2.5 MHz`, `3 MHz` → zero-drift decimation to 250 kSPS).
  - Also adds `--rtl-tcp host:port` relay support alongside `--driver auto|sdrplay|rtlsdr`, `--device-index`, and `--device-serial`.
  - Includes a built-in V4 driver check: if tuning below 24 MHz fails on an RTL-SDR Blog V4 because an older non-Blog Osmocom `rtlsdr.dll` is loaded, an amber banner warns you and points to the one-command downloader (`python bridge/rtlsdr/fetch_rtlsdr_dll.py`).
- **Multi-Hardware Selector & Dynamic RTL-SDR Front-End Controls**:
  - **Signal Source → SDR Live** now probes both **SDRplay API** and **RTL-SDR Driver**, listing every attached RSP1A and RTL-SDR V3 / V4 in a **Hardware** selector (or **Auto** to attach the first available radio).
  - When an RTL-SDR is selected or connected, the front-end panel and toolbar **BW** selector dynamically switch to RTL-SDR controls:
    - **Bandwidth**: `250 kHz` – `3 MHz`.
    - **Tuner RF Gain**: snaps to the dongle's exact hardware gain table (e.g. `0.0` – `49.6 dB` on R820T2 / R828D) plus **Auto** (hardware Tuner AGC) and an **ADC OVERLOAD** indicator.
    - **HF / Direct Sampling**: `Auto` / `Off` / `Q-Branch` / `I-Branch` with live active mode status and V3 vs V4 guidance.
    - **Freq Correction (PPM)**: `-100` to `+100 ppm` slider with quick `0` reset.
    - **Toggles**: **I/Q Mirror Cancel**, **RTL Digital AGC**, **Offset Tuning**, and **Bias-T 4.5V** (automatically switched off on disconnect and never restored on restart for antenna safety).
- **Windows Installer & Driver Helper**:
  - Added `bridge/rtlsdr/fetch_rtlsdr_dll.py` to download the official x64 RTL-SDR Blog V4 `rtlsdr.dll` (backwards-compatible with V3 and generic RTL2832U dongles) into `bridge/rtlsdr/win64/`.
  - `desktop/build_bridge.py` and `.github/workflows/desktop-build.yml` automatically fetch and bundle `rtlsdr.dll` inside the Windows desktop installer (`_internal/rtlsdr/`).
- **Live verification**: RTL-SDR Blog V3 hardware detection, automatic Direct Sampling switching, and live reception in a live test (2026-12-14); Blog V4 live confirmation pending.

## v0.2.61-alpha (2026-12-14) — 3D Hardware S-Meters, Radio Faceplate & Voice Transcription Polish

- **Realistic 3D S-Meters & Radio Hardware Faceplate**:
  - New **Settings → Appearance → S-Meter** selector with live visual previews, letting you choose between six physical S-meter styles (all calibrated identically to `S9 = -54 dBFS`, 6 dB/S-unit):
    - **Digital LED Bar (3D)** (default): physical 12-segment LED bargraph module (7 green, 3 yellow/amber, 2 red) inside a raised molded metallic housing with dark interior mask, unlit tinted lenses, glowing lit dies, and peak-hold segment.
    - **Analog — Amber**: warm amber-orange backlit moving-coil S-meter dial (`SIGNAL LEVEL`, boxed `S`, `1 3 5 7 9 +20 +40 +60`, secondary hairline scale) with a smoothly damped red needle, cast dial shadow, mechanical pivot shroud, and curved glass sheen — framed cleanly inside a full-bleed backlit cavity with zero cropping at any width.
    - **Analog — Vintage (FT-101)**: classic incandescent cream-lit analog S-meter inside a deep gunmetal recessed bezel with twin warm top lamp pools, green `S1–S9` / red `+20..+60` arc scale, and dark red-tipped needle — framed cleanly with zero cropping.
    - **Analog — Horizontal (Ivory)** & **Analog — Horizontal (Warm Glow)**: classic clear-acrylic edgewise linear S-meters (in crisp daylight ivory or warm yellowish-amber vintage tungsten backlighting with twin lamp glow) featuring a recessed top movement slot, `S1..S9` baseline, bold crimson `+20..+60` bar, calibrated `dBFS` reference dots, and a top-hanging vermilion-red pointer blade with cast shadow.
    - **Digital Slim Bar**: preserves the original compact gradient bar.
  - **Authentic transceiver panel look**: upgraded the VFO bar to a satin machined faceplate with a recessed glass-fronted VFO frequency window, machined recessed Step tray, and tactile 3D pushbutton keycaps (with backlit LED top bars for active ham bands and HD programs) that adapt cleanly across all 6 themes (Dark, Black, Night, Green, Light, Sepia).
- **Voice Transcription display improvements**:
  - **Continuous text & pause-based paragraphs**: new toggle in **Voice Transcription → Settings** joins consecutive overs on the same receiver, frequency, and mode into flowing text, and the new **Paragraph pause** slider (`Off`, `0.5 s`–`15.0 s`, default `2.5 s`) automatically starts a new paragraph whenever speech pauses longer than the threshold (reflected live on screen as well as in Copy and `.txt` export; `.csv` stays per-segment).
  - **Detachable floating & resizable window**: new **Detach / Dock** button pops Voice Transcription out into a draggable, edge/corner-resizable floating overlay window on top of the FFT (with adjustable background opacity `55%`–`100%`, header collapse, and remembered window position/size) so the spectrum and waterfall keep full vertical space.
  - **Show original text under translation**: new checkbox lets you show or hide the dimmed pre-translation text line underneath translated output (works in both segment view and per-paragraph in continuous view).
  - **Adjustable font size**: new **Font size** slider (`11 px` – `24 px`, default `13 px`) scales the transcript area for comfortable reading from across the desk.
  - **Auto-detected language badge beside Transcribe**: when **Language** is set to **Auto detect**, a live `Detected: ...` badge now sits right next to the **Transcribe** button in the Receivers strip, showing the latest detected language (and translation target when active).
  - **Clean word spacing in offline translations**: fixed SentencePiece detokenization leaving `▁` (U+2581) markers instead of spaces on Portuguese / multi-language target tokens outside the bundled `sentencepiece.model` vocabulary.
- **Interactive Roadmap & System Flowchart (`Settings → Roadmap`)**:
  - New **Roadmap** tab inside **Settings** mapping all 5 stages of SDRME_SDR (RF Front-End → Tuning & Spectrum → Demodulation & DSP → Intelligence/Schedules/Recording/CAT → Platform & Future Milestones) with every function and sub-function clickable.
  - Clicking any function or sub-function highlights upstream/downstream signal flow, displays plain-English details and where to find it, supports **All / Live / Planned** filtering and search, and provides direct jump buttons straight to the corresponding panel or Settings tab.
- **EiBi on-air station highlight**:
  - When a scheduled shortwave station is detected on the tuned frequency in the EiBi bar, the broadcast info now stands out inside a warm amber pill with slightly larger `13 px` text, while the "No scheduled broadcast" message stays dark and subdued.
- **One-shot Squelch Auto push button**:
  - Pressing **Auto** on Squelch (in the main Demodulator panel and on extra receivers `RX2..RX6`) now measures the current channel noise level once at the moment it is pressed, sets the squelch slider to the optimal muting dBFS threshold, and leaves that fixed value alone instead of continuously chasing the noise floor in the background. The slider stays freely adjustable at all times.
- **Spectrum Peak Hold accuracy fix**:
  - Fixed the amber **Peak** trace floating `+7` to `+11 dB` above the live spectrum. Peak Hold previously latched infinite maxima of unsmoothed single-frame FFT noise bins even while turned off. It now tracks the actual displayed spectrum trace, holds detected signal peaks (`> 7.5 dB` above the band noise floor) cleanly at their true dB level while letting random noise-floor grass settle back onto the live trace, and resets flush to the live trace whenever **Peak** is turned on, **Clr** is pressed, or center frequency / span / RF-IF gain changes.

## v0.2.60-alpha (2026-12-13) — Less aggressive LNA Auto + IF AGC & Multi-language Transcription Translation

- **Voice Transcription — Translate to Portuguese, English, and other languages (offline)**:
  - The **Translate to English** checkbox in **Voice Transcription → Settings** is now a **Translate to** selector: **Off (original language)**, **English (`en`)**, **Portuguese (`pt`)**, **Portuguese (Brazil) (`pb`)**, **Spanish (`es`)**, **French (`fr`)**, **German (`de`)**, **Italian (`it`)**, **Dutch (`nl`)**, **Russian (`ru`)**, **Ukrainian (`uk`)**, **Polish (`pl`)**, **Czech (`cs`)**, **Japanese (`ja`)**, **Chinese (`zh`)**, **Korean (`ko`)**, **Arabic (`ar`)**, **Turkish (`tr`)**, **Greek (`el`)**, and **Indonesian (`id`)**.
  - **English** keeps Whisper's fast single-pass translation (zero extra download). **Portuguese** and all other target languages reuse the already-installed **CTranslate2** engine with lightweight offline Argos OpenNMT models (~40 MB per pair, downloaded once on first use into `%LOCALAPPDATA%\SDRME_SDR\translate-models`, or pre-fetched with `python bridge\stt_server.py --download-translate pt`). Also lets `large-v3-turbo` translate.
  - When someone already speaks the chosen target language (e.g., Portuguese on 40 m while *Translate to* is Portuguese), translation is skipped cleanly without round-tripping. For third languages (e.g., Spanish → Portuguese), Whisper pivots to English and CTranslate2 translates to Portuguese in ~30 ms.
  - Transcript lines show the target arrow badge (e.g. **EN→PT**, **ES→PT**, **ES→EN**) plus a compact dimmed line underneath with the original spoken text (handy for callsigns), and `.txt` / `.csv` exports record the target language.
  - Requires `sentencepiece` (added to `bridge/requirements-stt.txt`); if not yet installed, the original transcript is still shown with an inline reminder.
  - **Windows desktop installer & NVIDIA GPU setup**: `desktop/electron-builder.yml` now ships `resources/stt/requirements-stt.txt` alongside `stt_server.py`, and **Help → Install Voice Transcription (Whisper + NVIDIA GPU)...** in the desktop app opens a guided setup offering **Install with NVIDIA GPU (CUDA 12)** (`faster-whisper`, `sentencepiece`, `nvidia-cublas-cu12`, `nvidia-cudnn-cu12==9.*`) or **Install (CPU only)** — keeping the installer small while enabling one-click CUDA 12 GPU acceleration. Selecting **NVIDIA GPU (CUDA)** without CUDA 12 DLLs now displays an inline hint with the exact fix, and clicking **Stop engine** clears normal startup logs so only real critical errors appear in red.
  - New tests: `python scripts/test_stt_translate.py` (18 checks) plus updated `npm run test:stt`.
- **LNA Auto stops over-attenuating on healthy signals and static spikes**:
  - **No more false step-ups inside normal IF AGC range**: previously LNA Auto stepped up whenever IF AGC reached `56 dB`, even though `56–58 dB` is normal, linear IF AGC headroom (ceiling is `59 dB`). It now only steps up when IF AGC is pegged at `59 dB` (or `>= 58 dB` with ADC peak `>= 0.45`) for **3 consecutive ticks** (~2.25 s), with a **3.0 s** step-up hold.
  - **Brief static crashes ignored**: ADC clipping threshold raised from `0.80` to **`0.92`** and requires **2 consecutive ticks** (~1.5 s) before stepping up or setting an overload floor, so single-sample lightning / switching spikes no longer pump the LNA down. Real hardware `PowerOverloadChange` still steps up immediately, with a calmer **1.5 s** hold (was `0.7 s`) so IF AGC has time to settle first.
  - **Faster, hunt-free sensitivity recovery**: overload floor expires in **25 s** (was `60 s`) and quiet wait is **6 s** (was `8 s`). Step-down is now **step-size aware** (`ifgr_db <= min(34, 53 - step_db)`), so LNA Auto recovers sensitivity promptly across small 6 dB steps without bouncing across the RSP1A's 19 dB LNA-bypass cliffs (e.g., HF state 4 → 3).
  - **Clean band / span changes**: retuning by more than 250 kHz (or changing sample rate / IF mode) clears any stale overload floor / hardware overload flag and pauses Auto LNA for a **1.5 s** settle window so a strong signal on the previous band cannot trap a quiet new band at high attenuation.
  - **Respects pending gain retries**: LNA Auto pauses while a previous `UPDATE_TUNER_GR` change is still retrying against IF AGC, preventing stacked jumps.
  - **IF AGC off**: ADC-peak step-up raised from `0.50` to **`0.65`** with 2-tick debounce; quiet step-down raised from `0.08` to **`0.10`**.
- **Tests**: `npm run test:lna` expanded to **41 checks** covering static spikes, healthy 56–58 dB IF AGC stability, pegged 59 dB debounce, 19 dB HF cliff anti-hunting, pending-GR pause, and retune floor reset.
- Restart the app so the bridge and transcription engine pick up the changes.

## v0.2.59-alpha (2026-12-13) — Voice Transcription (local Whisper)

- **Voice Transcription**: a **Transcribe** button in the Receivers strip opens a **Voice Transcription** panel. Switch it on per receiver (RX1..RX6 chips in the panel, or the microphone button on each receiver row); when someone speaks, the over is detected automatically and written down a moment after the talker stops: time (UTC or local), receiver, frequency, mode, the **detected language** and the text. Click a line's frequency to tune back. **.txt** / **.csv** save, Copy, Clear and a filter box.
- **Runs on your PC, offline**: OpenAI's Whisper through **faster-whisper** (CTranslate2), in its own Python process (`bridge/stt_server.py`) started by the app's server on 127.0.0.1:8766. It is never inside the RSP1A bridge, runs at below-normal priority on 2 CPU threads by default and takes one over at a time, so the bridge, the speaker audio and fax / digital-mode programs keep priority. Audio is tapped before the mix and nothing is added to the audio path: the voice detector only reads a copy. One-time setup: `pip install faster-whisper` (the model, *small* by default, about 480 MB, downloads on first use or with `--download small`).
- **Language**: *Auto detect* (default) shows the language Whisper heard on every line (with its certainty when below 99 %); a **Language** setting pins it when you know it. **Translate to English** makes Whisper write English for any language (shown as e.g. ES→EN; not with *large-v3-turbo*).
- **Settings in the panel**: model (tiny, base, small, medium, large-v3-turbo, large-v3, or a model folder), CPU / NVIDIA GPU (Auto uses CUDA when cuBLAS / cuDNN are installed and falls back to the CPU), CPU threads, **ham-radio vocabulary** (primes Whisper with CQ, QSL, 59 and the NATO alphabet), voice detector sensitivity, hang time and maximum segment length. Saved with the other settings and in Export / Import.
- **Tested on a user's 28.324 MHz USB recording** (cloud PC, 2 CPU threads, *small* int8): played as an I/Q file through the real USB demodulator, the detector cut the two overs and Whisper returned *"CQ contest, CQ contest with C7 at Juliett Echo Tango."*, language English 97 %. Without the ham vocabulary the same audio gave *"Tiki Contest, Tiki Contest ..."*. About 0.4 to 0.7 s of work per second of speech on that slower machine.
- Whisper's known inventions on noise ("Thank you for watching", ...) are dropped, its own Silero voice filter is a second check after ours, and overs longer than 20 s are split.
- Test: `npm run test:stt` (resampler, voice detector, CSV), `npm run test:stt -- --iq <iq.wav> USB 0 http://127.0.0.1:8766` (I/Q file through the demodulator, detector and engine).

## v0.2.58-alpha (2026-12-13) — 3D Spectrum

- **3D spectrum** (issue #44): a new **3D** button in the toolbar above the spectrum turns the FFT pane into a 3D surface. Height is the signal level, the colour comes from the selected palette, and the last 128 FFT frames (a few seconds) recede into the distance, so steady carriers show as ridges and bursts as hills. The waterfall below stays flat.
- A **tilt slider** next to the button sets the viewing angle, from low and almost side-on to steep from above.
- **Click-to-tune still works**: the front edge of the surface uses exactly the same frequency scale as the flat spectrum, so a click or drag there tunes as before, passband edges can still be dragged, and the VFO line, passband, RX2..RX6 lines, bookmark and SW tags line up with it. The live trace (and peak hold) is drawn crisply along the front edge, and the dB labels and the hover readout follow the front edge's scale.
- Zoom, pan, Floor / Range / Auto and the palette apply to the surface at once. The cost does not depend on sample rate or FFT size: each frame is reduced to 1024 peak-preserving columns before it reaches the graphics card, so a 1-bin carrier never disappears.
- **The audio always comes first** (Radio Fax and other modes must not flutter or stutter): the 3D view watches the speaker buffer and lowers its own detail at once if the buffer runs low, a gap happens or drawing takes too long (amber dots on the **3D** button), and goes back up after 15 s of steady audio. It only redraws when a new FFT frame arrives or the view changes, and each grid point is drawn once, so it costs about six times less graphics work than the first version of this PR.
- Needs WebGL2 (the waterfall already uses it); without it the button is greyed out. The 3D view and the tilt are remembered between sessions and included in Settings > Export / Import.

## v0.2.57-alpha (2026-12-13) — LNA fixes, LNA Auto (issue #43) and louder audio

- **LNA State no longer gets stuck**: with **IF AGC** on, moving the LNA slider sometimes did nothing until IF AGC was switched off and on. While IF AGC is adjusting the gain the SDRplay API can refuse a gain change; the bridge logged it and forgot it, and then treated the same LNA state as "no change". Now each change is retried, and one that is still refused is re-sent every half second until the radio takes it.
- **LNA Auto**: a new **Auto** button next to the LNA state readout lets the bridge pick the LNA state for the best sensitivity without overload. On a front-end or ADC overload it adds one state of attenuation (and does not go back below it for a minute); when IF AGC has no IF gain left (a weak signal) it removes one state, so the RF stage gives more gain; when IF AGC is near the end of its range it adds one. One state at a time with hold times, so it does not hunt. With IF AGC off it follows the ADC level. The slider shows the state Auto chose; click **Auto** again to take over from there. Remembered between sessions.
- **LNA steps in dB**: under the slider, the gain reduction of every state on the current band (HF: 0, 6, 12, 18, 37, 42, 61 dB), and the readout shows the dB of the current state. The RSP1A's LNA only has these hardware steps, so it cannot move in 1 dB steps; for fine 1 dB control switch IF AGC off and use **IF Gain Reduction** (20 to 59 dB).
- The overload quick button (*LNA → n*) is hidden while Auto is on (Auto does that by itself).
- **Louder audio** (too soft even at 100 % volume): measured, analog speech left the demodulator at about -20 dBFS RMS (peaks -8 to -11 dBFS), and weak AM / SSB 6 to 12 dB lower. The AGC now aims about 5 dB higher (about -14 dBFS, peaks at the soft limiter) and allows 6 dB more gain on weak signals; with AGC off the fixed gain went up the same. AM, USB, LSB, CW, NFM and WFM, extra receivers and recordings all get it. Digital voice was already near full scale and is unchanged. You may want to turn the AF volume down a little after updating.
- New tests: `npm run test:lna` (25 checks, no radio needed) and `npm run test:audio-level` (16 checks; the old levels fail 4 of them).
- Restart the app so the bridge picks up the change.

## v0.2.56-alpha (2026-12-13) — Shortwave Schedule (EiBi)

- **Identify shortwave broadcasts**: new **SW Schedule** in the top bar opens a floating window that loads the free **EiBi** broadcast schedule (eibispace.de, by Eike Bierwirth): about 9,000 broadcast and utility entries from 10 kHz to 30 MHz for the current season (B26 = winter 2026/27).
  - **Download** gets `sked-<season>.csv` (and `README.TXT` for the code names) from eibispace.de through the SDRME server, so it works in the browser version and in the desktop app. The season box is filled in for today's date (A = summer from the last Sunday of March, B = winter from the last Sunday of October). **Import file** reads a `sked-*.csv` (and optionally `README.TXT`) you saved yourself.
  - **At <frequency>**: everything scheduled within ±0.5 / 1 / 2 / 5 kHz of the tuned frequency, on-air entries first (green **ON AIR**), then **MAYBE** (right time but the schedule says irregular, alternative frequency, test, alternating weeks) and **OFF** (other times, so you can see the whole day on that frequency). **On air now** (with the count): every entry on air right now, the whole list (about 1,500 at night, scrolls smoothly), with a search box (station, language, target, site, kHz).
  - Times and days use the current **UTC** time and day. A broadcast that runs over midnight counts the day it started; weekday lists (Mo-Fr, We-Mo, 1245, SaSu), first / last weekday of the month (1.Sa, Last7), single dates (24Dec), entries valid for part of the season and inactive entries are all handled.
  - Codes are spelled out: language (E = English), target area (WAf = West Africa, or a country), transmitter site (/PHL-t = Tinang, Philippines) and home country.
- **EiBi line under the frequency display**: with **Identify on the VFO** on (default), a line under the VFO names the broadcast on the tuned frequency (station, language, target, transmitter, schedule) whenever you are between 10 kHz and 30 MHz, with **+N more** when several are scheduled. It follows the selected receiver and refreshes every 20 seconds.
- **SW button** in the spectrum toolbar (or **Show on spectrum** in the window): labels the broadcasts on air in view (only entries whose time and day match; irregular ones are left out) with a dotted line and a green tag showing just the station name, a different colour from the pink Frequency Manager bookmarks, from the bottom of the FFT (bookmark tags use the top). Hover for every station on that frequency; click to tune. Shown when the view is 2 MHz wide or less.
- A click on any entry or label tunes it: **AM** for broadcasts, **CW** for Morse, **USB / LSB** for utility stations (receiver 1; RX2..RX6 keep their mode).
- The schedule is saved in the app (and travels with **Settings > Export / Import**); the window, the switches and the tolerance are remembered. It is separate from the Frequency Manager: it is a reference list of thousands of time-dependent entries, not your own bookmarks.
- New test: `npm run test:eibi` (45 checks; `npm run test:eibi -- sked-b26.csv` also loads a real file). `scripts/gen-eibi-codes.ts` rebuilds the bundled code names from a newer README.TXT.

## v0.2.55-alpha (2026-12-13) — SDR-Console Memories and Memory Banks

- **Import SDR-Console memories**: the Frequency Manager window has **Import SDR-Console**, which reads the XML file SDR-Console saves from its Memories (*Save...*, `SDR-QuickMemory_000_1.xml`). A panel shows what the file holds first; then **Add to my entries** (memories already there are skipped, so importing twice adds nothing) or **Replace banks ...** (your entries in those banks are replaced, entries without a bank stay).
- **Export SDR-Console**: saves your entries as `SDR-QuickMemory_000_1.xml` in SDR-Console's own layout (UTF-16, `SDR-XML-Root Description="Memories"`, 9 banks of 40 slots), ready for SDR-Console's Memories *Load...*. Imported memories you did not edit go back with SDR-Console's own values in the same bank and slot; a user's file (260 memories, 9 banks) comes back slot for slot.
- **Memory banks 1 to 9**: entries can now belong to a bank, like SDR-Console's. A **Bank** row filters the list (remembered), new bookmarks go into the bank shown, a **B1..B9** tag marks each entry, the edit form has a **Bank** field, and **Sort > Bank** shows SDR-Console's order. Banks also travel in **Export / Import settings**.
- Modes: LSB, USB, CW, AM, N-FM, W-FM and Wide-U (Wide USB for DRM) both ways; unknown SDR-Console mode numbers are matched by filter width and kept as they were; digital-voice and pager entries go to SDR-Console as N-FM.
- 37 of a user's memories had no frequency in SDR-Console's file (`Frequency="0"`), only a name such as *14.185.000 USB*: the frequency is taken from the name (or the saved spectrum centre) and noted on the entry. One (*6m begins*) has no frequency anywhere and is not imported.
- New test: `npm run test:sdrc-memories` (add a file path to also check a real SDR-Console file).

## v0.2.54-alpha (2026-12-12) — Less Robotic Digital Voice

- **Less robotic, less buzzy digital voice** (P25 trunked recording): the built-in vocoder (mbelib) gave the upper voice harmonics a new random phase every 20 ms, so voiced sounds lost their natural pitch-pulse shape and sounded buzzy or robotic. The phase is now rebuilt from the shape of the voice spectrum, the way commercial AMBE / IMBE decoders do it (US patent 5,701,390; constants from mbelib-neo, which matched them to DVSI's decoders). This applies to P25 Phase 1 and Phase 2, DMR, YSF, NXDN and D-Star.
- **Voice tone switch** under the digital **Audio** row: **Natural** (new, default) or **Classic** (the old mbelib sound), so you can compare by ear on a live call. The choice is remembered and is included in Settings > Export / Import.
- What the recording showed: the system is a P25 LSM simulcast control channel with **Phase 2 TDMA** voice calls. Every one of the 1,992 AMBE+2 voice frames decoded with **0 bit errors**, so the radio side (demodulation, sync, FEC) is already clean and was not the cause. One talker (call 2, TS1) is muffled in the transmitted audio itself: the voice parameters sent over the air already fall about 25 dB from 500 Hz to 3.5 kHz, while the other talkers are flat. No decoder can put back treble that the radio did not send; the Noise Filter and Smart / Super filters make muffled voices worse, so keep them off for P25.
- Before / after samples from the recording: `p25-voice/P25P2_call1_*`, `P25P2_call2_TS1_*`, `P25P2_call2_TS2_*` (`_before` = v0.2.53, `_after` = this version).
- New replay tools: `npm run test:p25 -- <iq.wav> [c4fm|lsm]` (Phase 1 / control channel) and `npm run test:p25p2 -- <iq.wav> <ccStart> <ccEnd> <voiceStart> <voiceEnd> [slot] [lsm|c4fm] [out] [natural|classic]` (Phase 2 calls in a recording where the RSP1A was retuned to the voice channel).

## v0.2.53-alpha (2026-12-12) — User Guide Caught Up

- **User Guide and in-app Help up to date**: the guide (**Settings > Help**, **F1**, `docs/USER_GUIDE.md`) now covers everything added since v0.2.47-alpha.
  - New section **Export and import settings** (was *Moving settings between the app and the browser*), and **Export / Import** in the Settings tab list.
  - New section **What the app remembers**: frequency and mode (also on RF Sim and after an I/Q WAV), source, span, Step, Demodulator, Noise Filter, volume, display, RSP1A gains, bookmarks and palettes; mute and Bias-T are left off on purpose.
  - **Band buttons**: the full list (80m to 70cm, including 11m CB) with the mode each one uses, and that they always tune RX1.
  - New section **Desktop app menus** (File, View, Help).
  - **Keyboard shortcuts**: right-click a digit to round, double-click the AF knob to mute.
  - **Updating**: new versions appear on the Releases page by themselves (**Help > Releases (updates)**).
  - Two new troubleshooting tips (app and browser sound different; a setting that does not come back).
- README: **Settings > Export / Import** listed under *Settings, themes and layout*; *Current Status* and ARCHITECTURE's *Current version* were behind and are corrected; *Keeping in sync* now lists every document to update before each merge, including the User Guide.
- No change to how the app works. The version is raised so the desktop app's built-in Help gets the new guide.

## v0.2.52-alpha (2026-12-12) — Settings Export / Import

- **Settings > Export / Import**: the desktop app (127.0.0.1:37820) and the browser version (localhost:3000) keep separate settings, so the AF volume, Noise Filter, AGC and RSP1A gains saved since v0.2.50-alpha could differ and make one sound quieter than the other. **Export settings** saves everything to `SDRME_settings_<date>.json`; **Import settings...** in the other one shows what the file holds (settings, bookmarks, custom palettes, last frequency, AF volume) and asks before replacing anything, then reloads. Bookmarks and custom palettes are merged, the rest is replaced.
- Desktop app: **File > Export / Import settings...** opens the same page.
- The Frequency Manager's **Backup / Restore settings** buttons are now called **Export / Import settings** (same file format, old backup files still import).
- The **HD Radio on / off** switch is now included in the file (it was missed before). The **audio output device** is left out on purpose: each side has its own device ids, so a copied one would not match.
- No change to the audio path: the app and the browser use the same audio chain and gain. If the app is still quieter after importing, check the app's own slider in the Windows **Volume mixer**.

## v0.2.51-alpha (2026-12-12) — Last Frequency Restored

- **The app starts on the frequency it was closed on**: on RF Sim, a frequency outside the selected test band (for example after a ham band button or Direct entry) came back as the band's default 7.132 MHz while the mode was restored, so the restart looked half-forgotten. The same happened after listening to an I/Q WAV. Now the frequency always comes back: the test band that covers it is picked, or the simulator is centred on it.
- RSP1A Live was already restored and reconnects on the saved frequency; unchanged.

## v0.2.50-alpha (2026-12-12) — Noise Filter Remembered, Ham Band Buttons

- **Ham band buttons**: a **Band** row under **Step** with 80m (3.500), 40m (7.000), 20m (14.000), 17m (18.068), 15m (21.000), 12m (24.890), 11m (26.965), 10m (28.000), 2m (144.0) and 70cm (420.0 MHz). One click tunes receiver 1 there in LSB (below 10 MHz), USB (above) or NFM (2 m, 70 cm); on RSP1A Live the span follows. Styled like the HD1..HD4 buttons: the band the frequency is in lights amber.
- **The Noise Filter comes back as you left it**: on / off, strength (Off / Light / Voice / DX Max), MMSE-STSA or Wiener, Smart / Super AI filter and its strength, voice lift, Impulse Noise Blanker and threshold, and Auto Notch are saved with the last session. Before, every start reset it to *NR Active, Voice, 55 %*. A Smart or Super filter that was on loads again by itself once the receiver runs.
- **Other settings that used to reset are remembered too**: the AF volume (mute is not restored, so the app never starts silent), WFM stereo, FM de-emphasis (75 / 50 µs), CW pitch, the digital voice audio choice (Voice / Raw / Muted), FFT size, waterfall floor / range / Auto, peak hold, and the RSP1A front end (IF mode, LO plan, I/Q fix, LNA state, IF gain, IF AGC, MW / DAB / RF notches).
- **Bias-T is never restored**: it feeds DC up the antenna cable, so it always starts off and you switch it on when you need it.
- Each saved value is checked on its own when the app starts; a missing or out-of-range value just falls back to the default.

## v0.2.49-alpha (2026-12-12) — Automatic Releases

- **Releases publish themselves**: when a PR that raises the version in `package.json` is merged into `main`, GitHub Actions builds the Windows installer, creates the tag (for example `v0.2.49-alpha`) and publishes the GitHub Release with `SDRME_SDR-Setup-<version>-x64.exe` attached. Nobody needs to push a tag by hand any more.
- The Release text is this file's section for that version, followed by GitHub's list of merged PRs, plus a short *Install* note. A `.sha256` file with the installer's checksum is attached next to it.
- **No duplicates**: pushing a tag by hand still works, but if the automatic run already published that version the tag run stops without building, and two runs for the same version wait for each other. Merges that do not change the version (docs only) build nothing on `main`.
- **Pull requests** show a warning in the Actions run when `package.json` still has a version that is already released (so merging would not publish anything), or a note saying which Release the merge will publish.
- **Actions > Desktop installer > Run workflow** has a **publish** box: tick it to publish the Release for the current version if it is missing (for example after a failed run).
- No change to the app itself besides the version number.

## v0.2.48-alpha (2026-12-12) — Round the Frequency at a Digit

- **Right-click a frequency digit** to round the frequency there: that digit and every digit to its right become 0, and if the digit was 5 or more the digit to its left goes up by one. 14.233.400: right-click the **4** → 14.233.000, the first **3** → 14.200.000, the **2** → 14.000.000. 14.233.700: right-click the **7** → 14.234.000.
- The browser's right-click menu no longer opens on the digits.
- With RX2..RX6 selected it rounds that receiver's frequency, like scrolling or clicking the digits.
- New check: `npm run test:vfo-round` (9 cases, including a user's examples).
- Tested: `npm run lint` clean, `npm run test:vfo-round` passes; checked in Chromium (simulator): right-clicks on the 100 Hz, 10 kHz and 100 kHz digits round as expected, no menu, no page errors.

## v0.2.47-alpha (2026-12-11) — User Guide
GitHub issue #20.

- **User Guide**: a new plain-language guide, [docs/USER_GUIDE.md](docs/USER_GUIDE.md), covering installing, the first minute, the screen, tuning (click, digits, Direct, Tune knob, arrow keys), volume and mute, bookmarks and the Frequency Manager, the modes and filters, HD Radio, digital voice and pagers, Identify signal, several receivers at once, the noise filters and AI filters, the display, recording, CAT control, DRM with Dream, Settings, keyboard shortcuts, moving settings to another PC and common problems.
- **Settings > Help**: the guide opens inside the app (it is built into the app, so it also works without internet), with a row of section buttons on top that jump to each section and an **Open on GitHub** button. The Settings window is wider while Help is open. All six themes apply.
- **F1** opens the guide from anywhere; in the desktop app, **Help > User Guide** in the menu does the same.
- New npm package: `marked` (Markdown to HTML for the guide). Run `npm install` after pulling.
- Tested: `npm run lint` clean, `vite build` OK; checked in Chromium: F1 opens Settings > Help, the section buttons scroll to their sections, tables and notes render in the Dark and Light themes; no page errors.

## v0.2.46-alpha (2026-12-11) — Top Menu Cleanup
GitHub issue #19.

- **Top menu**: *Receiver* removed (it was only the screen you are on) and *Noise Filter* removed (the same as the Noise Filter section in the left panel and the **N** key). The middle of the top bar now holds just **Frequency Manager ▾**.
- **Bookmark next to the frequency**: the bookmark button moved from the top bar to the frequency readout, right of **Direct**. It is **lit** (filled, cyan) when the frequency on display is already in the Frequency Manager, and its tooltip names the entry. Clicking it while lit opens the Frequency Manager on that entry instead of saving a duplicate. With RX2..RX6 selected in the Receivers strip it saves (and checks) that receiver's frequency, mode and bandwidth, matching what the readout shows.
- **Frequency Manager window you can move and resize**: it no longer darkens and covers the spectrum. It floats over the screen, opens on the right by default, can be dragged by its title bar and resized from the bottom-right corner, and remembers where you left it. The spectrum and waterfall behind it keep running and can be clicked to tune while it is open. Esc or × closes it; clicking the *Frequency Manager* label again also closes it.
- **RSP1A Bridge in Settings**: the bridge setup guide (Python packages, script download, manual start, **Switch to RSP1A & Connect**) is now the **RSP1A Bridge** tab of **Settings**, between Appearance and About. The *RSP1A Setup* link in Signal Source opens that tab.
- **Layout after a user's first look**: right of the frequency, a small column: the **RX** tag (when several receivers run) on top beside *MHz*, and **Direct** and the **Bookmark** button under it. They stay in the same place with or without an RX tag.
- Colours use the theme tokens, so all six themes apply.
- Tested: `npm run lint` clean; checked in Chromium: the new top bar, the Bookmark button dark and lit, *Saved ...* pop-up, the lit button opening the floating window on the entry, dragging the window (position saved), Settings > RSP1A Bridge; no page errors.

## v0.2.45-alpha (2026-12-11) — Tune the Selected Receiver from the Top
GitHub issue #25.

- With several receivers running, the frequency display at the top now **follows the receiver you picked** in the Receivers strip (the highlighted **RX** button, or its tag on the FFT). Pick **RX2** and the top shows RX2's frequency, mode and bandwidth, with an **RX2** tag in its colour next to *MHz*.
- Everything that tunes from the top now tunes that receiver: scrolling or clicking the **digits**, **Direct** entry, the **Tune** knob and the **left / right arrow keys**. Before, they always moved RX1 (the main VFO). Click **RX1** to go back to the main VFO.
- RX2 to RX6 stay inside the current span, as before: tuning past the edge stops at the edge (the RSP1A centre does not move for them).
- The **S-meter** at the top shows the selected receiver when it is the **only one you hear** (its **S** solo pressed alone, or every other receiver muted), with an RX tag beside the reading. While you monitor several receivers at once it stays on RX1.
- Unchanged: the HD buttons, RDS and digital strips at the top stay on RX1. The Frequency Manager, CAT control and double-click re-centre still act on RX1.

## v0.2.44-alpha (2026-12-11) — Volume Knob and Mute by the Tune Knob
GitHub issue #22.

- **AF volume knob** right of the main **Tune** knob, in the receiver panel at the top. It sets the same output volume as the **AF Gain** slider in Audio Output; the two always agree. Scroll over it (2 % per notch, Shift = 10 %), drag up / down, or focus it and use the arrow keys, PageUp / PageDown (10 %), Home / End (0 / 100 %). A lit arc and tick marks show the level.
- **Mute button** under the knob (shows *AF 68* or *MUTE*). Double-clicking the knob, Space on the focused knob, or the existing **M** key also mute. Muted: the button and pointer turn red. Turning the knob while muted unmutes, like a real radio.
- Drawn with the theme colours, so it follows all six themes (Dark, Black, Night, Green, Light, Sepia).

## v0.2.43-alpha (2026-12-11) — Settings, Light Theme, Version, HD Buttons, Hide the Left Panel
GitHub issues #16, #17, #18 and #21.

- **Settings button** (top right, next to Start Audio) opens a new Settings window with two tabs. The RSP1A Bridge (issue #19) and a Users Guide (issue #20) are planned to move in here too.
- **Dark and Light themes** (issue #17): Settings > Appearance > Theme (six themes, see below). Light gives light panels with dark text and darker accent colours so they stay readable. The spectrum, waterfall and scopes keep their dark background in both themes so the waterfall palettes look the same. The choice is remembered (and goes with Settings backup / restore).
- **Font choice** (issue #17): Settings > Appearance > Font: IBM Plex Sans (default), Inter, Roboto, Segoe UI, Verdana, Tahoma, Calibri, Arial; picked for easy reading on a PC screen. The frequency readout and other numbers keep the JetBrains Mono font so digits stay lined up. Remembered.
- **Version on screen** (issue #18): the version (for example `v0.2.43-alpha`) shows next to the *RSP1A Spectrum* name in the top bar; click it for **About**. **Settings > About** shows the version, build date, whether you run the desktop app or the browser, links to GitHub, release notes, downloads and *Report a problem*, and the open-source credits. The version comes straight from `package.json` when the app is built, so it can never be out of date.
- **Big HD1 to HD4 buttons next to the frequency** (issue #16): the HD Radio program buttons moved from the left panel to the main display, as a 2 × 2 block between the **Direct** button and the tuning knob, and are larger. They are always drawn (so nothing moves). Only the programs the station actually carries are lit (cyan) and clickable, with their name in the tooltip; the others are dark and disabled, and all of them are dark while HD is OFF or outside WFM. A station with more than 4 programs adds columns. **HD ON / OFF** stays in the Demodulator section.
- **After a first look**: the **selected HD program is lit amber** (was a faint blue), and the HD buttons **toggle**: press the amber one again and you hear the normal analog FM (no button amber) while HD keeps running, so you can switch back to a program at once. Turning HD ON again starts on HD1. **Six themes** instead of two: **Dark** (navy, the original), **Black** (neutral black and grey), **Night** (red on black, keeps your night vision), **Green** (green phosphor), **Light** (cool grey) and **Sepia** (warm paper); each has a colour swatch in Settings. They are generated by `scripts/gen-themes.mjs` into `src/themes.css`.
- **Hide the left panel** (issue #21): the new button left of the *RSP1A Spectrum* name (or **Ctrl+B**) hides the whole left panel so the spectrum and waterfall use the full width; press it again to bring the panel back. Remembered. The panel keeps running while hidden (CAT, recorder, filters).
- For developers: every hard-coded panel colour (`bg-[#1E2738]` and similar) is now a theme token (`bg-sdr-1e2738`) defined in `src/index.css`. **New code should use these tokens or `slate-*`, not `bg-[#...]`**, or the light theme will not reach it (see ARCHITECTURE.md, *Themes and Settings*).
- Tested: `npm run lint` and `npm run build` clean; checked in Chromium in both themes (screenshots of the main screen, Settings, About, HD2 selected, left panel hidden and shown with Ctrl+B), theme survives a reload, no page errors.
## v0.2.42-alpha (2026-12-11) — HD Radio (NRSC-5)
A user saw the HD Radio sidebands on an FM station (the "bars" on either side of it) and asked for them to be decoded inside the app, with nothing extra to install.

- **HD Radio in WFM** (RSP1A Live): the Demodulator section has a new **HD ON / OFF** button and **HD1 to HD4** program buttons (more appear when a station lists them; programs the station announces are shown brighter, with their genre in the tooltip). While HD acquires (about 4 to 6 seconds after tuning) you hear the analog FM; then the digital audio takes over, in stereo, at 44.1 kHz. If the digital signal drops out, the analog audio comes back by itself.
- **Station and song info**: a new strip under the RDS strip shows the program (HD1, HD2 · Classic Rock ...), the **station name**, the **song title and artist** (or the slogan when there is no song info) and the digital signal quality (MER). The control rack shows how many programs the station carries.
- **Nothing to install**: the decoder is [nrsc5](https://github.com/theori-io/nrsc5) (open source). Its Windows library, `bridge/nrsc5/win64/libnrsc5.dll` (4 MB, self-contained), is now in the repository, so `git pull` brings it for `npm run dev`, and the installer bundles it inside the bridge. Linux / macOS developers build it with `bash bridge/nrsc5/build_nrsc5.sh --native`. The bridge says in its console which nrsc5 it loaded; the desktop app's **Help > About** says whether it is bundled.
- **How it works**: the bridge takes the ±200 kHz around the main VFO out of the wideband RSP1A stream, resamples it exactly to 744 187.5 samples/s (nrsc5's native FM rate) with an FFT channel filter, and feeds it to libnrsc5 on its own thread, so the spectrum and the IQ stream are not slowed down. Audio of the chosen program comes back as a new binary frame (`HDAU`) and the station data as `hd_status` messages. Details in ARCHITECTURE.md.
- **Span**: use a span of **500 kHz or more** (2 MHz is the best choice). At 250 kHz the RSP1A's analog filter is only 300 kHz wide and cuts the sidebands off; the HD line then says so. The station must not sit at the very edge of the span. At 10 MHz the cut-out costs about a third of a CPU core more.
- **Licensing**: nrsc5 is GPL-3.0, and its audio decoder is reverse-engineered from HD Radio's patented HDC codec. Fine for your own listening; read *HD Radio* in the README before handing installers out widely. The licence file goes into the installer with the library.
- **First live test**: HD works. With **AFC** on, the strong station locked and lost lock again and again: AFC moves the VFO in small steps, and each step shifted the bridge's cut-out, a phase jump nrsc5 cannot follow. Now AFC is **paused while HD is on** (the AFC row says *paused for HD*; nrsc5 follows the carrier itself), and the bridge keeps the cut-out where the station was tuned for any VFO move under 3 kHz. `test:hd` now wanders the VFO by up to ±1 kHz in 10 Hz steps: the old code lost lock 3 times (182 audio frames), the new one plays all 246. A user confirmed HD stays locked with AFC left on.
- **Console fix** (after the merge): the bridge printed *HD Radio event EventType.SIG: 'list' object has no attribute 'services'* on stations that send service names. Harmless (only the program names from that message were skipped), now read correctly, so HD2 / HD3 can show the station's own names.
- Tested: `npm run test:hd` (new) plays nrsc5's own HD capture (KUT 90.5 MHz) through the bridge's real DSP path as a 2 MSPS RSP1A stream with the station 300 kHz off centre: synchronised, station name *KUT*, slogan, song title, 2 programs listed, 11.4 s of HD1 and HD2 audio from 16.9 s of signal, MER 12.4 dB. The frozen bridge (PyInstaller) loads the bundled library (`self-test` reports nrsc5 `33f8912`). UI checked in the browser against a stand-in bridge (HD strip, program buttons, hd_config sent). `npm run lint` clean. Not yet tried on air: first live check is a user's (an FM station).
## v0.2.41-alpha (2026-12-11) — Audio Keeps Playing at 10 MHz Bandwidth
GitHub issue #11: a user switched the RSP1A from 2 MHz to 10 MHz bandwidth, listened to an FM broadcast station in WFM, and after a minute or two the audio stopped. Refreshing the page and restarting `npm` did not bring it back; only going back to 2 MHz did.

What was wrong: the audio stream sent to the browser is the same 250 kSPS at every bandwidth, so the browser does the same work at 2 and 10 MHz. The bridge does not: at 10 MHz it has to take in 10 million samples a second in Python, shift the station to the middle and filter it down to 250 kSPS, and draw the waterfall. On this test machine that cost about 500 ms of CPU per second of signal, and on a busy or slower PC (with the browser, the FM stereo decoder and the waterfall running alongside) it could not keep up. Three things then made it worse instead of just glitchy: the hand-off from the RSP1A's driver only held about 25 ms of samples at 10 MSPS (the rest was thrown away silently), the driver calls the bridge about 10,000 times a second, and every frame waiting to go to the browser was queued with no limit. With half a CPU core available, the old bridge delivered only 188 of the 250 kSPS the audio needs; the new one delivers all of it.

- **About 2.3× less CPU at 10 MHz** (about 500 to 220 ms per second of signal; 6 MHz about 300 to 150; 2 MHz about 160 to 110): the frequency shift to the station used a full-precision `exp()` per sample and is now a cached table; the I/Q balance correction measures on every 8th sample (it still corrects every sample); the ADC peak meter no longer copies the samples.
- **Sample hand-off ring** (`SampleRing`): the RSP1A driver's callback now only copies its samples into a ring that holds 0.84 s at 10 MSPS (4 s at 2 MSPS), instead of a queue that held about 25 ms. When the DSP thread is behind it takes bigger batches to catch up; if it is ever more than half a second behind it skips to the newest samples (a short gap, not growing delay) and says so in the bridge window.
- **Stream watchdog**: if the RSP1A sends nothing for 2 seconds while connected, the bridge restarts its stream with the same settings (what changing the bandwidth used to do by hand) and logs it.
- **Bounded sending**: if the browser or the bridge's network loop falls behind, waterfall frames are skipped first, and audio frames only if a client is hopelessly behind, so delay can no longer build up without limit.
- **Bridge DSP line** under **Bandwidth** in the RSP1A panel: how busy the bridge is at this bandwidth (for example *Bridge DSP 25 %*). It turns amber, with *skipped … ms* or *restarts …*, if it ever falls behind, which tells us next time whether it is the bridge or something else.
- Extra receivers (2 to 6) still run only at spans of 2 MHz or less, as before.
- **New test**: `npm run test:wideband` (`scripts/test_wideband_realtime.py`) feeds the bridge a synthetic WFM station at the real 2, 6 and 10 MSPS rates in 1008-sample callbacks, as the RSP1A does, and checks the DSP keeps up, no samples are skipped, the audio stream stays at 250 kSPS and the FM tone comes out clean.
- **After the first live test (audio no longer stopped, but short gaps, for example while taking a screenshot; Bridge DSP 74 %, up to 94 %, skipped 444 ms)**:
  - **Speakers fed from the audio thread**: the speaker buffer was drained by a ScriptProcessor, whose callback runs on the page's main thread, so any pause there (a screenshot, the waterfall, React redrawing the panel) stopped the speakers even with audio waiting. It is now an AudioWorklet on the browser's audio thread (`src/dsp/playbackWorklet.ts`) with a 250 ms cushion (was 160 ms) that grows by 50 ms after every gap, up to 600 ms, and shrinks back after two minutes without one. Tested in Chromium: a 200 ms main-thread stall now plays through without a gap. The old player stays as a fallback where AudioWorklet is not available.
  - **Bridge another ~35 % lighter at 10 MHz** (DSP thread 47 % to 30 % of real time on the test machine with the 128k FFT): the waterfall FFT runs on its own thread (a second core), the channel filter runs as small matrix products instead of many convolutions (~150 to ~93 ms per second of signal), and the int16 conversion, DC removal and I/Q balance correction are one fused pass. When the DSP thread is above 60 % the waterfall drops from 45 to 25 frames a second, so the audio keeps its headroom.
  - **More catch-up room**: the bridge waits until it is 1.2 s behind before skipping (was 0.5 s; its ring now holds 1.68 s at 10 MSPS), and the browser keeps up to 1.6 s of incoming I/Q after a pause (was 0.5 s).
  - **Audio buffer** line under Bridge DSP: buffer fill / target in ms and a gap count (amber after a gap).
- **After the second live test (still 2 to 3 gaps while taking screenshots, buffer target climbing 250 to 400 ms, so the page paused for more than ~350 ms)**:
  - The speaker cushion now starts at **400 ms** and grows by **100 ms** per gap, up to **1.2 s** (was 250 / 50 / 600 ms). In the browser test a 300 ms page pause plays through, 450 ms leaves a 70 ms gap, and the cushion then grows past it.
  - **Catch-up after a pause**: RSP1A Live now drains the whole waiting backlog (up to ~1 s) at once instead of one 98 ms block every 20 ms, so the speaker buffer refills quickly.
  - **One BLAS thread in the bridge**: numpy's OpenBLAS starts a busy-waiting worker thread per CPU core for each matrix product, and the channel filter now runs many small ones. On an 8-core PC the bridge sat at 56 to 99 % (about 30 % on the 4-core test machine) and took CPU from the browser. The bridge now asks for one BLAS thread (also about 8 % faster on the test machine).
  - **Bridge timing readout** (small grey line under Bridge DSP; click it to copy the numbers): the DSP thread's own CPU time against its busy time, channel filter and waterfall ms per second, RSP1A callbacks per second, the whole bridge process's CPU and the BLAS thread count. Bridge warnings (*DSP fell behind*, *restarting the stream*) now also show in the `npm run dev` window.
  - **What the readout showed on a user's PC**: quiet, the bridge uses 30 % of one core (its DSP thread 26 %, all real work) and the speaker buffer sits on target. While the Windows Snipping Tool editor opens, the DSP thread is busy 98 % of the time but on the CPU only 54 %, and even the RSP1A driver's callbacks slow from 4990 to 4381 a second: Windows briefly starves every program, the browser included. So the bridge now runs at **above-normal priority** on Windows, and the speaker cushion covers the rest after at most one gap per longer pause (it grows to fit, up to 1.2 s).
  - **Audio buffer setting** (Audio Output section): **Auto** (0.4 s, grows by 0.1 s after a gap, up to 1.2 s), **1 s** or **1.5 s**. With 1 s a 900 ms page pause plays through in the browser test, so the Snipping Tool editor and System settings windows no longer cut the audio; the cost is hearing a tuning change about that much later. Saved with the other settings (and in Backup / Restore).
  - **A second clock from the audio thread**: Chrome slows a page's timers when its window is hidden or covered (the Windows snipping overlay can do that); the audio thread now nudges the DSP loop every ~21 ms whenever the page timer is late.
- Desktop app: `package.json` version is 0.2.41-alpha (v0.2.40-alpha is the Frequency Manager in its own PR).
- Tested: `npm run test:wideband` passes (load at 10 MSPS 39 % of real time on this machine, 41 % with a CPU hog on the same core, 0 samples skipped, 250.2 kSPS, tone 67 dB clean); `test_bridge_decimator.py`, `test_multi_rx_bridge.py` pass; `npm run lint` clean. Not yet tested with a user's RSP1A at 10 MHz.
## v0.2.40-alpha (2026-12-11) — Frequency Manager and a Foldable Scopes Row
A user wanted a tidier screen: the Audio Noise Filter Spectrum and AF Oscilloscope should fold away, and Quick Signal Presets should become a **Frequency Manager** opened from the top bar, replacing Band Plan, with a quick Bookmark button.

- **Frequency Manager** replaces the **Band Plan** tab in the top bar and the **Quick Signal Presets** tray in the bottom-right corner. It is a split button:
  - **Frequency Manager** (the label) opens the full window, as Band Plan did: **Bookmark** the current frequency, search, **edit** any entry (pencil: name, frequency, mode, bandwidth or USB / LSB low and high edge, notes), **delete** (trash, then Yes), tune by clicking an entry, the old band plan reference list (a folded **Band Plan** pill at the bottom, open state remembered) and **Backup / Restore settings**.
  - **The arrow** next to it drops down a quick list under the top bar: click an entry to tune, **Bookmark** button, search, and **Edit entries & band plan...** to open the full window. Esc or a click outside closes it.
  - **The bookmark icon** next to the arrow saves the current frequency, mode, bandwidth and passband filter in one click (a short "Saved ..." note appears). The entry is named like `446.000 MHz DMR`; rename it in the window (a Bookmark pressed inside the window opens the new entry for renaming right away).
- **Bookmarks remember the filter**: besides frequency, mode and bandwidth, an entry now keeps the USB / LSB low edge, the AM sideband offset and Wide USB (DRM IF), and tuning it restores them. Old bookmarks still work (same storage key, the new fields are optional) and keep the current low edge as before.
- **Audio Spectrum & Oscilloscope** row: now a 3D section pill like the left panel. Click it to fold the row; the waterfall takes back the space, the two scopes stop drawing (a little less CPU) and the pill shows the NR reduction. Folded / open is remembered after a restart. With the presets gone, the noise-filter spectrum and oscilloscope share the row (7 : 5).
- **After a first look**: the Frequency Manager text is larger (window and drop-down). **Sort** by **Frequency**, **Name** or **System** (mode); click the active one again to reverse; remembered.
- **Bookmarks on the spectrum**: a **Marks** button in the spectrum toolbar (also a **Show on spectrum** box next to the Bookmark button in the Frequency Manager) draws every saved entry in view as a dashed magenta line with its name on the FFT. Click a name to tune it. Names that would overlap stack in up to 3 rows; beyond that only the line shows (hover a name for frequency, mode and notes). On / off is remembered.
- Removed `BandPlanModal.tsx`; new `FrequencyManager.tsx`.
- Desktop app: `package.json` version is 0.2.40-alpha, so the next installer is `SDRME_SDR-Setup-0.2.40-alpha-x64.exe`.
- Tested: `npm run lint` clean; checked in the browser (headless Chromium): drop-down, one-click bookmark, window edit / delete, scopes row folded and still folded after a reload, no page errors.

## v0.2.39-alpha (2026-12-11) — Adjustable Low and High Filter Edges (USB / LSB / AM)
GitHub issue #7: a user asked for separately adjustable low and high passband edges, for example 1100 to 2300 Hz for SSTV, and pointed at SDR Console, where you drag the edges of the filter on the FFT and pick from presets you can adjust.

- **Passband panel (Demodulator section, USB and LSB)**: the single Passband Width slider is replaced by **Low** and **High** sliders (50 Hz steps; low 50 to 3000 Hz, high up to 4000 Hz, at least 300 Hz apart) and a readout such as `1100–2300 Hz · 1.20 kHz`.
- **Filter buttons** (a 3-column grid, after a user's SDR Console examples): **1kHz, 1.6kHz, 2.0kHz … 3.6kHz** and **SSTV** (1100–2300 Hz). Move the edges after picking one and **Save to <filter>** keeps the new edges in it.
- **Filter Definitions** (the **•••** button): edit each filter's title, low and high edge, choose which ones show as buttons, **Add current** (the edges you have now), **Copy**, **Delete**, move up / down, pick the **Default filter** (what USB / LSB start with when no edges were saved; 2.8kHz = 150–2950 Hz out of the box) and **Defaults** to get the built-in list back. Up to 24 filters, saved at once and included in Backup / Restore settings. (Not taken from SDR Console: the window / filter-length choice and the response plots, because our SSB filter designs itself from the edges.)
- **Drag the edges on the spectrum**: point at either edge of the main receiver's shaded passband (the cursor turns into ↔) and drag. In USB / LSB (and AM, see below) each edge moves on its own; in NFM, CW, the digital modes and Wide USB either edge widens or narrows the passband (Wide USB: the upper edge). A click elsewhere still tunes as before.
- **The edges are real filter edges**: the USB / LSB channel filter (the steep Kaiser FIR from v0.2.33-alpha) is centred on the new passband, so with SSTV the 1200 Hz sync to 2300 Hz white tones pass flat (within 0.7 dB) while 400 Hz and 3000 Hz are about 93 dB down and the opposite sideband about 94 dB down (`npm run test:ssb-edges`).
- **Flatter top end in every USB / LSB filter**: the audio clean-up low-pass sat right on the high edge, so the top of the passband sloped down by about 2 dB (SSTV white 2 dB under the sync, 2.6 kHz voice 2 dB under 1 kHz). It now sits 1.5× higher; the steep FIR still sets the edge.
- **AM**: the same Passband panel with **Lower** and **Upper** sliders, so each sideband is set on its own (200 to 8000 Hz below / above the carrier), and AM filter buttons **4kHz, 5kHz … 16kHz** (9kHz is the default) plus **Lower 4.5k** and **Upper 4.5k** to keep one sideband and drop a neighbour on the other. AM has its own Filter Definitions list. Dragging an AM edge on the spectrum moves only that sideband. In the demodulator the passband centre moves by half the difference between the sides; the envelope detector does not mind the offset. AM's channel filter is now the steep FIR as well (flat to the edge, 70 dB down 500 Hz further): with one side at 300 Hz a tone 3 kHz away on that side is about 92 dB down, where the old Butterworth managed about 26 dB. AM sidebands are remembered with the session and across mode changes.
- The low edge is remembered with the last session and when you switch to another mode and back. The frequency display's **BW** shows the real width (high − low). Receivers 2 to 6 keep their single filter width.
- Desktop app: `package.json` version is 0.2.39-alpha (includes v0.2.38-alpha's section pills), so the next installer is `SDRME_SDR-Setup-0.2.39-alpha-x64.exe`.
- Tested: `npm run lint` clean, `test:ssb-edges` (new) passes in USB and LSB for SSTV, Voice and Wide, and for AM with symmetric, upper-only and lower-only sidebands; `test:cw-alias`, `test:drm`, `test:multirx`, `test:afc`, `test:pocsag` pass; checked in the browser (presets, sliders, edge drag).

## v0.2.38-alpha (2026-12-10) — Section Titles You Can Spot
A user found the left panel busy: the folding sections were there, but their titles were hard to pick out.

- **Every left-panel section title is now a raised "pill"**: a rounded bar with a soft 3D look (light-to-dark gradient, a thin highlight along the top edge and a drop shadow), uppercase bold title. Open sections get a cyan edge on the left and a slightly blue tint; folded ones stay neutral grey-blue, so you can tell at a glance which are open. Hover lights the border cyan. Applies to Signal Source, Demodulator, Audio Output, CAT Control, Audio / Baseband Recorder and Noise Filter.
- Clicking the title still folds and unfolds the section, the open / folded state is still remembered, and the buttons on the right of a title (RSP1A Setup, CAT On/Off, NR Active) still work while the section is folded.
- The CW / POCSAG message log's fold button uses the same pill so the two panels match.
- Style lives in `src/index.css` (`.section-pill`), used by `CollapsibleSection.tsx` and `MessageLog.tsx`; no settings or behaviour changed.
- Desktop app: `package.json` version is 0.2.38-alpha, so the next installer is `SDRME_SDR-Setup-0.2.38-alpha-x64.exe`.
- The root `package-lock.json` stays untracked (now in `.gitignore`), as on `main`, so `npm install` on Windows no longer blocks `git switch`.
- Not yet: drag and drop to reorder sections ("not yet"), noted in OPEN-ITEMS.md.
- Tested: `npm run lint` clean; screenshots of open and folded sections in `section-pills/`.

## v0.2.37-alpha (2026-12-10) — Cleaner Digital Voice: No More Background Ripple
A user found a DMR repeater and heard a ripple behind the voice. Replaying their I/Q recording through the app's DMR path showed the radio side is perfect: 1461 AMBE+2 voice frames, every one with 0 bits corrected, 0 Golay failures. The ripple was made by our vocoder output, not by the transmission. (This version follows v0.2.36-alpha, the Windows installer, which is in its own PR.)

- **Unvoiced sound (the background between and under words, and "s" / "f" sounds)**: mbelib, which our vocoder is ported from, builds it from a few random-phase tones per band that are redrawn every 20 ms, plus a term that is always positive (`mbe_rand()` is 0 to 1), so every frame also carried a DC step. On a user's recording the background frames had a per-frame DC step of about 50 to 65 % of their level and the low-frequency thump repeated at the 50 Hz frame rate; v0.2.21-alpha's `uvquality` 8 made the DC part about twice as strong. Unvoiced bands are now real band-shaped white noise, overlap-added across frames the way the P25 vocoder spec (TIA-102.BABA) and JMBE do it. Measured on the replay: per-frame DC 0.65 to 0.02 of the frame level, energy below 40 Hz from -1 dB to -34 dB (relative to the 300 to 3000 Hz speech band), speech tone balance unchanged (every octave from 150 Hz to 3.6 kHz within 0.2 dB). Applies to every mbelib mode: DMR, YSF, P25 Phase 1 and 2, NXDN, D-Star.
- **Voice auto-gain no longer pumps up the pauses**: the gain followed the frame peaks of the last 0.5 s, so in every pause it climbed towards 50x and lifted the talker's background noise to within a few dB of the speech. Frames more than 20 dB below the speech peak are now left out of the gain tracking. Speech level is unchanged (p90 -12.9 dBFS before and after); the spread between speech and pauses went from 27.7 dB to 32.8 dB.
- **Voice auto-gain peak limiter**: the per-frame peak cap moved the gain down and back up every 20 ms on loud speech (a third of the speech frames hit it), a 50 Hz flutter on loud vowels, strongest on a close, loud talker such as a handheld next to the antenna. It is now a limiter: the cut is reached in 2 ms and released at 0.5 dB per frame. Frame-to-frame gain movement on speech 0.39 to 0.30 dB (0.73 to 0.56 dB on a louder talker), samples squeezed by the soft knee 0.2 % to 0.01 %.
- Desktop app: `package.json` version is now 0.2.37-alpha, so the installer is `SDRME_SDR-Setup-0.2.37-alpha-x64.exe` and includes everything from v0.2.36-alpha.
- **Noise Filter and Smart / Super AI filters now work on decoded digital voice** (DMR, YSF, P25, NXDN, D-Star, TETRA with Audio = Voice; Raw stays untouched for DSD+). Before, they were silently bypassed in every digital mode. A DMR handheld sounds like a loud hiss: replaying their I/Q, the AMBE+2 frames themselves are 73 % fully unvoiced with the speech only about 5 dB above that background (on a repeater user, 42 % and over 20 dB), so the hiss is what the radio encoded from its microphone, not a decoding fault. With the Noise Filter at 85 % the median level of the hiss drops about 10 dB, with Smart about 14 dB.
- What is left is in the transmission: that talker's background (mic rumble or room noise) is encoded in the AMBE+2 frames as low-frequency unvoiced energy, so a quiet hiss or rumble in the pauses is real.
- **New**: `npm run test:dmr -- <iq.wav> [offsetHz] [outPrefix]` (`scripts/replay-dmr.ts`) replays an RSP1A I/Q WAV through the app's DMR path, prints Sync / Golay / Voice / AFC per second and the bits-corrected histogram, and writes the 48 kHz speaker audio and the raw 8 kHz vocoder audio. `MbeDecoder.defaults.uvSynthesis = 'mbelib'` brings back the old unvoiced synthesis for A/B listening.
- Before / after clips (project files): `dmr-ripple/DMR_repeater_before.wav`, `dmr-ripple/DMR_repeater_after.wav`.
- Tested: `npm run lint` clean; `test:multirx`, `test:afc`, `test:pocsag` pass; YSF replay of that recording decodes the same (Voice 950/45) with the new synthesis.

## v0.2.36-alpha (2026-12-10) — Windows Installer
A user asked for a Windows 10 / 11 app they can send to a friend or publish on GitHub.

- **One setup .exe** (`SDRME_SDR-Setup-<version>-x64.exe`): installs per user (no administrator rights), adds **SDRME_SDR** to the Start menu and the Desktop, and uninstalls from Windows Settings. The app opens in its own window; no Git, Node.js, Python or `npm` needed.
- **Built-in bridge**: the RSP1A bridge is frozen with PyInstaller together with its own Python, numpy, websockets and pyserial, and starts hidden on **Connect** as before. CAT on COM ports works the same (pyserial built in). Closing the window stops the bridge and the TETRA codec helpers.
- **SDRplay API check**: if `sdrplay_api.dll` is not installed, the app says so at start and opens the [SDRplay API page](https://www.sdrplay.com/api/) on request (*Don't show this again* available; also **Help > Check SDRplay API**).
- **TETRA codec**: the ETSI codec cannot be shipped, so **Help > Install TETRA codec** downloads ETSI's reference code and builds it on the user's PC (into `%LOCALAPPDATA%\SDRME_SDR\tetra_codec`), with the one-time `winget` compiler step explained in the dialog and the README. The TETRA "codec not installed" hints name this menu.
- **DRM**: unchanged, Wide USB into Dream over a virtual audio cable (choose it in *Audio Output Device*).
- Screen MP4 records the app window itself; links open in the default browser; audio and DSP keep running when the window is minimised.
- **GitHub Actions** (`Desktop installer` workflow): every PR to `main` builds the installer as a downloadable artifact (kept 7 days); pushing a tag such as `v0.2.36-alpha` publishes a GitHub Release with it. Linux and macOS targets are prepared but not built yet.
- Source users: nothing changes for `npm run dev` or the desktop icon. New `bridge/requirements.txt` (`pip install -r bridge\requirements.txt`).
- **Backup / Restore settings** (Band Plan window): saves bookmarks, custom palettes, palette choice, CAT setup, audio output, panel layout and the last session to `SDRME_settings_<date>.json`, and loads it back (bookmarks and custom palettes merged by id, the rest replaced, then the page reloads). A user asked where their saved bookmarks went: the desktop app has its own settings store, separate from the browser's, so Backup in the browser version and Restore in the app moves them over.
- Known: the installer is not code-signed, so SmartScreen warns on first run (More info > Run anyway).
- Checked here: frozen bridge `--probe` / `self-test` / `build-tetra-codec` error path; the packaged app (same setup built for Linux) starts, serves the production UI, finds the bundled bridge and shows the RF simulator; `npm run lint` and `npm run build` clean. The Windows installer itself is built by GitHub Actions; the first install on a Windows PC is a user's test.

## v0.2.35-alpha (2026-12-10) — Up to 6 Receivers at Once
A user asked for up to 6 receivers (VFOs) that can be heard together or one at a time, to monitor a band with several channels.

- **Receivers panel** (between the frequency display and the spectrum): **+ Add receiver** adds receivers 2 to 6 next to the main VFO (receiver 1). Each has its own frequency, mode (AM, NFM, WFM, USB, LSB, CW, DMR, YSF, P25, D-Star, NXDN), filter width, squelch (manual or AUTO), S-meter, level, **Mute**, **Solo** and remove. With no solo, every unmuted receiver is mixed; with solo, only the soloed ones are heard. The mix feeds the speakers, the MP3 recorder and the AI filters, through a soft limiter so several loud channels do not clip.
- **Spectrum and waterfall**: each receiver in its own colour (passband, dashed centre line, numbered tag, waterfall line). The selected receiver (RX button or tag) is the one a click, drag or wheel on the display tunes; a new receiver is selected straight away, so *Add receiver*, then click the signal.
- **RSP1A bridge**: new `set_aux_vfos` command; the bridge cuts one 250 kSPS stream per extra receiver (`IQDX` frames) from a shared overlap-save FFT channelizer, about 7 ms of CPU per receiver per second at 2 MSPS (a separate NCO and FIR per receiver cost about 140 ms). Extra receivers run at spans up to 2 MHz. **Restart the app (close the server window) so the new bridge is loaded.**
- **Simulator and I/Q WAV**: extra receivers demodulate the same I/Q as the main one.
- Remembered with the last session. Receiver 1 keeps TETRA, POCSAG, P25 trunk following, the message log and CAT.
- Tests: `npm run test:multirx` (new): mixer (all heard, solo, mute, two solos, out of span, no clipping at 150 %) and bridge channelizer (right channel at the right frequency, level kept, phase-continuous across FFT hops, nothing folding in from 160 to 360 kHz away, more than 120 dB down). `npm run lint` clean, `npm run build` OK; checked in headless Chromium with the simulator (3 receivers on 40 m).

## v0.2.34-alpha (2026-12-10) — Traces Follow the Palette
A user asked for the Audio Spectrum, the AF Oscilloscope and the signal area of the FFT to follow the palette (their LWA Greens waterfall had cyan traces over it).

- New `paletteAccentRgb()` (`src/utils/palettes.ts`): the most vivid colour in the palette's strong half, brightened if it is dark. It colours the FFT line, the Filtered Output line of the Audio Noise Filter Spectrum (and its legend) and the AF Oscilloscope line.
- The fill under the FFT trace and under the Filtered Output runs through the palette itself, strong colour at the top fading to the weak colour at the bottom. Custom palettes (SDR Console imports) work the same way and update live while editing.
- Unchanged: peak hold (amber), raw input (grey dashed), VFO line and passband shading.
- Tested: `npm run lint`; checked in headless Chromium with Inferno (orange traces) and SDRuno Sharp.

## v0.2.33-alpha (2026-12-10) — AFC Moves the Dial, Clean SSB Sidebands, Big Clock
A user's first test of v0.2.32-alpha.

- **AFC moves the frequency display**: a user expected the dial and tuning line to drift onto the signal. Every 100 ms the VFO now moves 35 % of the AFC correction (10 Hz steps) and the demodulator hands that amount back from its internal correction, so the audio stays put while the display walks onto the carrier (2 kHz in about a second). Also fixed: the AFC did nothing when it was switched on while a station was already transmitting, because the noise floor started at the carrier level and the 6 dB gate never opened; it now also moves when the instantaneous frequency is spread much less than noise would be (an FM carrier).
- **USB heard in LSB**: the SSB channel filter was a 4th-order Butterworth at the half passband, only about 9 dB down where the opposite sideband starts (500 Hz past the edge after the Weaver shift) and 20 dB down at 1 kHz into it. It is now a ~500-tap Kaiser FIR, flat to the passband edge and 75 dB down 450 Hz past it: a tone on the other sideband is 90 to 97 dB down (300 Hz, 1 kHz, 2 kHz). The FIR's symmetric taps are folded, which also halves the cost of the IQ decimator.
- **Clock**: the UTC / Local time is now a large overlay in the bottom-left corner of the FFT (above the frequency axis) instead of small text in the toolbar.
- Tested: `npm run lint`; `npm run test:afc` (now also AFC follow: VFO moves 1800 Hz onto a carrier present from the start, residual -1 Hz; SSB opposite sideband rejection 90-97 dB both ways; WFM AFC quiet on noise); `npm run test:cw-alias`, `npm run test:drm` pass. Clock overlay checked in headless Chromium. USB / LSB processing costs about 57 ms of CPU per second of signal (NFM 29 ms).

## v0.2.32-alpha (2026-12-10) — Click-to-Tune Fix, AFC, Auto Squelch, Time Display, Screen MP4, Remembers Where It Was
A user's list of six fixes and additions.

- **Click-to-tune fix**: clicking a signal on a zoomed display sometimes did not land on it. When zoomed in, the view follows the VFO, so right after the click the same pixel stood for a different frequency, and the small mouse movements that come with any click (pointer events while the button is down) re-tuned against that moved view and pushed the VFO further each time. In a headless test with a 2 px wobble at 8× zoom, a click 30 % right of centre moved the VFO 21.3 kHz instead of 7.1 kHz. Now a click tunes exactly once to the clicked frequency and re-centres the zoomed view on it (and drops any Shift + drag pan); a drag only starts after 4 px and uses the frequency scale from the moment of the click. Same test now: +7.1 kHz, -7.1 kHz, +3.5 kHz, exactly where clicked. **Double-click** on RSP1A Live also moves the RSP1A's centre frequency to the signal. The mouse wheel over the display no longer scrolls or zooms the browser page as well (the wheel listener is now non-passive).
- **AFC** switch under AGC (NFM, WFM): a power-weighted average of the FM discriminator moves the demodulator's mixer onto the carrier (about 0.3 s time constant), only while the signal is at least 6 dB above the noise floor; ±5 kHz on NFM (at most half the passband), ±60 kHz on WFM. Restarts from 0 whenever the VFO, the mode or the switch changes. Shows the correction next to the switch.
- **Auto squelch**: **Auto** button left of the squelch slider. The demodulator now tracks the noise floor in the passband (falls within ~0.15 s, rises 0.6 dB/s on noise and 0.15 dB/s while a signal is up, carried across passband changes) and Auto keeps the squelch 6 dB above it. The slider follows; dragging it returns to manual.
- **Time display**: **Off / UTC / Local** in the spectrum toolbar with a running clock; the waterfall gets a dashed gridline every 10 s labelled with the time. Each waterfall row's arrival time is kept, so the lines sit where those seconds really are even when the frame rate varies.
- **Screen MP4**: records the SDRME window or tab with the receiver audio (tapped after the AF gain), with a quality setting from Low (720p 15 fps, 1.5 Mb/s) to Ultra (1440p 60 fps, 16 Mb/s). H.264 MP4 in Chrome / Edge, WebM fallback elsewhere. Saved to Downloads when stopped.
- **Remembers where it was**: source, VFO and centre frequency, mode, passband, step, RSP1A span, AGC, squelch, Auto squelch and AFC are saved (`localStorage`, `sdrme.lastSession.v1`) and restored at start; RSP1A Live reconnects by itself.
- Tested: `npm run lint`; new `npm run test:afc` (synthetic 250 kSPS NFM 1.8 kHz off and WFM 25 kHz off: AFC settles on 1800 Hz and 25002 Hz, stays at 0 on noise; noise floor rises 1.2 dB during an 8 s carrier, Auto squelch open on 100 % of the carrier and closed on noise afterwards); `npm run test:cw-alias` and `npm run test:pocsag` still pass. In headless Chromium with the simulator: clicks on a zoomed display, the time gridlines, restore after reload (NFM, AFC on, Auto squelch on came back), and a 3 s Screen MP4 (H.264 1600×1000). The headless browser has no sound device, so the audio track in the MP4 could only be checked in a separate test page (H.264 + Opus); the RSP1A and the audio in the MP4 still need a check on a user's PC.

## v0.2.31-alpha (2026-12-10) — CAT: No Freeze While a Port Opens, Bluetooth Ports Marked

**First release on `main`** (2026-12-10): PR #1 is merged and all work now happens on `main`; see *Moving an existing checkout to `main`* in the README. CAT control verified live with FLDigi and N1MM.

A user's N1MM worked on COM3 ↔ COM4. Adding COM5 froze the spectrum and audio for several seconds, then showed *The semaphore timeout period has expired*. That port is a **Bluetooth** serial port (*Standard Serial over Bluetooth link*), not their second com0com pair.

- **Freeze fix**: the bridge opened COM ports on its network loop, and every FFT and audio frame goes out through that loop, so a port that took seconds to fail stopped everything. Ports now open in their own thread (amber dot, *opening…*) and CAT settings and port listing run off the loop. Only the small frequency / mode updates while tuning stay inline, so they keep their order.
- **Port list**: the bridge tags every port as virtual (com0com, VSPE, other emulators), Bluetooth, USB or other. The CAT dropdown lists *Virtual pairs (com0com / VSPE)* first and *Other ports (not for CAT pairs)* after, **Add COM port** pre-selects a free virtual port, and picking a Bluetooth port shows a warning.
- Tested: `python scripts/test_cat_control.py` 44 / 44, including a simulated port that takes 1.5 s to fail with the semaphore timeout (configure returns in under 1 ms, the port shows *opening* and then the error); dropdown grouping checked in the UI with a user's port names.

## v0.2.30-alpha (2026-12-10) — CAT: pyserial in the Right Python
A user's CAT section said *pyserial is not installed* on COM3 although `py -m pip install pyserial` reported it already installed.

- **Cause**: the app starts the bridge with the first of `python`, `py -3`, `python3` that answers, and on a user's PC `python` is a different interpreter from `py` (Python 3.14), so pyserial was installed in the wrong one.
- **Fix**: the bridge now reports which Python it runs on. When pyserial is missing, the CAT section shows that Python's path, the exact command for it (`"<path>" -m pip install pyserial`) and an **Install pyserial for this Python** button. The bridge runs pip with its own interpreter (`--user` as a fallback), loads pyserial without a restart and re-opens the CAT ports.
- Tested: bridge in a Python without pyserial, CAT port configured (red, *pyserial is not installed*), button pressed: pyserial installed, port list filled and the port opened. `python scripts/test_cat_control.py`: 40 / 40.

## v0.2.29-alpha (2026-12-10) — CAT Control for N1MM, WSJT-X and Other Programs
A user asked for CAT control in both directions over their virtual COM port pairs, with several ports active at once like SDR Console, and the settings in their own left-panel section.

- **Kenwood TS-2000 on COM ports**: the bridge emulates a TS-2000 on every COM port you pick (one end of each com0com / VSPE pair). Any number of ports at once, each with its own baud rate. A frequency or mode change from one program reaches SDRME and **all the other programs** (pushed at once to programs using auto-information such as N1MM, seen on the next poll by the others). Tuning in SDRME updates every program.
- **Hamlib rigctld server** (optional, TCP 4532): WSJT-X and JTDX connect with *Hamlib NET rigctl* and need no COM pair. Several clients can connect at once.
- **New left-panel section, CAT Control**: CAT On / Off, a dropdown per port listing the COM ports the bridge finds (com0com and VSPE ports included, Refresh button), baud rate, add / remove ports, rigctld on / off and TCP port, a green / red status dot per port with its error, and the frequency and mode the programs see. Settings are remembered and re-applied whenever the bridge connects.
- Modes: USB, LSB, CW, AM, FM (NFM; WFM and the digital modes report as FM and stay as they are when a program answers FM). WSJT-X's data modes (PKTUSB) map to USB. PTT / TX commands are accepted and shown, nothing transmits.
- Needs `python -m pip install pyserial` on the PC for COM ports (the rigctld server works without it). Setup steps for N1MM and WSJT-X are in the README (*CAT control*).
- Tested: `python scripts/test_cat_control.py` (40 checks: the command sequences Hamlib's TS-2000 driver and its NET rigctl client send, including a full `\dump_state` parse, two serial ports at once with one on auto-information, rigctld, sync in every direction). End to end with the real bridge (fed by a fake `rsp_tcp`) and the real UI: a program on a serial port set 14.074 MHz USB and SDRME's VFO followed; switching SDRME to LSB showed up in the program's next `IF;`. Not yet tried with N1MM and WSJT-X themselves.

## v0.2.28-alpha (2026-12-10) — Stop Signals 250 kHz Away Leaking Into the Audio
A user heard FT8 under a CW signal on 6825 kHz with nothing on the spectrum there, and had heard the same kind of leak on SSB, AM and FM.

- **Cause, in the bridge (every mode)**: the bridge turns the RSP1A's 2 MSPS stream into the 250 kSPS stream the browser demodulates with an 8-tap Hann block filter. That filter is only **7.7 dB down 249 kHz from the VFO** (21 dB at 375 kHz, 32 dB at 500 kHz), so anything about 250, 500 or 750 kHz from the tuned frequency folds back onto it. 40 m FT8 at 7074 kHz is 249 kHz above 6825 kHz and landed at 6824 to 6826 kHz. A user's IQ recording has the FT8 bursts (12.6 s every 15 s) right around the CW carrier; they are baked into that file.
- **Fix**: a stateful Kaiser polyphase FIR decimator (`PolyphaseDecimator` in `bridge/rsp1a_ws_bridge.py`) for the 250 kSPS IQ stream and for the 250 kHz / 500 kHz / 1 MHz span spectrum. Flat to ±100 kHz (0.0 dB), -6 dB at the ±125 kHz edge, **below -100 dB from 150 kHz out** (-128 dB at 249 kHz). 10 MSPS spans run two stages (8 then 5). About 5 % of one CPU core at 2 MSPS, 23 % at 10 MSPS. The outer 25 kHz each side of a 250 kHz span now rolls off a little on the display.
- **Second, smaller leak, in the browser demodulator**: going from 250 kSPS to the ~50 kHz IF it averaged blocks of 5 samples (boxcar), so stations 50 or 100 kHz ± a few kHz from the VFO came through 26 to 38 dB down. It is now a Kaiser FIR (`src/dsp/firDecimator.ts`, flat to ±20 kHz, ~90 dB down beyond ±30 kHz) in every mode; Wide USB for DRM uses it too (its +20 dB neighbour 48 kHz away: -49 dB before, -80 dB now).
- **Measured** (`scripts/test_bridge_decimator.py`, synthetic 2 MSPS stream: CW on 6825.000 kHz, five FT8 signals at 7074.6 to 7076.3 kHz as strong as the CW): FT8 in the 250 kSPS stream next to the CW was **+31 dB over the noise, now +0.0 dB** (gone). `npm run test:cw-alias`: +20 dB stations 50 / 100 kHz away were -32 dB in the CW audio and -46 dB in USB, now -86 / -87 dB. Before / after clips in `alias-leak/` in the project files.
- A recording made with the old bridge keeps what leaked into it; replaying a user's 6825 kHz file still has the FT8 next to the CW.

## v0.2.27-alpha (2026-12-10) — Wide USB Fix (USB Only, Like SDR Console)
A user saw that v0.2.26's Wide USB straddled the VFO (LSB and USB together). It now works like SDR Console's wide USB.

- **Passband is 0 Hz to the Passband Width above the VFO**, USB only, and the audio carries it at 0 to BW. Switching Wide USB on sets the width to **10 kHz**; the slider stays live from 4 to 20 kHz in 0.5 kHz steps. Tune the VFO to the **lower edge** of the DRM block (5965 kHz for the 5965 kHz station). The spectrum shading shows the same 0..BW region. Any mode change switches Wide USB off.
- With a 0 Hz edge anything just below the VFO would mirror into the audio, so the channel filter is now a **191-tap linear-phase FIR** (about ±0.7 kHz transition): +10 dB signals on the LSB side come out at -71 dB, the response is flat within 0.1 dB from 2 to 8 kHz and -0.8 dB at 0.5 / 9.5 kHz. Anti-alias filter, sinc resampler, slow AGC and the NB / NR / AI / squelch bypass are unchanged.
- A user's recording at VFO 5.965 MHz, 10 kHz: DRM robustness mode B found, guard-interval correlation 0.89 (v0.2.26: 0.86). New replay `drm/DRM_5965_wideUSB_10k_for_Dream.wav` replaces the 12 kHz IF file.

## v0.2.26-alpha (2026-12-10) — Wide USB for DRM (Dream)
A user wanted to hear DRM on 5965 kHz; USB stopped at 4 kHz, too narrow for a 10 kHz DRM signal.

- **Wide USB for DRM (Dream)** button under Passband Width in USB. With the VFO on the centre of a DRM signal the audio output carries a ±10.5 kHz channel centred on **12 kHz**, the IF the Dream decoder expects. Route it to Dream through a virtual audio cable; setup steps in the README (*DRM with Dream*).
- Clean path for OFDM: anti-alias filter ahead of the decimator (a +20 dB station 45 kHz away stays below -49 dB in the channel; the plain boxcar let it in at -12 dB), 8-tap windowed-sinc resampler instead of linear interpolation (images below -90 dB instead of about -24 dB), flat to 0.15 dB across ±4.8 kHz, slow RMS AGC. Noise blanker, spectral NR, AI filters, squelch and the audio EQ are bypassed in this mode. The spectrum shades the ±10.5 kHz channel.
- Checked on a user's recording `SDRME_5965000Hz_250kSPS_IQ.wav`: the DRM block is 5.965 to 5.975 MHz (centre 5.970), it comes out on 7 to 17 kHz, and the OFDM guard-interval correlation finds **robustness mode B** at 0.86 (other modes under 0.05). The resulting audio is `drm/DRM_5970_IF12k_for_Dream.wav` in the project files (can be opened in Dream as a file). New test `npm run test:drm`.
- A built-in DRM decoder (Dream in the bridge) is still on the Planned Modes list.

## v0.2.25-alpha (2026-12-10) — Smooth Continuous Zoom
A user asked why zoom jumped 1×, 2×, 4× ... It only knew those seven steps; the display and the bridge never needed them.

- **Zoom is now continuous from 1× to 64×.** The Zoom slider on the right edge works on a log scale (the same travel always zooms by the same ratio), and shows values like `3.4×` plus the visible span.
- **Ctrl + wheel** on the display zooms about 15 % per notch with a short glide instead of doubling. The mouse wheel or arrow keys over the Zoom slider move it about 15 % per notch too.
- **RSP1A bridge**: the "visible window" message that makes the bridge cut its high-resolution zoom slice is now sent at most about 10 times a second (plus a final one when you stop), so a drag or glide does not flood the link. The display itself still follows every frame.

## v0.2.24-alpha (2026-12-10) — Display Tidy-Up and Palette Editor
Cosmetic release, no DSP changes.

- **Zoom, Floor and Range moved to vertical sliders on the right edge** of the spectrum and waterfall (they were small horizontal sliders in the top toolbar). The rail also holds **Auto** (contrast) and the visible span, plus **VFO** to re-centre a panned zoom. Each slider works by drag, click, mouse wheel and the keyboard (arrows, Page Up / Down, Home / End). Dragging Floor or Range switches Auto off, as before; while Auto is on the sliders follow the automatic values. Ctrl + wheel on the display still zooms.
- **Palette editor** (Palette → **Edit**): make your own waterfall / spectrum palettes from colour stops (position 0 to 255 plus a colour). Click the gradient to add a stop, drag a stop to move it, pick its colour, Reverse, Duplicate a built-in to edit it, and see a live waterfall preview. Custom palettes appear under *Custom* in the Palette list and are kept between sessions, as is the selected palette.
- **SDR Console palettes**: **Import XML** reads SDR Console's `SDR-CustomPalettes_000.xml` (UTF-16; `Col` = Windows COLORREF colours, `Pos` = stop positions, `Title`), and **Export all** / **Export selected** write the same format back (UTF-16 with BOM), so palettes go both ways. A user's 12 palettes import and re-export byte-identical. Re-importing replaces custom palettes with the same name.
- **Collapsible left panel**: Signal Source, Demodulator, Audio Output, Audio / Baseband Recorder and Noise Filter each fold with a click on the title; the panel remembers which are open. Header controls stay usable while folded (RSP1A Setup, NR On/Off, AF level, a red REC tag while recording). The Recorder and Audio Output used to sit inside the Demodulator section and are now their own sections. Noise Filter in the top bar opens its section if it was folded.
- DRM (Digital Radio Mondiale) added to the Planned Modes in OPEN-ITEMS.

## v0.2.23-alpha (2026-12-10) — Weak-Signal YSF / C4FM Decoding
A user's weak YSF repeater (about 6 dB SNR in the channel) decoded with many FICH failures and broken voice. Replaying their recording, before → after:

| | Before | After |
|---|---|---|
| Frames synced (of ~523) | 446 | 485 + flywheel |
| FICH failures | 37 | 5 |
| Callsign blocks (CSD) ok / failed | 323 / 86 | 497 / 26 |
| Voice frames good / bad | 1669 / 351 (17 % bad) | 2538 / 77 (3 % bad) |

- **Narrower channel filter for DMR, YSF and P25 C4FM**: the filter in front of the FM discriminator was 7.75 kHz wide (at 12.5 kHz bandwidth), letting in so much noise that a weak signal fell below the FM threshold and turned into clicks. It is now 5 kHz (follows the bandwidth setting, 0.4 x BW, at least 4.2 kHz). This is the biggest gain. P25 LSM and Phase 2 keep the wide filter.
- **Carrier AFC**: while a DMR / YSF / P25 frame sync is held, the receiver retunes itself onto the carrier (about 0.2 s time constant, up to ±3 kHz), so the narrow filter stays centred. Tested with the recording mistuned by -1.5, +0.8 and +2.5 kHz: same result as on frequency. The AFC readout now shows the total offset.
- **YSF sync flywheel**: frames repeat every 100 ms, so a sync word with a few noisy symbols (up to 10 bit errors at the expected spot) is accepted, and the decoder coasts up to 3 frames; the FICH CRC still decides whether a frame is real.
- **YSF FICH reuse**: if the FICH is lost in the middle of a call, the previous Voice/Comm FICH (FN + 1) is reused for up to 2 frames, so 100 ms of speech is not dropped.
- **Soft-decision decoding**: the FICH and DCH (callsign) Viterbi decoders use the symbol confidence instead of hard bits, and V/D Mode 2's 3x repeated voice bits are decided by summed confidence instead of a 2-of-3 vote.
- No change on the strong recordings: DMR 392/4, YSF 260/0 (also at -1.5 kHz offset), NXDN 169/3, P25 Phase 2 299/1, and the built-in simulator carriers.
- Before / after audio: `sdr-replays/YSF_weak_before.wav` / `_after.wav` in the project files.

## v0.2.22-alpha (2026-12-10) — TETRA: What the Carrier Carries, Encryption and Call Following
- **Why there was no TETRA audio:** two recordings of one site decode cleanly (BSCH 517/0 and 560/6, every control block passes its CRC), but **no call happened in either recording**: every timeslot is control or idle. So there was simply no voice to play. The receiver could not say so before.
- **The frequency list named the wrong main (control) carrier** for that cell: the cell's own SYSINFO broadcast says which one it is. The listed one is a second carrier that only carries traffic when calls are assigned to it.
- **The cell offers no air-interface encryption** (SYSINFO "AIE service" bit off) and all signalling in the recordings is clear.
- **New: TETRA signalling decoder** (`src/dsp/tetraMac.ts`): SCH/HD, BNCH, STCH and SCH/F blocks (cell descrambling, de-interleaving, rate 2/3 RCPC Viterbi, CRC-16), MAC-RESOURCE (address, encryption mode, channel allocation), SYSINFO (main carrier, AIE service) and CMCE call control (D-SETUP with its end-to-end encryption flag, D-CONNECT, D-TX-GRANTED, D-RELEASE, ...).
- **The VFO strip now says what is going on**: `Main carrier · No calls (control / idle only)`, `Secondary carrier (main …) · Voice on TS2`, the call (`SSI … → TS2 … MHz`), an **ENC** badge for encrypted calls, and a slot map in the diagnostics (`Slots CVII`: C control, I idle, V voice, E encrypted voice) plus `MAC ok/fail` and `No encryption` / `AIE offered` / `Encrypted PDUs n`.
- **Encrypted calls are muted** instead of being sent to the codec (they would only produce noise).
- **New: Follow calls** (on by default, button under the TETRA mode): park on the main carrier; when a call is assigned to another carrier of the cell, the VFO hops there and comes back 3 s after the traffic stops. The cell's scrambling code is kept across the hop, so voice starts with the first burst.
- **Frame 18 is never treated as speech** (it is the control frame of every multiframe).
- **Voice path verified end to end** with the real ETSI EN 300 395-2 codec built from a user's own zip: a voice recording was encoded with ETSI `scoder` + `ccoder`, put on TS2 of a simulated TETRA carrier (π/4-DQPSK, 20 dB SNR, ±400 Hz offset), received by `TetraDecoder` and decoded through the bridge's `cdecoder | sdecoder` pipeline: the speech came out **bit-identical** to decoding the encoder's output directly (correlation 1.0). Live speech still needs a call on the air.
- New `npm run test:tetra -- <recording.wav>` replays a Baseband WAV and prints sync, slot map, calls, encryption and hop requests every 5 s.

## v0.2.21-alpha (2026-12-09) — Less Robotic Digital Voice
- **Smoother vocoder synthesis** for every mbelib voice mode (P25 Phase 1 IMBE, P25 Phase 2 / DMR / YSF / NXDN AMBE+2, D-Star AMBE). A user reported P25 trunked voices still sounded robotic.
- **Voiced harmonics are now interpolated** across each 20 ms frame (amplitude, frequency and phase), as the TIA-102.BABA spec and JMBE do, for the low harmonics (l < 8) when the pitch changes by less than 10 %. Plain mbelib crossfades two fixed sinusoids instead, which makes the strongest harmonics beat at the 50 Hz frame rate: the "robot" buzz.
- **Unvoiced bands use 8 random-phase sinusoids instead of 3** (`uvquality`), so breath and fricatives sound like noise rather than a metallic whistle.
- Measured on a user's P25 Phase 2 recording: the 50 Hz frame-rate envelope modulation in speech dropped from 3.2 % to 0.4 % of the 5–150 Hz envelope energy (median of 11 speech segments). Decoding is unchanged (Voice 299/1), and DMR (392/4), YSF (260/0) and NXDN (169/3) replays decode as before.
- Cost: about 1.5 ms per 20 ms frame instead of 0.7 ms (worst case, all unvoiced).
- `MbeDecoder.defaults` / `uvquality` / `interpolateVoiced` switch back to plain mbelib for A/B tests.
- The remaining "vocoder" sound is the codec itself at 2450 bit/s plus mbelib's parameter decoding; the only route to radio-identical audio is a DVSI AMBE-3000 chip (e.g. a ThumbDV / DV3000 USB dongle) driven by the bridge. See OPEN-ITEMS.

## v0.2.20-alpha (2026-12-09) — Windows Desktop Icon
- **New: start SDRME_SDR from a Desktop icon** on Windows. Run `launcher\windows\Install-DesktopShortcut.ps1` once (command in the README) and an **SDRME_SDR** icon appears on the Desktop.
- Double-click: starts `npm run dev` in a minimized *SDRME_SDR server* window, waits until the app answers on `http://localhost:3000` and opens the browser. If it is already running it only opens the browser, so no second server.
- Runs `npm install` on the very first start if `node_modules` is missing; shows a message box if Node.js is missing, port 3000 is taken by another program or the server does not come up.
- Options: `-AppWindow` (own Edge window without tabs, like a desktop app) and `-StartMenu` (Start menu entry, can be pinned to the taskbar).
- Closing the *SDRME_SDR server* window now also stops the RSP1A bridge (`server.ts` handles SIGHUP), so the radio is free for the next start.
- Stop-gap until the native desktop app (Phase 2).

## v0.2.19-alpha (2026-12-09) — Rotary Main Tuning Knob
- **New: a main tuning knob** between the frequency display and the S-meter, drawn like the main dial of an HF transceiver: knurled skirt, rubber grip ring, dark spun face, finger dimple and a cyan index mark.
- **Mouse wheel tunes**: one notch = one tuning step (from the Step selector) and one click of the knob; **Shift** = 10 steps. The page no longer scrolls while the pointer is on the knob. Works the same on scaled Windows displays (125 % / 150 %) and touchpads.
- **Drag to spin** (50 clicks per turn) and **arrow keys / Page Up / Page Down** when the knob is focused.
- With channel steps (5 / 12.5 / 25 kHz) an off-channel frequency snaps to the next channel first.
- UI only; no DSP change. Checked with headless Chromium: 5 wheel notches = 5 kHz at 1 kHz step, half a turn of dragging = 25 steps, 20 fast notches all counted, layout wraps cleanly at 1000 px wide.

## v0.2.18-alpha (2026-12-09) — Super Filter No Longer Fades Weak Voices
- **Fixed: Super made a weak 40 m LSB voice very quiet, then fade to barely audible with bursts of loud syllables** (7.238 MHz). Reproduced on their I/Q recording: whenever the signal sank into the noise, DeepFilterNet 3 judged the frame "noise only" and applied a zero mask, cutting speech to -46 to -60 dBFS while RNNoise still kept it at about -20 dBFS.
- Super now runs RNNoise alongside DeepFilterNet as a safety net. When DeepFilterNet's output is 6 dB or more weaker than RNNoise's on the same audio, Super cross-fades to the RNNoise output (fully at 12 dB, fast in and slow out), so the voice never drops out. On the recording every dropout is gone and Super tracks the voice like Smart does; the status line shows `Deep fade: RNNoise safety net n%` while it is helping.
- Super uses a bit more CPU now (both networks run). Bench (`npm run test:ai`): Super 9.7 dB voice SNR at 0 dB input (was 8.9), 11.4 dB at 3 dB (was 10.6).

## v0.2.17-alpha (2026-12-09) — Smart and Super AI Voice Filters
- **New: two AI voice filters for weak, noisy voice**, in the Noise Filter panel (they need **NR Active**): **Smart filter** = RNNoise (light, ~30 ms delay) and **Super filter** = DeepFilterNet 3 (the strongest open speech enhancer, ~40 ms delay, 34 MB model downloaded once). Used in AM, NFM, USB and LSB; skipped in WFM, CW, POCSAG and the digital modes.
- **AI Strength** (how hard the network cuts noise), **Voice Lift** (speech-only make-up gain up to +24 dB for weak voices) and **Classic NR first** (off by default: the network hears the voice before the spectral NR, which is what it was trained on).
- Both run in a Web Worker (`src/workers/aiDenoiseWorker.ts`), so the waterfall and decoders are never held up; a status line shows delay, CPU load and lift. If the PC falls behind, the filter pauses for 2 s and plays the plain audio.
- Measured with `npm run test:ai` (new): a real voice in a 300-2700 Hz SSB channel with white noise and static crashes. At 0 dB input SNR Smart reaches 9.2 dB and Super 8.9 dB voice SNR; at 3 dB, 11.2 and 10.6 dB. Both use 8-19 % of one CPU core.
- Super safeguards: input level normalisation (very quiet input made the DeepFilterNet runtime output NaN), automatic rebuild if it ever does, and a cross-fade to the original on strong signals, where this DeepFilterNet build dulls clean speech.
- Setup: `git pull`, then `npm install` (adds `@shiguredo/rnnoise-wasm` and `@lofcz/deepfilternet-web`). No Python changes.

## Docs refresh (2026-12-09, no code change)
- README: current-status table (what works, what was tested on air), Windows PowerShell first-run and update steps, simulator and test pointers; the old `git init` push section is replaced by sync notes.
- OPEN-ITEMS: status at a glance and a planned-modes roadmap, easiest to hardest: RadioID callsign lookup, DMR Talker Alias, ACARS, M17, FLEX, ADS-B, FT8 / FT4, WSPR, VDL2, HFDL, other WSJT-X modes.
- ARCHITECTURE: component overview and DSP source map, bridge-side FFT and native `sdrplay_api` path, YSF V/D Mode 1 in the voice bit mapping.

## v0.2.16-alpha (2026-12-09) — YSF Callsigns
- **Fixed: YSF never showed the caller's callsign.** The old code read the first 160 raw payload bits of the header as ASCII. On air those bits are interleaved, convolutionally coded and whitened, so nothing ever matched. New `decodeYsfDch()` decodes the DCH properly, as DSD-FME does: 20 x N dibit de-interleave, rate 1/2 K=5 Viterbi, CRC-16 check, PN9 de-whitening.
- Callsigns are read from the header and terminator (CSD1: destination and source; CSD2: uplink and downlink), from every V/D Mode 1 frame (FN 0 / 1), and from V/D Mode 2 (DN) frames (FN 0 destination, 1 source, 2 uplink, 3 downlink). So late entry also shows the caller within a few frames. `**********` is shown as `ALL`; Radio ID mode (CM=1) shows the 5-digit ID. The strip shows `SRC`, `DST`, `UP`, `DN`, and the diag line gains `CSD ok/fail`. A "Call from ..." event is logged.
- Verified on a user's off-air YSF recording: `SRC <callsign> · DST ALL`, CSD 56/0 (every DCH block passed CRC). The simulator now transmits real CSD-coded DCH too.

## v0.2.15-alpha (2026-12-09) — Cleaner Digital Voice Audio
Found by replaying a user's P25 Phase 2 recording. Reception was nearly perfect: 299 of 300 voice frames decoded, 296 with zero bit errors. The "sometimes distorted" voice came from our audio path, not the radio link:
- **Gaps between speech lumps (main cause).** Decoders hand over speech in lumps (P25 Phase 2 ~120 ms, P25 Phase 1 180 ms per LDU, DMR 60 ms) and the voice FIFO started playing at the first frame. It ran dry between lumps: 810 ms of tiny gaps (each faded out and back in) in a 6 s call. `VoiceAudioFifo` is now a jitter buffer: it starts at 220 ms queued, or after 150 ms without new speech (end of a call), and refills after an underrun. Mid-speech gaps on the recording: 0.
- **Output limiter distortion.** Every output sample went through `Math.tanh()`, which already compresses 10-30 % at normal voice peaks. It is now linear up to 0.8 with a soft knee above (all modes).
- **DC / sub-audio.** mbelib speech carries a large DC component (median frame mean ~18 % of its peak), which ate headroom and made the gain pump. A 150 Hz high-pass now runs on all decoded digital voice (DSD-FME does the same).
- **Resampling.** 8 kHz -> 48 kHz now uses a Kaiser-windowed sinc instead of linear interpolation + one-pole low-pass. Images are below -86 dB (were about -28 dB).
- **Voice auto-gain.** Each frame's gain is capped by that frame's own peak and ramped across the frame (no steps), with a soft knee instead of a hard clip at 0.98.
- Result on the recording: energy at 4.5-8 kHz (distortion and images) fell from -28.5 dB to -49 dB of the total, and DC from -11 dB to -40 dB. Speech level is about 3 dB lower than before because nothing is squashed any more; raise AF gain if needed.

## v0.2.14-alpha (2026-12-09) — Simplex DMR Fix, YSF V/D Mode 1 Voice, Live Test Results
- **Fixed: unclear DMR audio from a handheld on simplex.** A DMR HT keys its carrier only during its own 30 ms timeslot. Between bursts the FM discriminator output is pure noise, and the 4-FSK front end tracked that noise: AFC, deviation and symbol timing were pulled away before every burst. In the simulator this gave `Voice 27/9` with only a few syncs. Now a carrier gate in `DigitalProtocolSuite` (instantaneous channel power against a ~15 dB on/off contrast test) puts `FourFskFrontEnd` on hold when the carrier is off. The symbol clock keeps running, tracking is frozen, and the matched filter is fed the held DC level instead of noise. Simplex DMR now decodes `Voice 255/0` from very clean signals down to noisy ones. A continuous carrier (repeater, P25 control channel) is never gated. The gate also covers YSF, P25 C4FM and NXDN.
- **Checked on real signals**: A user's off-air I/Q recordings (250 kSPS) replayed through the decoder. DMR simplex: `Voice 392/4`, CC 1 · TG 9 · SRC <DMR ID>, header and terminator decoded (before the fix: `Voice 147/69`, no call info, AFC dragged to -1.4 kHz). NXDN48: `Voice 169/3`, RAN 1 · TG 9.
- **New: YSF V/D Mode 1 voice.** A user's radio sends V/D Mode 1 (DT=0), which had no voice path, so YSF synced (`FICH fail 0`) but stayed silent. Each 144-bit block is a 72-bit DCH followed by a 72-bit AMBE+2 3600x2450 VCH using the same interleave as DMR. On that recording: `Voice 260/0`, 259 of 260 frames with zero Golay errors.
- **Live results (DMR handheld, 2026-12-09)**: D-Star, NXDN, P25 and POCSAG decode with good audio / text. DMR was unclear (fix above). YSF was silent (V/D Mode 1, fix above). TETRA not yet tested.

## v0.2.13-alpha (2026-12-09) — POCSAG Pagers and a Scrolling Message Log
- **New POCSAG mode** (`src/dsp/pocsagDecoder.ts`): decodes pager traffic at 512, 1200 and 2400 bit/s at the same time and accepts normal or inverted polarity, so the rate and polarity are found automatically. BCH(31,21) corrects up to 2 bit errors per codeword. Each page shows the time, rate, address (capcode), function bits, type (numeric, alpha or tone only) and the message text. Pager audio stays audible.
- **New message log panel** (`src/components/MessageLog.tsx`) under the VFO for modes that decode text: a scrolling box that wraps long lines and follows the newest text unless you scroll up (then **Jump to latest**). Copy, Save as `.txt`, Clear, a filter box for pages, collapse, and a drag handle to change its height. It is reusable for later text modes (FT8 / WSJT).
- **CW uses the same log**: the CW decoder now keeps 20,000 characters (was 140) and the log shows all of it, wrapped. Retuning starts a new line instead of wiping the text. The CW strip on the VFO now shows the newest characters (before, the end of the text was cut off).
- **Identify signal knows POCSAG**: a batch sync plus valid BCH codewords gives `POCSAG pager, 1200 bit/s` with a one-click Switch to the POCSAG decoder. A 2400 bit/s pager could be mistaken for P25 (its bits match the P25 frame sync), so P25 without a valid NID is dropped when POCSAG is confirmed. When a pager-like FSK signal has no POCSAG sync the card now says so (FLEX or other data).
- Mode buttons: the digital row is now two rows of four (CW, POCSAG, DMR, YSF / P25, NXDN, DSTAR, TETRA). Band plan: VHF paging preset (152.0075 MHz). Digital Voice Lab: POCSAG carrier on 145.575 MHz sending pages at 1200, 512 and 2400 bit/s every 11 s.
- **Verification** (`npm run test:pocsag`): all 1- and 2-bit errors corrected; every rate in both polarities with noise and a 900 Hz offset decodes 3/3 pages exactly; 44.1 kHz audio rate with a -1.5 kHz offset; 20 s of noise gives no false pages; full simulator RF path through the demodulator at -86 and -66 dBFS band noise decodes 5/5 pages; Identify gives POCSAG at the right rate for all three transmissions and no POCSAG false alarm on DMR, YSF or NXDN. Checked in headless Chromium (pages and CW text appear in the log). Not yet tested on a live pager signal.

## v0.2.12-alpha (2026-12-09) — MP3 Save No Longer Freezes the Receiver
- **Fix**: pressing **Save MP3** froze the FFT/waterfall and live audio until the file was written, because the whole recording was encoded to 192 kbps MP3 on the main thread at that moment.
- **New `src/workers/mp3EncoderWorker.ts`**: the MP3 encoder (lamejs) now runs in a Web Worker and encodes **while you record**. The audio engine batches the demodulated stereo audio (about 250 ms at a time) and hands it to the worker without copying. Pressing Save only flushes the last frame, and the download starts when the worker returns the file, while the receiver keeps running.
- Each recording gets its own worker, so starting a new recording while the last one is still saving is safe. Recorded audio is no longer kept as raw float samples in memory (about 23 MB per minute before; now only the MP3 bytes, about 1.4 MB per minute).
- If the browser cannot create a Worker, the old main-thread encoder is used as a fallback.
- **Verification**: headless Chromium test with 2 minutes of stereo audio: valid MPEG-1 Layer III file (2.9 MB), and the main thread was never blocked for more than 63 ms during save. Not yet checked on a user's PC.

## v0.2.11-alpha (2026-12-09) — NXDN Voice
- **New `src/dsp/nxdnDecoder.ts` (`NxdnDecoder`)**: NXDN48 (2400 sym/s) and NXDN96 (4800 sym/s) 4-FSK. Frame sync word 0xCDF59 in both polarities with a flywheel, PN9 descrambling, LICH parity and channel type, SACCH and FACCH1 (rate 1/2 K=5 convolutional code with depuncturing and de-interleaving, CRC-6 / CRC-12), RAN, VCALL (talkgroup, source unit, cipher type) and TX_REL, and AMBE+2 EHR voice through the existing mbelib port.
- **New NXDN mode button**: the two rates are decoded in parallel and the one with frame sync is shown, so there is nothing to configure. The strip labels the RAN as `RAN`.
- **Encrypted calls are muted**: calls whose VCALL says scrambler, DES or AES are logged and not played. On late entry, voice is held (up to about 0.3 s) until the SACCH superframe gives the cipher type.
- `FourFskFrontEnd` now takes a symbol rate. The signal identifier's NXDN result now switches to the NXDN decoder. Band plan: UHF NXDN preset. Digital Voice Lab: NXDN48 carrier at 145.560 MHz and NXDN96 at 145.540 MHz.
- **Verification**: CRC-6 / CRC-12 match DSD-FME's code on test vectors; SACCH and FACCH1 encoding is decoded correctly by DSD-FME's own Viterbi decoder (a wrong polynomial fails). Full RF test through the demodulator: both rates, -62 dBFS band noise and a 400 Hz tuning error, 0 bad voice frames, correct RAN / TG / SRC, encrypted test calls fully muted. Not yet tested on a live NXDN signal.

## v0.2.10-alpha (2026-12-09) — Signal Identifier ("which digital mode is this?")
- **New `src/dsp/signalIdentifier.ts` (`SignalIdentifier`)**: press **Identify signal** (Demodulator panel) on any frequency, in any mode, and for up to 4 s the receiver runs every supported sync detector in parallel on its own channel path: DMR (all 6 sync words), YSF, P25 Phase 1 (C4FM and LSM/CQPSK, with NID decode for NAC and frame type), P25 Phase 2 S-ISCH, NXDN48 / NXDN96 frame sync, D-Star frame sync and TETRA burst sync (BSCH with CRC, MCC/MNC). Normal and inverted polarity are both checked. The scan stops early once one mode is certain (usually under 1 s).
- **False-alarm guards**: short sync words only count on their protocol's frame grid (DMR 30 ms, YSF / NXDN 80-100 ms, P25 Phase 2 30 ms, D-Star 420 ms superframe), and P25 needs a valid NID.
- **Modulation hints when no sync is found**: occupied bandwidth, SNR, carrier offset, constant vs. varying envelope, 2- vs. 4-level FSK and symbol rate (1200 / 2400 / 3600 / 4800 / 6000 / 9600 / 18000 Bd from the clock line in |Δf|² or |x|²). This names things like "dPMR or another 4FSK 2400 Bd system", "Pager / data FSK at 1200 Bd", "Analog FM voice likely: try NFM", or "Nothing centred on the VFO".
- **Result card**: best mode with confidence and evidence (e.g. `19 sync words (BS Voice) · CC 1`, `NAC 0x293 · TSDU`), runner-up modes, a one-click **Switch to …** button (also selects P25 C4FM vs. LSM), and **Retune** when the signal is more than 800 Hz off the VFO. Modes are never switched automatically. **Auto-ID on tune** (off by default) starts a scan whenever the VFO settles on a new frequency for 700 ms.
- **NXDN**: identified (NXDN48 and NXDN96 both use a 192-symbol frame grid; fixed after the first commit, which assumed 384 for NXDN96 and could miss NXDN96). Switch selects the NXDN decoder from v0.2.11-alpha. P25 Phase 2 voice channels are identified but not switchable, because Phase 2 is decoded by following a grant from the control channel.
- **UX fix**: the Identify button was disabled until **Start Audio** was pressed, which looked broken after a reload. It is now always clickable and starts the receiver first if needed.
- **Verification**: Digital Voice Lab simulator: DMR, YSF, P25 CC (TSDU, NAC 0x293), P25 voice, D-Star, TETRA (MCC 310 / MNC 410) and P25 Phase 2 all identified at 99 %, also at -62 dBFS band noise. Synthetic NXDN48 / NXDN96 (normal and inverted), dPMR-style 4FSK 2400, 2FSK 1200 pager, analog FM, a bare carrier and pure noise all classified correctly, with no false mode on noise. Scan cost is about 0.2 CPU-seconds per second of signal while running; nothing runs when no scan is active.


## v0.2.9-alpha (2026-12-09) — P25 Phase 2 TDMA Voice
- **New `src/dsp/p25Phase2.ts` (`P25Phase2Decoder`)**: P25 Phase 2 outbound TDMA voice. It finds the S-ISCH sync, works out each burst's superframe slot from the I-ISCH (128-codeword table), reads the DUID, descrambles with the 44-bit LFSR seeded from WACN / System ID / NAC, and sends 4V and 2V voice codewords from the granted slot to the AMBE+2 decoder (same mbelib path as DMR).
- **H-DQPSK at 6000 sym/s**: `LsmQpskFrontEnd` now takes a symbol rate; a second instance runs at 6000 sym/s for TDMA voice channels.
- **Trunk following of clear Phase 2 grants**: grants on TDMA channels are no longer skipped when clear. The receiver hops, locks to the granted slot (`TS:1` / `TS:2`), and returns to the control channel after ~1.35 s without voice. Encrypted and data grants are still skipped.
- **System identity**: the control-channel decoder now keeps the WACN (`NET_STS_BCST`), System ID (`RFSS_STS_BCST`) and NAC (NID) needed for the scrambler seed. If they are not yet known, the diagnostic line says `waiting for WACN/SysID from the control channel`.
- **Simulator**: the Digital Voice Lab P25 trunk scenario now includes a clear Phase 2 grant (TG 202, 145.750 MHz, TS:2) with a 6000 sym/s TDMA carrier.
- **Verification**: burst and voice extraction checked bit-exact against a C harness transcribed from DSD-FME; scrambler matches OP25's `lfsr.py`. Full trunk simulation: Phase 1 and Phase 2 calls followed, 72/72 Phase 2 voice frames per call, audio present. Live: Phase 2 confirmed by a user on a mixed Phase 1/2 system (Voice 126/0, audio played). Also updated the trunk panel hint, which still said Phase 2 is skipped.

## v0.2.8-alpha (2026-12-09) — Fix: Digital Voice Silent on Live Signals
- **Fixed: DMR (and YSF / P25 / D-Star) decoded cleanly (`Voice 3614/19`) but played no audio on live signals.** In `mbelib.ts`, a frame following one with the maximum 56 harmonics (common with low-pitched voices) read `prev.log2Ml[57]`, past the end of the array. C mbelib reads a neighbouring field there, multiplied by zero; in JavaScript the read is `undefined`, so the whole frame became NaN. That NaN then latched the speech low-pass filter in `VoiceAudioFifo`, so every later sample was NaN (silence) until the page was reloaded. The simulator's voices never reach 56 harmonics, which is why it still played.
- The lookup is now bounds-safe (`log2MlAt`), `MbeDecoder` zeroes any non-finite sample and resets its state, and `VoiceAudioFifo` / `VoiceAutoGain` ignore non-finite input. Random-frame stress test: 50,000 AMBE+2 frames and 30,000 IMBE frames with zero NaN samples (previously the first NaN appeared at frame 73).

## v0.2.7-alpha (2026-12-09) — Real TETRA Voice via the ETSI Codec
- **New `bridge/tetra_codec/build_tetra_codec.py`**: builds the ETSI EN 300 395-2 TETRA speech codec on your PC from the zip you download from ETSI (md5-checked). It applies the osmo-tetra portability fixes, adds a stdin/stdout streaming shim, compiles `cdecoder` and `sdecoder` with gcc / clang / zig cc (WinLibs gcc recommended on Windows 11), and self-tests them. The ETSI code is never committed (git-ignored).
- **Bridge (`rsp1a_ws_bridge.py`)**: new `TetraCodecPipeline` runs `cdecoder - - | sdecoder - -` persistently, accepts `tetra_tch` / `tetra_reset` commands, returns 8 kHz speech as `tetra_pcm`, and announces codec status (`ready` / `missing` / `error`). New `--tetra-codec-dir` option (default `bridge/tetra_codec/bin`).
- **TETRA decoder (`digitalVoiceDecoders.ts`)**: on AACH-verified full-slot traffic bursts (NTS1), extracts B1 + B2 (432 bits), descrambles them with the cell's MCC/MNC/CC LFSR, tracks the timeslot from the last sync burst, locks to one traffic slot, and sends the frame to the bridge codec. `diagText` shows `Codec ETSI ready` / `not installed` and `TCH n (TSx)`.
- **UI**: the TETRA voice note shows whether the ETSI codec is active, and how to install it if not. See README, "Enabling TETRA voice".
- Clear (unencrypted) calls only. Live verification pending.

## v0.2.6-alpha (2026-12-09) — Real Digital Voice Audio (mbelib) for DMR, YSF & P25, New D-Star DV Mode
- **Fixed: no audio on real DMR / YSF / P25 signals.** The previous built-in "AMBE+2 / IMBE" synthesizer read pitch, gain and voicing from invented bit positions and used a non-standard P25 interleave and YSF whitening. The built-in simulator encoded with the same invented layout, so the Digital Voice Lab sounded fine while off-air voice was silent or garbled.
- **New `src/dsp/mbelib.ts` + `mbelibTables.ts`**: TypeScript port of mbelib 1.3.0 (ISC): Golay(23,12) / Hamming(15,11) FEC, PRNG de-whitening, AMBE+2 3600x2450, AMBE 3600x2400 (D-Star) and IMBE 7200x4400 parameter decoding, spectral enhancement and MBE synthesis. Verified against the original C library on random frames (identical parameters, synthesized energy within 0.013%).
- **Correct over-the-air voice bit mapping (`src/dsp/mbeVocoder.ts`)** from DSD / DSD-FME: DMR `rW/rX/rY/rZ`, P25 `iW/iX/iY/iZ`, YSF DN VeCH 26×4 interleave + PN9 (`0x1C9`) whitening + 3× majority vote, YSF VW `fr_interleave` (including the FT=1/FN=0 CSD3 sub-header frame).
- **Decoder wiring (`digitalVoiceDecoders.ts`)**: one stateful `MbeDecoder` per voice stream (per DMR timeslot), DSD-style output auto-gain (`VoiceAutoGain`), and mbelib's own repeat / mute concealment replaces the old ad-hoc error thresholds.
- **Live diagnostics**: `diagText` now includes `Voice ok/bad` frame counters for DMR, YSF, P25 and D-Star.
- **New D-Star DV mode (`src/dsp/dstarDecoder.ts`)**: GMSK 4800 bit/s slicer with Gardner timing and AFC, voice-frame and radio-header sync (both polarities), 21-frame superframe tracking, end-of-transmission detection, AMBE 3600x2400 voice, and slow-data decoding of the radio header (MY/suffix, UR, RPT1, RPT2, CRC-checked) and 20-character text messages. Added the `DSTAR` mode button, a 2m D-Star band plan preset, and a D-Star carrier at 145.590 MHz in the Digital Voice Lab.
- **Simulator**: DMR, YSF, P25 and D-Star test carriers now emit real-format voice frames. Simulator check: DMR 168/0, YSF 145/0, P25 171/0, D-Star 180/1 voice frames ok/bad.
- **TETRA**: unchanged. Voice still uses the placeholder synthesizer. Real TETRA speech needs the ETSI ACELP codec (see OPEN-ITEMS.md).

## v0.2.5-alpha (2026-12-08) — TETRA Control-Slot Muting & BSCH/AACH Fix, P25 LSM Simulcast Equalizer, DMR Match-Filter Upgrade & Live Diagnostics
- **ETSI TETRA Control-Channel Muting, BSCH & AACH Standards Fixes (`src/dsp/digitalVoiceDecoders.ts`)**:
  - **Eliminated 17.6 Hz "Engine Sound" on Control Channels**: Implemented the official ETSI EN 300 392-2 Clause 8.2.3.2 shortened **Reed-Muller `RM(30,14,8)`** AACH decoder (`d_min = 8`, corrects up to 3 bit errors) + cell-seeded (`MCC/MNC/CC`) BBK de-scrambling, classifying each NDB slot (`MCCH Control`, `Idle / Unalloc`, `Control Ch`, `Traffic TCH`) and strictly muting `TetraAcelpSynthesizer` on all control, idle, encrypted, or unverified bursts.
  - **Fixed Off-Air TETRA BSCH Decoding (`MCC / MNC / CC`)**: Corrected the ETSI EN 300 392-2 RCPC rate-2/3 Viterbi generator polynomials (`G3 = 0x17`, `G4 = 0x1b`), fixed the `(120, 11)` block interleaver to `((k + 1) * 11) % 120`, slowed the coarse FLL gain (`0.00015`) so the 80-bit `+π/4` frequency-correction tone (`f` bits) right before `SB1` no longer jerks frequency off-lock into BSCH, and resolved the `NTS1 ↔ NTS2` spectral-inversion tie using BSCH-verified polarity.
- **APCO P25 LSM Simulcast Adaptive Equalizer & ±1.8 kHz Pull-In (`src/dsp/p25Trunking.ts`, `demodulator.ts`)**:
  - Upgraded `LsmQpskFrontEnd` from a 31-tap Hann filter to a **9-symbol Root-Raised-Cosine (`α = 0.30`) matched filter** feeding a **7-tap `T/2` fractionally-spaced complex CMA adaptive equalizer**, a universal **differential-phasor Gardner TED** (works on both linear RRC CQPSK and constant-envelope C4FM), and a pre-RRC coarse FLL (`0.00045`, flat across `±3.5 kHz`) — decoding 100% of NIDs and TSBKs even under `60 µs / 0.80×` 2-tower simulcast multipath and `±1.8 kHz` carrier offset.
  - Widened the pre-RRC 4th-order Butterworth I/Q selectivity cutoff for `DMR`/`YSF`/`P25` (`7.2 kHz` minimum, `0.62 × BW`) to maintain flat group delay across the full symbol passband.
- **DMR Tier II Matched-Filter & Polarity Deadlock Fix (`src/dsp/digitalVoiceDecoders.ts`)**:
  - Widened `FourFskFrontEnd`'s RRC matched filter from `4` symbols to **9 symbols** (reducing ISI and boosting clean DMR sync quality from `61%` to `88%`).
  - Added inverted `Direct TS1/TS2` sync correlation and an automatic consecutive `Golay(20,8)` failure polarity flip (`>= 3` failures) so an inverted `BS Voice` repeater can never remain stuck on the opposite polarity.
- **Live RF Sync / FEC / AFC Diagnostics Strip (`src/types/sdr.ts`, `digitalVoiceDecoders.ts`, `VfoDisplay.tsx`)**:
  - Added a concise live `Sync / FEC / AFC` readout (`diagText`) directly in the VFO digital telemetry bar (e.g., `Sync 15 · NID 15/0 · TSBK 36/0 · AFC +21 Hz`, `Sync 39 · Golay fail 0 · AFC +17 Hz`, `STS 21 · BSCH 21/0 · AACH 101 · AFC -3 Hz`) so live off-air tuning and decoder lock state are immediately visible at a glance.

## v0.2.4-alpha (2026-12-08) — Live Off-Air Digital Decoding Overhaul (P25, DMR, YSF, TETRA & CW)
- **APCO P25 LSM Simulcast, Trunk Hop & IMBE Voice Fixes (`src/dsp/p25Trunking.ts`, `mbeVocoder.ts`, `digitalVoiceDecoders.ts`, `rsp1aBridgeClient.ts`, `App.tsx`)**:
  - Upgraded `LsmQpskFrontEnd` with a power-weighted pre-filter coarse FLL (`±3.2 kHz` pull-in), 4th-power blind residual AFC (zero 90° aliasing), wrap-free complex unit-phasor Gardner TED, and fractional linear interpolation (eliminating ±0.5-sample jitter at the live RSP1A `50 kHz` IF / `10.4167 sps` rate) — verified at `±1.8 kHz` offset and 2-tower simulcast multipath.
  - Fixed `decodeP25Imbe144` to implement official TIA-102.BABA Section 7.4–7.5 6×24 bit de-interleaving, `16×u0`-seeded 114-bit PRNG de-whitening, and native `unpackImbe4400` decoding so live off-air P25 Phase 1 voice frames synthesize cleanly.
  - Decoded P25 NID immediately at `curPos + 33`, flushed stale pre-hop DDC IQ buffers on trunk hops (`flushIqBuffer()`), gated out-of-band `IQDC` frames during frequency transitions, and cleared stale `encrypted` flags on clear HDU/TDU/idle transitions.
- **DMR Tier II Standards & AMBE+2 Voice Fixes (`src/dsp/digitalVoiceDecoders.ts`, `mbeVocoder.ts`)**:
  - Replaced `DMR_GOLAY20_PARITY` with the official ETSI TS 102 361-1 B.3.1 shortened extended `Golay(20,8,8)` (`0xC75`, `d_min = 8`, exact Table B.11 codewords).
  - Fixed `BPTC(196,96)` 13×15 matrix indexing (`mat[0] = R(3)`, data at `1 + r*15 + c`) and added 3-iteration **Hamming(15,11) row + Hamming(13,9) column** FEC so Talkgroup and Source ID recover even with channel bit errors.
  - Added `Golay(20,8)`-verified automatic polarity detection (eliminating the `BS Voice ↔ BS Data` complement trap on inverted RF), fixed AMBE+2 `c1` PRNG seed (`16×u0`), and reset stale encryption locks after idle gaps.
- **Noise-Proof 4-FSK Front-End (`FourFskFrontEnd`)**: Added fractional linear interpolation, protocol-anchored deviation scaling (DMR `648 Hz`, P25 `600 Hz`, YSF `900 Hz`) immune to open-squelch FM noise blowup, and midpoint-symmetric outer-symbol envelope tracking that locks `±2.5 kHz` frequency offsets in `<8` symbols without DC skew on inner-symbol runs.
- **Yaesu System Fusion C4FM (`YsfDecoder`)**: Fixed FICH block de-interleaver to the official MMDVMHost `20×5` dibit matrix (stride 40 bits) and added `CRC-16-CCITT (init = 0x0000)` validation alongside `0xFFFF`.
- **ETSI TETRA (`TetraDecoder`)**: Added pre-filter coarse FLL + 4th-power blind residual AFC, fractional linear interpolation for `83.333 kHz` IF (`4.6296 sps`), normal/inverted STS & NTS sync matching, and genuine ETSI EN 300 392-2 BSCH decoding (`0x00000003` LFSR `0xDB710641` de-scrambling, `(k*11)%120` de-interleaving, rate-2/3 RCPC Viterbi, bit-level CRC-16, and Table 21.11 SYNC PDU extraction).
- **Weak-Signal CW (`src/dsp/cwDecoder.ts`)**: Lowered the minimum carrier envelope threshold from `1.2e-4` to `2e-5` so weak S3–S5 HF CW signals decode reliably on live RSP1A hardware.

## v0.2.3-alpha (2026-12-08) — Live Off-Air P25 BCH(63,16,23) NID Fix & 11-Bit Error Correction
- **Fixed Off-Air P25 `Frames: 0` on Locked Control Channels (`src/dsp/digitalVoiceDecoders.ts`)**: Corrected the hex conversion of the official TIA-102.BAAA BCH(63,16,23) NID generator polynomial (`octal 6331141367235453 = 0xcd930bdd3b2b`, previously mistyped as `0xcd32617d4eb5`), which prevented real off-air P25 frames from passing NID validation even when LSM sync locked at 97% quality.
- **Full 11-Bit Berlekamp-Massey BCH(63,16,23) NID Decoder**: Upgraded `decodeP25Nid64` from 1-bit error correction to a full `GF(2^6)` Berlekamp-Massey + Chien search decoder correcting up to **11 bit errors** per 63-bit NID for reliable decoding during simulcast multipath fades.
- **Motorola ASTRO 25 `MFID 0x00` Guard & Live CC Heartbeat (`p25Trunking.ts`, `ControlRack.tsx`)**: Scoped standard TIA-102 TSBK opcodes strictly to `MFID 0x00` so Motorola vendor (`0x90`) patch-admin blocks are never misparsed as channel grants, and added a live `TRUNK (BP · TSBK · SYSID)` heartbeat strip directly under the green `● CC` button.

## v0.2.2-alpha (2026-12-08) — APCO P25 Trunked Control Channel Following & LSM Simulcast Demodulator
- **TIA-102 P25 Trunked Control Channel (`TSDU` / `TSBK`) Decoder (`src/dsp/p25Trunking.ts`, `digitalVoiceDecoders.ts`)**: Added full rate-1/2 4-state Trellis Viterbi FEC, 13×4 block de-interleaving, and CRC-16 (`0x1021`) validation across 1–3 TSBK blocks per `TSDU` frame, decoding:
  - **Dynamic Band Plan Learning**: `IDEN_UP (0x3D)`, `IDEN_UP_VU (0x34)`, and `IDEN_UP_TDMA (0x33)` — automatically mapping both Phase 1 FDMA (`1-xxxx`) and Phase 2 TDMA (`3-xxxx TS:1/2`) channel numbers to exact RF frequencies.
  - **System & Site Telemetry**: `RFSS_STS_BCST (0x3A)` and `NET_STS_BCST (0x3B)` (`System ID`, `RFSS`, `Site`, `WACN`, Control Channel verification).
  - **Voice Grant & Smart Filtering**: `GRP_V_CH_GRANT (0x00)`, `GRP_V_CH_GRANT_UPDT (0x02)`, `GRP_V_CH_GRANT_UPDT_EXP (0x03)`, and SNDCP/Data grants (`0x14/0x15/0x16/0x38/0x39`).
- **Single-Tuner Automatic Control Channel Following (`App.tsx`, `ControlRack.tsx`, `VfoDisplay.tsx`)**:
  - Enable **`Follow Control Channel`** while parked on any P25 FDMA Control Channel (including mixed Phase I / Phase II systems).
  - Automatically **mutes/skips Encrypted talkgroups**, **skips Data calls**, and **skips Phase 2 TDMA channels** (while logging them clearly in the live Trunk Activity list as `ENC`, `DATA`, or `P25-2`), and **instantaneously hops via wideband NCO** to clear Phase 1 FDMA voice grants to play built-in IMBE speech.
  - Automatically returns to the Control Channel on `TDU (0x3)` / `TDULC (0xF)`, encrypted `HDU`, or a `1.35 s` voice hang timer, with one-click **`Return CC`**, **`Mute Encrypted`**, **`Skip Data`**, and **`Hold TG`** controls.
- **LSM Simulcast Demodulator (`C4FM | LSM`)**: Added a `4800 sym/s` complex baseband Root-Raised-Cosine (`α = 0.2`) + complex Gardner TED + differential π/4-DQPSK / CQPSK slicer with decision-directed AFC (`LsmQpskFrontEnd`) so multi-tower simulcast P25 systems decode reliably without FM-discriminator multipath clicks.
- **Digital Voice Lab P25 Trunk Simulator (`signalGenerator.ts`, `types/sdr.ts`)**: Upgraded `Digital Voice Lab` with a live paired P25 Trunked Control Channel (`145.680 MHz`, broadcasting Band 1 FDMA + Band 3 TDMA tables, encrypted Ph2 `TG 3101`, and clear Ph1 `TG 101` grants) + P25 Ph1 Voice+TDU channel (`145.700 MHz`) for instant end-to-end offline testing.

## v0.2.1-alpha (2026-12-08) — Built-In Standalone Digital Voice Vocoders (AMBE+2 / IMBE / TETRA ACELP)
- **Zero-Dependency Native Speech Playback (`src/dsp/mbeVocoder.ts`, `digitalVoiceDecoders.ts`, `demodulator.ts`)**: Built pure TypeScript speech vocoders directly into the receiver so **DMR**, **Yaesu Fusion C4FM (YSF)**, **APCO P25 Phase 1**, and **ETSI TETRA** play live synthesized voice directly through your speakers/headphones with **no external DSD+ or VB-Audio Cable required**:
  - **DMR Tier II (AMBE+2 3600×2450)**: Extracts all 3 × 72-bit AMBE+2 frames per burst (`rW/rX/rY/rZ` de-interleave, `Golay(24,12)` + `c1` PRNG de-whitening + `Golay(23,12)`), tracks continuous 6-burst `A–F` voice superframes (`+288 dibits` / `60 ms` EMB continuations), mutes cleanly on encrypted bursts, and adds an **`Auto / TS1 / TS2`** timeslot audio filter.
  - **Yaesu System Fusion C4FM (AMBE+2 DN & IMBE VW)**: Decodes all 5 × `104-bit` VCH AMBE+2 blocks per `100 ms` `V/D Mode 2 (DN)` frame (PN9 de-whitening + 27×3 majority-vote FEC) and all 5 × `144-bit` IMBE frames in `Voice FR (VW)` mode.
  - **APCO P25 Phase 1 (IMBE 7200×4400)**: Strips TIA-102 status dibits across full `864-dibit` `LDU1`/`LDU2` frames and decodes all 9 × `144-bit` IMBE frames (`4×Golay(23,12) + 3×Hamming(15,11)`) into continuous speech.
  - **ETSI TETRA (TETRA ACELP 4.567 kbps)**: Extracts `137-bit` ACELP frames from Normal Downlink Bursts (`NTS1`/`NTS2`) and synthesizes `30 ms` (`240-sample @ 8 kHz`) vocal-tract formant LPC/CELP speech alongside Sync Burst (`STS`) `MCC/MNC/CC/TS` decoding.
- **Click-Free Voice Playback & UI Controls (`ControlRack.tsx`, `VfoDisplay.tsx`, `App.tsx`)**: Added a 3-way **`Voice | Raw | Mute`** digital audio selector defaulting to **`Voice`** (built-in vocoder), a **`DMR Timeslot` (`Auto | TS1 | TS2`)** selector, a live **`VOICE · AMBE+2 / IMBE / TETRA ACELP`** badge in the VFO digital strip, and real encoded speech-formant frames in the `Digital Voice Lab` RF simulator for instant offline testing.

## v0.2.0-alpha (2026-12-08) — CW Morse, DMR, Yaesu Fusion C4FM (YSF), APCO P25 & TETRA Decoders
- **CW Narrowband BFO & Live International Morse Code Decoder (`src/dsp/cwDecoder.ts`, `demodulator.ts`, `VfoDisplay.tsx`, `ControlRack.tsx`)**: Added a dedicated `CW` mode (`150–1200 Hz` passband, default `500 Hz`, adjustable `400–900 Hz` BFO pitch) paired with an adaptive baseband-envelope Morse decoder featuring Schmitt hysteresis, 2-means adaptive WPM estimation (`5–50 WPM`), live `KEY` indicator, and scrolling decoded text strip directly below the VFO.
- **DMR Tier II, Yaesu Fusion C4FM (YSF) & APCO P25 Phase 1 Protocol Decoders (`src/dsp/digitalVoiceDecoders.ts`)**: Added a shared `4800 sym/s` Root-Raised-Cosine matched-filter & Gardner timing-recovery 4-FSK demodulator feeding three standards-compliant frame decoders:
  - **DMR (ETSI TS 102 361)**: 48-bit BS/MS/Direct sync correlation, `Golay(20,8)` Slot Type decoding (`Color Code 0–15` + Data Type), TDMA `TS1`/`TS2` tracking, and `BPTC(196,96)` Full Link Control decoding (`Group/Private`, `Talkgroup ID`, `Source Radio ID`, encryption flag).
  - **YSF C4FM (Yaesu System Fusion)**: 40-bit frame sync, `20×10` FICH de-interleaver + rate-1/2 Viterbi + `Golay(24,12)` + CRC-16 (`Frame Type`, `V/D Mode 1/2 DN / Voice FR VW`, `DG-ID 00–99`), and DCH ASCII `Source → Destination` callsign extraction.
  - **APCO P25 Phase 1 (TIA-102)**: 48-bit frame sync, status-symbol stripping, `BCH(63,16)` NID error-correcting decoder (`12-bit NAC` + `DUID`: `HDU`, `LDU1`, `LDU2`, `TDU`, `TSDU`, `PDU`), and `TGID`/`Source ID`/`ALGID` (`Clear` vs `ENC`) extraction.
- **ETSI TETRA π/4-DQPSK Decoder (`src/dsp/digitalVoiceDecoders.ts`)**: Added a complex baseband `18,000 sym/s` (`25 kHz` BW) RRC matched-filter + complex Gardner timing + differential π/4-DQPSK demodulator matching ETSI `STS` (38-bit) and `NTS1/NTS2` (22-bit) training sequences and decoding Sync Burst `BSCH/SYNC` fields (`MCC`, `MNC`, `Color Code`, `Timeslot 1–4`, `Frame Number`).
- **Raw Discriminator Audio Tap (`Muted` / `Raw Discrim`)**: Digital voice modes default to silent audio (preventing harsh digital carrier buzz on speakers) with a one-click `Raw Discrim` toggle that outputs linear, phase-clean discriminator audio (bypassing AGC & STFT NR) directly into Windows `VB-Audio Cable` → **DSD+ / SDRTrunk** for patented AMBE+2 / IMBE / ACELP speech synthesis.
- **Digital Voice Lab Simulator & FT8/WSPR Band Plan Presets (`signalGenerator.ts`, `types/sdr.ts`, `BandPlanModal.tsx`)**: Added a live `Digital Voice Lab (DMR/YSF/P25/TETRA)` RF simulator scenario at `145.650 MHz` with standards-compliant test carriers on all four protocols, centered the 40m CW beacon at `7.094000 MHz`, and added `40m/20m FT8` & `20m WSPR` USB presets for quick routing to WSJT-X via `VB-Audio Cable`.

## v0.1.7-alpha (2026-12-08) — Waterfall Bandwidth-Switch Clear Fix & Clean Per-Category SDRplay API Updates
- **Fixed Periodic Waterfall Hiccup & Clear on Non-2 MHz Bandwidths (`bridge/rsp1a_ws_bridge.py`, `rsp1aBridgeClient.ts`, `App.tsx`)**: Fixed the bug where switching Bandwidth from `2 MHz` to any other span (`250 kHz`, `500 kHz`, `1 MHz`, `4–10 MHz`) caused the waterfall to fill for ~0.75 seconds and then wipe clean repeatedly. The 0.75s telemetry `status` message omitted `sample_rate`, causing the client to bounce `iqSampleRate` back to the initial `2 MHz` on every status tick and trigger a GPU waterfall clear. Live `sample_rate` is now broadcast in every status packet, synced on `SPC2` frames, and protected by a 600 ms switch grace window.
- **Isolated Per-Category SDRplay API v3 Hardware Updates (`bridge/rsp1a_ws_bridge.py`)**: Refactored `NativeSdrplayDriver.update_config()` so `sdrplay_api_Update()` is only invoked for parameters that actually changed, split cleanly by hardware category (`Fs/Bw/IF/LO`, `Frf`, `AGC`, `Gain`, `Bias-T`, `RF Notch`, `DAB Notch`), without overwriting `gRdB` while hardware IF AGC is active, and with console error logging if the API ever returns a non-zero status code.

## v0.1.6-alpha (2026-12-08) — VHF/FM Broadcast Anti-Ghost, Low-IF 2.048 MHz & Hardware Overload Telemetry
- **Low-IF 2.048 MHz Option (`bridge/rsp1a_ws_bridge.py`, `src/types/sdr.ts`, `ControlRack.tsx`)**: Added official SDRplay API v3 `Low-IF 2.048 MHz` (`Fs = 8.0 MSPS → 2.0 MSPS`) alongside `Low-IF 1.62 MHz` (`6.0 MSPS → 2.0 MSPS`) and `Zero-IF` in the `Ghost & Image Rejection` panel (`1.62M / 2.05M / Zero-IF`). Switching between `1.62M` and `2.05M` shifts VHF/FM analog image frequencies by `856 kHz` (`±3.24 MHz` vs `±4.096 MHz`) and changes the ADC master clock (`6 MHz` vs `8 MHz`), immediately moving or eliminating Low-IF FM images and clock birdies.
- **Live SDRplay API v3 `EventCallback` (`PowerOverloadChange` + `GainChange`)**: Implemented the native `sdrplay_api_EventParamsT` callback union with automatic `sdrplay_api_Update_Ctrl_OverloadMsgAck` acknowledgement so hardware analog front-end overloads (before the IF filter/AGC!) are caught immediately and surfaced as `HW OVERLOAD` alongside live `LNA GR (-XX dB)` and `IFGR Auto (XX dB)` readback.
- **Standard `-30 dBfs` IF AGC Setpoint & Band-Safe LNA Clamping**: Upgraded `setPoint_dBfs` from `-60 dBfs` to SDRplay's standard `-30 dBfs` (restoring 14-bit ADC dynamic range while keeping 30 dB peak headroom), clamped `LNAstate` to official per-band RSP1A limits (`0..6` HF `<60 MHz`, `0..9` VHF/UHF `60–1000 MHz`, `0..8` L-band), and added a one-click FM Broadcast IMD guard (`LNA → 6`) when tuned to 88–108 MHz with hot LNA gain or active overload.
- **Band-Aware HF LO Plan Guard (`<60 MHz` vs `VHF Direct`)**: Stopped sending `UPDATE_TUNER_LO_MODE` to hardware when tuned `>= 60 MHz` (eliminating unnecessary stream reset flashes since the RSP1A 120/144/168 MHz upconverter is bypassed above 60 MHz) and clearly displayed `VHF Direct (≥60M)` in the UI on VHF/FM/UHF bands.

## v0.1.5-alpha (2026-12-08) — WFM Audio Fix, Broadcast FM Stereo & RDS/RBDS Decoder
- **Fixed FM / WFM Mode-Switch Audio Stall (`src/dsp/demodulator.ts`)**: Fixed the persistent CIC decimation counter bug (`accCount === decim`) where switching from AM/SSB/NFM (`decim = 5`) into WFM (`decim = 1`) caused `accCount` to overshoot `1` and permanently halt audio output. Mode and decimation transitions now cleanly reset the accumulator and discriminator state with `accCount >= decim`.
- **Broadcast FM Stereo Multiplex Decoder (`src/dsp/fmStereoRds.ts`, `demodulator.ts`, `audioEngine.ts`, `noiseReduction.ts`)**: Added full BC-FM Stereo decoding at 250 kSPS IF (widened default WFM passband to `192 kHz` so stereo & RDS sidebands never clip), featuring a coherent 19 kHz Pilot PLL, 38 kHz DSB-SC `L-R` demodulator, smooth adaptive Stereo/Mono blend, selectable `75 µs (US) / 50 µs (EU)` de-emphasis, Stereo/Mono toggle, true 2-channel Stereo Web Audio playback & Stereo 192 kbps MP3 recording, and stereo-linked STFT noise reduction.
- **Live 57 kHz RDS / RBDS Decoder (`src/dsp/fmStereoRds.ts`, `VfoDisplay.tsx`)**: Added an IEC 62106 / NRSC-4-B compliant 57 kHz BPSK RDS/RBDS decoder (`3 × 19 kHz` pilot-locked downconverter + biphase matched filter + Costas loop + exact CRC-10 syndrome framing) displaying live `STEREO/MONO`, `RDS SYNC`, Station Name (`PS`), North American FCC Callsign & `PI`, Program Type (`PTY`), Traffic flags, and 64-character `RadioText` (`RT`) right below the VFO readout, plus a `100 kHz` FM tuning step and `FM Broadcast (Stereo + RDS)` simulator scenario.
- **Low-IF Quadrature Guard (`bridge/rsp1a_ws_bridge.py`)**: Restricted the Blind Circularity I/Q imbalance canceller strictly to Zero-IF (`if_type == 0`) so hardware Low-IF digital quadrature remains completely untouched for maximum FM Stereo & RDS SNR.

## v0.1.4-alpha (2026-12-08) — RSP1A Anti-Ghost, Low-IF & Image Rejection Suite
- **Hardware Low-IF Mode (`bridge/rsp1a_ws_bridge.py`, `src/types/sdr.ts`, `ControlRack.tsx`)**: Switched default RSP1A reception on `250 kHz–2 MHz` spans to official SDRplay API v3 **Low-IF** (`IF = 1.620 MHz`, `Fs = 6.0 MSPS` hardware ADC downconverted to `2.0 MSPS` complex I/Q), eliminating the center DC spike and achieving >75 dB IF image rejection. Added a `Low-IF / Zero-IF` toggle (automatically switching to Zero-IF on `4–10 MHz` wideband spans) with seamless API v3 Uninit/Init transition fallback.
- **HF Upconverter LO Plan Selector (`Auto / 120M / 144M / 168M`)**: Exposed the RSP1A internal HF upconverter local oscillator plan (`loMode`) in the `Ghost & Image Rejection` panel so operators can shift harmonic broadcast mirrors (such as strong 25m shortwave carriers folding onto 10m) completely out of the monitored band.
- **Real-Time Blind Circularity I/Q Imbalance Canceller (`I/Q Mirror Cancel`)**: Added an adaptive complex conjugate I/Q imbalance estimator and canceller (`c_raw = c_dc - w * conj(c_dc)`) in `WidebandDspProcessor` to suppress Zero-IF analog I/Q mirror images across wideband `4–10 MHz` spans.
- **Raw ADC Peak Overload Monitor & Safer Default LNA**: Added real-time raw 14-bit ADC peak monitoring with a live `OVERLOAD` indicator next to `LNA State` (at `>= 85%` full scale) and raised the default `LNA State` to `3` to prevent strong shortwave broadcast signals from driving nonlinear mixer ghosts.
- **One-Click `Shift LO Test` (`App.tsx`, `ControlRack.tsx`)**: Added a one-click ghost verification button that shifts the hardware center LO by `±180 kHz` while keeping the VFO locked on the suspect frequency — real off-air signals stay stationary while mixer/image ghosts jump or vanish.

## v0.1.3-alpha (2026-12-07) — 128k Zoomed High-Definition FFT Waterfall, MP3 Audio & Stereo I/Q Baseband WAV
- **64k / 128k High-Definition Zoomed FFT (`bridge/rsp1a_ws_bridge.py`, `rsp1aBridgeClient.ts`, `GpuWaterfallEngine.ts`, `SpectrumWaterfall.tsx`)**: Upgraded the native bridge to a rolling-overlap Blackman-Harris FFT up to `131,072` bins (`128k`, default `64k`) at ~45 FPS with zoomed-window `SPC2` slicing (`15.25 Hz/bin` at 2 MHz span — 8× finer resolution when zoomed into SSB/CW). Added a per-row `RG32F` frequency-projection texture in `GpuWaterfallEngine` so all 4096 GPU texels are dedicated strictly to the visible zoomed window while keeping older waterfall rows frequency-aligned across zoom and pan, plus a live Hz/bin RBW indicator and separate crisp waterfall vs. smooth top FFT trace buffers.
- **192 kbps MP3 Audio Recorder (`src/dsp/audioEngine.ts`, `ControlRack.tsx`, `App.tsx`)**: Upgraded the demodulated audio recorder (`Audio MP3`) to encode 48 kHz mono audio into high-quality 192 kbps `.mp3` files via `@breezystack/lamejs`.
- **16-Bit Stereo I/Q Baseband WAV Recorder (`BasebandIqRecorder`)**: Added a dedicated `Baseband WAV` recorder that captures raw complex I/Q streams into standard 16-bit stereo PCM `.wav` files (Ch0 = I, Ch1 = Q, with live MB readout and 192 MB RAM safety cap) compatible with SDRuno, SDR#, SDR++, and the built-in `I/Q WAV` player.

## v0.1.2-alpha (2026-12-07) — WebGL2 GPU Waterfall, 250 kHz–10 MHz Bandwidth, Zoom/Pan & Auto Floor/Range
- **WebGL2 GPU-Accelerated Waterfall (`src/components/GpuWaterfallEngine.ts` + `SpectrumWaterfall.tsx`)**: Replaced CPU row-copy waterfall with a zero-copy WebGL2 GPU ring-buffer texture (up to 8192×768, 16-bit RG8 dBFS precision), HiDPI peak-preserving spectrum rendering, and a peak-preserving multi-tap fragment shader so hairline carriers stay razor-sharp even across 10 MHz wide spans.
- **Selectable 250 kHz–10 MHz RSP1A Bandwidths (`bridge/rsp1a_ws_bridge.py` + `rsp1aBridgeClient.ts`)**: Added selectable `250 kHz`, `500 kHz`, `1 MHz`, `2 MHz` (Zero-IF @ 2 MSPS ADC) and `4 MHz`, `6 MHz`, `8 MHz`, `10 MHz` (ADC rate) spans powered by a non-blocking USB callback queue and dual-stream binary protocol (`SPEC` 2k–16k high-res FFT + `IQDC` continuous-phase NCO DDC 250 kSPS channelizer).
- **1×–64× GPU Zoom & Pan**: Added smooth zoom (`1×`..`64×`, `Ctrl+Scroll` or toolbar buttons) and horizontal pan (`Shift+Drag` / Right-Drag + `VFO` re-center button) that zoom/pan both the live FFT and the entire historical waterfall instantaneously on the GPU.
- **Auto FFT Floor & Range**: Added adaptive `Auto` contrast tracking that anchors the band noise floor (15th percentile) right along the bottom and smoothly scales Range to average band signal strength and peak headroom, with instant manual override.
- **Crackle-Free Audio Buffering (`audioEngine.ts`, `demodulator.ts`, `rsp1a_ws_bridge.py`)**: Added a 160 ms adaptive SDR audio jitter buffer (120 ms pre-roll with smooth fade-in and ±0.8% fractional-pointer clock-drift locking), persisted CIC decimation & linear resampler phase across blocks, switched live IQ polling to continuous 20 ms drain (`readAvailable`), and balanced bridge batching to 16 ms across 250 kHz–10 MHz.

## v0.1.1-alpha (2026-12-07) — Direct Native SDRplay API v3 Auto-Connect & Audio Device Routing
- **Native SDRplay API v3 Driver (`bridge/rsp1a_ws_bridge.py`)**: Added a direct Python `ctypes` driver (`NativeSdrplayDriver`) that loads `sdrplay_api.dll` (Windows) / `libsdrplay_api.so` (Linux) directly against the running `SDRplayAPIService` — eliminating the need for SoapySDR, PothosSDR, or `rsp_tcp`. Includes header-aware ABI layout detection (`sdrplay_api.h`) for API v3.07–v3.15+ compatibility and a `--probe` discovery mode.
- **One-Click Local Auto-Connect (`server.ts` + UI)**: Added loopback-only local endpoints (`GET /api/rsp1a/status`, `POST /api/rsp1a/start-bridge`, `POST /api/rsp1a/stop-bridge`) that inspect `SDRplayAPIService`, list idle RSP1A hardware, and automatically launch/stop the native bridge on Connect/Disconnect.
- **Multi-Device Audio Output Selector (`src/dsp/audioEngine.ts` + `ControlRack.tsx`)**: Added an Audio Output Device selector in the Demodulator & Audio panel supporting `AudioContext.setSinkId` (with `MediaStreamAudioDestinationNode` fallback), persistent selection in `localStorage`, live `devicechange` updates, and a one-click `Show Device Names` button for full Windows output labels (e.g., Speakers, NVIDIA HD Audio, VB-Audio Cable D).
- **Windows Dependency Fix (`package.json`)**: Removed conflicting pinned `esbuild` override to resolve `npm install` peer dependency errors with Vite 8 on Windows.

## v0.1.0-alpha (2026-12-07) — Phase 1 Web Receiver Prototype & RSP1A Bridge
- **DSP & Demodulation**: Added real-time Radix-2 Cooley-Tukey Complex FFT (1024/2048/4096, Blackman-Harris window), Complex NCO digital down-converter, 4th-order Butterworth channel selectivity filters, Envelope AM, Polar NFM/WFM (with 75 µs de-emphasis), Weaver USB/LSB demodulators, AGC (Fast/Med/Slow/Off), and soft squelch.
- **Adaptive Noise Reduction**: Added 512-point 75%-overlap WOLA STFT noise filter supporting Ephraim-Malah MMSE-STSA and Generalized Wiener estimators with continuous MCRA minimum-statistics noise floor tracking, user-adjustable 0–100% strength slider, time-domain Impulse Noise Blanker (NB), and spectral Auto Notch Filter (ANF).
- **Waterfall & Instrumentation UI**: Added 60 FPS HTML5 Canvas FFT spectrum + scrolling waterfall with 5 scientific colormaps, click/drag/scroll VFO tuning, calibrated S-meter, live Pre-NR vs. Post-NR audio spectrum comparison, oscilloscope, and WAV audio recording.
- **Hardware & Input Sources**: Added `bridge/rsp1a_ws_bridge.py` (SoapySDRPlay3 & `rsp_tcp` support) for streaming live IQ from SDRplay RSP1A API v3, stereo I/Q `.wav` file playback, and a multi-band RF signal simulator.
- **Repository & Tooling**: Added loopback-only, repo-scoped server-side GitHub REST proxy (`server.ts`) and core repo docs (`README.md`, `ARCHITECTURE.md`, `OPEN-ITEMS.md`, `RELEASE_NOTES.md`).
