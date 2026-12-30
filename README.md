# GameTiger Website

Source for [gametiger.codetiger.in](https://gametiger.codetiger.in), built with [Zola](https://www.getzola.org/) using a custom low-JS GameTiger theme.

## Structure

- `config.toml` — Zola site configuration
- `content/` — Markdown pages organized by section
- `templates/` — Custom Tera HTML templates (homepage, section, docs page)
- `static/` — CSS, minimal vanilla JS, brand images, app icons, and generated demos
- `scripts/` — Per-page QEMU demo/GIF capture scripts (using `GameTiger-full.uf2`)

## Local Development

Install [Zola](https://www.getzola.org/documentation/getting-started/installation/) (`brew install zola` on macOS), then run:

```bash
zola serve
```

Build the static site to `public/`:

```bash
zola build
```

## Homepage Game Boy Capture

The Mario GIF on the homepage is a silent QEMU recording. To regenerate it, use your own local *Super Mario Bros. Deluxe* GBC ROM:

```bash
python3 scripts/demos/gameboy.py --mario-rom /path/to/your/game.gbc --output static/demos/gameboy-mario.gif
```

The ROM is not included in this website repository. Running the regular demo capture script without `--mario-rom` still generates the open source Matrix Rain capture used in the Game Boy guide.
