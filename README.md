<div align="center">

<img src="docs/images/ww3ds-banner-spin.gif" alt="The game's HOME Menu banner: a turning Outset Island" width="380" />

# The Legend of Zelda: The Wind Waker 3DS

**The Wind Waker, running natively on the New Nintendo 3DS.**<br>
Not an emulator. You bring your own disc; Setup does the rest.

[![Console: New 3DS / New 2DS XL](https://img.shields.io/badge/console-New%203DS%20%7C%20New%203DS%20XL%20%7C%20New%202DS%20XL-0A84FF?style=for-the-badge)](#what-you-need)
[![Setup: Windows 10 / 11](https://img.shields.io/badge/setup-Windows%2010%20%7C%2011-5865F2?style=for-the-badge)](#install)
[![Bring your own disc](https://img.shields.io/badge/game%20data-Bring%20your%20own%20disc-FF453A?style=for-the-badge)](#what-you-need)
[![Discord](https://img.shields.io/badge/Discord-Join-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/WD84X5wzyX)

[**⬇ Download**](https://github.com/BryanKAdams/WindWaker3DS/releases) &nbsp;·&nbsp;
[Install](#install) &nbsp;·&nbsp;
[Full guide](docs/GUIDE.md) &nbsp;·&nbsp;
[Help](docs/GUIDE.md#something-wrong) &nbsp;·&nbsp;
[What's new](CHANGELOG.md)

<img src="docs/images/both-screens.png" width="420" alt="Link and Aryll on the Outset Island lookout, with the island map on the bottom screen">

</div>

> [!IMPORTANT]
> **You need your own USA GameCube disc of the game.** No game files are included here or in any download, and we can't help you find them.

## Highlights

- **About 30 frames per second** in most places, measured on a real New 3DS XL. [See the numbers](#speed).
- **True widescreen.** The picture fills the 3DS's 5:3 top screen and shows more of the world, instead of being stretched.
- **Two screens.** Map, items, gear, the Wind Waker and settings live on the bottom screen. Drag items onto X, Y and R.
- **New 3DS controls.** C-Stick camera, ZL to target, ZR to guard, optional gyro aiming. Every button can be changed.
- **Drawn for this console.** Setup converts the models and textures on your PC, so the 3DS's graphics chip can draw them directly.
- **A HOME Menu banner made from your own disc,** with a turning Outset Island.

## What you need

| | |
|---|---|
| **Console** | **New** 3DS, **New** 3DS XL or **New** 2DS XL with [Luma3DS and FBI](https://3ds.hacks.guide). The original 3DS and 2DS don't work. |
| **Game** | Your own USA GameCube disc of *The Wind Waker* (`GZLE01`, first release), as a plain `.iso` |
| **Computer** | Windows 10 or 11, 64-bit, once. About 3.5 GB free, besides your disc image. |
| **SD card** | About 2.8 GB free |

## Install

1. **Get Setup.** Download `WindWaker3DS-Setup.zip` from the [releases page](https://github.com/BryanKAdams/WindWaker3DS/releases),
   right-click it and choose **Extract All**.
2. **Run it.** Put your 3DS's SD card in the PC, open `WindWaker3DS-Setup.exe`, choose your disc image and press **Start**.
   No card reader? Setup can also send everything over Wi-Fi.
3. **Install it.** Put the card back in the 3DS and open **FBI → SD → cias → WindWaker3DS-with-banner.cia → Install**.

Start **Wind Waker 3DS** from the HOME Menu.

<p align="center"><img src="docs/images/setup.png" width="560" alt="The Setup window: choose your disc image, choose where the game should go, press Start"></p>

> [!NOTE]
> Windows may say it protected your PC, because the program isn't signed. Choose **More info → Run anyway**.
>
> Some antivirus programs may also warn about the converters inside Setup.
> [On VirusTotal](https://www.virustotal.com/gui/file/c53872cf7b25a02a576d4d4568d51e94baf66c6526a01c23060e1a4ec12e3ffb), about 10 of 65
> scanners flag version 1.0.0. We checked the flagged files against our own source, found nothing added, and believe these are false alarms.
> Only download Setup from this page. You can check your copy against `SHA256SUMS.txt` in the release.

Setup's window doesn't stay open? Drag your `.iso` file onto `WindWaker3DS-Setup.exe`: it then works in a text window and needs no browser.

Is your disc image an `.rvz`, `.wia`, `.gcz` or `.ciso`? [Convert it in Dolphin first](docs/GUIDE.md#your-disc-image).

## Speed

Measured on a real New 3DS XL at Standard picture quality (400 × 240) with real shadows **off**, about 20 seconds per place. The game
starts with shadows on, which we haven't timed, so it may run a little slower until you turn them off:

| Place | Average | Slowest 5% of frames |
|---|---|---|
| Outset Island | 29.9 fps | 27.3 fps |
| The forest on Outset | 29.9 fps | 24.4 fps |
| Dragon Roost Island | 29.6 fps | 21.9 fps |
| Forbidden Woods | 29.9 fps | 27.4 fps |
| Tower of the Gods | 29.9 fps | 26.8 fps |
| **All 14 places we time** | **29.9 fps** | **26.0 fps** |

Some places are slower. The slowest we have measured is the second fight with Gohma, inside Ganon's Tower, at about 26 fps.
You can also notice a short pause when a new area loads.

**Known problem:** late in the game, a hall in Helmaroc King's tower can turn bright orange. We plan to fix it in a later update.

## Good to know

- **The 3D slider is experimental.** Raising it froze earlier test versions. It didn't happen in our latest tests, but if you want to be
  safe, leave it down.
- **Saves** are in `/3ds/ww-touch/saves` on the SD card. Setup and updates leave them alone. Copy that folder now and then.
- **Don't share your converted files or your `WindWaker3DS-with-banner.cia`.** They hold data from your disc. Share this page instead.

Controls, settings, updates, backups and every error message are in the **[full guide](docs/GUIDE.md)**.

## Help and community

Look in [Something wrong?](docs/GUIDE.md#something-wrong) first. You can also ask on [Discord](https://discord.gg/WD84X5wzyX) or
[report a problem](https://github.com/BryanKAdams/WindWaker3DS/issues/new/choose).

## About

This page holds the releases, the guide and the bug reports. The game's source code is private; the "Source code" links GitHub adds to
a release contain only this page.

Thanks to [zeldaret/tww](https://github.com/zeldaret/tww), [SwitchWaker](https://github.com/centollOS/SwitchWaker),
[Aurora](https://github.com/encounter/aurora), [devkitPro](https://devkitpro.org) and the other projects in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). [License](LICENSE.md).

<sub>The Legend of Zelda and The Wind Waker belong to Nintendo. This is an unofficial fan project, not affiliated with or endorsed by
Nintendo. The picture of the two screens was taken in an emulator with an earlier test version.</sub>
