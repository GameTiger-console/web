+++
title = "Game Boy & GBC"
description = "Play .gb and .gbc games up to 4 MB with standard .sav files."
weight = 2

[extra]
card_image = "img/icons/gameboy.png"
card_kind = "icon"

+++

[`gameboy.tiger`](https://github.com/GameTiger-console/gb-emu/releases/latest) plays Game Boy and Game Boy Color ROMs from the microSD card using Walnut-CGB in [GameTiger-console/gb-emu](https://github.com/GameTiger-console/gb-emu).

![Game Boy emulator running Matrix Rain on GameTiger](/demos/gameboy-demo.gif)

## Setup & Saves

- Copy `.gb` or `.gbc` ROMs (up to **4 MB**) into `roms/` on your microSD card.
- Battery saves are stored in `saves/<game>.sav` in standard format compatible with desktop emulators.
- Writes go through a `.journal` file first so a sudden power loss won't corrupt your save.

## Controls & Limits

| Key | Action |
|---|---|
| **Arrows / A / B / Start / Select** | Game Boy buttons |
| **Hold Select** | Save and return to menu |

- **Known limit:** Sound is not yet implemented for Game Boy / GBC games.
- No commercial ROMs are included with GameTiger.
