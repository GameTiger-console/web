+++
title = "Physics, Effects & Audio"
description = "Tilemap physics, particle bursts, screen shake, levels, saved progress, and RTTTL music."
weight = 4

[extra]
card_image = "demos/python-garden-snake.gif"
card_kind = "visual"

+++

## Tilemap Physics (`World` & `Body`)

Built-in 2D AABB collision makes platformers and maze games fast and concise:

```python
def on_start(self):
    self.world = World(CELLS, 40, 16)
    self.body = Body(20, 50, 18, 24)
    self.body.gravity = 900

def on_update(self, ms):
    self.body.vx = 120 * (self.is_held(KEY_RIGHT) - self.is_held(KEY_LEFT))
    self.world.move(self.body, ms)

def on_key(self, key):
    if key == KEY_A and self.body.on_ground:
        self.body.vy = -300
```

- `World(cells, columns, size=16, platforms=(), passable=())` — `0` is empty, `platforms` stop downward motion only (drop through with `body.drop = True`), and `world.is_solid(x, y)` checks tiles.
- `Body(x, y, w, h)` — Exposes `x`, `y`, `vx`, `vy`, `gravity`, `on_ground`, `on_ceiling`, `on_wall` (`-1`, `0`, `1`), and `body.touches(other)`.

## Particles & Screen Shake

- `self.burst(x, y, color, count=12, speed=80, gravity=160)` — Spawns up to 64 active particles rendered automatically on top of your frame.
- `self.shake(strength=4, ms=300)` — Camera shake effect.

## Multi-Level Games

Add a comment within the first 500 characters of your `.py` file to enable a level picker (up to 6 levels):

```python
# Levels: Easy, Normal, Hard
```

Read the chosen level via `self.level` (`1`, `2`, `3`, ...).

## Saving Progress

Store numbers, strings, lists, tuples, or dicts (up to 2047 characters of `repr(data)`) on the microSD card:

```python
def on_start(self):
    self.progress = self.load_data({"stage": 1, "coins": 0})

def stage_done(self):
    self.progress["stage"] += 1
    self.save_data(self.progress)
```

High scores are saved automatically without calling `save_data`.

## Sound Effects & RTTTL Music

Play built-in sound effects with `play_sound(...)`:
`SOUND_CLICK`, `SOUND_SELECT`, `SOUND_MOVE`, `SOUND_DROP`, `SOUND_PICKUP`, `SOUND_BONUS`, `SOUND_JUMP`, `SOUND_HIT`, `SOUND_EXPLOSION`, `SOUND_WIN`, `SOUND_LOSE`.

Set looping chiptune music in `on_start` using RTTTL strings (optional bass track):

```python
self.set_music(
    "Lead:d=8,o=5,b=140:c,e,g,4c6,p,4g",
    "Bass:d=4,o=3,b=140:c,g,c,8g",
)
```

Use `random_int(n)` for integers from `0` to `n - 1`. See the six [built-in Python games](https://github.com/GameTiger-console/micropython/tree/main/games) for full examples of physics, music, and saves in action.
