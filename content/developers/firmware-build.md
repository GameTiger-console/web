+++
title = "Building the Firmware"
description = "Arm toolchain, Pico SDK 2.3.1, CMake builds, and asset generation."
weight = 2

[extra]
card_image = "demos/home-menu.gif"
card_kind = "visual"

+++

## Prerequisites

**macOS ([Homebrew](https://brew.sh)):**
```bash
brew install git cmake
brew install --cask gcc-arm-embedded
```

**Debian / Ubuntu:**
```bash
sudo apt-get update
sudo apt-get install git cmake build-essential gcc-arm-none-eabi \
  libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib
```

## Clone & Build

Clone [GameTiger-console/firmware](https://github.com/GameTiger-console/firmware) and [Pico SDK 2.3.1](https://github.com/raspberrypi/pico-sdk/tree/2.3.1):

```bash
git clone --recurse-submodules https://github.com/GameTiger-console/firmware GameTiger
git clone -b 2.3.1 https://github.com/raspberrypi/pico-sdk
git -C pico-sdk submodule update --init lib/tinyusb
export PICO_SDK_PATH=$PWD/pico-sdk

cd GameTiger
# Lite firmware (GameTiger.uf2)
cmake -S firmware -B build
cmake --build build -j4

# Full firmware with latest .tiger apps bundled (GameTiger-full.uf2)
cmake -S firmware -B build -DGAMETIGER_APPS=ON
cmake --build build -j4
```

`picotool` 2.3.0+ is fetched automatically if not installed (pass `-DPICOTOOL_FORCE_FETCH_FROM_GIT=1` if an older system version conflicts).

## Assets, Icons & Fonts

- **Sprites:** `python tools/sprite.py` regenerates C++ headers in `firmware/assets/generated/`.
- **3D Voxel Icons:** `tools/models.py` generates `.obj` meshes and `tools/render_icons.sh` renders pixel-art PNGs via Blender.
- **Fonts:** `sdk/tools/font.py` regenerates `sdk/assets/generated/fonts.h` (commit font changes in `sdk` first).
