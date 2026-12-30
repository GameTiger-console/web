+++
title = "Doom"
description = "Classic shareware Doom ported to GameTiger with PWM audio and flash saves."
weight = 5

[extra]
card_image = "img/icons/doom.png"
card_kind = "icon"

+++

`doom.tiger` is a port of [rp2040-doom](https://github.com/kilograham/rp2040-doom) adapted for GameTiger's 320×240 ST7789 display, PWM speaker, and buttons. It bundles the shareware episode and saves games directly to flash.

![Doom shareware running on GameTiger](/demos/doom-gameplay.gif)

## Installation

Included in `GameTiger-full.uf2`, or copy `doom.tiger` from the [doom releases](https://github.com/GameTiger-console/doom/releases/latest) into `apps/` on your microSD card.

> The first launch copies the binary into flash and takes a few seconds. It stays cached in flash until you launch another ROM or `.tiger` app.

## Controls

| Key | In Game | In Menus |
|---|---|---|
| **Arrows** | Walk and turn | Move |
| **A** | Shoot | Confirm / Yes |
| **B** | Open doors & switches | Back / No |
| **B + Arrows** | Run and strafe | — |
| **Select** | Next weapon | — |
| **Select + Left / Right** | Previous / next weapon | — |
| **Select + B** | Toggle automap | — |
| **Start** | Open menu / Save | Close menu |
| **Hold Select** | Return to GameTiger home | Return to GameTiger home |

## License

The GameTiger Doom port is licensed under **GPL-2.0** in the [doom repository](https://github.com/GameTiger-console/doom). The bundled shareware WAD data remains under id Software's shareware terms.
