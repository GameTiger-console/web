+++
title = "Graphics, Pictures & Motion"
description = "Drawing primitives on the 320×240 display, fonts, PNG sprite sheets, and smooth interpolation."
weight = 3

[extra]
card_image = "demos/python-blocks.gif"
card_kind = "visual"

+++

The display is **320 × 240** (`WIDTH`, `HEIGHT`) with `(0, 0)` at the top-left and 24-bit `0xRRGGBB` colors. Coordinates may be fractional or off-screen.

## Drawing Primitives

| Method | Draws |
|---|---|
| `screen.clear(color)` | Fill entire screen |
| `screen.fill_rect(x, y, w, h, color, alpha=255)` | Filled rectangle (optional transparency `0`–`255`) |
| `screen.round_rect(x, y, w, h, radius, color)` | Filled rounded rectangle |
| `screen.circle(x, y, radius, color)` | Filled circle |
| `screen.ring(x, y, radius, width, color, part=1)` | Circular arc/ring clockwise from top (`part` in `0`–`1`) |
| `screen.line(x1, y1, x2, y2, width, color)` | Anti-aliased line with round caps |
| `screen.rect(x, y, w, h, color)` | Rectangle outline |
| `screen.pixel(x, y, color)` | Single pixel |

## Text & Fonts

Use `screen.text(text, x, y, scale=1, font=, color=)`, `screen.text_right(...)`, `screen.text_center(text, y, ...)`, and `text_width(text, font, scale)`.

| Font | Line Height | Best For |
|---|---|---|
| `SMALL` | 18 px | Labels and hints |
| `NORMAL` | 24 px | Standard UI text |
| `LARGE` | 37 px | Titles and scores |
| `PIXEL` | 8 px | Crisp retro text (great at `scale=2` or `3`) |

Omitting `font` and `color` draws white outlined text that stays readable over any background.

## Inline Images & Tilemaps

Define small inline `Image` sprites once at module level (outside your class):

```python
HEART = Image((
    ".rr.rr.",
    "rrrrrrr",
    "rrrrrrr",
    ".rrrrr.",
    "..rrr..",
    "...r...",
), {"r": 0xE03030})
```

Draw efficiently in batches with `screen.images(img, places, x, y, step)` or `screen.tiles(images, board, cols, x, y)` using a `bytearray` for the board.

## PNG Sprite Sheets (`.pictures` & `.game`)

For larger art and animations, pack PNGs into flash so they consume **zero RAM**:

1. Create `mygame.pictures` next to `mygame.py`:
   ```text
   hero    pictures/hero_run.png   32 32
   tiles   pictures/terrain.png    16 16
   sky     pictures/sky.png
   ```
2. Build for the [simulator](/python-games/quickstart/#desktop-simulator-no-hardware-required) (`python tools/pictures.py games/mygame.pictures` in [GameTiger-console/micropython](https://github.com/GameTiger-console/micropython)) or bundle a single `.game` file for the console (`--pack`).
3. Draw with `Sheet`:
   ```python
   HERO = Sheet("hero")
   SKY = Sheet("sky")

   def on_draw(self, screen):
       screen.background(SKY, 0)
       screen.sprite(HERO, self.time // 50, self.x, self.y, self.goes_left)
   ```

## Smooth Movement

Interpolate between fixed `on_tick` positions using `self.tick_part`, `lerp(a, b, part)`, and `ease(part)`:

```python
def on_tick(self):
    self.last_x = self.x
    self.x += 10

def on_draw(self, screen):
    screen.clear(0)
    x = lerp(self.last_x, self.x, ease(self.tick_part))
    screen.circle(x, 100, 8, 0xFFC800)
```
