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

**Decision for Petri:** per-key brightness for everything, plus a whole-grid tint showing the selected track's color. Red tint while recording.
