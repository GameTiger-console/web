#!/usr/bin/env python3
"""Record Doom's built-in attract-mode demo (DEMO1) from GameTiger-full.uf2.

Generates:
  - static/demos/doom-gameplay.gif (smooth 25 fps built-in E1M1 demo with combat & exploration)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
WEB_ROOT = SCRIPTS_DIR.parent
DEMOS_DIR = WEB_ROOT / "static" / "demos"
sys.path.insert(0, str(SCRIPTS_DIR))

from capture import QemuConsole
from fetch_firmware import ensure_firmware


def run(firmware: Path, qemu: str | None = None) -> None:
    print(f"[doom] Using firmware: {firmware}")
    out_gif = DEMOS_DIR / "doom-gameplay.gif"

    with QemuConsole(firmware=firmware, qemu=qemu) as console:
        console.wait(3.2)  # Home screen (Doom is first alphabetically)
        console.press("A", hold=0.08, after=4.5)  # Copy Doom to flash slot & show keys screen
        console.press("A", hold=0.1, after=0.2)   # Start Doom from keys screen
        # Wait for title screen + screen melt into built-in attract-mode DEMO1
        console.wait(13.5)

        with console.record(out_gif, fps=25, speed=1.35):
            console.wait(7.5)
    print(f"  wrote {out_gif}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--firmware", type=Path)
    parser.add_argument("--qemu")
    parser.add_argument("--force-fetch", action="store_true")
    args = parser.parse_args()
    fw = ensure_firmware(firmware=args.firmware, force=args.force_fetch)
    run(fw, qemu=args.qemu)


if __name__ == "__main__":
    main()
