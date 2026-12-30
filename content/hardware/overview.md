+++
title = "Hardware Overview (V3 & V4)"
description = "Specifications for the built RP2040 V3 console and upcoming RP2350 V4."
weight = 1

[extra]
card_image = "img/photos/console-menu.jpg"
card_kind = "visual"

+++

<div class="media-grid cols-2">
  <figure class="media-item">
    <img src="/img/photos/console-menu.jpg" alt="GameTiger V3 front" style="image-rendering:auto">
    <figcaption>GameTiger V3 (RP2040)</figcaption>
  </figure>
  <figure class="media-item">
    <img src="/img/photos/pcb-back.jpeg" alt="GameTiger V3 PCB back" style="image-rendering:auto">
    <figcaption>Custom V3 Circuit Board</figcaption>
  </figure>
</div>

## V3 Specifications (Built & Verified)

| Subsystem | Specification |
|---|---|
| **MCU** | Raspberry Pi RP2040 @ 266 MHz, 264 KB SRAM |
| **Flash** | 8 MB QSPI |
| **Display** | 320 × 240 IPS LCD, ST7789 driver |
| **Inputs** | D-Pad (4 directions), A, B, Start, Select + Power/Boot/Reset |
| **Audio** | Onboard speaker driven by PAM8302A amplifier via PWM |
| **Storage** | microSD slot driven by PIO (up to 33 MHz, ~4 MB/s sequential read) |
| **Power** | USB-C + onboard LiPo battery charger |

## V4 Status (In Development)

**Version 4** upgrades the board to an **RP2350** and is designed in KiCad 10 on the `main` branch of [GameTiger-console/hardware](https://github.com/GameTiger-console/hardware). It has not been fabricated or tested yet; V3 remains frozen at tag [`v3`](https://github.com/GameTiger-console/hardware/tree/v3).

Next: [PCB & Manufacturing](/hardware/pcb/) · [Case & Enclosure](/hardware/case/)
