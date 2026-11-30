![Petri](assets/petri_banner.png)

# Petri

**push buttons, make sound · experimental noise playground**
A S.C.I.E.N.C.E. lab project.

Petri is a hands-on music rig built around a FREEPOET Grid, an iPad and a Tulip Creative Computer. The goal is a Deluge-style piano-roll sequencer on the grid that stays in two-way sync with the iPad, and that eventually drives the Dreadbox Alecto through Tulip CV outputs.

## Parts of the project

| Part | What it is | Lives in |
|---|---|---|
| Petri grid | iii Lua scripts on the FREEPOET Grid (piano roll, transport, boot animation) | `grid/` |
| Petri link | the iPad side: Mozaic prototype first, maybe a Swift Playgrounds app later | `ipad/` |
| Petri Tulip | Python on the Tulip: splash screen, AMY synth, Mabee DAC CV outs | `tulip/` |

## Big picture

- **Piano roll like the Deluge:** scale-folded pitch rows, notes drawn with length, a moving playhead.
- **Transport and navigation on the grid:** play, stop, record, scroll, octave, zoom, track select.
- **Two-way link:** edits on the grid show on the iPad and vice versa. The iPad program holds the pattern; the grid mirrors and edits it over a shared MIDI/SysEx message protocol.
- **Host:** Loopy Pro or Cubasis plays the output, handles audio loops and effects, and shares the clock.
- **Long-term:** the grid sequencer and the iPad side drive the Tulip, and the Tulip's Mabee DAC CV outs play the Alecto.

## Files

- `grid/petri_boot.lua` – 16×8 Petri boot animation for iii (any key skips; brightness levels — colors come from the Grid's palette)
- `grid/petri_link.lua` – link test v0.1, grid side: one track, one bar, 7 rows of C major; upload with diii, then `first("petri_link.lua")` to run it at startup
- `ipad/petri_link_mozaic.txt` – link test v0.1b, iPad side: paste into Mozaic and tap Upload. AUM routing: grid → Mozaic, Mozaic → grid, Mozaic → synth (ch 1)
- `tulip/petri_splash.py` + `assets/petri_splash.png` – Tulip splash screen (add `import petri_splash` to `boot.py`)
- `assets/petri_logo.jpg` – **official logo** (mascot + wordmark)
- `assets/` – also the README banner, Tulip splash, mascot-only art (JPG) and editable mascot (SVG)
- `firmware/` – FREEPOET Grid firmware with `grid_led_rgb(x,y,r,g,b)` for per-key RGB in iii (patch + .uf2)
- `docs/` – cheat sheet, link protocol, grid key map, grid color test, Tulip CV setup

## Status (Nov 29, 2026)

- [x] Name, mascot and logo done
- [x] Tulip CV parts ordered
- [x] Mozaic bought
- [x] Grid color test: per-key color works through the palette on firmware 260826 (each brightness level = a color)
- [ ] Set up the Petri palette on the Grid (`docs/Petri Key Map.md`)
- [ ] Flash and test the `grid_led_rgb` firmware (`firmware/`)
- [x] Grid shows up as MIDI on the iPad in iii mode (AUM)
- [x] Draft the two-way message protocol (`docs/Petri Protocol.md`)
- [x] Draft the grid key map (`docs/Petri Key Map.md`)
- [x] Mozaic + iii link test working: tap to add/remove notes, plays in AUM
- [ ] Link v0.2: full key map (gestures, transport row, 8 tracks, scroll, zoom, scales)
- [ ] First Tulip CV test when parts arrive
