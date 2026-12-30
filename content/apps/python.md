+++
title = "Python & Built-in Games"
description = "MicroPython runtime with six built-in games and custom .py scripts from the SD card."
weight = 1

[extra]
card_image = "img/icons/python.png"
card_kind = "icon"

+++

[`python.tiger`](https://github.com/GameTiger-console/micropython/releases/latest) (from [GameTiger-console/micropython](https://github.com/GameTiger-console/micropython)) runs MicroPython games on GameTiger—both six built-in games (stored in flash, no SD card required) and your own `.py` scripts from the `python/` folder on the microSD card.

## Built-in Games

Every built-in game is written in Python using the `gametiger` module, so you can read or modify them anytime.

<div class="media-grid">
  <figure class="media-item">
    <img src="/demos/python-blocks.gif" alt="Blocks built-in game">
    <figcaption>Blocks</figcaption>
  </figure>
  <figure class="media-item">
    <img src="/demos/python-garden-snake.gif" alt="Garden Snake built-in game">
    <figcaption>Garden Snake</figcaption>
  </figure>
  <figure class="media-item">
    <img src="/demos/python-2048.gif" alt="2048 built-in game">
    <figcaption>2048</figcaption>
  </figure>
  <figure class="media-item">
    <img src="/demos/python-minesweeper.gif" alt="Minesweeper built-in game">
    <figcaption>Minesweeper</figcaption>
  </figure>
  <figure class="media-item">
    <img src="/demos/python-ninja-frog.gif" alt="Ninja Frog built-in game">
    <figcaption>Ninja Frog</figcaption>
  </figure>
  <figure class="media-item">
    <img src="/demos/python-tic-tac-toe.gif" alt="Tic Tac Toe built-in game">
    <figcaption>Tic Tac Toe</figcaption>
  </figure>
</div>

## Running Your Own Python Games

1. Copy any `.py` (or `.game` bundle with pictures) into `python/` on the microSD card—or use **Settings → USB storage**.
2. Open **Python** on the home screen; your scripts appear alphabetically alongside the built-in games.
3. Copying a file with the same name as a built-in game temporarily overrides it until you delete or rename it.

| Key | Action |
|---|---|
| **Arrows / A / B** | Game controls |
| **Start** | Pause |
| **Select** | Leave game (hold to stop a hung script) |

Ready to create your own? Head to [Python Games → Quickstart & Simulator](/python-games/quickstart/).
