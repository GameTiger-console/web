+++
title = "NES"
description = "Custom NES emulator with audio, battery saves, and popular mappers."
weight = 3

[extra]
card_image = "img/icons/nes.png"
card_kind = "icon"

+++

[`nes.tiger`](https://github.com/GameTiger-console/nes-emu/releases/latest) (from [GameTiger-console/nes-emu](https://github.com/GameTiger-console/nes-emu)) runs `.nes` ROMs from `roms/` with full audio and battery-backed saves (`saves/<game>.nes.sav`).

![NES emulator running a scrolling tile demo on GameTiger](/demos/nes-demo.gif)

## Supported Mappers

Mappers **0, 1, 2, 3, 4, 7, 11, 28, 34, 66, 71, and 206** are supported (covering the vast majority of the NES library). Unsupported mappers display an on-screen message.

## Controls & Limits

| Key | Action |
|---|---|
| **Arrows / A / B / Start / Select** | NES controller |
| **Hold Select** | Save and return to menu |

- NTSC timing is targeted; PAL (European) titles run faster than intended.
- No commercial ROMs are included with GameTiger.
