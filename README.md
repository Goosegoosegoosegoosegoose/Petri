![Petri](assets/petri_banner.png)

# Petri

**push buttons, make sound · experimental noise playground**
A S.C.I.E.N.C.E. lab project.

Petri is a hands-on music rig built around a FREEPOET Grid, an iPad and a Tulip Creative Computer. The goal is a Deluge-style piano-roll sequencer on the grid that stays in two-way sync with the iPad, and that eventually drives the Dreadbox Alecto through Tulip CV outputs.

## Parts of the project

| Part | What it is | Lives in |
|---|---|---|
| Petri grid | iii Lua scripts on the FREEPOET Grid (piano roll, transport, boot animation) | `grid/` |
| Petri link | the iPad side: Mozaic prototype first, maybe a Swift Playgrounds app later | `ipad/` (to come) |
| Petri Tulip | Python on the Tulip: splash screen, AMY synth, Mabee DAC CV outs | `tulip/` |

## Big picture

- **Piano roll like the Deluge:** scale-folded pitch rows, notes drawn with length, a moving playhead.
- **Transport and navigation on the grid:** play, stop, record, scroll, octave, zoom, track select.
- **Two-way link:** edits on the grid show on the iPad and vice versa. The iPad program holds the pattern; the grid mirrors and edits it over a shared MIDI/SysEx message protocol.
- **Host:** Loopy Pro or Cubasis plays the output, handles audio loops and effects, and shares the clock.
- **Long-term:** the grid sequencer and the iPad side drive the Tulip, and the Tulip's Mabee DAC CV outs play the Alecto.

## Files

- `grid/petri_boot.lua` – 16×8 Petri boot animation for iii (any key skips; uses color if `grid_led_rgb` exists)
- `tulip/petri_splash.py` + `assets/petri_splash.png` – Tulip splash screen (add `import petri_splash` to `boot.py`)
- `assets/petri_logo.jpg` – **official logo** (mascot + wordmark)
- `assets/` – also the README banner, Tulip splash, mascot-only art (JPG) and editable mascot (SVG)
- `docs/` – cheat sheet, grid color test, Tulip CV setup

## Status (Nov 28, 2026)

- [x] Name, mascot and logo done
- [x] Tulip CV parts ordered
- [x] Mozaic bought
- [ ] Run the grid color test
- [ ] Check the grid shows up as MIDI on the iPad in iii mode
- [ ] Draft the two-way message protocol
- [ ] Draft the grid key map
- [ ] Mozaic + iii prototype
- [ ] First Tulip CV test when parts arrive
