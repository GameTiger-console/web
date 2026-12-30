+++
title = "Testing & QEMU Emulator"
description = "Host sanitizer tests, rp2040js timing checks, and the QEMU gametiger-v3 machine."
weight = 4

[extra]
card_image = "demos/nes-demo.gif"
card_kind = "visual"

+++

GameTiger has three complementary verification layers: fast host tests, cycle-level `rp2040js` checks, and the full QEMU `gametiger-v3` console emulator.

## 1. Host Tests (Sanitizers)

The firmware, SDK, and every app repo include a `tests/run.sh` suite that compiles with host driver mocks and AddressSanitizer/UBSan:

```bash
firmware/tests/run.sh
firmware/tests/run.sh screenshots   # Also saves rendered screens & audio
```

## 2. Cycle-Accurate Timing (`rp2040js`)

`firmware/tools/emulator` runs real UF2/ELF binaries on [rp2040js](https://github.com/wokwi/rp2040js) to measure real RP2040 timing and flash cache behavior:

```bash
cd firmware/tools/emulator && npm ci
QUIET=1 npx tsx firmware.ts ../../build/GameTiger.uf2 ../../build/GameTiger.elf out "1:splash,1.6:home" 50
```

## 3. QEMU Console Emulator (`gametiger-v3`)

The [emulator repository](https://github.com/GameTiger-console/emulator) maintains clean patches on top of [2xs/qemu-rp2040-pico](https://github.com/2xs/qemu-rp2040-pico) adding the ST7789 display, PIO, PWM audio, ADC battery, buttons, and microSD card.

```bash
# macOS: brew install ninja pkgconf glib pixman
git clone https://github.com/GameTiger-console/emulator
cd emulator
scripts/setup.sh && scripts/build.sh
```

Run interactively or execute the full visual regression suite:

```bash
build/qemu-system-arm -M gametiger-v3 -kernel GameTiger-full.uf2 -display cocoa,zoom-to-fit=on
python3 firmware/tools/qemu/test.py
```

The website's own demo GIFs and screenshots are also captured directly from this QEMU emulator using `scripts/run_all.py` in [GameTiger-console/web](https://github.com/GameTiger-console/web).
