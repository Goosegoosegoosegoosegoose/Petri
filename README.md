![Petri](assets/petri_banner.png)

# Petri

**push buttons, make sound · experimental noise playground**
A S.C.I.E.N.C.E. lab project.

Petri is a piano roll sequencer on a FREEPOET Grid, with a Tulip Creative Computer as its screen, knobs and CV outputs. The grid holds the patterns and plays them over USB MIDI; the Tulip turns notes into gates and triggers for the Dreadbox Alecto and Herbs and Stones Gentle Wham.

## Parts of the project

| Part | What it is | Lives in |
|---|---|---|
| Petri grid | iii Lua scripts on the FREEPOET Grid: the sequencer, a Loopy Pro controller, the boot animation | `grid/` |
| Petri Tulip | Python on the Tulip: start picture, display, 8 knobs, CV outs through Mabee DACs | `tulip/` |
| Grid firmware | FREEPOET firmware plus `grid_led_rgb` for true per-key RGB | `firmware/` |
| Petri link | grid ↔ iPad (Mozaic) sync experiment, on hold | `grid/petri_link.lua`, `ipad/` |

## Big picture

- **Engines:** each track is played by Biblion (notes you write), EUC (Euclidean), Taxis (chords, drum lanes, random) or Response (answers what you play). Biblion is short for *Biblion Hydrauleos*, Greek for "scroll of the water organ".
- **Biblion, the piano roll:** 8 tracks, scale-folded pitch rows, notes drawn with length, a moving playhead, kit tracks for drums.
- **Color zones:** every kind of control has its own color, so whole groups can be found at a glance. Per-key color is a must.
- **Tulip:** CV outs now; next, a screen that labels everything and 8 encoders (M5Stack 8-Encoder unit) for deep editing.
- **Euclid mode:** T-1 style generative tracks (Steps, Pulses, Rotate, Repeats, Voicing, Range…), set on the grid, the Tulip's screen or the XL 3.
- **Response:** you play live and Petri answers, or plays a second line along with you: Answer, Echo, Canon, Counterpoint.
- **Launch Control XL 3:** one column per track, for playing live: thin out, repeat, swing, shorten, mute (`docs/Launch Control XL 3.md`).
- **8 small knobs:** the same jobs on every page. 1-4: tempo, scale, root, pattern. 5-8: track, page, left/right, up/down.

## Files

- `grid/petri.lua` + `grid/p_conf.lua`, `p_core.lua`, `p_draw.lua`, `p_keys.lua`, `p_link.lua` (the Tulip link) – the sequencer, in six files: 8 tracks, Biblion (the piano roll), settings page (SET: press the bright page key again), overview page, copy/paste/double/clear, undo/redo, tempo keys and tap tempo, color zones, own clock or external MIDI clock, auto-save. Per-key RGB with the RGB firmware, the 16-level palette otherwise. Sends its state as CCs 100–108 on channel 16 for the Tulip screen. Settings and colors are in `p_conf.lua`.
- `grid/p_gen.lua` + `p_pages.lua` (shared), `p_euclid.lua` + `p_eupage.lua` (EUC page, after the Torso T-1), `p_taxis.lua` + `p_taxpage.lua` (Taxis page, after the OXI One) – optional. Petri works without them
- `grid/p_resp.lua` + `tulip/petri/petri_answer.py`, `petri_response.py` – Response: the Tulip works out the answers, the grid plays them (optional; needs `p_pages.lua`)
- Which of these load is set in `PARTS` in `p_conf.lua`. Response is off: there isn't room for everything (see Limits)
- `grid/p_mix.lua` + `tulip/petri/petri_xl.py` – the live mixer on a Launch Control XL 3 (optional; needs `p_gen.lua`)
- `web/` – Petri in a browser: the real Lua and Python code with stand-in sounds. `python3 web/build.py` after changing code, then serve the folder
- `grid/compact/` – the same files with comments stripped: **upload these to the Grid** (petri.lua last), then `first("petri.lua")`. Upload with nothing running: `first("idle.lua")` and replug first (`grid/idle.lua`), or the upload runs out of memory. Rebuild with `for f in petri p_conf p_core p_draw p_keys p_link p_gen p_mix p_pages p_euclid p_eupage p_taxis p_taxpage p_resp; do python3 tools/strip_lua.py grid/$f.lua grid/compact/$f.lua; done`
- `tools/sim_test.lua` – runs Petri on desktop Lua 5.4 against a fake grid and checks the gestures: `lua5.4 tools/sim_test.lua` (add `compact` to test the compact files)
- `grid/loopygrid.lua` – the grid as a Loopy Pro controller (clips, mutes, stops, transport) with colored feedback
- `grid/petri_boot.lua` – 16×8 Petri boot animation for iii
- `grid/petri_link.lua` + `ipad/petri_link_mozaic.txt` – grid ↔ Mozaic link test (on hold)
- `tulip/petri/petri.py` + `petri_knobs.py` – the Tulip app: screen and knobs. Install with `tulip/install.py`, start with `run('petri')`
- `tulip/petri/petri_cv.py` – Tulip CV (the app starts it): tracks 7–8 → Alecto triggers, track 6 → Gentle Wham A–F, through Mabee DACs on an I2C multiplexer
- `tulip/petri/petri_splash.png` – the picture the Tulip app starts with (made from `assets/petri_splash.png` with `tools/tulip_picture.py`)
- `firmware/` – FREEPOET Grid firmware with `grid_led_rgb(x,y,r,g,b)` (patch + .uf2 + install notes)
- `docs/Petri - Full Build Guide.pdf` – **the full build:** Grid + Tulip (USB power, no battery: the Tulip's switch is bridged, so it's always on when plugged in), then the knobs (PaHub + 8-Encoder), then CV, with a test at every stage
- `docs/Petri Features.md` – feature list, from next up to someday
- **`docs/Petri Engines Manual.md` – how each engine thinks, then every function step by step, with pictures**
- `docs/Euclid Mode.md`, `docs/Taxis Mode.md` – every key of the EUC and Taxis pages
- `docs/Response Mode.md` – the Response page: every key and setting
- `docs/Petri Key Map.md` – every key on every page
- `docs/Petri Test Plan.md` – hardware test checklist for the latest batch
- `docs/` – also the cheat sheet, link protocol, grid color test, Tulip CV setup, KeyStep Pro integration
- `assets/` – official logo, README banner, Tulip splash, mascot art and editable mascot (SVG)

## Limits worth knowing

- A single iii script upload is capped at 32,767 bytes; so Petri is split into files that `petri.lua` loads with `require("file.lua")`.
- Lua on the grid has 228 KB of RAM; `mem()` in diii shows how much is in use. **Not all of Petri fits at once,** so `PARTS` in `p_conf.lua` says which parts to load. Response is off. To use it, set `response = true` and `euclid` or `taxis` to `false`, then upload `p_conf.lua` again.
- The highest it gets while playing, measured with the grid's own Lua, built for a computer (`tools/mem32.lua`, minus 10 KB for the test itself). Not checked on the grid yet:

| Loaded | Empty song | 300 notes | 1,000 notes |
|---|---|---|---|
| EUC, Taxis, mixer (as it comes) | 198 KB | 209 KB | 220 KB |
| Everything | 211 KB | 222 KB | 234 KB: too much |
| EUC, Response, mixer | 174 KB | 174 KB | 181 KB |
| Taxis, Response, mixer | 187 KB | 195 KB | 208 KB |

- If it runs out, the grid restarts itself. So above `MEM_HIGH` (195 KB in `mem()`), Petri makes room by itself: undo starts over, then new patterns go to their files, then copies are dropped. diii says so when it happens.
- On the grid (Dec 19): 186 KB in `gc()` after a long session with five Taxis tracks and 128-step clips. No restarts.

## Status (Dec 15, 2026)

- [x] Name, mascot and logo
- [x] Grid shows up as USB MIDI in iii mode
- [x] Sequencer on the grid (`grid/petri.lua`) with color zones and a settings page
- [x] Per-key color through the Grid's level palette (firmware 260826)
- [x] RGB firmware built (`firmware/`)
- [x] RGB firmware flashed and working: true per-key color
- [x] Split into files; copy/paste/double/clear, undo, tempo keys, overview page (passes the desktop simulation)
- [ ] Test the new batch on the grid (`docs/Petri Test Plan.md`)
- [x] Launch Control XL 3 as the live mixer, on the Tulip's MIDI IN jack (simulator only)
- [ ] Test it on hardware
- [ ] First Tulip CV test (Alecto, Gentle Wham)
- [ ] Test the Tulip screen on hardware (built: labels, scale/root, BPM, clip)
- [ ] Test the Tulip knobs on hardware (built: M5Stack 8-Encoder + PaHub)
- [x] EUC and Taxis pages built (simulator and browser only)
- [x] Response page built (simulator and browser only)
- [ ] Make everything fit: put Petri's code into the grid's firmware, so it doesn't use RAM
- [ ] Check the memory numbers on the real grid
