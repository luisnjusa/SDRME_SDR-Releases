# Airspy libraries

SDRME_SDR uses these libraries for Airspy receivers on USB. `bridge/airspy_driver.py` loads them with ctypes.

| File | Radio | Source |
|---|---|---|
| `win64/airspyhf.dll`, `linux64/libairspyhf.so` | Airspy HF+, HF+ Dual Port, HF+ Discovery | [libairspyhf](https://github.com/airspy/airspyhf) 1.8.1, commit `eebf116c` |
| `win64/airspy.dll`, `linux64/libairspy.so` | Airspy R2, Airspy Mini | [libairspy](https://github.com/airspy/airspyone_host) 1.0.12, commit `bd15be38` |

The Windows files are committed and need only Windows' own DLLs. The Linux files are not committed: the installer build makes
them, and from source you run the script below once.

## Licences

- libairspyhf: BSD-3-Clause (`LICENSE-libairspyhf.txt`).
- libairspy: BSD-3-Clause and MIT (`LICENSE-libairspy.txt`).
- The Windows files contain [libusb](https://github.com/libusb/libusb) 1.0.27, LGPL-2.1. The script downloads its source, checks
  it, and links it in, so the DLLs can be rebuilt with another libusb version. On Linux the system's libusb is used.

**Do not update libairspy without reading the header of every file.** On 2025-06-11 its authors changed the licence of
`iqconverter_float.c / .h` and `iqconverter_int16.c / .h`. Those files may now be used "exclusively as part of the Airspy
ecosystem", and any other redistribution "is strictly prohibited without prior written consent". The GPL does not allow such a
limit. Commit `bd15be38` is the last one before that change; there those files are under the MIT licence. The script stops
if it finds the new text.

## Build

```bash
sudo apt install git curl build-essential libusb-1.0-0-dev pkgconf gcc-mingw-w64-x86-64
bash bridge/airspy/build_airspy.sh --win64    # Windows DLLs, on Linux or WSL
bash bridge/airspy/build_airspy.sh --native   # Linux .so files
npm run test:airspy                           # also shows if they load
```

On Linux, `52-sdrme-airspy.rules` lets a normal user open the radios:

```bash
sudo cp bridge/airspy/52-sdrme-airspy.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
```
