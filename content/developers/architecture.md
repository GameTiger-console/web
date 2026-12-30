+++
title = "System Architecture"
description = "How the firmware, apps, shared SDK, and hardware fit together."
weight = 1

[extra]
card_image = "img/photos/pcb-back.jpeg"
card_kind = "visual"

+++

The [firmware](https://github.com/GameTiger-console/firmware) runs the home screen and launches one `.tiger` app at a time. Firmware and apps use the same [GameTiger SDK](/developers/sdk/) for the screen, controls, sound, and storage.

<figure class="arch-diagram" aria-labelledby="architecture-diagram-title">
  <figcaption id="architecture-diagram-title">GameTiger, layer by layer</figcaption>
  <div class="arch-runtime">
    <div class="arch-card arch-firmware">
      <span class="arch-label">Resident firmware</span>
      <strong>Home screen</strong>
      <span>Finds and launches apps</span>
    </div>
    <div class="arch-handoff" aria-label="Launch and return">
      <span class="arch-arrow-wide" aria-hidden="true">⇄</span>
      <span class="arch-arrow-narrow" aria-hidden="true">↕</span>
      <small>Launch / return</small>
    </div>
    <div class="arch-card arch-app">
      <span class="arch-label">Active app</span>
      <strong>One <code>.tiger</code> app</strong>
      <span>Python, emulators, Doom, or PC</span>
    </div>
  </div>
  <div class="arch-connector" aria-hidden="true">Both use ↓</div>
  <div class="arch-layer arch-sdk">
    <span class="arch-label">Shared code</span>
    <strong>GameTiger SDK</strong>
    <span>Screen · controls · sound · storage</span>
  </div>
  <div class="arch-connector" aria-hidden="true">Runs on ↓</div>
  <div class="arch-layer arch-board">
    <span class="arch-label">Hardware</span>
    <strong>V3 RP2040 board</strong>
    <span>Display · speaker · microSD · USB-C</span>
  </div>
</figure>

## Flash Memory Map (8 MB)

| Region | Purpose |
|---|---|
| `0x10000000` – `0x1017EFFF` | Resident firmware (home screen, Settings, About, USB storage) + early bundled `.tiger` apps |
| `0x1017F000` | `AppBundle` table ([`applink.h`](https://github.com/GameTiger-console/sdk/blob/main/src/engine/applink.h)) indexing flash-bundled apps in `GameTiger-full.uf2` |
| `0x101C0000` – `0x101FFFFF` | Dedicated flash save area for standalone apps (e.g., [Doom](/apps/doom/)) |
| `0x10200000` – `appSlotEnd` | Active `.tiger` app execution slot (up to 4992 KB); free tail space is used for ROM copies or x86 page cache |
| Last 64 KB (`SAVE_AREA_SIZE`) | Shared `SaveData` (Settings & high scores) + fallback game save slots (`GAME_SAVE_AREA_SIZE`) |

## Launching & Returning From `.tiger` Apps

1. The home screen scans bundled apps (`AppBundle`) and `apps/*.tiger` on the microSD card (SD copies override flash copies of the same name).
2. Selecting an app copies its payload into `0x10200000` (skipped if already resident), writes a magic note into a watchdog scratch register, and resets the RP2040.
3. On boot, the first line of `main()` checks the watchdog register and jumps straight to the app's vector table (`sdk/src/drivers/program.cpp`).
4. When the user exits, the app writes a return note and resets back into the firmware home screen. Power-cycling always returns to the home screen.

## microSD & USB Storage

The microSD slot is driven by a custom PIO state machine (`sdbus.pio`) running at up to **33 MHz** (~4 MB/s sequential reads on V3) with [FatFs](https://elm-chan.org/fsw/ff/) on top. Opening **Settings → USB storage** dynamically re-enumerates USB with a Mass Storage interface alongside serial logging and `picotool`.
