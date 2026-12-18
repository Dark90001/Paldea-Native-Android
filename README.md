# Paldea Native

[![Latest release](https://img.shields.io/github/v/release/simipoB/Paldea-Native-Android?label=release)](https://github.com/simipoB/Paldea-Native-Android/releases/latest) [![Downloads](https://img.shields.io/github/downloads/simipoB/Paldea-Native-Android/total)](https://github.com/simipoB/Paldea-Native-Android/releases) [![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue)](LICENSE) [![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-support-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/simipob)

**Pokémon Scarlet and Violet (Switch, update 4.0.0) running natively on Android.** This is not emulation. The game's own ARM64 code runs on the phone, and its graphics are drawn by a native Vulkan renderer. Paldea Native is built on the [Galar Native](https://github.com/simipoB/Galar-Native-Android) engine.

> [!CAUTION]
> **This project is discontinued.** 1.1.13 (December 18, 2026) is the last release: there will be no more updates or fixes. The app, its releases and the code stay available as they are. Thank you for playing and for every report.

> [!NOTE]
> **Version 1.1** is current: [download it](https://github.com/simipoB/Paldea-Native-Android/releases/latest). It adds a new native Vulkan renderer. On a Galaxy S25+ (Snapdragon 8 Elite, Adreno 830), Scarlet and Violet hold a locked 30 fps in the field, in battles and in cutscenes. Other phones may behave differently: see [Compatibility](#compatibility).

> [!IMPORTANT]
> **No game files, code, shaders or keys are included.** You need your own dump of the game (base game + update 4.0.0) and the `prod.keys` from your own Switch.

**Contents:** [Get started](#get-started) · [What's new in 1.1](#whats-new-in-11) · [Playing](#playing) · [Settings](#settings-) · [Local play](#local-play) · [Mods and cheats](#mods-and-cheats) · [Compatibility](#compatibility) · [Known problems](#known-problems) · [Reporting a problem](#reporting-a-problem) · [Support the project](#support-the-project) · [Building](#building) · [How it works](#how-it-works) · [License](#license)

## Get started

**You need:**

- Android 12 or later, a 64-bit (arm64) phone, and Vulkan 1.0 or later.
- About 11 GB of free space for each game: 9.3 GB of game data plus 0.85 GB of compressed, translated shaders.
- 8 GB of RAM or more; 12 GB is recommended. Scarlet and Violet are heavier than Sword and Shield, so **Auto** picks settings one step lower for them.

**Steps:**

1. Install the newest `PaldeaNative-v<version>.apk` (for example `PaldeaNative-v1.1.12.apk`) from [Releases](https://github.com/simipoB/Paldea-Native-Android/releases/latest).
2. Open the app and tap **Choose game files**. Pick the base game, the 4.0.0 update and any DLC (`.nsp` or `.xci`). You can pick them all at once. Compressed files (`.nsz`, `.xcz`) must be decompressed first. A dump in one `.nup` file (from a Switch 2 console) works too: choose it alone, no keys needed. That includes **Pokémon Scarlet, Switch 2 Edition** (experimental, locked 30 fps).
3. Tap **Choose keys** and pick your `prod.keys` (add `title.keys` if your dump needs it). Your keys stay in the app's private storage and are never uploaded.
4. Tap **Set up the game**. Setup detects Scarlet or Violet from your files. When it finishes, the game starts.

One app runs both Scarlet and Violet. Each game has its own setup, saves, settings and mods, and its own home-screen shortcut.

**Updating:** install the new APK over the old one. Your setup and saves are kept, including from 1.0 and 1.01. The app can also update itself: ☰ → About → Updates finds new full releases here and installs them after you confirm. To turn the check off, use **Look for updates when the app starts**.

**Official builds** are signed with this key, the same one Galar Native and Arceus Native use:
`SHA-256: a5f49b44b6181758d82504f3beb0851c92093f454c792b49688728130673a070`
Any other build shows "Unofficial build". The in-app updater only installs builds signed with this key.

## What's new in 1.1

- **New native Vulkan renderer**, on by default. It's faster and smoother on most phones. The older engine is still included for troubleshooting (see [Known problems](#known-problems)).
- **Locked 30 fps** in the field on our test phone. Automatic resolution and a heat guard keep it steady, and the 3D render scale slider works.
- **Fixed** a freeze of the 3D view and dark fringes around some objects.
- **Faster starts:** shaders are kept on disk after they are first built, so later starts are faster and have less stutter.
- **Smoother frame pacing**, graphics settings picked for your phone, and movement that keeps step with the frame rate.
- **The game keeps running when you switch away**, and draws correctly when you come back or rotate the screen.
- **Better support for Mali, Xclipse and PowerVR GPUs.** If the GPU stops responding, the crash message now says so and offers to send a report.
- Frame generation is off in this release.

Each version's full notes are on the [releases page](https://github.com/simipoB/Paldea-Native-Android/releases).

## Playing

- **Touch:** on-screen controls, with **☰** (the settings menu) next to −. Sticks can be fixed or floating.
- **Controllers:** connecting one hides the touch controls. Hold **−** and **+** together for 1 second to open ☰, or hold **−** for 3 seconds to remap buttons. Rumble works on controllers and on the phone.
- **Handhelds** (AYN Odin / Thor, Retroid Pocket, AYANEO, Anbernic, Logitech G Cloud and similar) are detected, and their built-in controls are used from the start.

## Settings (☰)

Settings marked "next start" are applied the next time the game starts. ☰ → System → **Restart the game** does that for you.

| Page | Setting | Choices |
| --- | --- | --- |
| Display | Picture | 16:9, Fill, 20:9 (for widescreen mods), Widescreen (the picture stretched to your screen; the wider camera is only in Sword / Shield and Legends: Arceus) |
| | Upscaling | Auto, Sharp, SGSR, FSR 1, Smooth |
| | Edge smoothing | Off, Light, Strong |
| | Steady picture | Off, On (spots that flicker every frame are held steady) |
| | Colour | Natural, Vibrant, Cinematic |
| | Performance overlay | Off, On (fps, temperature, GPU, memory, battery) |
| Performance | Graphics | Auto, High, Low, Adaptive |
| | Mode | Auto, Quality (docked: 1080p, full effects), Performance (handheld: 720p, lighter, cooler) |
| | 3D render scale | Auto, or a lower fixed scale. Text and menus stay sharp |
| | Frame rate | Auto (30), 30, 60 (up to 60 where the phone can), Dynamic (60 where the phone can, 30 where it can't). The game speed stays right; 60 and Dynamic are experimental |
| | Power | Balanced, Battery saver |
| | Textures | Auto, Full, Half |
| Controls | | Button layout, remapping, rumble, fixed or floating sticks, touch control size, opacity and position |
| Mods, Cheats, Saves | | See [Mods and cheats](#mods-and-cheats); save export / import |
| Online | Local play | Off, On, and online play in rooms on a room server (see [Local play](#local-play)) |
| System | | Graphics driver, language, Quit, Restart, debug report |
| About | | Version, official / unofficial build, Updates |

**Auto** rates your phone's CPU, GPU and memory and picks settings to match. While you play, it keeps the frame rate steady and the phone cool. The menu shows what Auto picked. Your own choices always take priority.

**Graphics driver** (☰ → System → Graphics driver): the phone's own driver is the default and the safest choice. A driver package is optional, for speed or for a drawing problem on your phone:

- **Adreno 6xx–8xx:** Mesa **Turnip** (often faster), or a newer Qualcomm driver package.
- **Mali:** Mesa **PanVK**, when Arm's own driver shows a white or black screen (usually slower).
- **Xclipse** (Exynos 2200 and newer): Mesa **RADV for Xclipse** (experimental), or a newer Samsung driver package.
- **PowerVR:** no packages exist yet; the phone's own driver only.

Choose the package's `.zip` in that menu; the app ships and downloads none. A package made for another GPU is refused. If a package does not load, fails the driver check, or closes the game twice while it starts, the app goes back to the phone's own driver by itself and the menu says why. Choosing the package again tries it again.

**Languages:** English, Español, Português, Français, 日本語, 한국어 (Korean), 简体中文 (Simplified Chinese), 繁體中文 (Traditional Chinese). Auto follows the phone.

## Local play

Link battles, trades, Tera Raid Battles and the Union Circle work as on a Switch, with:

- **Phones on the same Wi-Fi:** turn on ☰ → Online → **Local play** on each phone, then use the game's own local play menus. The phones find each other by themselves.
- **Friends anywhere, over a VPN (free, no server):** install a VPN app such as [Tailscale](https://tailscale.com) on each phone and sign in to the same network (the free plan is enough). In ☰ → Online → **Play with friends over a VPN**, enter your friend's address as the VPN app shows it (like `100.101.102.103`); they enter yours. Restart the game, then play as on the same Wi-Fi.
- **Players anywhere, online (free):** in ☰ → Online → **Online play**, enter a room server's address and restart the game once. Then **Find rooms** lists the open rooms for this game, or **Make a room** (with a password if you like) and give your friends its code. In a room, use the game's own local link options: the others in the room are the players nearby. Works on mobile data too. Anyone can host the server for free on Cloudflare in about 5 minutes ([how](dm/server/cloudflare/README.md)), or on a PC ([dm/server](dm/server/README.md)).

Good to know:

- Everyone needs the same game version, and the same app version (versions from 12-17 on use a new local play protocol and don't see older ones).
- Mods and cheats stay on in local play if you have them on: it's up to you. Play with the same mods as the others (or none): different game data can desync or crash a link battle, trade or raid.
- Local play uses Wi-Fi or the VPN, never mobile data on its own. Online play works on any connection.
- Anyone on the same Wi-Fi or VPN network can see your game's room, as a Switch nearby could; the game's own link codes and passwords decide who joins. A listed online room can be joined by anyone using the same server: give it a password, or make it **Code only**, to keep it to your friends. Play with people you know: their game sends data that yours reads.
- Nintendo's online services (online trades and battles, ranked play, Mystery Gift over the internet) are not available.
- How it works: [docs/LOCAL_PLAY.md](docs/LOCAL_PLAY.md).

## Mods and cheats

- **Mods:** import a mod `.zip` (`romfs/` file replacements, `exefs/*.pchtxt` patches for 4.0.0) and turn mods on or off in ☰ → Mods. **Order and notes** sets the load order (higher wins), warns when two mods replace the same files, and keeps each mod's readme. Shaders that a mod brings are translated before the game starts (a short wait, once). If the game crashes with mods on, they are turned off at the next start.
- **Mods with their own code** (`exefs/subsdk0`–`subsdk9`, made with exlaunch), such as **Pokémon Compass**: import them like any other mod. The app prepares their code for your phone once before the game starts (a short wait). **Compass needs a new game:** with Compass on, a save made without it shows "save data cannot be loaded". Your save is not changed: turn the mod off to play it again. To keep your current save and start a Compass game, add a player (**Change player** under the game cards, then **Add a player**); each player has a save of their own. Tested on the Galaxy S25+ with Compass 2.1.1.1 on Scarlet 4.0.0 (a new game, up to character creation).
- **Cheats:** add them by hand or import a cheat `.txt` in ☰ → Cheats.

Mods stay separate from the app: nothing from a mod is bundled with it.

## Compatibility

Only the Galaxy S25+ was tested for 1.1. Reports from other phones help a lot.

| GPU | Status |
| --- | --- |
| **Adreno 7xx–8xx** (Snapdragon 8 Gen 1 and later) | Plays. Locked 30 fps in the field on Adreno 830. |
| **Older Adreno** | Untested. Expect to need Low graphics. |
| **Mali** | Untested by us. The game's textures are converted to a format Mali can read during setup. If you see missing or broken objects, try the **PanVK** driver. |
| **Xclipse** | Untested by us. Awaiting reports. |
| **PowerVR** | Untested. Awaiting reports. |

## Known problems

- A few grass blades next to some rocks can look black. The older engine shows this too, and the cause isn't found yet.
- A blocky mosaic was once seen on lake water after a battle. 1.1 has a fix for its likely cause, but it isn't confirmed yet. If you see it, please report it with a screenshot.
- Nintendo's online services are not available.
- Frame generation is off in this release.
- Occasional short hitches during play.
- If the new renderer misbehaves on your phone, the older engine is still included: ☰ → Performance → **Graphics engine** → **Older**, then restart the game. If the game doesn't get far enough to open ☰, add the line `DM_RENDERER=old` to `env.txt` in the app's `Android/data/…/files` folder instead. Pokémon Scarlet, Switch 2 Edition has no older engine. Please also report the problem.

## Reporting a problem

Something not working? Start with the [troubleshooting guide](docs/TROUBLESHOOTING.md): fixes by phone type (Adreno, Mali, Xclipse, PowerVR).

The issue page is closed, so ask for help elsewhere, for example in a community thread about Paldea Native. Give your phone model, GPU, Android version, the graphics driver you use, and the log:

- **Easiest:** ☰ → System → **Make a debug report** puts the logs and your phone's GPU and driver details into one ZIP in `Download/` (`PokemonViolet-debug-report.zip` or `PokemonScarlet-…`) and shows where it saved it. No game files or saves are included.
- Or attach the log yourself from `Documents/Paldea Native/Logs/`. After a crash, attach the `…-log-previous.txt` file (the run before). If the Documents folder can't be written, logs go to `Download/`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for more.

## Support the project

Paldea Native is free, and it will stay free. If you enjoy it and want to say thanks, you can buy me a coffee:

<a href="https://buymeacoffee.com/simipob"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="45"></a>

It's never required, and every version stays free either way. A bug report with a log helps just as much: see [Reporting a problem](#reporting-a-problem).

## Building

```sh
GAME=01008F6008C5E000 bash scripts/build_apk_pc.sh    # → PaldeaNative.apk (Scarlet + Violet)
```

Runs on Linux, or on Windows through WSL. The script fetches the tools it needs. See [docs/BUILDING.md](docs/BUILDING.md). Your own builds show "Unofficial build".

## How it works

Most of the app is shared with Galar Native: the engine, the renderer, the settings menu, drivers, mods and setup. What's specific to Scarlet and Violet:

- **Trinity engine data.** Almost everything is in `arc/data.trpfs`, and every file is Oodle-compressed. Oodle's decoder isn't open source, so setup decodes with the game's own decoder (the engine running the game's `OodleLZ_Decompress`), and only the files that hold shaders are taken out. Violet has 35,937 shaders.
- **Memory.** The game reserves 12 GB of address space for its allocator, and the SDK takes 1 GB more for its own bookkeeping. That's more than a phone app can map, so both are cut down (to 4 GB and 62 MB), the same way as for Pokémon Legends: Z-A, which uses the same engine.
- **One engine build and one shader chain** serve both Scarlet and Violet, as with Sword and Shield.
- **Textures on Mali, Xclipse and PowerVR:** the game's BC textures are converted to ETC2 / EAC / ASTC once during setup and kept on disk, at the size they have on the Switch.

## License

Paldea Native is free software under the **GNU General Public License, version 3 or later** ([LICENSE](LICENSE), [NOTICE](NOTICE)). You may use, share and change it. Anything you distribute that is based on it must use the same license and come with its source. The code that came from d2r-mobile / nxnative, and the engine's code from before the switch to the GPL, also remain under their original [MIT notice](LICENSE-MIT).

## Credits

- **[Galar Native](https://github.com/simipoB/Galar-Native-Android)**: the engine and app this is built on. Its README lists the projects it builds on.
- **[d2r-mobile](https://github.com/jhaizhou-ops/d2r-mobile)** and **nxnative** (MIT): the engine Galar Native is built on.
- The Pokémon Legends: Z-A port on the same engine showed the way through Trinity's packs and its allocator.

Pokémon, Pokémon Scarlet and Pokémon Violet are trademarks of Nintendo, Creatures Inc. and GAME FREAK inc. This project is not affiliated with or endorsed by them.
