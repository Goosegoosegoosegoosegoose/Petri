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

## Results

- Step 4:
- Step 5:
