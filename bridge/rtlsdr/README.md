# RTL-SDR Blog V3 / V4 Driver Library (`librtlsdr`)

SDRME_SDR communicates directly with RTL-SDR Blog V3, RTL-SDR Blog V4, and generic RTL2832U USB dongles via `ctypes` (`bridge/rtlsdr_driver.py`), with no extra Python SDR packages required.

## Windows (V3 & V4)
1. **USB Driver (once per dongle):** Use [Zadig](https://zadig.akeo.ie/) to replace the default bulk-in driver on `Bulk-In, Interface (Interface 0)` with **WinUSB**.
2. **DLL (`rtlsdr.dll`):**
   - **Desktop Installer:** Bundles the official [RTL-SDR Blog V4 driver](https://github.com/rtlsdrblog/rtl-sdr-blog/releases) (`x64/rtlsdr.dll` + companions) automatically — works for both **V3** and **V4**.
   - **Running from source (`npm run dev`):** Run once:
     ```powershell
     python bridge/rtlsdr/fetch_rtlsdr_dll.py
     ```
     Or copy `x64/rtlsdr.dll` (and companion DLLs) from the official `rtl-sdr-blog` `Release.zip` into `bridge/rtlsdr/win64/`.

> **Why the RTL-SDR Blog driver matters for V4:** The RTL-SDR Blog V4 uses an R828D tuner with a built-in 28.8 MHz HF upconverter and triple-band input filters. Legacy Osmocom `rtlsdr.dll` builds do not initialize the V4 upconverter properly. The RTL-SDR Blog driver supports **both V4 and V3** (plus generic RTL2832U dongles).

## Linux / macOS
**Linux (v0.2.83-alpha)**: `bash bridge/rtlsdr/build_rtlsdr_linux.sh` builds the [RTL-SDR Blog `librtlsdr` fork](https://github.com/rtlsdrblog/rtl-sdr-blog) (V4 and V3) into `bridge/rtlsdr/linux64/librtlsdr.so` (not committed; the Linux desktop app bundles it). It is built with `DETACH_KERNEL_DRIVER=ON`, so the DVB-T driver need not be blacklisted, and copies `rtl-sdr.rules` next to it: install that once with `sudo cp bridge/rtlsdr/linux64/rtl-sdr.rules /etc/udev/rules.d/ && sudo udevadm control --reload-rules && sudo udevadm trigger`, then replug the dongle.

**macOS**: install the [RTL-SDR Blog `librtlsdr` fork](https://github.com/rtlsdrblog/rtl-sdr-blog) (required for V4; `brew install librtlsdr` works for V3).
