# Hamlib's rigctld

**Follow my radio** in the CAT Control panel keeps a real radio and SDRMe on the same frequency and mode.
[Hamlib](https://hamlib.github.io/) knows how to talk to about 300 radios. `bridge/radio_link.py` starts its program `rigctld` as
a separate process, which listens on this computer only, and talks to it over TCP.

| File | What | Source |
|---|---|---|
| `win64/rigctld.exe`, `win64/libhamlib-4.dll` | Hamlib 4.7.2, unchanged from the official Windows release | [release 4.7.2](https://github.com/Hamlib/Hamlib/releases/tag/4.7.2), source `hamlib-4.7.2.tar.gz` on the same page |
| `win64/libusb-1.0.dll` | libusb 1.0.24, from the same release | [libusb v1.0.24](https://github.com/libusb/libusb/releases/tag/v1.0.24) |
| `win64/libgcc_s_seh-1.dll`, `win64/libwinpthread-1.dll` | compiler runtime, from the same release | [GCC](https://gcc.gnu.org/), [mingw-w64](https://www.mingw-w64.org/) |
| `linux64/rigctld` | the same version, built from the source, one file, without libusb | `build_hamlib.sh --native` |

The Windows files are committed. The Linux file is not: the installer build makes it, and from source you run the script once.

## Licences

- Hamlib library: LGPL-2.1-or-later. The program `rigctld`: GPL-2.0-or-later. Both fit the bridge's GPL-3.0-or-later.
- libusb: LGPL-2.1-or-later.
- libgcc: GPL-3.0 with the GCC Runtime Library Exception. winpthreads: MIT and BSD-3-Clause.

The texts are in `licenses/` and are copied next to the program in the installed app.

## Get or build the files

```bash
bash bridge/hamlib/build_hamlib.sh --win64    # downloads the official Windows release and checks it
sudo apt install curl build-essential
bash bridge/hamlib/build_hamlib.sh --native   # Linux, about 2 minutes
npm run test:radio-link                       # uses Hamlib's simulated radio
```

`SDRME_RIGCTLD` names another `rigctld` to use. Without one in this folder, a `rigctld` installed on the computer is used.
