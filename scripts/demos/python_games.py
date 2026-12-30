#!/usr/bin/env python3
"""Record Python & Built-in Games demos from GameTiger-full.uf2.

Generates:
  - static/demos/python-menu.gif
  - static/demos/python-2048.gif
  - static/demos/python-blocks.gif
  - static/demos/python-garden-snake.gif
  - static/demos/python-minesweeper.gif
  - static/demos/python-ninja-frog.gif
  - static/demos/python-tic-tac-toe.gif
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


def _open_python(console: QemuConsole) -> None:
    """Boot to home screen and open Python (6th item alphabetically)."""
    console.wait(3.2)
    for _ in range(5):
        console.press("R", hold=0.08, after=0.18)
    console.press("A", hold=0.08, after=1.4)


def _leave_game(console: QemuConsole) -> None:
    """Return from a Python game directly to the Python games list."""
    console.press("E", hold=0.15, after=0.5)


def run(firmware: Path, qemu: str | None = None) -> None:
    print(f"[python_games] Using firmware: {firmware}")

    with QemuConsole(firmware=firmware, qemu=qemu) as console:
        _open_python(console)

        # 0. Menu browse
        menu_gif = DEMOS_DIR / "python-menu.gif"
        with console.record(menu_gif, fps=12):
            console.wait(0.5)
            for _ in range(5):
                console.press("D", hold=0.08, after=0.45)
            console.wait(0.5)
        print(f"  wrote {menu_gif}")

        # Return to top (index 0: 2048)
        for _ in range(5):
            console.press("U", hold=0.08, after=0.12)

        # 1. 2048 (no level select)
        console.press("A", hold=0.08, after=0.5)
        g2048 = DEMOS_DIR / "python-2048.gif"
        with console.record(g2048, fps=15):
            console.wait(0.3)
            for key in ("L", "D", "R", "D", "L", "U", "R", "D", "L"):
                console.press(key, hold=0.08, after=0.32)
            console.wait(0.4)
        print(f"  wrote {g2048}")
        _leave_game(console)

        # 2. Blocks (index 1, has level select)
        console.press("D", hold=0.08, after=0.2)
        console.press("A", hold=0.08, after=0.35)  # Level select
        console.press("A", hold=0.08, after=0.4)   # Easy
        blocks = DEMOS_DIR / "python-blocks.gif"
        with console.record(blocks, fps=15):
            console.wait(0.3)
            console.press("A", hold=0.08, after=0.25)
            console.press("L", hold=0.08, after=0.18)
            console.press("L", hold=0.08, after=0.18)
            console.hold("D", 0.45, after=0.25)
            console.press("R", hold=0.08, after=0.18)
            console.press("A", hold=0.08, after=0.2)
            console.hold("D", 0.45, after=0.4)
        print(f"  wrote {blocks}")
        _leave_game(console)

        # 3. Garden Snake (index 2, has level select)
        console.press("D", hold=0.08, after=0.2)
        console.press("A", hold=0.08, after=0.35)
        console.press("A", hold=0.08, after=0.4)
        snake = DEMOS_DIR / "python-garden-snake.gif"
        with console.record(snake, fps=15):
            console.press("A", hold=0.08, after=0.6)  # Start
            console.press("D", hold=0.08, after=0.7)
            console.press("L", hold=0.08, after=0.7)
            console.press("U", hold=0.08, after=0.7)
            console.press("R", hold=0.08, after=0.7)
        print(f"  wrote {snake}")
        _leave_game(console)

        # 4. Minesweeper (index 3, has level select)
        console.press("D", hold=0.08, after=0.2)
        console.press("A", hold=0.08, after=0.35)
        console.press("A", hold=0.08, after=0.4)
        mines = DEMOS_DIR / "python-minesweeper.gif"
        with console.record(mines, fps=12):
            console.wait(0.3)
            for key in ("R", "R", "D", "D", "A", "R", "R", "A", "D", "L", "B", "R", "A"):
                console.press(key, hold=0.08, after=0.25)
            console.wait(0.4)
        print(f"  wrote {mines}")
        _leave_game(console)

        # 5. Ninja Frog (index 4, has level select)
        console.press("D", hold=0.08, after=0.2)
        console.press("A", hold=0.08, after=0.35)
        console.press("A", hold=0.08, after=0.45)
        frog = DEMOS_DIR / "python-ninja-frog.gif"
        with console.record(frog, fps=15):
            console.press("A", hold=0.08, after=0.2)  # Start if waiting
            console.set_key("R", True)
            console.wait(0.5)
            console.press("A", hold=0.14, after=0.35)  # Jump
            console.wait(0.4)
            console.press("A", hold=0.14, after=0.35)  # Jump again
            console.set_key("R", False)
            console.wait(0.3)
            console.set_key("L", True)
            console.wait(0.4)
            console.press("A", hold=0.14, after=0.35)
            console.set_key("L", False)
            console.wait(0.3)
        print(f"  wrote {frog}")
        _leave_game(console)

        # 6. Tic Tac Toe (index 5, has level select)
        console.press("D", hold=0.08, after=0.2)
        console.press("A", hold=0.08, after=0.35)
        console.press("A", hold=0.08, after=0.4)
        ttt = DEMOS_DIR / "python-tic-tac-toe.gif"
        with console.record(ttt, fps=12):
            console.wait(0.3)
            for key in ("A", "R", "D", "A", "L", "D", "A"):
                console.press(key, hold=0.08, after=0.45)
            console.wait(0.5)
        print(f"  wrote {ttt}")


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
