#!/usr/bin/env python3
# Copyright (c) 2026 Bryan Adams. All rights reserved.
"""Wind Waker 3DS Setup: the window.

A small page in installer/ui, shown in an Edge or Chrome window without the browser's buttons, and the program behind it. The
work itself (converting, copying to the card, sending over Wi-Fi) is done by scripts/3ds/setup/ww3ds_setup.py, started as a second
copy of WindWaker3DS-Setup.exe. scripts/3ds/setup/build_setup.py packs both, with everything a player needs. Windows only for now.
"""
from __future__ import annotations

import ctypes
import faulthandler
import http.server
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socketserver
import string
import struct
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.parse
import webbrowser

APP_NAME = "Wind Waker 3DS Setup"
GC_MAGIC = 0xC2339F3D
GC_ISO_SIZE = 1_459_978_240
CARD_NEEDS = 2_800_000_000
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".svg": "image/svg+xml"}
PACKED = bool(getattr(sys, "frozen", False))
HERE = Path(sys.executable).resolve().parent if PACKED else Path(__file__).resolve().parent
UI = HERE / "setup-files" / "ui" if PACKED else HERE / "ui"


def inspect_iso(path_str: str) -> dict:
    """Validate a GameCube Wind Waker ISO and return friendly status + fix advice."""
    path = Path(path_str).expanduser()
    if not path.is_file():
        return {"ok": False, "title": "File not found", "detail": f"Could not open {path}."}

    size = path.stat().st_size
    try:
        with path.open("rb") as f:
            head = f.read(64)
            f.seek(0x200)
            nkit_probe = f.read(16) if size > 0x210 else b""
    except OSError as exc:
        return {"ok": False, "title": "Cannot read file", "detail": str(exc)}

    if head.startswith(b"RVZ\x01"):
        return {
            "ok": False,
            "title": "This is a compressed RVZ file",
            "detail": "Convert it in Dolphin first: right-click the game, choose Convert File, pick ISO, and choose the new file here.",
        }
    if head.startswith(b"WIA\x01"):
        return {
            "ok": False,
            "title": "This is a compressed WIA file",
            "detail": "Convert it in Dolphin first: right-click the game, choose Convert File, pick ISO, and choose the new file here.",
        }
    if head.startswith(b"CISO"):
        return {
            "ok": False,
            "title": "This is a compressed CISO file",
            "detail": "Convert it in Dolphin first: right-click the game, choose Convert File, pick ISO, and choose the new file here.",
        }
    if head.startswith(b"\x01\xc0\x0b\xb1") or path.suffix.lower() == ".gcz":
        return {
            "ok": False,
            "title": "This is a compressed GCZ file",
            "detail": "Convert it in Dolphin first: right-click the game, choose Convert File, pick ISO, and choose the new file here.",
        }
    if head.startswith((b"7z\xbc\xaf", b"PK\x03\x04", b"Rar!")):
        return {
            "ok": False,
            "title": "This is a zip-type archive",
            "detail": "Extract it first, then choose the .iso file that was inside.",
        }
    if len(head) < 32:
        return {"ok": False, "title": "File is too small", "detail": "This is not a valid GameCube disc image."}

    magic = struct.unpack_from(">I", head, 0x1C)[0]
    if magic != GC_MAGIC:
        return {
            "ok": False,
            "title": "Not a GameCube ISO",
            "detail": "This file is something else. Choose a plain .iso copy of your GameCube disc.",
        }

    game_id = head[:6].decode("ascii", errors="replace")
    disc_num = head[6]
    rev = head[7]
    if game_id == "GZLP01":
        return {
            "ok": False,
            "title": "This is the European disc (GZLP01)",
            "detail": "Only the USA GameCube disc, first release (GZLE01), works.",
        }
    if game_id == "GZLJ01":
        return {
            "ok": False,
            "title": "This is the Japanese disc (GZLJ01)",
            "detail": "Only the USA GameCube disc, first release (GZLE01), works.",
        }
    if game_id != "GZLE01":
        return {
            "ok": False,
            "title": f"This is another game ({game_id})",
            "detail": "You need The Wind Waker for GameCube, USA (GZLE01).",
        }
    if disc_num != 0 or rev != 0:
        return {
            "ok": False,
            "title": f"This is a later release (revision {rev})",
            "detail": "You need the first USA release (GZLE01, revision 0).",
        }
    if b"NKIT" in nkit_probe or size < GC_ISO_SIZE:
        return {
            "ok": False,
            "title": "This disc image is not complete",
            "detail": f"It was shortened (trimmed or NKit) or the copy stopped early: it has {size:,} bytes, a full one has {GC_ISO_SIZE:,}. "
                      "Make a full copy of your disc.",
        }
    if size > GC_ISO_SIZE:  # the game checks for exactly this size
        return {
            "ok": False,
            "title": "This disc image is too big",
            "detail": f"It has {size:,} bytes, a proper copy has exactly {GC_ISO_SIZE:,}, and the game only starts with that. "
                      "Make a new copy of your disc.",
        }

    return {
        "ok": True,
        "title": "This is the right disc",
        "detail": path.name,
        "game_id": game_id,
        "revision": rev,
        "size": size,
        "path": str(path.resolve()),
    }


def find_discs() -> list[dict]:
    """The right disc image, if it lies where people put downloads. Only files of exactly the right size are opened."""
    home, found = Path.home(), []
    for folder in (HERE, HERE.parent, home / "Downloads", home / "Desktop", home / "Documents"):
        try:
            entries = list(os.scandir(folder))
            for entry in list(entries):
                if entry.is_dir() and folder.parent == home:
                    try:
                        entries += os.scandir(entry.path)
                    except OSError:
                        pass
            for entry in entries:
                if entry.name.lower().endswith((".iso", ".gcm")) and entry.is_file():
                    info = entry.stat()
                    in_cloud = getattr(info, "st_file_attributes", 0) & 0x441000  # reading it would download it
                    if info.st_size == GC_ISO_SIZE and not in_cloud and entry.path not in [d["path"] for d in found]:
                        check = inspect_iso(entry.path)
                        if check["ok"]:
                            found.append(check)
        except OSError:
            continue
    return found


def find_cards() -> list[dict]:
    """Drives that a 3DS has used: they have a "Nintendo 3DS" folder."""
    windll, found = ctypes.windll.kernel32, []
    windll.SetErrorMode(1)  # no "insert a disk" windows for empty card readers
    for letter in string.ascii_uppercase:
        root = Path(f"{letter}:\\")
        if letter == "C" or windll.GetDriveTypeW(str(root)) not in (2, 3):
            continue
        try:
            if (root / "Nintendo 3DS").is_dir():
                space = shutil.disk_usage(root)
                has_game = (root / "3ds/windwaker/game.iso").is_file()
                found.append({"path": str(root), "free": space.free, "total": space.total, "has_game": has_game,
                              "enough": has_game or space.free >= CARD_NEEDS})
        except OSError:
            continue
    return found


def pick_iso() -> str:
    """The normal Windows "Open" window, in front of ours."""
    class Dialog(ctypes.Structure):
        _fields_ = [("size", ctypes.c_uint32), ("owner", ctypes.c_void_p), ("instance", ctypes.c_void_p),
                    ("filter", ctypes.c_wchar_p), ("custom", ctypes.c_wchar_p), ("custom_max", ctypes.c_uint32),
                    ("filter_index", ctypes.c_uint32), ("file", ctypes.c_void_p), ("file_max", ctypes.c_uint32),
                    ("file_title", ctypes.c_wchar_p), ("file_title_max", ctypes.c_uint32), ("folder", ctypes.c_wchar_p),
                    ("title", ctypes.c_wchar_p), ("flags", ctypes.c_uint32), ("file_offset", ctypes.c_uint16),
                    ("extension_offset", ctypes.c_uint16), ("extension", ctypes.c_wchar_p), ("data", ctypes.c_void_p),
                    ("hook", ctypes.c_void_p), ("template", ctypes.c_wchar_p), ("reserved", ctypes.c_void_p),
                    ("reserved2", ctypes.c_uint32), ("flags_ex", ctypes.c_uint32)]
    name = ctypes.create_unicode_buffer(4096)
    front = ctypes.windll.user32.GetForegroundWindow
    front.restype = ctypes.c_void_p
    box = Dialog(size=ctypes.sizeof(Dialog), owner=front(), file=ctypes.addressof(name), file_max=4096,
                 filter="GameCube disc image\0*.iso;*.gcm;*.rvz;*.gcz;*.wia;*.ciso\0All files\0*.*\0",
                 title="Choose your Wind Waker disc image", flags=0x0008180C)
    return name.value if ctypes.windll.comdlg32.GetOpenFileNameW(ctypes.byref(box)) else ""


STAGES = ((r"\[1/6\]", 1, "Checking your disc image"), (r"\[2/6\]", 2, "Reading the disc"),
          (r"\[3/6\]", 12, "Converting the menus"), (r"\[4/6\]", 13, "Converting Link, the sea and Outset Island"),
          (r"\[5/6\]", 16, "Converting the characters and models"), (r"\[6/6\]", 22, "Checking every converted file"),
          (r"Making the animated", 24, "Making your HOME Menu banner"),
          (r"Your files are already converted", 25, "Already converted earlier"),
          (r"Looking at what is already", 25, "Looking at what is already there"), (r"Everything is already there", 99, "Finishing"),
          (r"Copied", 99, "Finishing"))


def progress_of(line: str, percent: int, stage: str) -> tuple[int, str]:
    """Where the work is, from one line of the converter: a quarter for converting, the rest for copying."""
    if m := re.search(r"(\d+)/(\d+) archives", line):
        return max(percent, 2 + 10 * int(m[1]) // max(1, int(m[2]))), stage
    if m := re.match(r"Copying to (.*): (\d+)%", line.strip()):
        return max(percent, 35 + 64 * int(m[2]) // 100), f"Copying to {m[1]}"
    if m := re.match(r"Checking the card: (\d+)%", line.strip()):
        return max(percent, 25 + 10 * int(m[1]) // 100), "Checking the files already on the card"
    if m := re.match(r"HELPERS (\d+)", line):  # about 127 for Link, the sea and Outset, then one for each of the 1,897 models
        done = int(m[1])
        at = 13 + 3 * done // 127 if done <= 127 else min(16 + 6 * (done - 127) // 1897, 22)
        return max(percent, at) if percent >= 13 else percent, stage
    for pattern, at, text in STAGES:
        if re.match(pattern, line.strip()):
            return max(percent, at), text
    return percent, stage


class Job:
    """One run of the converter, and what the window shows about it."""

    def __init__(self) -> None:
        self.lock, self.process = threading.Lock(), None
        self.state = {"running": False, "done": False, "ok": False, "percent": 0, "stage": "", "problem": "", "notice": "", "where": "", "cia": "",
                      "log": []}

    def snapshot(self) -> dict:
        with self.lock:
            return dict(self.state, log=self.state["log"][-200:])

    def command(self, iso: str, where: str, target: str) -> list[str]:
        command = [sys.executable] if PACKED else [sys.executable, str(HERE.parent / "scripts/3ds/setup/ww3ds_setup.py")]
        folder = str(HERE / "copy-to-sd-card")
        return command + [iso, "--for-app", *{"card": ("--card", target), "wifi": ("--wifi", target), "folder": ("--folder", folder)}[where]]

    def start(self, iso: str, where: str, target: str) -> dict:
        check = inspect_iso(iso)
        if not check["ok"]:
            return {"ok": False, "problem": f"{check['title']}. {check['detail']}"}
        if where not in ("card", "wifi", "folder") or (where == "card" and target not in [c["path"] for c in find_cards()]):
            return {"ok": False, "problem": "The SD card is gone. Put it back in the PC and choose it again."}
        with self.lock:
            if self.state["running"]:
                return {"ok": False, "problem": "Setup is already working."}
            self.state.update(running=True, done=False, ok=False, percent=0, stage="Starting", problem="", notice="", where=where, cia="", log=[])
        threading.Thread(target=self.work, args=(self.command(iso, where, target),), daemon=True).start()
        return {"ok": True}

    def work(self, command: list[str]) -> None:
        problem, code = "", 1
        try:
            self.process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                            encoding="utf-8", errors="replace", creationflags=0x08000000)
            for line in self.process.stdout:
                line = line.rstrip()
                if line.startswith("PROBLEM "):
                    problem = json.loads(line[8:])
                    continue
                if line.startswith("WAITING "):
                    with self.lock:
                        self.state["notice"] = json.loads(line[8:])
                    continue
                with self.lock:
                    self.state["percent"], self.state["stage"] = progress_of(line, self.state["percent"], self.state["stage"])
                    if m := re.search(r"cias, (\S+\.cia)", line):
                        self.state["cia"] = m[1]
                    if line and not line.startswith(("Copying to ", "Checking the card: ", "HELPERS ")):
                        self.state["log"].append(line)
            code = self.process.wait()
        except (OSError, ValueError) as error:
            problem = str(error)
        with self.lock:
            self.state.update(running=False, done=True, ok=code == 0, notice="")
            if code == 0:
                self.state.update(percent=100, stage="Done")
            else:
                self.state["problem"] = problem or "Something unexpected went wrong. Please report it and add setup-log.txt from Setup's folder."

    def stop(self) -> None:
        if self.process and self.process.poll() is None:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.process.pid)], capture_output=True, creationflags=0x08000000)


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def server_bind(self) -> None:
        socketserver.TCPServer.server_bind(self)  # without asking the network for this PC's name, which can take seconds

    def __init__(self) -> None:
        super().__init__(("127.0.0.1", 0), Page)
        self.token, self.job, self.seen, self.closing, self.met = secrets.token_hex(16), Job(), time.monotonic(), False, False
        self.address = f"127.0.0.1:{self.server_address[1]}"
        self.url = f"http://{self.address}/?t={self.token}"
        threading.Thread(target=self.serve_forever, daemon=True).start()

    def handle_error(self, request, client_address) -> None:
        pass  # the window was closed in the middle of an answer


class Page(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_) -> None:
        pass

    def answer(self, data, kind="application/json; charset=utf-8", status=200) -> None:
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        path = urllib.parse.urlparse(self.path).path
        target = UI / {"/": "index.html"}.get(path, path.strip("/"))
        if self.headers.get("Host") != self.server.address or target.parent != UI or target.suffix not in TYPES or not target.is_file():
            return self.answer(b"", status=404)
        self.server.closing = False  # the page was loaded again
        self.answer(target.read_bytes(), TYPES[target.suffix])

    def do_POST(self) -> None:
        url = urllib.parse.urlparse(self.path)
        given = self.headers.get("X-Setup") or urllib.parse.parse_qs(url.query).get("t", [""])[0]
        if self.headers.get("Host") != self.server.address or not secrets.compare_digest(given.encode(), self.server.token.encode()):
            return self.answer({"ok": False}, status=403)  # another page or program on this PC
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        self.server.seen, self.server.closing, self.server.met = time.monotonic(), url.path == "/closing", True
        job = self.server.job
        if url.path == "/closing":
            return self.answer({})
        if url.path == "/discs":
            return self.answer(find_discs())
        if url.path == "/cards":
            return self.answer(find_cards())
        if url.path == "/pick":
            path = pick_iso()
            return self.answer(inspect_iso(path) if path else None)
        if url.path == "/wifi":
            return self.answer({"problem": test_wifi(str(body.get("address", "")))})
        if url.path == "/start":
            return self.answer(job.start(str(body.get("iso", "")), str(body.get("where", "")), str(body.get("target", ""))))
        if url.path == "/status":
            return self.answer(job.snapshot())
        if url.path == "/open-folder":
            os.startfile(HERE / "copy-to-sd-card")
            return self.answer({})
        self.answer({}, status=404)


def test_wifi(address: str) -> str | None:
    if not PACKED:
        sys.path.insert(0, str(HERE.parent / "scripts/3ds/setup"))
    main = sys.modules["__main__"]
    engine = main if hasattr(main, "wifi_check") else __import__("ww3ds_setup")
    try:
        return engine.wifi_check(engine.wifi_address(address))
    except engine.Stop as problem:
        return str(problem)


def find_browsers() -> list[str]:
    """Edge comes with Windows 10 and 11."""
    import winreg
    found = []
    for name in ("msedge.exe", "chrome.exe"):
        for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                path = winreg.QueryValue(root, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{name}").strip('"')
            except OSError:
                continue
            if path and Path(path).is_file() and path not in found:
                found.append(path)
    return found


def note(text: str) -> None:
    """What happened to the window, for a report. Setup also works from a folder it may not write to."""
    try:
        with (HERE / "setup-window.txt").open("a", encoding="utf-8") as log:
            log.write(f"{time.strftime('%H:%M:%S')} {text}\n")
    except OSError:
        pass


def message(text: str, kind: int = 0x10) -> int:
    return ctypes.windll.user32.MessageBoxW(None, text, APP_NAME, kind | 0x40000)


def answered(server: Server, process, wait: float, after_exit: float) -> bool:
    """Whether the page got in touch: it does within a second of being shown."""
    began, ended = time.monotonic(), None
    while not server.met:
        now = time.monotonic()
        if process is not None and ended is None and process.poll() is not None:
            ended = now
        if now - began > wait or (ended is not None and now - ended > after_exit):
            return False
        time.sleep(0.2)
    return True


def windows(server: Server, profiles: list[str]):
    """Ways to show the page, best first: (name, start), where start gives the window's process or None for a tab."""
    def own_window(browser: str):
        # Its own browser profile, because an Edge that is already running would take the page over. Not mkdtemp: after "Run as
        # administrator" its folder is closed to the browser, which gives up those rights before it starts.
        profile = str(Path(tempfile.gettempdir()) / f"ww3ds-setup-{secrets.token_hex(6)}")
        os.mkdir(profile)
        profiles.append(profile)
        return subprocess.Popen([browser, f"--app={server.url}", "--window-size=900,860", f"--user-data-dir={profile}", "--no-first-run",
                                 "--no-default-browser-check", "--disable-background-timer-throttling", "--disable-extensions",
                                 "--disable-sync", "--disable-features=msEdgeSidebarV2,Translate"])
    for browser in find_browsers():
        yield browser, lambda browser=browser: own_window(browser)
    yield "the default browser", lambda: webbrowser.open(server.url) and None


def watch(server: Server, process) -> bool:
    """Until the player closes the page (True), or it is lost: the browser died or its page went quiet right after it was shown (False)."""
    shown = time.monotonic()
    while True:
        time.sleep(0.5)
        now = time.monotonic()
        silent, new, working = now - server.seen, now - shown < 90, server.job.snapshot()["running"]
        if server.closing:
            if silent > 6:
                note("the window was closed")
                return True
        elif process is not None and process.poll() is not None:
            if silent > 5:
                note(f"the browser ended by itself {now - shown - silent:.0f} s after it showed the page (exit code {process.poll() & 0xFFFFFFFF:#x})")
                return not (new or working)
        elif silent > (20 if new else 600) and not working:  # later on, a sleeping tab may be quiet for a while
            note(f"nothing from the window for {silent:.0f} s")
            return not new


def show_window(server: Server, wait: float = 45, after_exit: float = 8) -> bool:
    """Until the player closes the window. False if no browser could keep it open."""
    profiles: list[str] = []
    try:
        for name, start in windows(server, profiles):
            server.met = server.closing = False
            try:
                process = start()
            except (OSError, webbrowser.Error) as error:
                note(f"{name} did not start: {error}")
                continue
            if answered(server, process, wait, after_exit):
                note(f"{name} shows the page")
                if watch(server, process):
                    return True
            else:
                note(f"{name} did not show the page (exit code {process and process.poll()})")
            if process is not None and process.poll() is None:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True, creationflags=0x08000000)
        return False
    finally:
        server.job.stop()
        for profile in profiles:
            for _ in range(10):  # the browser needs a moment to let go of its files
                shutil.rmtree(profile, ignore_errors=True)
                if not Path(profile).exists():
                    break
                time.sleep(0.5)


def text_window() -> None:
    """Setup without a browser: the same work, with its questions in a text window."""
    note("going on in a text window")
    subprocess.Popen(([sys.executable] if PACKED else [sys.executable, str(HERE.parent / "scripts/3ds/setup/ww3ds_setup.py")]) + ["--text"],
                     creationflags=0 if PACKED else 0x10)


def main() -> int:
    windll = ctypes.WinDLL("kernel32", use_last_error=True)
    windll.CreateEventW.restype = ctypes.c_void_p
    give_way = ctypes.c_void_p(windll.CreateEventW(None, True, False, "WindWaker3DS-Setup-give-way"))
    windll.CreateMutexW(None, False, "WindWaker3DS-Setup-window")
    if ctypes.get_last_error() == 183:
        if message("Setup is already open.\n\nCan you see its window, or its tab in your browser?\n\nChoose No to close it and use Setup in a plain "
                   "text window instead. It needs no browser.", 0x24) == 7:
            windll.SetEvent(give_way)
            time.sleep(3)
            text_window()
        return 0
    try:
        (HERE / "setup-window.txt").unlink(missing_ok=True)
        crashes = (HERE / "setup-window.txt").open("a", encoding="utf-8")
        faulthandler.enable(crashes)
    except OSError:
        pass
    note(f"started, Windows {'.'.join(map(str, sys.getwindowsversion().platform_version))}, administrator: {bool(ctypes.windll.shell32.IsUserAnAdmin())}")
    try:
        return run(lambda: windll.WaitForSingleObject(give_way, -1))
    except Exception:
        report = traceback.format_exc()
        note(report)
        message("Setup could not open its window. Please report this:\n\n" + report[-900:])
        return 0


def run(told_to_close=None) -> int:
    server = Server()

    def step_aside() -> None:
        told_to_close()
        note("closed for the text window")
        server.job.stop()
        os._exit(0)
    if told_to_close:
        threading.Thread(target=step_aside, daemon=True).start()
    if os.environ.get("WW3DS_SETUP_TEST"):  # the tests drive it without a window
        Path(os.environ["WW3DS_SETUP_TEST"]).write_text(server.url, encoding="utf-8")
        while not server.closing:
            time.sleep(0.2)
        server.job.stop()
    elif not show_window(server):
        message("Your browser could not keep Setup's window open.\n\nPress OK to go on in a plain text window instead. It does the same work.", 0x40)
        text_window()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
