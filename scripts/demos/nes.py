#!/usr/bin/env python3
"""Record NES emulator demo from GameTiger-full.uf2 using a self-contained NES ROM.

Generates:
  - static/demos/nes-demo.gif (NES ROM list -> launching a self-contained scrolling demo ROM)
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


def make_scrolling_nes_rom() -> bytes:
    """Build a tiny, copyright-free NROM-128 NES ROM with checkerboard tiles and smooth scroll."""
    code = bytearray()

    def st(addr: int, val: int) -> None:
        code.extend([0xA9, val, 0x8D, addr & 0xFF, addr >> 8])

    def wait_vblank() -> None:
        # bit $2002 ; bpl -3
        code.extend([0x2C, 0x02, 0x20, 0x10, 0xFB])

    code.append(0x78)  # sei
    wait_vblank()
    wait_vblank()

    # Palette: deep navy bg, tiger gold, cyan, coral
    st(0x2006, 0x3F)
    st(0x2006, 0x00)
    for c in (0x01, 0x28, 0x2C, 0x16):
        st(0x2007, c)

    # Fill nametable $2000 with repeating colorful tiles (1, 2, 3, 0)
    st(0x2006, 0x20)
    st(0x2006, 0x00)
    # Use X/Y nested loop to fill 960 tiles cleanly
    # ldx #$00 ; ldy #$04
    code.extend([0xA2, 0x00, 0xA0, 0x04])
    loop_addr = 0xC000 + len(code)
    # txa ; and #$03 ; sta $2007 ; inx ; bne loop ; dey ; bne loop
    code.extend([0x8A, 0x29, 0x03, 0x8D, 0x07, 0x20, 0xE8, 0xD0, (loop_addr - (0xC000 + len(code) + 9)) & 0xFF])
    code.extend([0x88, 0xD0, (loop_addr - (0xC000 + len(code) + 3)) & 0xFF])

    # Enable background rendering
    st(0x2000, 0x00)
    st(0x2001, 0x0E)

    # Scroll X smoothly every vblank (scroll stored in X register)
    code.extend([0xA2, 0x00])  # ldx #0
    frame_loop = 0xC000 + len(code)
    wait_vblank()
    code.extend([0x8E, 0x05, 0x20])  # stx $2005 (scroll X)
    code.extend([0xA9, 0x00, 0x8D, 0x05, 0x20])  # lda #0 ; sta $2005 (scroll Y)
    code.extend([0xE8])  # inx
    code.extend([0x4C, frame_loop & 0xFF, frame_loop >> 8])  # jmp frame_loop

    prg = bytes(code).ljust(0x3F00, b"\x00") + b"\x40"
    prg = prg.ljust(0x3FFA, b"\x00") + bytes([0x00, 0xFF, 0x00, 0xC0, 0x00, 0xFF])

    # 4 CHR tiles (0=empty, 1=bordered box, 2=diagonal stripes, 3=diamond)
    t0 = b"\x00" * 16
    t1 = bytes([0xFF, 0x81, 0x81, 0x81, 0x81, 0x81, 0x81, 0xFF]) + b"\x00" * 8
    t2 = b"\x00" * 8 + bytes([0xC3, 0xE1, 0x70, 0x38, 0x1C, 0x0E, 0x87, 0xC3])
    t3 = bytes([0x18, 0x3C, 0x7E, 0xFF, 0xFF, 0x7E, 0x3C, 0x18]) * 2
    chr_rom = (t0 + t1 + t2 + t3).ljust(0x2000, b"\x00")

    return b"NES\x1a\x01\x01" + b"\x00" * 10 + prg + chr_rom


def run(firmware: Path, qemu: str | None = None) -> None:
    print(f"[nes] Using firmware: {firmware}")
    out_gif = DEMOS_DIR / "nes-demo.gif"

    with temp_sdcard([(make_scrolling_nes_rom(), "roms/Scroll Demo.nes")], size_mb=64) as card_img:
        with QemuConsole(firmware=firmware, card=card_img, qemu=qemu) as console:
            console.wait(3.2)
            # Home order: Doom (0), Game Boy (1), Media (2), NES (3)
            for _ in range(3):
                console.press("R", hold=0.08, after=0.2)
            console.press("A", hold=0.08, after=1.5)  # Open NES list

            with console.record(out_gif, fps=15):
                console.wait(0.8)
                console.press("A", hold=0.08, after=0.5)  # Copy & run ROM
                console.wait(2.8)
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
