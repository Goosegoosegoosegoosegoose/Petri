# Launch Control XL 3

One column per track. It changes what plays, never your notes. **Not tried on the real hardware yet.**

## Connect it

1. XL 3 **MIDI Out** (5-pin) to the Tulip's **MIDI IN** (3.5 mm). You need a 5-pin to 3.5 mm **Type A** cable or adapter.
2. Power the XL 3 from a phone charger, not the Tulip's hub. On the hub, the Tulip might pick it instead of the grid.
3. On the XL 3, press **Mode**, then button 16. Press Mode again.
4. Run `tulip.upgrade()` on the Tulip if it says it's too old for the XL 3.

Move a fader: the Tulip's header shows the track and the value, and "XL 3: on" appears above the boxes. If there's a hum, plug both into the same outlet, or use a ground loop isolator on the MIDI cable.

## What everything does (mode 16)

| Control | Job |
|---|---|
| Top knobs | **REPEAT**: off, x2, x3, x4, x6 |
| Middle knobs | **SWING**: off, light, medium, hard |
| Bottom knobs | **SHORTEN**: shorter notes |
| Faders | **NOTES**: all the way up = everything. Coming down, in-between notes go first, then the 16ths, then the 8ths. The bar's first beat goes last, then it's silent |
| Upper buttons | Choose the track |
| Lower buttons | Mute |
| Track left / right | Previous / next track |
| Page up / down | Previous / next tab, or bar on Biblion |
| Play | Play / stop |

All knobs: all the way left = off. Record does nothing yet.

Levels aren't saved. Petri starts with everything played as written, and a fader counts from the first time you move it. PRINT writes the engine's own notes, without these changes.

## Optional: bottom knobs for the EUC and Taxis tabs

Then they turn the 8 boxes at the bottom of the Tulip's screen, instead of SHORTEN.

1. On your PC, open Novation Components and update the XL 3 (Relative needs firmware 1.2 or newer).
2. Make a Custom Mode with these numbers, all on MIDI channel 16: faders CC 5-12, top knobs 13-20, middle knobs 21-28, upper buttons 37-44, lower buttons 45-52.
3. Bottom knobs: CC **53-60**, and under Advanced, **Relative**.
4. Send it to the XL 3 and pick it with Mode. Mode 16 still has SHORTEN.

## If something's off

- **A mute needs two presses:** set `TOGGLE = True` in `petri_xl.py`.
- **The bottom knobs are too fast or slow on the tabs:** change `TURN`.
- **Nothing happens:** the mode's Output Port has to be DIN 1 or All (Shift + Mode).

Code: `tulip/petri/petri_xl.py`, `grid/p_mix.lua`. Tests: `tools/xl_test.py`, `tools/mix_test.lua`.
