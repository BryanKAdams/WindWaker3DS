#!/usr/bin/env python3
"""Tests for the Setup window:  py installer/test_setup.py"""
from __future__ import annotations

import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import time
import threading
import unittest
from unittest import mock
import urllib.error
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ww3ds_setup as setup  # noqa: E402


def disc(game=b"GZLE01", revision=0) -> bytes:
    head = bytearray(0x300)
    head[0:6], head[7] = game, revision
    struct.pack_into(">I", head, 0x1C, setup.GC_MAGIC)
    return bytes(head)


class Discs(unittest.TestCase):
    def check(self, data: bytes) -> dict:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.iso"
            path.write_bytes(data)
            return setup.inspect_iso(str(path))

    def test_wrong_files_are_explained(self) -> None:
        for data, title, advice in ((b"RVZ\x01" + bytes(99), "RVZ", "Dolphin"), (b"PK\x03\x04" + bytes(64), "archive", "Extract"),
                                    (disc(b"GZLP01"), "European", "USA"), (disc(b"GZLJ01"), "Japanese", "USA"),
                                    (disc(b"GALE01"), "another game", "Wind Waker"), (disc(revision=1), "later release", "first USA"),
                                    (disc(), "not complete", "full copy"), (bytes(64), "Not a GameCube", "plain .iso")):
            result = self.check(data)
            self.assertFalse(result["ok"])
            self.assertIn(title, result["title"])
            self.assertIn(advice, result["detail"])


    def test_only_the_exact_size_is_right(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.iso"
            for extra, title in ((-1, "not complete"), (0, "right disc"), (1, "too big"), (32768, "too big")):
                with path.open("wb") as out:
                    subprocess.run(["fsutil", "sparse", "setflag", str(path)], capture_output=True)  # no real space is used
                    out.write(disc())
                    out.truncate(setup.GC_ISO_SIZE + extra)
                result = setup.inspect_iso(str(path))
                self.assertIn(title, result["title"])
                self.assertEqual(result["ok"], extra == 0)


class Progress(unittest.TestCase):
    def test_goes_up_to_the_end(self) -> None:
        percent, stage, seen = 0, "", []
        for line in ("[1/6] Checking your disc image: x", "      600/1321 archives", "[5/6] Converting 1897 models...",
                     "Making the animated HOME Menu banner from your disc...", "Checking the card: 100%", "Copying to E:\\: 50%", "Copied and checked."):
            percent, stage = setup.progress_of(line, percent, stage)
            seen.append(percent)
        self.assertEqual(seen, sorted(seen))
        self.assertEqual((seen[4], seen[5], percent), (35, 67, 99))


class HeldBack(unittest.TestCase):
    """A helper program that antivirus holds must be named, never leave Setup standing still without a word."""

    def test_helper_counts_move_the_bar(self) -> None:
        percent, stage = setup.progress_of("HELPERS 1", 5, "x")
        self.assertEqual(percent, 5)  # the first one runs while the disc is still being read
        seen = [setup.progress_of(f"HELPERS {n}", 13, "x")[0] for n in (10, 64, 127, 1000, 2024, 5000)]
        self.assertEqual((seen, seen[0], seen[2], seen[-1]), (sorted(seen), 13, 16, 22))

    def test_window_shows_and_clears_the_notice(self) -> None:
        job, seen = setup.Job(), []
        code = "import time\nfor t in ('WAITING \"held\"', 'WAITING \"\"'):\n print(t, flush=True); time.sleep(1)"
        worker = threading.Thread(target=job.work, args=([sys.executable, "-c", code],))
        worker.start()
        while worker.is_alive():
            seen.append(job.snapshot()["notice"])
            time.sleep(0.05)
        self.assertIn("held", seen)
        self.assertEqual((job.state["notice"], job.state["ok"], job.state["log"]), ("", True, []))


class LocalPage(unittest.TestCase):
    def test_only_answers_its_own_window(self) -> None:
        server = setup.Server()
        self.addCleanup(server.shutdown)
        base = f"http://{server.address}"
        self.assertIn(b"Wind Waker", urllib.request.urlopen(server.url, timeout=5).read())
        ask = lambda headers: urllib.request.urlopen(urllib.request.Request(base + "/status", b"{}", headers), timeout=5)  # noqa: E731
        self.assertFalse(json.loads(ask({"X-Setup": server.token}).read())["running"])
        for path, headers in (("/status", {}), ("/status", {"X-Setup": server.token, "Host": "other.example"})):
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(urllib.request.Request(base + path, b"{}", headers), timeout=5)
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(base + "/../ww3ds_setup.py", timeout=5)


class Window(unittest.TestCase):
    """A browser that starts, and shows nothing or dies, must never end Setup without a word."""

    def setUp(self) -> None:
        self.server, self.notes = setup.Server(), []
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        patch = mock.patch.object(setup, "note", self.notes.append)
        patch.start()
        self.addCleanup(patch.stop)

    def ask(self, path: str) -> None:
        urllib.request.urlopen(urllib.request.Request(f"http://{self.server.address}/{path}", b"{}", {"X-Setup": self.server.token}), timeout=5).close()

    def browser(self, seconds: float, shows: bool = True):
        """A stand-in browser that lives this long."""
        def start():
            process = subprocess.Popen([sys.executable, "-c", f"import time; time.sleep({seconds})"])
            self.addCleanup(process.wait)
            shows and self.ask("status")
            return process
        return start

    def closed_by_player(self):
        self.ask("status")
        self.ask("closing")

    def show(self, *ways) -> bool:
        with mock.patch.object(setup, "windows", lambda *_: [(str(n), way) for n, way in enumerate(ways)]):
            return setup.show_window(self.server, 3, 0.5)

    def test_browser_that_dies_is_replaced(self) -> None:
        self.assertTrue(self.show(self.browser(1), self.closed_by_player))
        self.assertIn("ended by itself", self.notes[1])
        self.assertEqual(self.notes[-1], "the window was closed")

    def test_browser_that_shows_nothing_is_replaced(self) -> None:
        self.assertTrue(self.show(self.browser(0, False), self.closed_by_player))

    def test_no_browser_is_reported(self) -> None:
        self.assertFalse(self.show(self.browser(0, False), self.browser(1)))

    def test_text_window_is_offered(self) -> None:
        with mock.patch.object(setup, "show_window", lambda _: False), mock.patch.object(setup, "message") as said, \
                mock.patch.object(setup, "text_window") as text:
            self.assertEqual(setup.run(), 0)
        said.assert_called_once()
        text.assert_called_once()

    def test_profile_is_open_to_a_normal_browser(self) -> None:
        profiles = []
        with mock.patch.object(setup, "find_browsers", lambda: ["x"]), mock.patch.object(setup.subprocess, "Popen"):
            next(iter(setup.windows(self.server, profiles)))[1]()
        rights = subprocess.run(["icacls", profiles[0]], capture_output=True, text=True).stdout
        Path(profiles[0]).rmdir()
        self.assertIn("(I)", rights)  # inherited from the player's own Temp folder
        self.assertNotIn("OWNER RIGHTS", rights)


if __name__ == "__main__":
    unittest.main()
