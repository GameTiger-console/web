+++
title = "Installing Firmware"
description = "Choose between GameTiger-full.uf2 and GameTiger.uf2 and flash over USB."
weight = 1

[extra]
card_image = "demos/getting-started-settings.png"
card_kind = "visual"

+++

Download the latest release from [GitHub Releases](https://github.com/GameTiger-console/firmware/releases/latest):

- **`GameTiger-full.uf2`** — Includes the home screen plus all bundled `.tiger` apps in flash, so no microSD card is required to get started.
- **`GameTiger.uf2`** — Lite firmware containing only the home screen, *Settings*, and *About*, loading `.tiger` apps from the microSD card.

## Flashing Steps

1. Connect GameTiger to your computer over USB-C.
2. Switch the console on while holding the **Boot** button. It mounts as a USB drive.
3. Copy `GameTiger-full.uf2` (or `GameTiger.uf2`) onto the drive. The console reboots automatically.

Updates preserve your settings and high scores. With `GameTiger-full.uf2`, placing a newer `.tiger` file in `apps/` on the microSD card overrides the bundled copy.

![GameTiger Settings screen](/demos/getting-started-settings.png) ![GameTiger About screen](/demos/getting-started-about.png)
