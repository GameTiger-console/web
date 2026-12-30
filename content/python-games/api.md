+++
title = "Core Game API"
description = "Game class lifecycle, input callbacks, scoring, state helpers, and MicroPython limits."
weight = 2

[extra]
card_image = "demos/python-menu.gif"
card_kind = "visual"

+++

Subclass `Game` from `gametiger` and pass your class to `run(MyGame)`. The engine automatically handles starting, pausing (**Start**), retrying, high scores, and exiting (**Select**).

## Lifecycle Callbacks

Only `on_start` and `on_draw` are required.

| Method | When It Runs |
|---|---|
| `on_start(self)` | Start of each round—initialize state here |
| `on_draw(self, screen)` | Every frame (~60 fps)—draw the full screen |
| `on_tick(self)` | Fixed interval configured with `self.set_tick_time(ms)` |
| `on_update(self, ms)` | Every frame, with elapsed milliseconds since last frame |
| `on_key(self, key)` | When a button is pressed |
| `on_key_held(self, key)` | Repeatedly while a button is held |
| `on_key_released(self, key)` | When a button is released |

Key constants: `KEY_UP`, `KEY_DOWN`, `KEY_LEFT`, `KEY_RIGHT`, `KEY_A`, `KEY_B`.

## Built-in `self` Helpers

| Property / Method | Purpose |
|---|---|
| `self.score` | Current round score (starts at `0`) |
| `self.high_score` | Best saved score on the card (read-only) |
| `self.level` | Selected level starting at `1` (read-only) |
| `self.set_tick_time(ms)` | Interval between `on_tick` calls |
| `self.tick_part` | Progress (`0.0`–`1.0`) toward the next `on_tick` |
| `self.wait_for_start()` | Show *"Press A to start"* before the first round |
| `self.is_held(key)` | `True` while `key` is currently held |
| `self.set_key_repeat(delay_ms, interval_ms)` | Configure `on_key_held` repeat timing |
| `self.game_over(text=, sound=)` | End round (optional text up to 31 chars & sound) |
| `self.game_won(text=)` | End round with *"You won"* (or custom text) |
| `self.pause()`, `self.is_playing()` | Pause game / check if active |
| `self.burst(...)`, `self.shake(...)` | Particle burst and screen shake effects |
| `self.save_data(data)`, `self.load_data(default)` | Persist progress to the SD card |
| `self.set_music(melody, bass=)` | Play RTTTL chiptune music during play |

## Runtime Limits

- **Heap (~48 KB):** Variables, lists, and inline `Image` objects share ~48 KB (2 bytes per pixel). Packed PNG `Sheet` assets ([Graphics, Pictures & Motion](/python-games/graphics/#png-sprite-sheets-pictures-game)) live in flash and take **0 bytes** of RAM.
- **Large classes:** Scripts are parsed one class/function at a time. Split classes longer than ~200 lines using inheritance (`class Base(Game):` → `class MyGame(Base):`).
- **MicroPython subset:** Includes `math`, `array`, `collections`, `struct`. No multi-file imports; recursion depth is ~20; integers fit ~30 bits. See the [MicroPython differences guide](https://docs.micropython.org/en/latest/genrst/index.html) and [built-in game sources](https://github.com/GameTiger-console/micropython/tree/main/games) for working examples.
- **Debugging:** `print()` and full tracebacks write to the USB serial port.
