# Petri firmware: FREEPOET Grid + `grid_led_rgb`

`FP-Grid-260826-rgb.uf2` is FREEPOET's open-source Grid firmware ([FreepoetOfficial/FREEPOET-GRID](https://github.com/FreepoetOfficial/FREEPOET-GRID), GPL-3.0, commit `c9b5078`) with one addition: a Lua function for per-key color in iii mode.

```lua
grid_led_rgb(x, y, r, g, b)   -- x 1-16, y 1-8, r/g/b 0-255
grid_refresh()
```

- The color stays on that key until `grid_led` or `grid_led_all` next touch it. Those still use the brightness-level palette.
- `grid_intensity` still dims everything, including RGB keys.
- `device_version()` returns `v260503-iii-rgb`, so you can tell this build from the official one.
- Everything else is unchanged. The change is in `grid_led_rgb.patch`: 3 files, about 25 lines.

## Install

1. Unplug the Grid. Hold the button in the hole on the bottom with a thin probe, keep holding, and plug in USB-C.
2. Drag `FP-Grid-260826-rgb.uf2` onto the `RPI-RP2` disk. It ejects itself when done.
3. Your iii scripts, `init.lua` and the color palette are kept. They live after the firmware in flash, and this build ends in the same 64 KB block as the official 260826 (`0x50000`), so they stay at the same address.

**To undo:** do the same with FREEPOET's official `FP-Grid-260826.uf2` from freepoet.co.uk/grid.

## Test (diii, iii mode)

```lua
print(device_version())   -- v260503-iii-rgb
grid_led_all(0) for x=1,16 do for y=1,8 do grid_led_rgb(x,y,(x*16)%256,(y*32)%256,80) end end grid_refresh()
```

## How it was built

- Built with Pico SDK 2.2.0 (TinyUSB `86ad6e5`) and Ubuntu's `gcc-arm-none-eabi` 13.2.1, `-DPICO_BOARD=pico -DPICO_NO_PICOTOOL=1`.
- The UF2 was written from the `.bin` with family ID `0xe48bff56` (RP2040).
- Ubuntu's newlib doesn't use retargetable locking, so `src/newlib_locks.c` compiles to nothing, which is fine.
- Checked against the official 260826 file:
  - The boot2 block (flash-chip setup) is identical.
  - The same iii version (`v1.1.2`) and internal version tag (`v260503`) are present.
  - The family ID and start address are the same.
- The official file is about 11 KB bigger, from their different toolchain and SDK, but it fills the same flash block.
- **Tested on hardware (Dec 15, 2026):** `device_version()` prints `v260503-iii-rgb`, and the gradient test lights every key in its own color.
