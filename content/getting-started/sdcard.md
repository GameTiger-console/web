+++
title = "microSD Card Setup"
description = "Format your card as FAT32, create folders, and copy files over USB storage."
weight = 2

[extra]
card_image = "demos/home-menu.gif"
card_kind = "visual"

+++

Format the microSD card as **FAT32** or **FAT16** (cards larger than 32 GB usually ship as exFAT and must be reformatted to FAT32).

## Folder Layout

| Folder | Contents |
|---|---|
| `apps/` | Modular `.tiger` programs that appear on the home screen ([Apps & Emulators](/apps/)) |
| `python/` | Your [Python games](/python-games/quickstart/) (`.py` or `.game`) |
| `roms/` | [Game Boy](/apps/gameboy/) (`.gb`, `.gbc`) and [NES](/apps/nes/) (`.nes`) ROMs |
| `videos/` | Converted `.gtv` videos for [Media Player](/apps/media/) |
| `x86/disks/` | Bootable `.img` disk images and `.iso` CDs for the [PC Emulator](/apps/x86/) |
| `saves/` | Created automatically by the console for game saves |

## Standalone `.tiger` Releases

If you flashed lite `GameTiger.uf2` (or want to override a bundled app in `GameTiger-full.uf2`), grab the latest `.tiger` files from GitHub Releases:

- [`python.tiger`](https://github.com/GameTiger-console/micropython/releases/latest) — [Python & Built-in Games](/apps/python/)
- [`gameboy.tiger`](https://github.com/GameTiger-console/gb-emu/releases/latest) — [Game Boy & GBC](/apps/gameboy/)
- [`nes.tiger`](https://github.com/GameTiger-console/nes-emu/releases/latest) — [NES](/apps/nes/)
- [`media.tiger`](https://github.com/GameTiger-console/media/releases/latest) — [Media Player](/apps/media/)
- [`doom.tiger`](https://github.com/GameTiger-console/doom/releases/latest) — [Doom](/apps/doom/)
- [`x86.tiger`](https://github.com/GameTiger-console/x86/releases/latest) — [PC Emulator](/apps/x86/)

> You can copy files without removing the card by selecting **Settings → USB storage** on the console. Eject the drive safely on your computer before leaving the screen.
