#!/usr/bin/env python3
"""Record homepage and Getting Started demos from GameTiger-full.uf2.

Generates:
  - static/demos/home-menu.gif               (splash + browsing all bundled apps)
  - static/demos/getting-started-settings.png (Settings screen)
  - static/demos/getting-started-about.png    (About screen)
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
    print(f"[home_and_menu] Using firmware: {firmware}")

    # 1. Homepage hero animation: splash screen -> carousel through bundled apps
    out_gif = DEMOS_DIR / "home-menu.gif"
    with QemuConsole(firmware=firmware, qemu=qemu) as console:
        with console.record(out_gif, fps=15):
            console.wait(2.8)  # Splash screen animation into home menu
            for _ in range(7):
                console.wait(0.75)
                console.press("R", hold=0.08, after=0.1)
            console.wait(0.8)
    print(f"  wrote {out_gif}")

    # 2. Getting Started screenshots: Settings and About
    with QemuConsole(firmware=firmware, qemu=qemu) as console:
        console.wait(3.2)  # Wait for home screen
        # Navigate left from first app to wrap around to About & Settings
        console.press("L", hold=0.08, after=0.35)  # About
        console.press("A", hold=0.08, after=0.5)
        about_png = DEMOS_DIR / "getting-started-about.png"
        console.screenshot(about_png)
        print(f"  wrote {about_png}")

        console.press("B", hold=0.08, after=0.35)
        console.press("L", hold=0.08, after=0.35)  # Settings
        console.press("A", hold=0.08, after=0.5)
        settings_png = DEMOS_DIR / "getting-started-settings.png"
        console.screenshot(settings_png)
        print(f"  wrote {settings_png}")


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
