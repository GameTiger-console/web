+++
title = "GameTiger SDK & Native Apps"
description = "Build standalone .tiger apps with gametiger_app(), app.json, and pack.py."
weight = 3

[extra]
card_image = "img/icons/gameboy.png"
card_kind = "icon"

+++

The [GameTiger SDK](https://github.com/GameTiger-console/sdk) is included as the `sdk/` submodule in the firmware and every native app repository.

## Screen-Based Apps (`gametiger_app`)

Apps like [gb-emu](https://github.com/GameTiger-console/gb-emu), [nes-emu](https://github.com/GameTiger-console/nes-emu), [micropython](https://github.com/GameTiger-console/micropython), and [media](https://github.com/GameTiger-console/media) use the full engine (`RomListScreen`, saves, theme, main loop):

```cmake
include(${CMAKE_CURRENT_LIST_DIR}/sdk/gametiger.cmake)
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
project(my_app LANGUAGES C CXX ASM)
pico_sdk_init()

add_executable(my_app src/registry.cpp src/icons.cpp)
target_include_directories(my_app PRIVATE src assets)
gametiger_app(my_app)
```

Custom-loop apps (like [doom](https://github.com/GameTiger-console/doom) or [x86](https://github.com/GameTiger-console/x86)) link only the board header, linker script (`sdk/linker/pico_flash_region.ld`), and selected drivers (`sdbus`, `sdcard`, `storage`). See [System Architecture](/developers/architecture/) for flash slot rules.

## Packaging a `.tiger` File

Create `app.json` describing your app's home-screen tile and optional key-hint screen:

```json
{
  "name": "My App",
  "text": "Short subtitle",
  "accent": "#4c66d8",
  "icon": "assets/icon.png",
  "largeIcon": "assets/icon-large.png",
  "keys": [
    ["Arrows", "Move"],
    ["A", "Action"]
  ]
}
```

Package with `pack.py` (requires Pillow and NumPy) and check free heap with `memory.sh`:

```bash
python3 sdk/tools/pack.py build/my_app.bin build/my_app.tiger app.json
sdk/tools/memory.sh build/my_app.elf 200
```

## Versioning Rules

- Bump `APP_VERSION` in `sdk/src/engine/applink.h` on breaking ABI changes (v3 requires respecting `appSlotEnd` for flash bundles).
- Only append new fields at the end of `Settings` (`savedata.h`) and new IDs at the end of `ScreenEnum` (`screen.h`)—never reorder.
