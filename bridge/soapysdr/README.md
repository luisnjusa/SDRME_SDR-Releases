# SoapyRemote client library

SDRME_SDR uses this library for **Hardware > Network SDR > Soapy**: it receives from a radio on another device that runs
`SoapySDRServer`.

| File | What it is |
|---|---|
| `win64/libsoapyremote.dll` | Windows x64 build, committed. Needs only Windows' own DLLs |
| `linux64/libsoapyremote.so` | Linux x64 build, not committed. The installer build makes it; from source run the script below once |
| `soapy_lib.py` | The ctypes wrapper the bridge uses |
| `build_soapy_remote.sh`, `src/` | Rebuild both from source |

The library is [SoapySDR](https://github.com/pothosware/SoapySDR) 0.8.1 and the client half of
[SoapyRemote](https://github.com/pothosware/SoapyRemote) 0.5.4 in one file. Both are under the Boost Software License 1.0
(`LICENSE-soapysdr.txt`). Three things differ from a normal SoapySDR install:

- The SoapyRemote driver is linked in and plugin loading is replaced by `src/modules_stub.cpp`. The library never loads
  other SoapySDR plugins from the PC, so it cannot open local radios.
- SoapyRemote's Winsock code, which upstream enables only for Visual C++, is also enabled for MinGW.
- Server discovery with Avahi / Bonjour is left out. The app always gets the address from you.

```bash
sudo apt install git cmake build-essential g++-mingw-w64-x86-64
bash bridge/soapysdr/build_soapy_remote.sh --win64    # Windows DLL, on Linux or WSL
bash bridge/soapysdr/build_soapy_remote.sh --native   # Linux .so
python bridge/soapysdr/soapy_lib.py                   # does it load?
```
