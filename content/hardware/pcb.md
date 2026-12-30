+++
title = "PCB & Manufacturing"
description = "KiCad project, JLCPCB Gerbers, BOM, positions, and automated CI checks."
weight = 2

[extra]
card_image = "img/photos/pcb-back.jpeg"
card_kind = "visual"

+++

The [hardware repository](https://github.com/GameTiger-console/hardware) contains everything needed to inspect or manufacture the GameTiger PCB.

## Repository Contents

| Folder | Contents |
|---|---|
| `pcb/` | KiCad project, custom symbols (`GameTiger.kicad_sym`), footprints (`GameTiger.pretty`), and 3D models |
| `scripts/` | `fab.sh` and `jlc_positions.py` (footprint rotation/center corrections by LCSC part number) |
| `scripts/models/` | CadQuery scripts generating 3D component models |

## Automated Checks & Release Artifacts

Every push and PR runs KiCad 10 in CI, enforcing strict **ERC**, **DRC** (schematic parity, warnings as errors), up-to-date zone fills, and 3D model coverage. Passing builds and tags publish:

- **`GameTiger-jlcpcb`** — `GameTiger-gerbers.zip`, `jlc/bom.csv`, and `jlc/positions.csv` ready for JLCPCB SMT assembly (parts without an `LCSC` field are hand-soldered).
- **`GameTiger-3d`** — `GameTiger.step` and `GameTiger.glb` centered at the board's center of mass.
- **`GameTiger-docs`** — Schematic and PCB layout PDFs.
- **`GameTiger-checks`** — Full ERC and DRC reports.

Generate the same manufacturing package locally with KiCad 10 installed:

```bash
scripts/fab.sh
```

For the proven **V3 (RP2040)** board, use the [`v3` tag](https://github.com/GameTiger-console/hardware/tree/v3) and [V3 Schematic PDF](https://github.com/GameTiger-console/hardware/blob/v3/docs/GameTigerSchematic.pdf).
