#!/usr/bin/env python3
"""
Follow my radio: keeps a real radio (Icom, Yaesu, Kenwood, Elecraft, ...) and the receiver on the same frequency and mode.

cat_control.py lets other programs control SDRME. This file does the opposite: it controls a radio on a COM port, or asks
a program that already controls it (flrig, rigctld, wfview, ...). Hamlib knows the radios: its rigctld program runs as a
separate process, listens on this computer only, and is talked to over TCP.

Rules:
- The radio wins when the link starts, so switching it on never moves the radio.
- Only changes of the radio's own reading count as "someone turned the dial". A radio that rounds to 10 Hz, or refuses a
  frequency, therefore never pulls the receiver back.
- Nothing is sent while the radio transmits, and its frequency is not taken over then (split).
- It never makes the radio transmit: no PTT command exists here, and DTR / RTS are kept off, because many radios can be
  set to transmit on those lines.

Needs only the Python standard library.
"""

import ctypes
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = "rigctld.exe" if os.name == "nt" else "rigctld"
PLATFORM_DIR = "win64" if os.name == "nt" else ("macos" if sys.platform == "darwin" else "linux64")

MODEL_NETRIGCTL = 2
MODEL_FLRIG = 4
MODEL_DUMMY = 1
HIDDEN_MODELS = {MODEL_DUMMY, 6}  # Hamlib's simulated radios
DIRECTIONS = ("both", "from_radio", "to_radio")
LINES = ("off", "on", "unset")  # unset: for ports without these lines
HANDSHAKES = ("auto", "none", "hardware")

POLL_S = 0.15            # pause between two readings of the radio
MODE_EVERY_S = 1.0
SETTLE_S = 0.7           # how long a radio may take to show a frequency it was sent
ROUNDING_S = 1.5         # a small difference this soon after a command is the radio's rounding
ROUNDING_HZ = 50
OPEN_TIMEOUT_S = 15.0
REPLY_TIMEOUT_S = 10.0
RETRY_S = 4.0
SEND_EVERY_S = 0.05      # a fast turn of the knob sends at most 20 frequencies a second
MAX_ERRORS = 3           # readings in a row without an answer before the link starts again

# SDRME's modes as Hamlib names. Modes that are not listed (ADS-B, DRM, VDL2, ...) leave the radio's mode alone.
APP_TO_HAMLIB = {
    "LSB": "LSB", "USB": "USB", "CW": "CW", "AM": "AM", "NFM": "FM", "WFM": "FM", "ACARS": "AM",
    "DMR": "FM", "YSF": "FM", "P25": "FM", "TETRA": "FM", "DSTAR": "FM", "NXDN": "FM", "M17": "FM", "POCSAG": "FM",
    "FREEDV": "USB", "RTTY": "USB", "NAVTEX": "USB", "DSC": "USB", "PSK31": "USB", "ALE": "USB", "HFDL": "USB",
    "SSTV": "USB", "WEFAX": "USB",
}
# Radio modes that already are what SDRME asks for: a radio on USB-DATA stays there when SDRME says USB
SAME_MODE = {
    "USB": {"USB", "PKTUSB", "RTTY", "RTTYR", "USBD1", "USBD2", "USBD3"},
    "LSB": {"LSB", "PKTLSB", "LSBD1", "LSBD2", "LSBD3"},
    "CW": {"CW", "CWR", "CWN"},
    "AM": {"AM", "AMN", "AMS", "SAM", "PKTAM"},
    "FM": {"FM", "FMN", "WFM", "PKTFM", "PKTFMN", "C4FM", "DSTAR", "DMR", "P25", "NXDN", "FM-D"},
}
# Hamlib names -> Kenwood codes of cat_control.RigState
HAMLIB_TO_CODE = {
    "LSB": 1, "PKTLSB": 1, "LSBD1": 1, "LSBD2": 1, "LSBD3": 1,
    "USB": 2, "PKTUSB": 2, "USBD1": 2, "USBD2": 2, "USBD3": 2,
    "CW": 3, "CWN": 3, "CWR": 7, "RTTY": 6, "RTTYR": 9,
    "FM": 4, "FMN": 4, "WFM": 4, "PKTFM": 4, "PKTFMN": 4, "C4FM": 4, "DSTAR": 4, "DMR": 4, "P25": 4, "NXDN": 4,
    "AM": 5, "AMN": 5, "AMS": 5, "SAM": 5, "PKTAM": 5,
}


class LinkError(Exception):
    """Something the user can read and act on."""


class NoAnswer(LinkError):
    """The radio does not answer; why() says what the user can do, once rigctld has let go of the port."""


# -----------------------------------------------------------------------------
# Hamlib's rigctld program
# -----------------------------------------------------------------------------

def find_rigctld():
    """SDRME_RIGCTLD, the one that comes with SDRME, or one installed on this computer. None if there is none."""
    own = os.environ.get("SDRME_RIGCTLD")
    if own:
        return own if os.path.isfile(own) else None
    roots = [os.path.join(HERE, "hamlib", PLATFORM_DIR), os.path.join(HERE, "hamlib")]
    bundle = getattr(sys, "_MEIPASS", None)
    if bundle:
        roots.insert(0, os.path.join(bundle, "hamlib"))
    for root in roots:
        path = os.path.join(root, EXE)
        if os.path.isfile(path):
            return path
    return shutil.which("rigctld")


def _popen_options():
    if os.name == "nt":
        return {"creationflags": 0x08000000}  # CREATE_NO_WINDOW
    return {}


def _run_rigctld(args, timeout=15):
    exe = find_rigctld()
    if not exe:
        raise LinkError("The radio library (Hamlib) is missing from this copy of SDRMe. Install SDRMe again.")
    try:
        done = subprocess.run([exe, *args], capture_output=True, text=True, errors="replace", timeout=timeout,
                              stdin=subprocess.DEVNULL, **_popen_options())
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise LinkError(f"The radio library (Hamlib) did not start: {exc}") from exc
    return done.stdout


def parse_models(text):
    """`rigctld -l` -> [{id, maker, model, status}]; the columns are found from the title line."""
    models = []
    columns = None
    for line in text.splitlines():
        if columns is None:
            if "Rig #" in line and "Macro" in line:
                columns = [line.index(name) for name in ("Mfg", "Model", "Version", "Status", "Macro")]
            continue
        number = line[:columns[0]].strip()
        if not number.isdigit() or int(number) in HIDDEN_MODELS:
            continue
        maker, model, _version, status = (line[a:b].strip() for a, b in zip(columns, columns[1:]))
        models.append({"id": int(number), "maker": maker, "model": model, "status": status})
    return models


_models_cache = None
_caps_cache = {}
_version_cache = None


def list_models():
    global _models_cache
    if _models_cache is None:
        _models_cache = parse_models(_run_rigctld(["-l"]))
    return _models_cache


def hamlib_version():
    global _version_cache
    if _version_cache is None:
        m = re.search(r"Hamlib\s+(\S+)", _run_rigctld(["-V"]))
        _version_cache = m.group(1) if m else ""
    return _version_cache


def model_info(model):
    """How a radio is connected: {name, network, baud_min, baud_max, hardware_handshake}."""
    if model not in _caps_cache:
        text = _run_rigctld(["-m", str(int(model)), "-u"])

        def field(name):
            m = re.search(rf"^{name}:\s*(.*)$", text, re.M)
            return m.group(1).strip() if m else ""

        if not field("Model name"):
            raise LinkError("This version of SDRMe does not know that radio. Pick it from the list again.")
        port = field("Port type").lower()
        speed = re.match(r"(\d+)\.\.(\d+) baud.*ctrl=(\S+)", field("Serial speed"))
        _caps_cache[model] = {
            "name": f"{field('Mfg name')} {field('Model name')}".strip(),
            "network": "network" in port or "udp" in port,
            "baud_min": int(speed.group(1)) if speed else 0,
            "baud_max": int(speed.group(2)) if speed else 0,
            "hardware_handshake": bool(speed) and "RTS" in speed.group(3).upper(),
        }
    return _caps_cache[model]


# -----------------------------------------------------------------------------
# Settings
# -----------------------------------------------------------------------------

def clean_config(cfg):
    """The settings from the app, checked. Values that make no sense become the default."""
    cfg = cfg if isinstance(cfg, dict) else {}

    def number(key, default=0):
        try:
            return int(cfg.get(key) or default)
        except (TypeError, ValueError):
            return default

    def choice(key, allowed):
        return cfg.get(key) if cfg.get(key) in allowed else allowed[0]

    civ = str(cfg.get("civ") or "").strip().lower()
    civ = re.sub(r"^0x|h$", "", civ)
    return {
        "enabled": bool(cfg.get("enabled")),
        "model": number("model"),
        "port": str(cfg.get("port") or "").strip(),
        "baud": number("baud"),  # 0 = the radio's usual speed
        "host": str(cfg.get("host") or "").strip(),
        "follow_mode": cfg.get("follow_mode") is not False,
        "direction": choice("direction", DIRECTIONS),
        "civ": civ if re.fullmatch(r"[0-9a-f]{1,2}", civ) else "",
        "lines": choice("lines", LINES),
        "handshake": choice("handshake", HANDSHAKES),
    }


def rigctld_args(cfg, info, tcp_port):
    args = ["-m", str(cfg["model"]), "-T", "127.0.0.1", "-t", str(tcp_port)]
    conf = ["cache_timeout=0", "retry=1"]
    if info["network"]:
        if cfg["model"] == MODEL_NETRIGCTL:
            conf.append("timeout=1000")  # a server without \\get_lock_mode makes each mode change wait this long
        if cfg["host"]:
            args += ["-r", cfg["host"]]
    elif cfg["model"] != MODEL_DUMMY:
        args += ["-r", cfg["port"]]
        if cfg["baud"]:
            args += ["-s", str(cfg["baud"])]
        hardware = info["hardware_handshake"] if cfg["handshake"] == "auto" else cfg["handshake"] == "hardware"
        if cfg["handshake"] != "auto":
            conf.append("serial_handshake=" + ("Hardware" if hardware else "None"))
        level = cfg["lines"].upper()
        if level != "UNSET":
            conf.append(f"dtr_state={level}")
        if level != "UNSET" and not hardware:  # with hardware handshake RTS belongs to the serial driver
            conf.append(f"rts_state={level}")
        if cfg["civ"]:
            args += ["-c", str(int(cfg["civ"], 16))]
    return args + ["--set-conf=" + ",".join(conf)]


# -----------------------------------------------------------------------------
# One running rigctld
# -----------------------------------------------------------------------------

_job = None


def _end_with_bridge(proc):
    """Windows: rigctld ends when the bridge ends, even if that is killed; otherwise it would keep the COM port."""
    global _job
    if os.name != "nt":
        return
    try:
        from ctypes import wintypes

        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.CreateJobObjectW.restype = wintypes.HANDLE
        k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        k32.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
        k32.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
        if _job is None:
            # JOBOBJECT_EXTENDED_LIMIT_INFORMATION is 144 bytes on 64-bit Windows, LimitFlags at byte 16
            limits = (ctypes.c_byte * 144)()
            ctypes.c_uint32.from_buffer(limits, 16).value = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            job = k32.CreateJobObjectW(None, None)
            if not job or not k32.SetInformationJobObject(job, 9, limits, 144):
                return
            _job = job
        k32.AssignProcessToJobObject(_job, wintypes.HANDLE(int(proc._handle)))
    except Exception as exc:  # the link works without it
        print(f"[RadioLink] rigctld is not tied to the bridge: {exc}", file=sys.stderr, flush=True)


def _die_with_parent():  # pragma: no cover - runs in the child process, Linux only
    ctypes.CDLL(None).prctl(1, 15)  # PR_SET_PDEATHSIG, SIGTERM


class Rigctld:
    """Starts rigctld for one radio and asks it questions. Every failure is a LinkError."""

    def __init__(self, cfg, keep_going=lambda: True):
        self.cfg = cfg
        self.info = model_info(cfg["model"])
        self.keep_going = keep_going
        self.sock = None
        self.buf = b""
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            self.tcp_port = s.getsockname()[1]
        args = [find_rigctld(), *rigctld_args(cfg, self.info, self.tcp_port)]
        options = _popen_options()
        if sys.platform.startswith("linux"):
            options["preexec_fn"] = _die_with_parent
        try:
            self.proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL, **options)
        except OSError as exc:
            raise LinkError(f"The radio library (Hamlib) did not start: {exc}") from exc
        _end_with_bridge(self.proc)
        try:
            self._connect()
        except BaseException:
            self.close()
            raise

    def _connect(self):
        end = time.monotonic() + OPEN_TIMEOUT_S
        while time.monotonic() < end and self.keep_going():
            if self.proc.poll() is not None:
                break
            try:
                self.sock = socket.create_connection(("127.0.0.1", self.tcp_port), timeout=1.0)
                self.sock.settimeout(REPLY_TIMEOUT_S)
                self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                return
            except OSError:
                time.sleep(0.05)
        raise NoAnswer()

    def ask(self, command):
        """Sends one command; returns (code, {name: value}). Code 0 is OK, below 0 an error of the radio."""
        try:
            self.sock.sendall(f"+{command}\n".encode("ascii"))
            values = {}
            while True:
                while b"\n" not in self.buf:
                    data = self.sock.recv(4096)
                    if not data:
                        raise NoAnswer()
                    self.buf += data
                raw, self.buf = self.buf.split(b"\n", 1)
                line = raw.decode("ascii", "replace").strip()
                if line.startswith("RPRT"):
                    return int(line.split()[1]), values
                name, sep, value = line.partition(":")
                if sep:
                    values[name.strip()] = value.strip()
        except (OSError, ValueError, IndexError) as exc:
            raise NoAnswer() from exc

    def close(self):
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=1.5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=2)


def why(cfg, info):
    """Why a radio does not answer, in words for the user. Call it when rigctld has ended: it tries the COM port itself."""
    if info["network"]:
        where = cfg["host"] or "this computer"
        return f"No answer from {info['name']} on {where}. Is that program running, and its remote control switched on?"
    port = cfg["port"]
    try:
        if os.name == "nt":
            os.close(os.open("\\\\.\\" + port, os.O_RDWR))
        else:
            os.close(os.open(port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK))
    except FileNotFoundError:
        return f"{port} is not there. Is the radio switched on and its cable plugged in?"
    except PermissionError:
        if os.name == "nt":
            return (f"{port} is in use by another program. Close that program, or let it share the radio (flrig and rigctld "
                    "are at the top of the radio list).")
        return (f"SDRMe may not use {port}: your user is not in the group for serial ports. Run once "
                "\"sudo usermod -aG dialout $USER\", then log out and in.")
    except OSError as exc:
        return f"{port} cannot be used: {exc.strerror or exc}. Another program may have it."
    return (f"{info['name']} does not answer on {port}. Check that the radio is on, that the model is right and that the "
            "speed is the same as in the radio's menu.")


# -----------------------------------------------------------------------------
# The link
# -----------------------------------------------------------------------------

class RadioLink:
    """Keeps one radio and cat_control.RigState together, in its own thread."""

    SOURCE = "radio"

    def __init__(self, state, own_rigctld_port=lambda: None):
        self.state = state
        self.own_rigctld_port = own_rigctld_port
        self.config = clean_config({})
        self.info = None
        self.status = "off"
        self.message = ""
        self.note = ""
        self.freq = 0
        self.mode = ""
        self.tx = False
        self._thread = None
        self._run_id = 0
        self._want = queue.Queue()

    # --- called by the CAT manager ---
    def configure(self, cfg):
        cfg = clean_config(cfg)
        running = self._thread is not None and self._thread.is_alive()
        if cfg == self.config and running == cfg["enabled"]:
            return
        self.stop()
        self.config = cfg
        self.message = ""
        try:
            self.info = model_info(cfg["model"]) if cfg["model"] else None
        except LinkError as exc:
            self.info = None
            self.message = str(exc)
        if not cfg["enabled"]:
            return
        self.status = "starting"
        self._want = queue.Queue()
        self._thread = threading.Thread(target=self._run, args=(self._run_id, cfg, self._want), name="radio-link", daemon=True)
        self._thread.start()

    def stop(self):
        self._run_id += 1
        self._want.put(("stop", None))
        if self._thread:
            self._thread.join(timeout=REPLY_TIMEOUT_S + 4)
        self._thread = None
        self.status, self.note, self.freq, self.mode, self.tx = "off", "", 0, "", False

    def drive(self, freq_hz=None, app_mode=None):
        """SDRME or a CAT program chose a frequency or a mode."""
        if self.status != "connected" or self.config["direction"] == "from_radio":
            return
        if freq_hz is not None:
            self._want.put(("freq", int(freq_hz)))
        if app_mode is not None and self.config["follow_mode"]:
            self._want.put(("mode", str(app_mode).upper()))

    def report(self):
        return {
            "enabled": self.config["enabled"],
            "state": self.status,
            "message": self.message,
            "note": self.note,
            "freq": self.freq,
            "mode": self.mode,
            "tx": self.tx,
            "model": self.config["model"],
            "info": self.info,
        }

    # --- the thread ---
    def _check_config(self, cfg):
        if not cfg["model"]:
            raise LinkError("Pick your radio from the list.")
        info = model_info(cfg["model"])
        if not info["network"] and cfg["model"] != MODEL_DUMMY and not cfg["port"]:
            raise LinkError("Pick the COM port of your radio.")
        if cfg["model"] == MODEL_NETRIGCTL:
            host, _, port = (cfg["host"] or "127.0.0.1:4532").rpartition(":")
            if host in ("127.0.0.1", "localhost", "") and port == str(self.own_rigctld_port()):
                raise LinkError("This is SDRMe's own rigctld server. Use the address of the program that controls the radio.")

    def _run(self, run_id, cfg, want):
        alive = lambda: run_id == self._run_id  # noqa: E731
        while alive():
            rig = None
            problem = ""
            try:
                self._check_config(cfg)
                rig = Rigctld(cfg, alive)
                self._session(rig, cfg, want, alive)
            except LinkError as exc:
                problem = exc
            except Exception as exc:  # never take the bridge down
                print(f"[RadioLink] stopped: {exc!r}", file=sys.stderr, flush=True)
                problem = "The link to the radio stopped. It starts again by itself."
            if rig:
                rig.close()
            if problem and alive():
                text = why(cfg, model_info(cfg["model"])) if isinstance(problem, NoAnswer) else str(problem)
                if text != self.message:
                    print(f"[RadioLink] {text}", flush=True)
                self.status, self.message, self.note, self.tx = "error", text, "", False
            end = time.monotonic() + RETRY_S
            while alive() and time.monotonic() < end:
                time.sleep(0.05)

    def _session(self, rig, cfg, want, alive):
        """Runs until the link is stopped (returns) or the radio is gone (LinkError)."""
        to_app = cfg["direction"] != "to_radio"
        errors = 0
        ptt_failures = 0     # a radio that cannot say whether it transmits is not asked again
        freq = None          # the radio's reading that SDRME knows about
        mode = None
        sent_freq, sent_at = None, 0.0
        mode_at = 0.0
        want_freq = want_mode = None

        def read_freq():
            nonlocal errors
            code, values = rig.ask("f")
            try:
                value = int(float(values["Frequency"])) if code == 0 else 0
            except (KeyError, ValueError):
                value = 0
            if value <= 0:
                errors += 1
                if errors >= MAX_ERRORS:
                    raise NoAnswer()
                return None
            errors = 0
            return value

        def read_mode():
            code, values = rig.ask("m")
            return values.get("Mode") if code == 0 else None

        while alive():
            # Newest wish only: a fast turn of the tuning knob must not queue up in the radio
            try:
                waiting = (want_freq is not None or want_mode) and not self.tx
                item = want.get_nowait() if waiting else want.get(timeout=POLL_S)
                while True:
                    if item[0] == "stop":
                        return
                    if item[0] == "freq":
                        want_freq = item[1]
                    else:
                        want_mode = item[1]
                    item = want.get_nowait()
            except queue.Empty:
                pass

            if freq is not None and ptt_failures < 2:
                code, values = rig.ask("t")
                ptt_failures = 0 if code == 0 else ptt_failures + 1
                self.tx = code == 0 and values.get("PTT", "0") != "0"
                if self.tx:
                    continue

            if freq is not None and want_freq is not None:
                early = sent_at + SEND_EVERY_S - time.monotonic()
                if early > 0:
                    time.sleep(early)
                    continue
                target, want_freq = want_freq, None
                code, _ = rig.ask(f"F {target}")
                before, end = freq, time.monotonic() + SETTLE_S
                while code == 0 and alive() and want.empty():
                    now = read_freq()
                    if now is not None and (now != before or now == target):
                        freq = now
                        break
                    if time.monotonic() > end:
                        break
                    time.sleep(0.05)
                sent_freq, sent_at = target, time.monotonic()
                refused = code != 0 or (want.empty() and abs(freq - target) > 10_000)
                self.note = f"The radio cannot tune to {target / 1e6:.6f} MHz." if refused else ""
                self.freq = freq
                continue

            if freq is not None and want_mode is not None:
                target, want_mode = APP_TO_HAMLIB.get(want_mode), None
                if target and mode not in SAME_MODE[target]:
                    code, _ = rig.ask(f"M {target} -1")
                    if code == 0:
                        mode = read_mode() or target
                        self.mode, mode_at = mode, time.monotonic()
                    else:
                        self.note = f"The radio did not take the mode {target}."
                continue

            now = read_freq()
            if now is None:
                continue
            first = freq is None
            if now != freq:
                rounding = (sent_freq is not None and time.monotonic() - sent_at < ROUNDING_S
                            and abs(now - sent_freq) <= ROUNDING_HZ)
                freq = self.freq = now
                if not rounding:
                    self.note = ""
                    if to_app:
                        self.state.set_vfo_freq(self.state.rx_vfo, now, self.SOURCE)
            if first or time.monotonic() - mode_at >= MODE_EVERY_S:
                mode_at = time.monotonic()
                now_mode = read_mode()
                if now_mode and now_mode != mode:
                    mode = self.mode = now_mode
                    code = HAMLIB_TO_CODE.get(now_mode)
                    if code and to_app and cfg["follow_mode"]:
                        self.state.set_mode(code, self.SOURCE)
            if first:
                self.status, self.message = "connected", ""
                print(f"[RadioLink] {rig.info['name']} connected at {freq} Hz {mode or ''}", flush=True)


def self_test():
    """Build check: the bundled Hamlib starts and a simulated radio goes to a frequency. Returns its version."""
    rig = Rigctld(clean_config({"model": MODEL_DUMMY}))
    try:
        if rig.ask("F 14074000")[0] != 0 or int(float(rig.ask("f")[1]["Frequency"])) != 14074000:
            raise LinkError("Hamlib's simulated radio did not answer")
    finally:
        rig.close()
    if len(list_models()) < 200:
        raise LinkError("Hamlib's list of radios is not complete")
    return hamlib_version()
