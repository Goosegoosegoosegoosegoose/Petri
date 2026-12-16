![Petri](assets/petri_banner.png)

# Petri

**push buttons, make sound · experimental noise playground**
A S.C.I.E.N.C.E. lab project.

Petri is a piano roll sequencer on a FREEPOET Grid, with a Tulip Creative Computer as its screen, knobs and CV outputs. The grid holds the patterns and plays them over USB MIDI; the Tulip turns notes into gates and triggers for the Dreadbox Alecto and Herbs and Stones Gentle Wham.

## Parts of the project

| Part | What it is | Lives in |
|---|---|---|
| Petri grid | iii Lua scripts on the FREEPOET Grid: the sequencer, a Loopy Pro controller, the boot animation | `grid/` |
| Petri Tulip | Python on the Tulip: CV outs through Mabee DACs, splash screen; later the display and the 8 encoders | `tulip/` |
| Grid firmware | FREEPOET firmware plus `grid_led_rgb` for true per-key RGB | `firmware/` |
| Petri link | grid ↔ iPad (Mozaic) sync experiment, on hold | `grid/petri_link.lua`, `ipad/` |

## Big picture

- **Piano roll:** 8 tracks, scale-folded pitch rows, notes drawn with length, a moving playhead, kit tracks for drums.
- **Color zones:** every kind of control has its own color, so whole groups can be found at a glance. Per-key color is a must.
- **Tulip:** CV outs now; next, a screen that labels everything and 8 encoders (M5Stack 8-Encoder unit) for deep editing.
- **Euclid mode:** T-1 style generative tracks (Steps, Pulses, Rotate, Repeats, Voicing, Range…), set on the Tulip's encoders.
- **Response mode:** call and response with you playing live: Answer, Echo, Canon, Counterpoint.
- **EM-K9:** fixed performance knobs (e.g. pulses per track, swing).

## Files

- `grid/petri.lua` – the sequencer: 8 tracks, piano roll, settings page (tap SET), color zones, own clock or external MIDI clock, auto-save. Uses per-key RGB when the RGB firmware is on, the 16-level palette otherwise. Sends its state as CCs 100–108 on channel 16 for the Tulip screen.
- `grid/compact/petri.lua` – the same sequencer with comments stripped: **upload this one to the Grid** (smaller, loads with less memory). Rebuild with `python3 tools/strip_lua.py grid/petri.lua grid/compact/petri.lua`
- `grid/loopygrid.lua` – the grid as a Loopy Pro controller (clips, mutes, stops, transport) with colored feedback
- `grid/petri_boot.lua` – 16×8 Petri boot animation for iii
- `grid/petri_link.lua` + `ipad/petri_link_mozaic.txt` – grid ↔ Mozaic link test (on hold)
- `tulip/petri_cv.py` – Tulip CV: tracks 7–8 → Alecto triggers, track 6 → Gentle Wham A–F, through Mabee DACs on an I2C multiplexer
- `tulip/petri_splash.py` + `assets/petri_splash.png` – Tulip splash screen (add `import petri_splash` to `boot.py`)
- `firmware/` – FREEPOET Grid firmware with `grid_led_rgb(x,y,r,g,b)` (patch + .uf2 + install notes)
- `docs/Petri - Full Build Guide.pdf` – **the full build:** Grid + Tulip (with battery), then the knobs (PaHub + 8-Encoder), then CV, with a test at every stage
- `docs/Petri Features.md` – feature list, from next up to someday
- `docs/Euclid Mode.md` – Euclid mode design (T-1 style)
- `docs/Response Mode.md` – Response mode design (call and response)
- `docs/` – also the cheat sheet, key map, link protocol, grid color test, Tulip CV setup, KeyStep Pro integration
- `assets/` – official logo, README banner, Tulip splash, mascot art and editable mascot (SVG)

## Limits worth knowing

- A single iii script upload is capped at 32,767 bytes; bigger code gets split into files loaded with `require("file.lua")`.
- Lua on the grid has roughly 200 KB of RAM; `mem()` in diii shows how much is in use.

## Status (Dec 15, 2026)

- [x] Name, mascot and logo
- [x] Grid shows up as USB MIDI in iii mode
- [x] Sequencer on the grid (`grid/petri.lua`) with color zones and a settings page
- [x] Per-key color through the Grid's level palette (firmware 260826)
- [x] RGB firmware built (`firmware/`)
- [x] RGB firmware flashed and working: true per-key color
- [ ] Test the grid and EM-K9 together through the hub on the Tulip
- [ ] First Tulip CV test (Alecto, Gentle Wham)
- [ ] Tulip screen: labels, scale/root, BPM, overview
- [ ] Tulip encoders (M5Stack 8-Encoder + PaHub)
- [ ] Euclid mode
- [ ] Response mode
