+++
title = "Developers"
description = "Build a native app, work on the firmware, or test GameTiger in QEMU."
sort_by = "weight"
weight = 5

[extra]
cards_heading = "Build and test"
nav_icon = "img/icons/x86.png"
sidebar_blurb = "SDK and testing"
content_after_cards = true

+++

You can start with a Python game or work directly with the C++ code. GameTiger V3 uses an RP2040, and each native app is a `.tiger` file that the firmware launches from the home screen.

## Choose your route

| You want to… | Start here |
|---|---|
| Make your first game without a compiler | [Python quickstart](/python-games/quickstart/) and [game API](/python-games/api/) |
| Build or change a native app | [Build an existing app](#build-an-existing-native-app), then read the [SDK guide](/developers/sdk/) |
| Change the home screen or board support | [Build the firmware](/developers/firmware-build/) and read the [system architecture](/developers/architecture/) |
| Test without a console | [Desktop simulator](/python-games/quickstart/#desktop-simulator-no-hardware-required) for Python; [QEMU and host tests](/developers/testing-qemu/) for firmware and native apps |

## Build an existing native app

The [Game Boy app](https://github.com/GameTiger-console/gb-emu) is a useful example. It uses the shared SDK and its build script produces `gameboy.tiger`.

1. Install the Arm toolchain, CMake, Python, Pillow, and NumPy. Follow the [firmware build prerequisites](/developers/firmware-build/#prerequisites) and the [SDK packaging requirements](/developers/sdk/#packaging-a-tiger-file).
2. Clone [Pico SDK 2.3.1](https://github.com/raspberrypi/pico-sdk/tree/2.3.1), set `PICO_SDK_PATH` to its directory, then build:

   ```sh
   git clone --recurse-submodules https://github.com/GameTiger-console/gb-emu
   cd gb-emu
   export PICO_SDK_PATH=/path/to/pico-sdk
   ./build.sh
   ```

3. Copy `build/gameboy.tiger` into `apps/` on a FAT32 microSD card. The app appears on the GameTiger home screen. Add your own `.gb` or `.gbc` files to `roms/` if you want to run games.

For your own app, start with the [SDK build and packaging guide](/developers/sdk/). Read [System Architecture](/developers/architecture/) before changing flash layout, app loading, or saved data.

## Test as you work

Run `tests/run.sh` in the app or firmware repository for fast host checks. The [QEMU guide](/developers/testing-qemu/) explains how to run the V3 console emulator and capture its screen without hardware. When you have a board, test the final `.tiger` file there too.
