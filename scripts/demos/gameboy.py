#!/usr/bin/env python3
"""Record a Game Boy demo from GameTiger-full.uf2.

Generates:
  - static/demos/gameboy-demo.gif (ROM list -> Matrix Rain running on Game Boy)

Pass --mario-rom and --output to capture Mario gameplay from a locally supplied
ROM without adding that ROM to the website. GIF recordings are silent.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
WEB_ROOT = SCRIPTS_DIR.parent
DEMOS_DIR = WEB_ROOT / "static" / "demos"
GB_GAMES_DIR = WEB_ROOT.parent / "gb-emu" / "tests" / "gbgames"
sys.path.insert(0, str(SCRIPTS_DIR))

from capture import QemuConsole, temp_sdcard
from fetch_firmware import ensure_firmware


def _read_colortest() -> bytes:
    header = GB_GAMES_DIR / "colortest.h"
    body = header.read_text(encoding="utf-8").split("{", 1)[1]
    return bytes(int(v, 16) for v in re.findall(r"0x([0-9a-fA-F]{2})\b", body))


def run(
    firmware: Path,
    qemu: str | None = None,
    mario_rom: Path | None = None,
    output: Path | None = None,
) -> None:
    print(f"[gameboy] Using firmware: {firmware}")
    if mario_rom is not None:
        mario_rom = mario_rom.expanduser().resolve()
        if not mario_rom.is_file() or mario_rom.suffix.lower() != ".gbc":
            raise SystemExit(f"Expected a local Mario .gbc ROM: {mario_rom}")
        files: list[tuple[Path | bytes, str]] = [(mario_rom, "roms/Super Mario Bros. Deluxe.gbc")]
    else:
        matrix_rom = GB_GAMES_DIR / "matrixrain.gb"
        if not matrix_rom.is_file():
            raise SystemExit(f"Missing open-source demo ROM: {matrix_rom}")
        files = [(matrix_rom, "roms/Matrix Rain.gb")]
        if (GB_GAMES_DIR / "colortest.h").is_file():
            files.append((_read_colortest(), "roms/Color Test.gbc"))

    out_gif = output or DEMOS_DIR / "gameboy-demo.gif"
    with temp_sdcard(files, size_mb=64) as card_img:
        with QemuConsole(firmware=firmware, card=card_img, qemu=qemu) as console:
            console.wait(3.2)
            # Home order: Doom (0), Game Boy (1)
            console.press("R", hold=0.08, after=0.25)
            console.press("A", hold=0.08, after=1.5)  # Open Game Boy list

            if mario_rom is None:
                with console.record(out_gif, fps=15):
                    console.wait(0.7)
                    console.press("D", hold=0.08, after=0.6)  # Highlight Matrix Rain.gb
                    console.press("A", hold=0.08, after=0.6)  # Copy & launch
                    console.wait(3.2)
            else:
                console.press("A", after=0.6)  # Copy & launch
                console.wait(9)               # Title screen
                console.press("S", after=1.2)
                console.press("A", after=1.5)  # Pick a new save file
                console.press("A", after=3.0)  # Enter World 1-1
                console.press("A", after=2.0)  # Start the level
                with console.record(out_gif, fps=15):
                    console.wait(0.4)
                    console.hold("R", 1.2)
                    console.set_key("R", True)
                    console.press("A", hold=0.15, after=0.9)
                    console.wait(0.3)
                    console.set_key("R", False)
                    console.wait(1.0)
    print(f"  wrote {out_gif}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--firmware", type=Path)
    parser.add_argument("--qemu")
    parser.add_argument("--mario-rom", type=Path, help="Local Super Mario Bros. Deluxe .gbc ROM")
    parser.add_argument("--output", type=Path, help="Output GIF (default: gameboy-demo.gif)")
    parser.add_argument("--force-fetch", action="store_true")
    args = parser.parse_args()
    fw = ensure_firmware(firmware=args.firmware, force=args.force_fetch)
    run(fw, qemu=args.qemu, mario_rom=args.mario_rom, output=args.output)


if __name__ == "__main__":
    main()
