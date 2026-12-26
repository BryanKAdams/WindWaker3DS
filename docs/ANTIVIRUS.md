# Antivirus warnings in Wind Waker 3DS Setup

**If your antivirus blocks a file, stop Setup and leave the file in quarantine.** Keep protection on. Don't add an exception for the Setup folder, even if an older Setup message suggests it.

Already playing and updating to [v1.0.3](https://github.com/BryanKAdams/WindWaker3DS/releases/tag/v1.0.3)? If the game files are already on your SD card, install `WindWaker3DS.cia` from that release over your current version using FBI. You can skip Windows Setup.

## What we found

Setup uses six small Windows programs to convert textures, models and other data from your disc for the 3DS. The texture converter, `texture_cook.dll`, drew the most warnings. Several scanners gave it the same detection name, which also appeared on the ZIP containing it.

We rebuilt all six converters from the source files saved for the release. **Every rebuilt converter matched the published copy byte for byte.** We also checked the release ZIPs from 1.0.0 through 1.0.3. All four contain the same six converter files.

We think these may be false positives, meaning antivirus software may have mistaken legitimate files for malware. The rebuild helps rule out changes after compilation. It can't prove that the software is safe, and we don't know exactly what triggered each alert.

## What the warnings mean

- **Windows says the app is unrecognized.** Setup is unsigned. [Microsoft SmartScreen](https://learn.microsoft.com/en-us/microsoft-365/security/defender/developer-faq) may show a reputation warning when it has little information about a program.
- **Antivirus names a threat or quarantines a file.** Take that alert seriously, even if you see a matching file name below. Leave the file blocked and [report the warning](#report-a-warning).
- **Setup pauses at 13%.** A delay alone doesn't tell us what happened. Check your antivirus history for a blocked file. Version 1.0.3 can show which program it's waiting for.

## Check your download on Windows

1. Get `SHA256SUMS.txt` from the [same release](https://github.com/BryanKAdams/WindWaker3DS/releases) as your Setup ZIP.
2. Open the folder containing the ZIP in File Explorer. Click the address bar, type `powershell` and press **Enter**.
3. Run this [checksum command](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash). It reads the ZIP without opening Setup.

   ```powershell
   (Get-FileHash -Algorithm SHA256 -LiteralPath '.\WindWaker3DS-Setup.zip').Hash
   ```

4. Compare all 64 characters with the line for the ZIP in `SHA256SUMS.txt`. Uppercase and lowercase letters mean the same thing. If they differ, don't run the file.

For **v1.0.3 only**, the expected ZIP checksum is

```text
81f770e2ffdef2071ae133c93835c55e039c409865a544fa802347f1b176cf9e
```

A match confirms you have the published ZIP. Keep any antivirus block in place even if the checksum matches.

## VirusTotal results for v1.0.3

We checked these reports on **December 26, 2026**. [VirusTotal collects results from separate antivirus vendors](https://docs.virustotal.com/docs/false-positive). Each link opens the report for the exact file we checked. Results may change as vendors update their scanners.

| File | What it does | Scanners that flagged it |
|---|---|---|
| [WindWaker3DS-Setup.zip](https://www.virustotal.com/gui/file/81f770e2ffdef2071ae133c93835c55e039c409865a544fa802347f1b176cf9e) | Contains Setup and the converters | 5 of 49 |
| [WindWaker3DS-Setup.exe](https://www.virustotal.com/gui/file/5cf65bb02ac932307b19591ec08167b245c4aa1014a872fc657b65b5348a17ea) | Opens Setup | 0 |
| [texture_cook.dll](https://www.virustotal.com/gui/file/8bb28506be885cff8158055e3806ed1d2389d78b723274642e58c809b9d86f8e) | Converts textures | 9 of 70 |
| [dmap-cook.exe](https://www.virustotal.com/gui/file/6fe4b0379cccc6b57add7eacc446a54acb3b96fa3b2127d21bd3dfa4371423f5) | Converts dungeon maps | 2 of 68 |
| [gc2pica-cook.exe](https://www.virustotal.com/gui/file/945b3934f4e0a5a92636433e8008d114d3da778cd668a97200c2d77bb7b9345a) | Converts scenes and models | 1 of 69 |
| [warp-cook.exe](https://www.virustotal.com/gui/file/1383d1e467027f1871d7eff13c797d40ab582155164668e28c14ac9759508284) | Converts the boat's wake effect | 1 of 70 |
| [model_cook.dll](https://www.virustotal.com/gui/file/1735a964f92c8fb716cbd4cc0ba2dd73bff9152798028ae188f3b119023cdddd) | Converts models | 0 |
| [gc2pica-cook-scene.exe](https://www.virustotal.com/gui/file/d8cbb34d3f7adb21680b463612a648a20eb8e8a2f4c377ec84f3c77059a24939) | Converts scenes | 0 |

There was no report available for the separate v1.0.3 game file, `WindWaker3DS.cia`. The ZIP and its contents are scanned separately, so their counts can differ.

<details>
<summary>More detail about the texture converter</summary>

Six scanners reported `Gen:Variant.Midie.194779` on the texture converter. Microsoft reported `Trojan:Win32/Wacatac.B!ml` on the texture, dungeon map and scene/model converters.

We checked the texture converter's source and traced a debugger check in the compiled file to Microsoft's standard error-reporting code. We found no code in the project's texture converter that connects to the internet or starts other programs. These findings apply to that converter alone.

</details>

## Report a warning

[Report a problem on GitHub](https://github.com/BryanKAdams/WindWaker3DS/issues/new/choose) with the Setup version, file name, antivirus product and exact warning. If you include a screenshot, hide your Windows username and any personal information. Please leave out your disc image, converted game files and saves.

[Back to installation](../README.md#install)
