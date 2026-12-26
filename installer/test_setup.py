#!/usr/bin/env python3
"""Tests for the Setup window:  py installer/test_setup.py"""
from __future__ import annotations

import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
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


class Progress(unittest.TestCase):
    def test_goes_up_to_the_end(self) -> None:
        percent, stage, seen = 0, "", []
        for line in ("[1/6] Checking your disc image: x", "      600/1321 archives", "[5/6] Converting 1897 models...",
                     "Making the animated HOME Menu banner from your disc...", "Checking the card: 100%", "Copying to E:\\: 50%", "Copied and checked."):
            percent, stage = setup.progress_of(line, percent, stage)
            seen.append(percent)
        self.assertEqual(seen, sorted(seen))
        self.assertEqual((seen[4], seen[5], percent), (35, 67, 99))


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
    """A browser that starts and shows nothing must never end Setup without a word."""

    def setUp(self) -> None:
        self.server, self.said, self.opened = setup.Server(), [], []
        self.addCleanup(self.server.shutdown)
        for name, value in (("message", lambda text, *_: self.said.append(text)), ("note", lambda *_: None),
                            ("find_browsers", lambda: [str(Path(setup.os.environ["WINDIR"]) / "System32/where.exe")])):  # exits at once
            patch = mock.patch.object(setup, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def visit(self, url: str) -> None:
        self.opened.append(url)
        urllib.request.urlopen(urllib.request.Request(f"http://{self.server.address}/status", b"{}", {"X-Setup": self.server.token}), timeout=5)

    def test_next_browser_is_used(self) -> None:
        profiles = []
        with mock.patch.object(setup.webbrowser, "open", self.visit):
            self.assertIsNone(setup.open_page(self.server, profiles, 2, 0.5))
        self.assertEqual((self.opened, self.said), ([self.server.url], []))
        for profile in profiles:
            Path(profile).rmdir()

    def test_no_browser_is_explained(self) -> None:
        profiles, real, waits = [], setup.answered, []

        def answered(server, process, wait, after_exit):
            waits.append(wait)
            return real(server, process, min(wait, 0.5), 0.2)
        with mock.patch.object(setup.webbrowser, "open", lambda url: False), mock.patch.object(setup, "answered", answered):
            with self.assertRaises(SystemExit) as ended:
                setup.open_page(self.server, profiles)
        self.assertEqual((ended.exception.code, waits[-1]), (0, 600))
        self.assertIn(self.server.url, self.said[0])
        self.assertIn("report", self.said[1])
        for profile in profiles:
            Path(profile).rmdir()

    def test_profile_is_open_to_a_normal_browser(self) -> None:
        profiles = []
        with mock.patch.object(setup.webbrowser, "open", self.visit):
            setup.open_page(self.server, profiles, 2, 0.5)
        rights = subprocess.run(["icacls", profiles[0]], capture_output=True, text=True).stdout
        Path(profiles[0]).rmdir()
        self.assertIn("(I)", rights)  # inherited from the player's own Temp folder
        self.assertNotIn("OWNER RIGHTS", rights)


if __name__ == "__main__":
    unittest.main()
