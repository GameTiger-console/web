+++
title = "Media Player"
description = "Stream full-screen 30 fps color video with audio from the microSD card."
weight = 4

[extra]
card_image = "img/icons/media.png"
card_kind = "icon"

+++

[`media.tiger`](https://github.com/GameTiger-console/media/releases/latest) (from [GameTiger-console/media](https://github.com/GameTiger-console/media)) streams full-screen 320×240 color videos with sound at 30 fps directly from the microSD card using GameTiger's `.gtv` format.

<div class="media-grid cols-2">
  <figure class="media-item">
    <img src="/demos/bad-apple.gif" alt="Bad Apple shadow animation playing on GameTiger Media Player">
    <figcaption>Bad Apple!! (Japanese shadow animation)</figcaption>
  </figure>
  <figure class="media-item">
    <img src="/demos/big-buck-bunny.gif" alt="Big Buck Bunny playing on GameTiger Media Player">
    <figcaption>Big Buck Bunny</figcaption>
  </figure>
</div>

> *Big Buck Bunny* is © 2008 [Blender Foundation](https://peach.blender.org) ([CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)). *Bad Apple!!* is a shadow animation by Anira to the song by Alstroemeria Records, from *Touhou Project* by ZUN. Videos are not bundled—convert your own with `video.py` below.

## Converting Videos

Use `tools/video.py` from the [media repository](https://github.com/GameTiger-console/media) (requires `ffmpeg` and `numpy`):

```bash
python3 tools/video.py movie.mp4              # Writes movie.gtv (letterboxed)
python3 tools/video.py movie.mp4 --fill       # Crops sides to fill 4:3 screen
python3 tools/video.py movie.mp4 --rate 500   # Lower bitrate for slower SD cards
```

Copy the resulting `.gtv` file into `videos/` on your microSD card and open **Media** on the home screen. Default bitrate is 800 KB/s (up to ~48 MB/min, much smaller for animation).

## Controls

| Key | Action |
|---|---|
| **A / Start** | Pause / Resume |
| **Left / Right** | Seek ±10 seconds (snaps to 2-second keyframes) |
| **B / Select** | Back to video list |
