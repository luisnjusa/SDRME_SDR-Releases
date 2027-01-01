#!/usr/bin/env python3
"""
SDRME CAT control: lets logging / digital-mode programs (N1MM Logger+, WSJT-X, JTDX, Log4OM, fldigi, ...)
read and set the receiver's frequency and mode, and follows the receiver when you tune in SDRME.

Changelog (UTC):
- 2027-01-01T20:00:00Z: Follow my radio: the shared RigState also drives a real radio (radio_link.py).
- 2026-12-10T05:30:00Z: Initial version (v0.2.29-alpha).
  * Kenwood TS-2000 emulation on any number of serial ports at once (one end of a com0com / VSPE virtual
    pair each), like SDR Console's multi-port CAT: a change made by one program goes to SDRME and every
    other port (polling programs see it on the next IF;/FA;, ports with AI1/AI2 get an unsolicited IF;).
  * Optional Hamlib rigctld-compatible TCP server (default 127.0.0.1:4532) for WSJT-X / JTDX
    ("Hamlib NET rigctl"), so WSJT-X needs no COM pair at all.
  * One shared RigState: VFO A/B, RX/TX VFO (split), mode, PTT flag (TX is only tracked; SDRME is a receiver).

The module only needs the Python standard library. Serial ports need pyserial (pip install pyserial);
the rigctld server works without it.
- 2026-12-10T06:00:00Z: python_info() (the interpreter running the bridge, so the UI can show the exact pip command)
  and install_pyserial(): runs "<this python> -m pip install pyserial" and loads it without a bridge restart.
  Before, pip could install pyserial in one Python, while the app started the bridge with another (v0.2.30-alpha).
- 2026-12-10T06:40:00Z: Ports open in their own thread (state "opening"), so a slow port (for example a Bluetooth
  serial port that takes seconds to fail with "semaphore timeout") never holds up the bridge. list_serial_ports()
  tags each port with a kind: virtual (com0com / VSPE / other emulators), bluetooth, usb or other (v0.2.31-alpha).
- 2026-12-10T20:30:00Z: install_pyserial() does not try pip inside the frozen desktop bridge, where pyserial is
  bundled (v0.2.36-alpha).
- 2026-12-16T00:50:00Z: FREEDV reports as USB (Kenwood mode 2) and a USB code from the CAT program keeps FREEDV
- 2026-12-16T17:30:00Z: M17 (v0.2.76-alpha) reports as FM (Kenwood mode 4) and is kept when FM comes back, like DMR / YSF
  (v0.2.65-alpha).
- 2027-01-01T20:00:00Z: Follow my radio (radio_link.py): RigState.on_drive tells it what SDRME or a program chose. The app now
  says whether the user tuned (freq_user / mode_user) or it only repeats a value from CAT, so a user who tunes right after
  a CAT change is no longer ignored.
"""

import importlib
import socket
import subprocess
import sys
import threading
import time

import radio_link

HAS_PYSERIAL = False
try:
    import serial  # type: ignore
    import serial.tools.list_ports  # type: ignore
    HAS_PYSERIAL = True
except Exception:  # pragma: no cover - depends on the PC
    serial = None
    HAS_PYSERIAL = False


def python_info():
    return {"python": sys.executable, "python_version": sys.version.split()[0]}


def install_pyserial():
    """Installs pyserial into the interpreter running the bridge and loads it. Returns (ok, message)."""
    global HAS_PYSERIAL, serial
    if HAS_PYSERIAL:
        return True, "pyserial is already loaded"
    if getattr(sys, "frozen", False):
        # Desktop app (v0.2.36-alpha): pyserial is bundled; there is no pip inside the frozen bridge.
        return False, "pyserial is missing from this SDRME_SDR build. Reinstall SDRME_SDR."
    out = ""
    for extra in ([], ["--user"]):
        cmd = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "pyserial"] + extra
        print(f"[CAT] Running: {' '.join(cmd)}", flush=True)
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
            out = (r.stdout + r.stderr).strip()
            if r.returncode == 0:
                break
        except Exception as e:  # pragma: no cover
            out = str(e)
    try:
        importlib.invalidate_caches()
        import site
        try:
            usp = site.getusersitepackages()
            if usp and usp not in sys.path:
                sys.path.append(usp)
        except Exception:
            pass
        serial = importlib.import_module("serial")
        importlib.import_module("serial.tools.list_ports")
        HAS_PYSERIAL = True
        print("[CAT] pyserial installed and loaded", flush=True)
        return True, "pyserial installed and loaded"
    except Exception as e:
        tail = out.splitlines()[-3:] if out else []
        return False, f"Could not install pyserial: {e}. " + " ".join(tail)


# -----------------------------------------------------------------------------
# Mode mapping
# -----------------------------------------------------------------------------

# Kenwood MD codes: 1 LSB, 2 USB, 3 CW, 4 FM, 5 AM, 6 FSK, 7 CW-R, 9 FSK-R
APP_TO_KENWOOD = {
    "LSB": 1, "USB": 2, "CW": 3, "NFM": 4, "WFM": 4, "AM": 5,
    # Digital voice / pager decoders run on an FM-style channel
    "DMR": 4, "YSF": 4, "P25": 4, "TETRA": 4, "DSTAR": 4, "NXDN": 4, "POCSAG": 4,
    # [2026-12-16T17:30:00Z] M17 (v0.2.76-alpha)
    "M17": 4,
    # [2026-12-16T00:50:00Z] FreeDV is decoded from USB audio
    "FREEDV": 2,
}
# [2026-12-16T17:30:00Z] M17 added
FM_FAMILY = {"NFM", "WFM", "DMR", "YSF", "P25", "TETRA", "DSTAR", "NXDN", "M17", "POCSAG"}
# [2026-12-16T00:50:00Z] App modes that report as USB and are kept when a USB code comes back
USB_FAMILY = {"USB", "FREEDV"}
KENWOOD_TO_APP = {1: "LSB", 2: "USB", 3: "CW", 4: "NFM", 5: "AM", 6: "USB", 7: "CW", 9: "USB"}

# Hamlib mode names <-> Kenwood codes
HAMLIB_TO_KENWOOD = {
    "LSB": 1, "PKTLSB": 1, "USB": 2, "PKTUSB": 2, "CW": 3, "CWR": 7, "FM": 4, "PKTFM": 4, "FMN": 4,
    "WFM": 4, "AM": 5, "AMN": 5, "SAM": 5, "RTTY": 6, "RTTYR": 9,
}
KENWOOD_TO_HAMLIB = {1: "LSB", 2: "USB", 3: "CW", 4: "FM", 5: "AM", 6: "RTTY", 7: "CWR", 9: "RTTYR"}
HAMLIB_PASSBAND = {1: 2700, 2: 2700, 3: 500, 4: 12000, 5: 6000, 6: 2700, 7: 500, 9: 2700}

# Hamlib rmode_t bits used in \dump_state
H_AM, H_CW, H_USB, H_LSB, H_RTTY, H_FM, H_WFM, H_CWR, H_RTTYR = 0x1, 0x2, 0x4, 0x8, 0x10, 0x20, 0x40, 0x80, 0x100
H_PKTLSB, H_PKTUSB, H_PKTFM = 0x400, 0x800, 0x1000
H_ALL = H_AM | H_CW | H_USB | H_LSB | H_RTTY | H_FM | H_WFM | H_CWR | H_RTTYR | H_PKTLSB | H_PKTUSB | H_PKTFM

FREQ_MIN_HZ = 1000
FREQ_MAX_HZ = 2_000_000_000


def app_mode_to_kenwood(app_mode):
    return APP_TO_KENWOOD.get(str(app_mode).upper(), 2)


# -----------------------------------------------------------------------------
# Shared radio state
# -----------------------------------------------------------------------------

class RigState:
    """One virtual radio shared by SDRME and every CAT port / rigctld client."""

    def __init__(self):
        self.lock = threading.RLock()
        self.freq = [7074000, 7074000]  # VFO A, VFO B (Hz)
        self.mode = 2                   # Kenwood MD code
        self.app_mode = "USB"           # SDRME's own mode name (keeps WFM/DMR/... when an FM-style code comes back)
        self.rx_vfo = 0
        self.tx_vfo = 0
        self.tx = False
        self.version = 0                # bumps on every change, ports push AI updates when it moves
        self.on_external_change = None  # callback(freq_hz, app_mode_or_None, source)
        self.on_drive = None            # callback(freq_hz=None, app_mode=None): a real radio should go there
        self._ext_until = 0.0           # ignore stale app echoes right after an external change
        self._ext_freq = None

    # --- helpers (call with lock held) ---
    @property
    def rx_freq(self):
        return self.freq[self.rx_vfo]

    @property
    def split(self):
        return self.rx_vfo != self.tx_vfo

    def _bump(self):
        self.version += 1

    # --- from SDRME (the web app) ---
    def set_from_app(self, freq_hz=None, app_mode=None, freq_user=None, mode_user=None):
        """freq_user / mode_user: True = chosen in SDRME, False = repeats a CAT value or the start value, None = not said."""
        with self.lock:
            changed = False
            drive = {}
            if freq_hz is not None:
                f = int(round(freq_hz))
                now = time.monotonic()
                # A program just set a frequency and SDRME has not caught up yet: don't let the stale
                # app value bounce the radio back (it would look like the rig moved on its own)
                stale = now < self._ext_until and self._ext_freq is not None and f != self._ext_freq
                if freq_user:
                    stale = False
                if not stale and FREQ_MIN_HZ <= f <= FREQ_MAX_HZ and f != self.freq[self.rx_vfo]:
                    self.freq[self.rx_vfo] = f
                    changed = True
                    if freq_user is not False:
                        drive["freq_hz"] = f
            if app_mode:
                m = str(app_mode).upper()
                code = app_mode_to_kenwood(m)
                if m != self.app_mode or code != self.mode:
                    if mode_user is not False:
                        drive["app_mode"] = m
                    self.app_mode = m
                    if code != self.mode:
                        self.mode = code
                        changed = True
            if changed:
                self._bump()
            if drive and self.on_drive:
                self.on_drive(**drive)
            return changed

    # --- from a CAT program ---
    def _external(self, freq_changed, mode_changed, source):
        self._bump()
        if freq_changed:
            self._ext_until = time.monotonic() + 0.8
            self._ext_freq = self.rx_freq
        cb = self.on_external_change
        if cb and (freq_changed or mode_changed):
            app_mode = None
            if mode_changed:
                app_mode = KENWOOD_TO_APP.get(self.mode, "USB")
                if self.mode == 4 and self.app_mode in FM_FAMILY:
                    app_mode = self.app_mode
                # [2026-12-16T00:50:00Z] USB from the CAT program keeps FREEDV
                if self.mode == 2 and self.app_mode in USB_FAMILY:
                    app_mode = self.app_mode
                self.app_mode = app_mode
            try:
                cb(self.rx_freq, app_mode, source)
            except Exception as e:  # pragma: no cover
                print(f"[CAT] notify error: {e}", file=sys.stderr, flush=True)
        if self.on_drive and source != radio_link.RadioLink.SOURCE and (freq_changed or mode_changed):
            self.on_drive(freq_hz=self.rx_freq if freq_changed else None, app_mode=self.app_mode if mode_changed else None)

    def set_vfo_freq(self, vfo, hz, source):
        with self.lock:
            hz = int(round(hz))
            if not (FREQ_MIN_HZ <= hz <= FREQ_MAX_HZ):
                return False
            if self.freq[vfo] == hz:
                return True
            self.freq[vfo] = hz
            self._external(vfo == self.rx_vfo, False, source)
            return True

    def set_mode(self, code, source):
        with self.lock:
            if code not in KENWOOD_TO_APP:
                return False
            if code == self.mode:
                return True
            self.mode = code
            self._external(False, True, source)
            return True

    def set_rx_vfo(self, vfo, source):
        """Kenwood FR: selects the receive VFO and cancels split (TX follows RX)."""
        with self.lock:
            prev = self.rx_freq
            self.rx_vfo = vfo
            self.tx_vfo = vfo
            self._external(self.rx_freq != prev, False, source)

    def set_tx_vfo(self, vfo, source):
        with self.lock:
            if self.tx_vfo != vfo:
                self.tx_vfo = vfo
                self._external(False, False, source)

    def set_tx(self, on, source):
        with self.lock:
            if self.tx != bool(on):
                self.tx = bool(on)
                self._external(False, False, source)

    def kenwood_if(self):
        """TS-2000 IF answer: 38 chars, mode at [29], VFO at [30], split at [32] (as Hamlib parses it)."""
        with self.lock:
            vfo_digit = self.tx_vfo if self.tx else self.rx_vfo
            return (
                "IF"
                + f"{self.freq[vfo_digit]:011d}"  # P1 frequency
                + "    "                          # P2 step (4 spaces)
                + "+00000"                        # P3 RIT/XIT offset
                + "0" + "0"                       # P4 RIT, P5 XIT
                + "000"                           # P6/P7 memory channel
                + ("1" if self.tx else "0")       # P8 RX/TX
                + str(self.mode)                  # P9 mode
                + str(self.rx_vfo)                # P10 VFO / function
                + "0"                             # P11 scan
                + ("1" if self.split else "0")    # P12 split
                + "0" + "00" + "0"                # P13 tone, P14 tone number, P15 shift
                + ";"
            )


# -----------------------------------------------------------------------------
# Kenwood TS-2000 command interpreter
# -----------------------------------------------------------------------------

# Commands a real TS-2000 accepts as "set" without an answer; we take them and do nothing.
_KENWOOD_IGNORED_SETS = {
    "AG", "AN", "BC", "BY", "CA", "CN", "CT", "EX", "FS", "FW", "GT", "IS", "KS", "KY", "LK", "MF",
    "MG", "ML", "NB", "NL", "NR", "PA", "PC", "PL", "PR", "PS", "QR", "RA", "RC", "RD", "RG", "RL",
    "RM", "RT", "RU", "SC", "SD", "SH", "SL", "SQ", "TN", "TO", "TS", "VX", "XT", "MX", "DC", "SB",
}
# Read-only queries with fixed harmless answers
_KENWOOD_FIXED_QUERIES = {
    "PS": "PS1;", "KS": "KS020;", "PC": "PC100;", "AN": "AN1;", "RA": "RA00;", "PA": "PA00;",
    "NB": "NB0;", "NR": "NR0;", "LK": "LK00;", "FW": "FW0000;", "SH": "SH00;", "SL": "SL00;",
    "RT": "RT0;", "XT": "XT0;", "SQ": "SQ0000;", "RC": "", "TO": "TO0;", "CT": "CT0;", "BC": "BC0;",
    "FV": "FV1.00;", "TY": "TY000;", "DC": "DC00;", "SB": "SB0;", "MX": "MX0;", "GT": "GT000;",
}


class KenwoodSession:
    """Parses a byte stream of ';'-terminated Kenwood commands and produces answers."""

    def __init__(self, state, name):
        self.state = state
        self.name = name
        self.ai = 0
        self.buf = ""
        self.commands = 0

    def feed(self, text):
        out = []
        self.buf += text
        while ";" in self.buf:
            raw, self.buf = self.buf.split(";", 1)
            cmd = raw.strip().upper()
            # tolerate stray CR/LF between commands
            cmd = cmd.replace("\r", "").replace("\n", "")
            if not cmd:
                continue
            self.commands += 1
            ans = self.handle(cmd)
            if ans:
                out.append(ans)
        if len(self.buf) > 256:  # junk without terminators
            self.buf = ""
        return "".join(out)

    def handle(self, cmd):
        st = self.state
        name, arg = cmd[:2], cmd[2:]
        if name == "ID":
            return "ID019;"
        if name == "IF":
            return st.kenwood_if()
        if name in ("FA", "FB"):
            vfo = 0 if name == "FA" else 1
            if arg:
                try:
                    st.set_vfo_freq(vfo, int(arg), self.name)
                except ValueError:
                    return "?;"
                return ""
            with st.lock:
                return f"{name}{st.freq[vfo]:011d};"
        if name == "MD":
            if arg:
                try:
                    st.set_mode(int(arg[0]), self.name)
                except ValueError:
                    return "?;"
                return ""
            with st.lock:
                return f"MD{st.mode};"
        if name == "FR":
            if arg:
                if arg[0] in "01":
                    st.set_rx_vfo(int(arg[0]), self.name)
                return ""
            with st.lock:
                return f"FR{st.rx_vfo};"
        if name == "FT":
            if arg:
                if arg[0] in "01":
                    st.set_tx_vfo(int(arg[0]), self.name)
                return ""
            with st.lock:
                return f"FT{st.tx_vfo};"
        if name == "AI":
            if arg:
                try:
                    self.ai = int(arg[0])
                except ValueError:
                    return "?;"
                return ""
            return f"AI{self.ai};"
        if name == "TX":
            st.set_tx(True, self.name)
            return ""
        if name == "RX":
            st.set_tx(False, self.name)
            return ""
        if name == "SM":
            return "SM00000;"
        if not arg and name in _KENWOOD_FIXED_QUERIES:
            return _KENWOOD_FIXED_QUERIES[name]
        if arg and name in _KENWOOD_IGNORED_SETS:
            return ""
        if arg:
            # unknown set command: accept quietly, a real rig would act and stay silent
            return ""
        return "?;"


# -----------------------------------------------------------------------------
# Serial ports
# -----------------------------------------------------------------------------

_VIRTUAL_HINTS = ("com0com", "cnca", "cncb", "vspe", "eterlogic", "virtual serial", "emulator", "eltima",
                  "vsp", "null-modem", "null modem", "hhd ", "fabulatech")


def classify_port(desc, hwid=""):
    text = f"{desc} {hwid}".lower()
    if "bluetooth" in text or "bthenum" in text or "bthmodem" in text:
        return "bluetooth"
    if any(h in text for h in _VIRTUAL_HINTS):
        return "virtual"
    if "usb" in text or "vid:pid" in text or "ftdi" in text or "cp210" in text or "ch340" in text:
        return "usb"
    return "other"


def list_serial_ports():
    """Every COM / tty port the PC reports, including com0com and VSPE virtual ports, with a kind tag."""
    found = {}
    hwids = {}
    if HAS_PYSERIAL:
        try:
            for p in serial.tools.list_ports.comports():
                desc = p.description or ""
                if desc == "n/a":
                    desc = ""
                found[p.device] = desc
                hwids[p.device] = p.hwid or ""
        except Exception:
            pass
    if sys.platform.startswith("win"):
        # com0com and VSPE ports are always listed here, even when SetupAPI enumeration misses them
        try:
            import winreg  # type: ignore
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DEVICEMAP\SERIALCOMM")
            i = 0
            while True:
                try:
                    dev_name, port, _ = winreg.EnumValue(key, i)
                except OSError:
                    break
                i += 1
                hwids[port] = (hwids.get(port, "") + " " + dev_name).strip()
                if port not in found or not found[port]:
                    label = dev_name.split("\\")[-1]
                    if "com0com" in dev_name.lower() or label.upper().startswith("CNC"):
                        label = f"com0com ({label})"
                    found[port] = found.get(port) or label
        except Exception:
            pass

    def sort_key(dev):
        digits = "".join(ch for ch in dev if ch.isdigit())
        return (dev.rstrip("0123456789"), int(digits) if digits else 0)

    return [
        {"device": d, "description": found[d], "kind": classify_port(found[d], hwids.get(d, ""))}
        for d in sorted(found, key=sort_key)
    ]


class SerialCatPort:
    """One COM port speaking Kenwood TS-2000 to one program."""

    def __init__(self, state, port, baud):
        self.state = state
        self.port = port
        self.baud = int(baud)
        self.session = KenwoodSession(state, port)
        self.ser = None
        self.thread = None
        self.running = False
        self.status = "closed"
        self.message = ""
        self.last_activity = 0.0

    def start(self):
        """Returns at once; the port opens in its own thread (a Bluetooth port can take many seconds to fail)."""
        if not HAS_PYSERIAL:
            self.status = "error"
            self.message = "pyserial is not installed (pip install pyserial)"
            return
        self.status = "opening"
        self.message = "opening…"
        self.running = True
        self.thread = threading.Thread(target=self._open_and_loop, name=f"cat-{self.port}", daemon=True)
        self.thread.start()

    def _open_and_loop(self):
        try:
            ser = serial.Serial(
                self.port, self.baud, bytesize=8, parity="N", stopbits=1, timeout=0.05,
                write_timeout=1.0, rtscts=False, dsrdtr=False, xonxoff=False,
            )
        except Exception as e:
            self.status = "error"
            self.message = str(e)
            self.running = False
            print(f"[CAT] Could not open {self.port}: {e}", flush=True)
            return
        if not self.running:  # removed while it was opening
            try:
                ser.close()
            except Exception:
                pass
            return
        self.ser = ser
        self.status = "open"
        self.message = f"{self.baud} baud, 8N1"
        print(f"[CAT] {self.port} open at {self.baud} baud (Kenwood TS-2000)", flush=True)
        self._loop()

    def _write(self, text):
        if text and self.ser:
            try:
                self.ser.write(text.encode("ascii"))
            except Exception as e:
                self.status = "error"
                self.message = f"write failed: {e}"
                self.running = False

    def _loop(self):
        seen_version = self.state.version
        last_ai_freq = None
        while self.running:
            try:
                data = self.ser.read(256)
            except Exception as e:
                self.status = "error"
                self.message = f"read failed: {e}"
                break
            if data:
                self.last_activity = time.time()
                self._write(self.session.feed(data.decode("ascii", "ignore")))
            # Auto-information: push the new state when someone else (SDRME or another port) changed it
            if self.session.ai and self.state.version != seen_version:
                seen_version = self.state.version
                info = self.state.kenwood_if()
                if info != last_ai_freq:
                    last_ai_freq = info
                    self._write(info)
            elif not self.session.ai:
                seen_version = self.state.version
        self.running = False

    def stop(self):
        self.running = False
        if self.thread and self.status != "opening":
            self.thread.join(timeout=1.0)
        if self.ser:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None
        if self.status == "open":
            self.status = "closed"

    def info(self):
        return {
            "port": self.port,
            "baud": self.baud,
            "state": self.status,
            "message": self.message,
            "commands": self.session.commands,
            "active": (time.time() - self.last_activity) < 3.0 if self.last_activity else False,
        }


# -----------------------------------------------------------------------------
# Hamlib rigctld-compatible TCP server
# -----------------------------------------------------------------------------

_VFO_TOKENS = {"VFOA", "VFOB", "CURRVFO", "MAIN", "SUB", "TX", "RX", "VFO", "MEM", "MAINA", "MAINB",
               "SUBA", "SUBB", "NONE"}

_LONG_TO_SHORT = {
    "\\SET_FREQ": "F", "\\GET_FREQ": "f", "\\SET_MODE": "M", "\\GET_MODE": "m", "\\SET_VFO": "V",
    "\\GET_VFO": "v", "\\SET_PTT": "T", "\\GET_PTT": "t", "\\SET_SPLIT_VFO": "S", "\\GET_SPLIT_VFO": "s",
    "\\SET_SPLIT_FREQ": "I", "\\GET_SPLIT_FREQ": "i", "\\SET_SPLIT_MODE": "X", "\\GET_SPLIT_MODE": "x",
}


def _dump_state():
    rx = f"{FREQ_MIN_HZ} {FREQ_MAX_HZ} 0x{H_ALL:x} -1 -1 0x3 0x0"
    tx = f"{FREQ_MIN_HZ} {FREQ_MAX_HZ} 0x{H_ALL:x} 1000 100000 0x3 0x0"
    lines = [
        "1",          # protocol version
        "2",          # rig model (NET rigctl)
        "0",          # ITU region (deprecated)
        rx, "0 0 0 0 0 0 0",
        tx, "0 0 0 0 0 0 0",
        f"0x{H_ALL:x} 1", f"0x{H_ALL:x} 10", f"0x{H_ALL:x} 100", "0 0",
        f"0x{H_USB | H_LSB | H_PKTUSB | H_PKTLSB | H_RTTY | H_RTTYR:x} 2700",
        f"0x{H_CW | H_CWR:x} 500",
        f"0x{H_AM:x} 6000",
        f"0x{H_FM | H_PKTFM:x} 12000",
        f"0x{H_WFM:x} 200000",
        "0 0",
        "0",          # max_rit
        "0",          # max_xit
        "0",          # max_ifshift
        "0",          # announces
        "",           # preamp list
        "",           # attenuator list
        "0x0", "0x0", "0x0", "0x0", "0x0", "0x0",  # has_get/set func, level, parm
        "vfo_ops=0x0",
        "ptt_type=0x1",
        "targetable_vfo=0x3",
        "has_set_vfo=1",
        "has_get_vfo=1",
        "has_set_freq=1",
        "has_get_freq=1",
        "has_set_conf=0",
        "has_get_conf=0",
        "has_power2mW=0",
        "has_mW2power=0",
        "timeout=0",
        "rig_model=2",
        "rigctld_version=SDRME CAT",
        "agc_levels=",
        "done",
    ]
    return "\n".join(lines) + "\n"


class RigctldSession:
    def __init__(self, state, name):
        self.state = state
        self.name = name
        self.commands = 0

    @staticmethod
    def _vfo_index(tok, st):
        t = tok.upper()
        if t in ("VFOB", "SUB", "SUBA", "SUBB", "MAINB"):
            return 1
        if t in ("VFOA", "MAIN", "MAINA"):
            return 0
        if t == "TX":
            return st.tx_vfo
        return st.rx_vfo

    def handle_line(self, line):
        line = line.strip()
        if not line:
            return ""
        self.commands += 1
        ext = False
        sep = "\n"
        if line[0] in "+;|,":
            ext = True
            if line[0] != "+":
                sep = line[0]
            line = line[1:].strip()
        parts = line.split()
        if not parts:
            return ""
        cmd = parts[0]
        args = parts[1:]
        key = _LONG_TO_SHORT.get(cmd.upper(), cmd)
        st = self.state

        # strip an optional VFO argument (sent when the client runs in --vfo mode)
        target = None
        if args and args[0].upper() in _VFO_TOKENS and key not in ("V", "S"):
            target = args[0]
            args = args[1:]

        def rprt(code=0):
            if ext:
                return f"{line}:{sep}RPRT {code}\n"
            return f"RPRT {code}\n"

        def values(name_vals):
            if ext:
                body = sep.join(f"{n}: {v}" for n, v in name_vals)
                return f"{line}:{sep}{body}{sep}RPRT 0\n"
            return "".join(f"{v}\n" for _, v in name_vals)

        try:
            with st.lock:
                if key == "\\chk_vfo" or cmd.lower() == "\\chk_vfo":
                    return "0\n" if not ext else f"{line}:{sep}ChkVFO: 0{sep}RPRT 0\n"
                if key.lower() == "\\dump_state":
                    return _dump_state()
                if key == "f":
                    v = self._vfo_index(target, st) if target else st.rx_vfo
                    return values([("Frequency", str(st.freq[v]))])
                if key == "F":
                    v = self._vfo_index(target, st) if target else st.rx_vfo
                    ok = st.set_vfo_freq(v, float(args[0]), self.name)
                    return rprt(0 if ok else -1)
                if key == "m":
                    return values([("Mode", KENWOOD_TO_HAMLIB.get(st.mode, "USB")),
                                   ("Passband", str(HAMLIB_PASSBAND.get(st.mode, 2700)))])
                if key == "M":
                    code = HAMLIB_TO_KENWOOD.get(args[0].upper()) if args else None
                    if code is None:
                        return rprt(-1)
                    st.set_mode(code, self.name)
                    return rprt(0)
                if key == "v":
                    return values([("VFO", "VFOB" if st.rx_vfo == 1 else "VFOA")])
                if key == "V":
                    if args:
                        idx = self._vfo_index(args[0], st)
                        st.set_rx_vfo(idx, self.name)
                    return rprt(0)
                if key == "t":
                    return values([("PTT", "1" if st.tx else "0")])
                if key == "T":
                    st.set_tx(bool(int(args[0])) if args else False, self.name)
                    return rprt(0)
                if key == "s":
                    return values([("Split", "1" if st.split else "0"),
                                   ("TX VFO", "VFOB" if st.tx_vfo == 1 else "VFOA")])
                if key == "S":
                    on = bool(int(args[0])) if args else False
                    if on:
                        tx = self._vfo_index(args[1], st) if len(args) > 1 else 1 - st.rx_vfo
                        if tx == st.rx_vfo:
                            tx = 1 - st.rx_vfo
                        st.set_tx_vfo(tx, self.name)
                    else:
                        st.set_tx_vfo(st.rx_vfo, self.name)
                    return rprt(0)
                if key == "i":
                    return values([("TX Frequency", str(st.freq[st.tx_vfo]))])
                if key == "I":
                    txv = st.tx_vfo if st.split else 1 - st.rx_vfo
                    st.set_vfo_freq(txv, float(args[0]), self.name)
                    return rprt(0)
                if key == "x":
                    return values([("TX Mode", KENWOOD_TO_HAMLIB.get(st.mode, "USB")),
                                   ("TX Passband", str(HAMLIB_PASSBAND.get(st.mode, 2700)))])
                if key == "X":
                    return rprt(0)
                low = cmd.lower()
                if low == "\\get_powerstat":
                    return values([("Power Status", "1")])
                if low == "\\set_powerstat":
                    return rprt(0)
                if low == "\\get_info" or key == "_":
                    return values([("Info", "SDRME SDR")])
                if low in ("\\get_vfo_info",):
                    v = self._vfo_index(target or (args[0] if args else "currVFO"), st)
                    return values([("Freq", str(st.freq[v])),
                                   ("Mode", KENWOOD_TO_HAMLIB.get(st.mode, "USB")),
                                   ("Width", str(HAMLIB_PASSBAND.get(st.mode, 2700))),
                                   ("Split", "1" if st.split else "0"),
                                   ("SatMode", "0")])
                if low == "\\get_lock_mode":
                    return values([("Locked", "0")])
                if low in ("\\set_lock_mode", "\\set_conf", "\\halt", "\\set_vfo_opt"):
                    return rprt(0)
                if key == "l":  # get_level (STRENGTH etc.)
                    return values([("Level", "0")])
                if key in ("L", "U", "G", "J", "Z", "N", "R", "O", "C", "D"):
                    return rprt(0)
                if key in ("j", "z", "o"):
                    return values([("Value", "0")])
                if key == "u":
                    return values([("Func Status", "0")])
                if key == "q" or key.upper() == "Q":
                    return None  # close
        except (ValueError, IndexError):
            return rprt(-1)
        return rprt(-11)  # RIG_ENAVAIL: feature not available


class RigctldServer:
    def __init__(self, state, host, port):
        self.state = state
        self.host = host
        self.port = int(port)
        self.sock = None
        self.thread = None
        self.running = False
        self.status = "closed"
        self.message = ""
        self.clients = 0
        self.commands = 0
        self.last_activity = 0.0
        self._conns = set()

    def start(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind((self.host, self.port))
            s.listen(8)
            s.settimeout(0.5)
        except OSError as e:
            self.status = "error"
            self.message = f"port {self.port}: {e}"
            print(f"[CAT] rigctld could not listen on {self.host}:{self.port}: {e}", flush=True)
            return
        self.sock = s
        self.running = True
        self.status = "listening"
        self.message = f"{self.host}:{self.port}"
        self.thread = threading.Thread(target=self._accept_loop, name="rigctld", daemon=True)
        self.thread.start()
        print(f"[CAT] rigctld-compatible server on {self.host}:{self.port}", flush=True)

    def _accept_loop(self):
        while self.running:
            try:
                conn, addr = self.sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            threading.Thread(target=self._client, args=(conn, addr), daemon=True).start()

    def _client(self, conn, addr):
        self.clients += 1
        self._conns.add(conn)
        sess = RigctldSession(self.state, f"rigctld {addr[0]}:{addr[1]}")
        buf = b""
        conn.settimeout(0.5)
        try:
            while self.running:
                try:
                    data = conn.recv(4096)
                except socket.timeout:
                    continue
                if not data:
                    break
                buf += data
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    text = line.decode("ascii", "ignore").rstrip("\r")
                    self.commands += 1
                    self.last_activity = time.time()
                    ans = sess.handle_line(text)
                    if ans is None:
                        return
                    if ans:
                        conn.sendall(ans.encode("ascii"))
        except OSError:
            pass
        finally:
            self.clients -= 1
            self._conns.discard(conn)
            try:
                conn.close()
            except OSError:
                pass

    def stop(self):
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        for c in list(self._conns):
            try:
                c.close()
            except OSError:
                pass
        if self.thread:
            self.thread.join(timeout=1.0)
        self.sock = None
        if self.status == "listening":
            self.status = "closed"

    def info(self):
        return {
            "port": self.port,
            "state": self.status,
            "message": self.message,
            "clients": self.clients,
            "commands": self.commands,
            "active": (time.time() - self.last_activity) < 3.0 if self.last_activity else False,
        }


# -----------------------------------------------------------------------------
# Manager used by the bridge
# -----------------------------------------------------------------------------

class CatManager:
    MAX_PORTS = 8

    def __init__(self, on_external_change=None, rigctld_host="127.0.0.1"):
        self.state = RigState()
        self.state.on_external_change = on_external_change
        self.rigctld_host = rigctld_host
        self.lock = threading.Lock()
        self.enabled = False
        self.ports = {}      # device -> SerialCatPort
        self.rigctld = None
        self.radio = radio_link.RadioLink(self.state, lambda: self.rigctld.port if self.rigctld else None)
        self.state.on_drive = self.radio.drive
        self.config = {"enabled": False, "ports": [], "rigctld": False, "rigctld_port": 4532}

    def configure(self, cfg):
        """cfg: {"enabled": bool, "ports": [{"port": "COM11", "baud": 38400}], "rigctld": bool, "rigctld_port": 4532,
        "radio": settings of radio_link.clean_config}"""
        radio = radio_link.clean_config(cfg.get("radio"))
        with self.lock:
            if radio != self.radio.config:
                self.radio.stop()  # first, so that its COM port is free for a program
            enabled = bool(cfg.get("enabled", False))
            wanted = {}
            for p in (cfg.get("ports") or [])[: self.MAX_PORTS]:
                if isinstance(p, str):
                    dev, baud = p, 38400
                else:
                    dev, baud = str(p.get("port") or "").strip(), int(p.get("baud") or 38400)
                if dev:
                    wanted[dev] = baud
            if not enabled:
                wanted = {}
            # One program per COM port: the real radio's port is not for programs
            if radio["enabled"]:
                wanted.pop(radio["port"], None)
            # close ports no longer wanted (or with a new baud rate)
            for dev in list(self.ports):
                sp = self.ports[dev]
                if dev not in wanted or wanted[dev] != sp.baud or sp.status not in ("open", "opening"):
                    sp.stop()
                    del self.ports[dev]
            for dev, baud in wanted.items():
                if dev not in self.ports:
                    sp = SerialCatPort(self.state, dev, baud)
                    sp.start()
                    self.ports[dev] = sp

            want_rigctld = enabled and bool(cfg.get("rigctld", False))
            rport = int(cfg.get("rigctld_port") or 4532)
            if self.rigctld and (not want_rigctld or self.rigctld.port != rport or self.rigctld.status != "listening"):
                self.rigctld.stop()
                self.rigctld = None
            if want_rigctld and not self.rigctld:
                self.rigctld = RigctldServer(self.state, self.rigctld_host, rport)
                self.rigctld.start()
            self.enabled = enabled
            self.radio.configure(radio)
            self.config = {
                "enabled": enabled,
                "ports": [{"port": d, "baud": b} for d, b in wanted.items()],
                "rigctld": bool(cfg.get("rigctld", False)),
                "rigctld_port": rport,
                "radio": radio,
            }

    def update_from_app(self, freq_hz=None, app_mode=None, freq_user=None, mode_user=None):
        self.state.set_from_app(freq_hz, app_mode, freq_user, mode_user)

    @property
    def active(self):
        """Something is running, so the app wants to see the status."""
        return self.enabled or self.radio.config["enabled"]

    def status(self):
        with self.lock:
            st = self.state
            with st.lock:
                rig = {
                    "freq": st.rx_freq,
                    "mode": KENWOOD_TO_HAMLIB.get(st.mode, "USB"),
                    "split": st.split,
                    "tx": st.tx,
                }
            return {
                "enabled": self.enabled,
                "pyserial": HAS_PYSERIAL,
                "ports": [sp.info() for sp in self.ports.values()],
                "rigctld": self.rigctld.info() if self.rigctld else None,
                "rig": rig,
                "radio": self.radio.report(),
            }

    def stop(self):
        with self.lock:
            self.radio.stop()
            for sp in self.ports.values():
                sp.stop()
            self.ports.clear()
            if self.rigctld:
                self.rigctld.stop()
                self.rigctld = None
