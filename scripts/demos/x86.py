#!/usr/bin/env python3
"""Record x86 PC Emulator demo from GameTiger-full.uf2 using a minimal bootable disk.

Generates:
  - static/demos/x86-demo.gif (disk list -> SeaBIOS boot -> banner + on-screen keyboard)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
WEB_ROOT = SCRIPTS_DIR.parent
DEMOS_DIR = WEB_ROOT / "static" / "demos"
sys.path.insert(0, str(SCRIPTS_DIR))

from capture import QemuConsole, temp_sdcard
from fetch_firmware import ensure_firmware


def make_boot_disk() -> bytes:
    """Create a tiny bootable x86 floppy/disk image that prints a banner and echoes keys."""
    banner = (
        b"\r\n"
        b"  GameTiger x86 PC Emulator (i686)\r\n"
        b"  SeaBIOS + VGA/VESA + PS/2 Keyboard\r\n"
        b"\r\n"
        b"  C:\\> "
    )
    # Minimal 16-bit real-mode boot sector:
    # print banner via INT 10h AH=0Eh, then read/echo keys via INT 16h AH=00h
    code = bytearray([
        0x31, 0xC0,             # xor ax, ax
        0x8E, 0xD8,             # mov ds, ax
        0xBE, 0x20, 0x7C,       # mov si, 0x7C20 (banner)
        0xFC,                   # cld
        # print_loop: (offset 0x08)
        0xAC,                   # lodsb
        0x84, 0xC0,             # test al, al
        0x74, 0x06,             # jz key_loop
        0xB4, 0x0E,             # mov ah, 0x0E
        0xCD, 0x10,             # int 0x10
        0xEB, 0xF5,             # jmp print_loop
        # key_loop: (offset 0x13)
        0xB4, 0x00,             # mov ah, 0x00
        0xCD, 0x16,             # int 0x16
        0xB4, 0x0E,             # mov ah, 0x0E
        0xCD, 0x10,             # int 0x10
        0xEB, 0xF6,             # jmp key_loop
    ])
    sector = bytes(code).ljust(0x20, b"\x90") + banner + b"\x00"
    boot = sector.ljust(510, b"\x00") + b"\x55\xAA"
    return boot + bytes((1440 * 1024) - 512)  # 1.44 MB floppy image


def run(firmware: Path, qemu: str | None = None) -> None:
    print(f"[x86] Using firmware: {firmware}")
    out_gif = DEMOS_DIR / "x86-demo.gif"

    # x86 needs >= 530 MB free on the card for its virtual RAM file -> use 1024 MB sparse card
    with temp_sdcard([(make_boot_disk(), "x86/disks/GameTiger-Boot.img")], size_mb=1024) as card_img:
        with QemuConsole(firmware=firmware, card=card_img, qemu=qemu) as console:
            console.wait(3.2)
            # Home order: Doom (0), Game Boy (1), Media (2), NES (3), PC Emulator (4)
            for _ in range(4):
                console.press("R", hold=0.08, after=0.2)
            console.press("A", hold=0.08, after=0.6)  # Keys screen
            console.press("A", hold=0.08, after=2.0)  # Launch PC Emulator disk list

            with console.record(out_gif, fps=12):
                console.wait(0.8)
                console.press("A", hold=0.08, after=7.5)  # Create RAM file + SeaBIOS + boot banner
                console.press("E", hold=0.08, after=1.0)  # Toggle on-screen keyboard
                console.press("R", hold=0.08, after=0.35)
                console.press("A", hold=0.08, after=0.45) # Type a key
                console.press("R", hold=0.08, after=0.35)
                console.press("A", hold=0.08, after=0.6)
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
