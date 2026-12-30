+++
title = "Quickstart & Simulator"
description = "Write your first Python game and run it on your computer or directly on GameTiger."
weight = 1

[extra]
card_image = "demos/python-ninja-frog.gif"
card_kind = "visual"

+++

Games in Python run straight from the microSD card—you only need a text editor, no compiler, and nothing to flash.

## Run on the Console

1. Connect GameTiger and open **Settings → USB storage** (or insert the microSD card into your computer).
2. Create a file like `dodge.py` inside the `python/` folder.
3. Eject the drive, choose **Python** on the home screen, and launch your game.

If a script has a syntax or runtime error, the console displays the exact line number and message.

## Complete First Game

```python
from gametiger import *

class Dodge(Game):
    def on_start(self):
        self.x = 150
        self.rock_x = random_int(300)
        self.rock_y = 0
        self.set_tick_time(20)
        self.wait_for_start()

    def on_tick(self):
        if self.is_held(KEY_LEFT):
            self.x = max(self.x - 4, 0)
        if self.is_held(KEY_RIGHT):
            self.x = min(self.x + 4, WIDTH - 20)
        self.rock_y += 4
        if self.rock_y > 200 and abs(self.rock_x - self.x) < 20:
            self.game_over()
        elif self.rock_y > HEIGHT:
            self.score += 1
            self.rock_x = random_int(300)
            self.rock_y = 0

    def on_draw(self, screen):
        screen.clear(0x101830)
        screen.fill_rect(self.x, 220, 20, 20, 0xFFC800)
        screen.fill_rect(self.rock_x, self.rock_y, 20, 20, 0xA0A0A0)
        screen.text(self.score, 8, 8)

run(Dodge)
```

## Desktop Simulator (No Hardware Required)

The [micropython repository](https://github.com/GameTiger-console/micropython) includes an SDL2 simulator that reloads your game automatically whenever you save the file.

Install CMake, a C++ compiler, and SDL2 (`brew install cmake sdl2` on macOS, or `apt install cmake g++ libsdl2-dev` on Debian/Ubuntu), then run:

```bash
tools/simulator.sh games/catch.py
```

| Desktop Key | Console Button |
|---|---|
| **Arrows** or **W A S D** | D-Pad |
| **X** or **Space** | A |
| **Z** or **C** | B |
| **Enter** or **P** | Start (Pause) |
| **Backspace** or **Escape** | Select (Quit) |

Useful simulator flags:
- `--level 2` — Start directly on level 2.
- `--picture shot.bmp 5` — Save a screenshot after 5 seconds without opening a window.

> A computer is faster and has more RAM than the RP2040, so test on the console or QEMU emulator periodically.
