# Grid Color Test

Checks whether iii on the FREEPOET Grid can set per-key color.

1. Boot the grid into iii mode, plugged into the PC (hold the corner key nearest USB-C while plugging in; look for the plasma animation).
2. Open greenhouse.vfmod.com in Chrome or Edge and connect, **or** run `pip install monome-diii`, then `diii`.
3. Type `print(grid_led)` – should print a function (console works).
4. Type `print(grid_led_rgb)` – a function means per-key color; `nil` means brightness levels plus one tint.
5. List any color functions:
   ```lua
   for k in pairs(_G) do if k:find("color") or k:find("rgb") then print(k) end end
   ```
6. If step 4 gave a function, try:
   ```lua
   grid_led_rgb(1, 1, 255, 0, 0)
   grid_refresh()
   ```
   The top-left key should turn red.

## Results (Nov 29, 2026)

- Step 4: `grid_led_rgb` is `nil`, so there's no per-key color.
- Step 5: the only color function is `grid_color`. `grid_color(r, g, b)` (0–255 each) tints the **whole grid** one color, e.g. `grid_color(255,0,0)` turns everything red. Each key still has its own brightness (0–15).
- Grid functions in this firmware: `grid_led`, `grid_led_all`, `grid_led_get`, `grid_refresh`, `grid_intensity`, `grid_color`, `grid_size_x`, `grid_size_y`, `event_grid`.
- The Lua `debug` library isn't available on the grid.

**Update (Nov 30, 2026): per-key color works, through the palette.**

- After updating to firmware **260826**, the color-setting screen lets you set red, green and blue for each of the 16 brightness levels separately (on 260512 only the preset row responded).
- A key's brightness level picks its color. Test: level 3 set to green and level 7 to blue on the color screen, then `grid_led(1,1,3) grid_led(2,1,7)` in iii → one green key and one blue key at the same time.
- **Mapping:** iii brightness *n* = column *n + 1* on the color screen (counting columns 1–16 from the left, USB-C port on the left). Column 1 is level 0 (off); leave it black.
- Petri uses this as a 15-color palette. See the Petri palette in [[Petri Key Map]].
