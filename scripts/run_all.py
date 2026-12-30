#!/usr/bin/env python3
"""Run all (or selected) GameTiger website demo capture scripts.

Usage:
    python3 scripts/run_all.py                          # Run all demos
    python3 scripts/run_all.py home_and_menu doom       # Run specific demos
    python3 scripts/run_all.py --firmware ../firmware/build/GameTiger-full.uf2
"""
from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from fetch_firmware import ensure_firmware

AVAILABLE_DEMOS = [
    "home_and_menu",
    "python_games",
    "gameboy",
    "nes",
    "doom",
    "x86",
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("demos", nargs="*", help=f"Subset to run (default: all: {', '.join(AVAILABLE_DEMOS)})")
    parser.add_argument("--firmware", type=Path, help="Local GameTiger-full.uf2 override")
    parser.add_argument("--tag", help="Specific firmware release tag to download")
    parser.add_argument("--force-fetch", action="store_true", help="Re-download firmware release")
    parser.add_argument("--qemu", help="Path to qemu-system-arm")
    args = parser.parse_args()

    selected = args.demos or AVAILABLE_DEMOS
    unknown = [d for d in selected if d not in AVAILABLE_DEMOS]
    if unknown:
        parser.error(f"Unknown demo(s): {', '.join(unknown)}. Available: {', '.join(AVAILABLE_DEMOS)}")

    fw = ensure_firmware(firmware=args.firmware, tag=args.tag, force=args.force_fetch)
    for name in selected:
        mod = importlib.import_module(f"demos.{name}")
        mod.run(fw, qemu=args.qemu)


if __name__ == "__main__":
    main()
