# Wind Waker 3DS: the full guide

**Contents:** [Before you start](#before-you-start) · [Your disc image](#your-disc-image) · [Run Setup](#run-setup) ·
[Install on the 3DS](#install-on-the-3ds) · [First start](#first-start) · [Controls](#controls) · [The bottom screen](#the-bottom-screen) ·
[Settings](#settings) · [Speed](#speed) · [Saves](#saves) · [Update](#update) · [Uninstall](#uninstall) ·
[Something wrong?](#something-wrong) · [Questions](#questions) · [Report a problem](#report-a-problem)

## Before you start

**Which 3DS?** Look for the small **C-Stick** above the A, B, X and Y buttons. If it's there, you have a New model and the game can run.
The original 3DS, 3DS XL and 2DS are too slow and don't have enough memory. The game won't start on them.

**Custom firmware.** You need Luma3DS, and FBI to install the game. [3ds.hacks.guide](https://3ds.hacks.guide) explains both from
the start. If you already have a HOME Menu full of homebrew, you're ready.

**Space.** About 2.8 GB on the SD card, and about 3.5 GB on your PC while Setup works, besides the disc image itself.

## Your disc image

You need the **USA** GameCube version, first release: game ID `GZLE01`, revision 0.

- **From your disc:** a Wii with the Homebrew Channel can copy your disc with CleanRip.
- **You have an `.rvz`, `.gcz`, `.wia` or `.ciso`:** open Dolphin, right-click the game, choose **Convert File**, pick **ISO** and convert.
- **Not sure which version you have?** In Dolphin, right-click the game, then **Properties → Info**.

European, Japanese and Wii U (HD) versions don't work. Setup checks this first and tells you.

## Run Setup

1. Download `WindWaker3DS-Setup.zip` from the [releases page](https://github.com/BryanKAdams/WindWaker3DS/releases).
2. Right-click it, choose **Extract All**, and open the new folder. Setup can't run from inside the zip.
3. Turn the 3DS off and put its SD card in the PC.
4. Open `WindWaker3DS-Setup.exe`. If Windows says it protected your PC, choose **More info → Run anyway**: the program isn't signed.
5. Choose your disc image. If it's in Downloads, Documents or on the Desktop, Setup may find it by itself.
6. Choose where the game should go. Your SD card shows up by itself when you put it in the PC.
7. Press **Start**.

Setup converts the game's models and textures into the 3DS's own formats. That took under a minute on our test PC. Copying to the
card takes longer, several minutes on a slow card reader. Every file is then read back from the card to make sure it arrived whole.

**Stopped halfway?** Run it again. It skips what is already done, and repairs files that are missing or damaged.

**No card reader?** There are two ways:

- **Over Wi-Fi:** open [ftpd](https://github.com/mtheall/ftpd) on the 3DS and keep it open. In Setup choose **Over Wi-Fi**, type the address
  ftpd shows and press **Connect**. It sends 2.6 GB, which can take an hour or more, so keep the 3DS plugged in.
- **A folder on this PC:** Setup makes a folder called `copy-to-sd-card`. Copy what's inside to the top level of the card.

<details>
<summary><b>What Setup puts on the card</b></summary>

```text
SD card
├─ cias
│  ├─ WindWaker3DS-with-banner.cia   the game, with an animated HOME Menu banner made from your disc
│  └─ WindWaker3DS.cia               the same game with a plain banner
└─ 3ds
   ├─ windwaker
   │  ├─ game.iso                    your disc image, which the game reads while you play
   │  └─ registered-models/          models converted from your disc
   └─ ww-touch                       more models, textures and menu art
```

Setup doesn't touch your saves or anything else on the card. You can delete the two `.cia` files after installing. Keep the rest.
</details>

<details>
<summary><b>For people who like command lines</b></summary>

```text
WindWaker3DS-Setup.exe "D:\games\wind waker.iso" --card E:\
WindWaker3DS-Setup.exe "D:\games\wind waker.iso" --folder D:\out
WindWaker3DS-Setup.exe "D:\games\wind waker.iso" --wifi 192.168.1.50:5000
```

`setup-log.txt`, next to the program, has everything from the last run.
</details>

## Install on the 3DS

1. Put the card back and turn the 3DS on.
2. Open **FBI → SD → cias**.
3. Choose **WindWaker3DS-with-banner.cia**, then **Install CIA**.

If that file is missing or doesn't install, use **WindWaker3DS.cia**. The game is the same.

## First start

The first start takes longer than later ones, because the game prepares a cache on the card.

**No sound, or it sounds wrong?** The game brings its own sound firmware, so you normally don't have to do anything. If you do have a
problem, let the game use your console's own copy: press **L + Down + SELECT** to open Luma's menu, choose
**Miscellaneous options → Dump DSP firmware**, then restart the game. You only do this once.

## Controls

| 3DS | In the game |
|---|---|
| Circle Pad | Move |
| C-Stick | Camera |
| **ZL** | Target |
| **ZR** | Guard, crouch |
| A, B | Action, sword |
| X, Y, R | Your three items |
| **L** | Map and items on the bottom screen |
| START | Pause |
| SELECT + Up | Frame-rate display: off, number, graph |
| SELECT + Y | Quick settings during play (X saves) |

On the original pad, R is the GameCube's Z button. Change any button in **Settings → Controls → Button layout**. **Button defaults** puts them all back.

## The bottom screen

- **Map:** double-tap to zoom, drag to look around, tap the compass to come back to Link.
- **Items:** drag an item onto X, Y or R.
- **Gear** shows your equipment. The baton gets its own tab once you have it.
- **The cog** opens Settings.

## Settings

| Page | Setting | What it does |
|---|---|---|
| Theme | Theme | Classic, Leaf Menu, Open Sea or Story Chart |
| | Layout | Standard, or Sidebars with the buttons around the panel |
| | Christmas mode | Off at first |
| Display | Aspect ratio | 5:3 fills the screen. 4:3 is the original shape, with bars at the sides |
| | Picture quality | **Standard** 400 × 240 · **Wide** 800 × 240 · **Wide + Smooth** adds smoother edges |
| | Shadows | **Off** (fastest), **Circles**, **Link only** or **Everyone** for real shadows. **Everyone** at first |
| | FPS display | Off, a number, or a graph |
| Controls | Touch camera | Drag on empty space to turn the camera |
| | Gyro aiming | Tilt the 3DS to aim the bow, hookshot, boomerang and telescope |
| | Button layout | Change any button |
| More | Frame limit | 30 is the game's own rate. Auto lets it run as fast as it can |
| | Faster sailing | The boat moves faster. On at first |
| | Dialogue | Text speed, and holding B to skip text |

Tap **Save** to keep a change, or **Back** to drop it. The first start uses Standard quality, which is the fastest.

## Speed

The game aims for 30 frames per second. When a scene is too heavy it draws fewer pictures, but the game itself keeps its normal speed.
Most places run at about 30 on a real New 3DS XL, with short dips.
The slowest place we have measured is the second fight with Gohma, inside Ganon's Tower, at about 26. The [table on the front page](../README.md#speed)
has more numbers. **Wide** (800 × 240) also held about 30 in five of the six places we timed, but a hall in Helmaroc King's tower ran at 24.

If it feels slow:

1. Set **Picture quality** to **Standard**.
2. Set **Shadows** to **Off** or **Circles**.
3. Turn the **FPS display** off.

## Saves

Your saves are in `/3ds/ww-touch/saves` on the SD card. Updates and Setup leave them alone.

**Back up:** copy that folder to your PC. **Restore:** copy it back with the game closed.

**Move to or from Dolphin:** the files are ordinary GameCube `.gci` saves, the kind Dolphin keeps in a GCI folder. Back up both sides first.

## Update

1. Download the new `WindWaker3DS-Setup.zip` and run it with your card, as before. It copies only what changed.
2. Install the new CIA with FBI, over the old one. Your saves stay.

If the release notes say **"CIA only"**, you can skip Setup and install the new `WindWaker3DS.cia`. That gives you the plain banner.

## Uninstall

1. On the 3DS: **System Settings → Data Management → Nintendo 3DS → Software**, choose Wind Waker 3DS and delete it.
2. On the card, delete `/3ds/windwaker` and `/3ds/ww-touch`. **Your saves are inside `ww-touch`,** so copy `saves` first if you want them.

## Something wrong?

### In Setup

| Message | What to do |
|---|---|
| "The setup-files folder is missing or incomplete" | You opened it inside the zip. Right-click the zip, **Extract All**, and start it from the new folder. |
| "This is the European disc", "Japanese disc", "another game" or "a later release" | You need the first USA release: `GZLE01`, revision 0. |
| "This is a compressed … file" | Convert it with Dolphin. See [Your disc image](#your-disc-image). |
| "This disc image is not complete" | It was shortened, or copying stopped early. Copy your disc again. |
| "Waiting for your card" | Check that the card has a `Nintendo 3DS` folder. Use the card once in the 3DS if it's new. |
| "The 3DS didn't answer" | Keep ftpd open on the 3DS, check the address, and check that the PC and the 3DS are on the same network. |
| "needs … GB free" | Free some space on the drive it names. |
| "The copy stopped" | Check the card's lock switch and the reader, then run Setup again. It continues. |
| "came back damaged from the card" | Try another card reader and run Setup again. If it keeps happening, the card may be failing: back it up and replace it. |
| "files are not what this version of the game needs" | The disc image is damaged or modified. Use a clean copy. |
| "The animated banner could not be made" | Nothing to worry about. Install `WindWaker3DS.cia`. |

### On the 3DS

| What you see | What to do |
|---|---|
| "Prepare the matching files on the PC and copy them to the SD card" | Files are missing, or from another version. Run Setup again with the same card. |
| FBI can't install the CIA | Check the free space, then try `WindWaker3DS.cia`. |
| "The game has stopped responding." | The game froze and saved a report on the SD card. If the picture doesn't come back, hold POWER to turn the 3DS off, then [report it](#report-a-problem). |
| The 3D slider does nothing | The game stopped last time while 3D was on, so it keeps 3D off. Move the slider all the way down once, then up again. |
| Crashes or strange pictures | Run Setup again, which checks every file. If it stays, [report it](#report-a-problem). |
| No sound | See [First start](#first-start). |
| Slow | See [Speed](#speed). |

## Questions

**Why do I need a PC?** The 3DS is too slow to convert the models and textures while you play. Doing it ahead of time is a big part of
what makes the game run well.

**Is this an emulator?** No. The game's own code is built for the 3DS's processor. That's also why only one disc version works.

**Can I share the converted files?** No. They're made from your disc and hold Nintendo's game data. That includes
`WindWaker3DS-with-banner.cia`. Share the link to this page instead.

**Should I use the 3D slider?** 3D is experimental. Raising the slider froze earlier test versions. It didn't happen in our latest tests, but
leave it down if you want to be safe.

**Mac or Linux?** Not yet. A Windows virtual machine should work, but we haven't tried it.

**Does it go online?** Setup and the game don't send your files or saves anywhere.

## Report a problem

[Open a report](https://github.com/BryanKAdams/WindWaker3DS/issues/new/choose) with:

- your console model and the version you installed
- where you were in the game, and what you did just before
- your picture quality setting, and whether the 3D slider was up
- `setup-log.txt` for a Setup problem, or the newest `crash-….txt` (a crash) or `freeze-….txt` (a freeze) from `/3ds/ww-touch` on the SD card

Don't attach your disc image, converted files or `WindWaker3DS-with-banner.cia`. They hold game data.
