"""Build the firmware carousel from each linked app's own icon."""
from pathlib import Path
import sys
from PIL import Image

root, output = map(Path, sys.argv[1:])
output.mkdir(exist_ok=True, parents=True)
for name, size, suffix in [('menu', 48, ''), ('large', 96, '-large')]:
    base = root / 'firmware/assets/sprites/menu'
    icons = [base / f'{item}{suffix}.png' for item in ('settings', 'about')]
    icons += [root / app / f'assets/icon{suffix}.png'
              for app in ('micropython', 'gb-emu', 'nes-emu', 'media', 'x86')]
    sheet = Image.new('RGBA', (size * len(icons), size))
    for i, path in enumerate(icons):
        sheet.paste(Image.open(path).convert('RGBA').resize((size, size)), (i*size, 0))
    indexed = sheet.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
    palette = list(zip(*[iter(indexed.getpalette('RGBA'))]*4))
    sprite = name + 'Sprite'
    def array(kind, field, values):
        return f'const {kind} {field}[] = {{' + ','.join(map(str, values)) + '};\n'
    header = f'#pragma once\nconst int {sprite}Width={sheet.width}, {sprite}Height={size};\n'
    header += array('Color', sprite+'PaletteColors', (f'Color({r},{g},{b})' for r,g,b,_ in palette))
    header += array('uint8_t', sprite+'PaletteAlphas', (a for _,_,_,a in palette))
    header += array('uint8_t', sprite+'PixelData', indexed.tobytes())
    header += array('uint16_t', sprite+'SpriteData', (v for i in range(len(icons)) for v in (i*size,0,size,size)))
    header += array('uint16_t', name+'ItemFrames', range(len(icons)))
    (output / (sprite+'.h')).write_text(header)
