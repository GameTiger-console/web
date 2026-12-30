+++
title = "Case & Enclosure"
description = "3D-printable STL files, laser-cut acrylic SVGs, and Blender source."
weight = 3

[extra]
card_image = "img/photos/console-splash.jpg"
card_kind = "visual"

+++

The [case repository](https://github.com/GameTiger-console/case) provides enclosure files for the **V3 (RP2040)** board.

| Path | Contents |
|---|---|
| `GameTigerCase.blend` | Editable Blender source design |
| `print/` | 3D-printable STLs: full case (`GameTigerCase.stl`), split shells (`GameTigerCaseFront.stl`, `GameTigerCaseBack.stl`), and buttons (Start, Select, power, boot, reset) |
| `cut/` | Laser-cut acrylic drawings (`-1mm` and `-3mm` SVGs) |

> **Compatibility note:** These files are sized for the V3 board (`hardware` tag `v3`). The upcoming RP2350 V4 board has a new layout and will require updated case geometry.
