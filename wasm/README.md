# GameTiger v3 web target

Open **Play** on the Zola site. The checked-in module runs from static hosting over HTTPS or localhost. It needs WebAssembly, module workers and synchronous OPFS file handles. Sound starts on a user gesture.

The module links the firmware splash, carousel, settings and About screens, SDK framebuffer, mixer, save system, FatFs and application sources. The web registry links apps at build time. ARM UF2 and .tiger machine code require a hardware build. The web target includes Python, GB/GBC, NES, GTV and a tiny386 disk player. Doom is outside this build. The PC player uses direct arrow, Enter, Backspace and Space controls mapped to the console buttons. Select leaves the PC. Its disk writes persist and guest RAM is volatile.

The Settings screen reports virtual USB power. The sidebar provides card access. Hardware USB mass-storage enumeration, battery discharge and timing measurements require a hardware-level test.

The worker owns a 1 GiB FAT32 disk image and flash backing file in the origin-private filesystem. The sidebar and firmware use the same FatFs instance. Imports create new files in the displayed folder. Reopen an app to rescan its list. Copy scripts to /python, cartridges to /roms, GTV to /videos and bootable images to /x86/disks. The first card contains a single original CC0 input tester. Browser site-data removal clears the card and settings.

## Rebuild

Place the GameTiger repositories listed below beside this web checkout and initialize the firmware SDK submodule. Install Emscripten, CMake, Make and Python with Pillow. From the web repository run

```sh
export EM_CACHE="$PWD/.cache/emscripten"
emcmake cmake -S wasm -B .cache/wasm -G 'Unix Makefiles' -DCMAKE_BUILD_TYPE=MinSizeRel
cmake --build .cache/wasm --parallel
zola serve
```

The build emits console.mjs and console.wasm under static/console. The orthographic PCB render uses pcb/GameTigerPCB.blend with docs/pcb-front.png as its solder-mask texture, both from the hardware v3 tag. Keep software notices with the distributed bundle.

## Source revisions for the bundled build

- firmware c736e60535ff2245e1a3c3d341a4f9ec32fb8f8c
- firmware/sdk 4832702044a3466eeb39bb25947d5958febb9686
- micropython ebf9603102d21e80f2b1f7fe790eff1e9dada50a
- gb-emu 18c7e2dacedb17849ee4370f104ef104ba536382
- nes-emu f3e50894635db33b0ca2004a6244bac8efbd93c9
- media 047e9b8c013b48bea346037e3f4271731f2cb53d
- x86 c0c3d8a9e63ec9b1504684324fdc722f87f4faa2
