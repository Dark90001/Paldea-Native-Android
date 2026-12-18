# Compatible devices

Which phones and tablets run Paldea Native (Pokémon Scarlet and Violet). Only our own test phone, a Galaxy S25+, was tested for 1.1. The rest of this page sums up what is known, by graphics chip.

What matters most is the **graphics chip (GPU)**, more than the phone's brand. To find yours, look up your phone's processor: Snapdragon chips have an **Adreno** GPU, Samsung Exynos chips an **Xclipse** (or Mali on older ones), MediaTek Dimensity and Helio chips a **Mali** (some cheaper ones a PowerVR), Google Tensor G1–G4 a **Mali**, Tensor G5 a **PowerVR**.

**What every device needs:** Android 12 or newer, a 64-bit phone, Vulkan 1.0 or later, about 11 GB of free space for each game, and your own game dump and keys. 8 GB of RAM or more; 12 GB is recommended. On Mali, Xclipse and PowerVR, setup also keeps the game's textures converted for your GPU, which takes more space (see the [troubleshooting guide](TROUBLESHOOTING.md)).

## Tested

| Device | Chip | GPU | Notes |
|---|---|---|---|
| Samsung Galaxy S25+ | Snapdragon 8 Elite | Adreno 830 | Our test phone. A locked 30 fps in the field, in battles and in cutscenes |

## By graphics chip

| GPU | Status |
|---|---|
| **Adreno 7xx–8xx** (Snapdragon 8 Gen 1 and later) | Plays. Locked 30 fps in the field on Adreno 830. |
| **Older Adreno** | Untested. Expect to need Low graphics. |
| **Mali** | Untested by us. The game's textures are converted to a format Mali can read during setup. If you see missing or broken objects, try the **PanVK** driver (☰ → System → Graphics driver, downloaded separately). |
| **Xclipse** | Untested by us. |
| **PowerVR** | Untested. |

## Your device isn't listed?

The issue page is closed. If it doesn't play and you ask for help, for example in a community thread about Paldea Native, give your phone's name, its chip and GPU and the app version, and make a debug report (☰ → System → **Make a debug report**: a ZIP in `Download/`). The logs are also in `Documents/Paldea Native/Logs/`: after a crash, the `…-log-previous.txt` file is the run that crashed.
