# Petri Tulip Link

How the grid and the Tulip talk: every message, both ways. All of it is on **MIDI channel 16** over USB. Grid side: `grid/p_link.lua` (and `send_state` in `p_core.lua`). Tulip side: `tulip/petri/petri.py`. This replaces the older `Petri Protocol.md` draft, where the iPad owned the pattern. Here **the grid owns everything**; the Tulip only shows it and asks for changes.

## Tulip → grid

| CC | Value | Meaning |
|---|---|---|
| 50 | 1 = "I know nothing yet, send everything", 2 = "still here" | hello, every 2 s. After 6 s without one, the grid stops sending notes |
| 51 | 1 play/stop, 2 mute, 3 copy bar, 4 paste bar, 5 undo, 6 redo, 7 double, 8 SET page; 9 next page (roll, EUC, Taxis); 10 make this page's engine the active one; 11–18 tab 1–8 of the EUC or Taxis page | knob pushes |
| 52–59 | 64 + clicks turned (63 = one down, 65 = one up) | tempo, track, bar, rows, scale, root, zoom, length. On the EUC and Taxis pages: the open tab's 8 settings |

While a note is held on the grid, everything except tempo and play waits.

## Grid → Tulip

| Message | Meaning |
|---|---|
| CC 50 = 1 | answer to every hello (link version 1) |
| CC 100 scale (1–6), 101 root (0–11), 102 track (1–8) | sent when they change |
| CC 103 page | 0 piano roll, 1 SET page, 2 overview, 3 EUC, 4 Taxis |
| CC 104 zoom (1–3), 107 clip length ÷ 16, 108 playing | |
| CC 105, 106 | bpm ÷ 128, bpm mod 128 |
| CC 109 page on screen (from 1), 110 scale degree on the bottom row | |
| CC 118, 119 | mutes of tracks 1–7 (one bit each); 119: 1 = track 8 muted, 2 = outside clock, 4 = clip copied, 8 = bar copied, 16 = EUC is the track's engine, 32 = Taxis is |
| CC 117 | step that's playing in the selected track's clip (on EUC and Taxis: of what's on screen, 127 = none) |
| CC 111 = track, then notes, then CC 112 = number of notes mod 128 | the selected track's whole clip. If the count is wrong, the Tulip asks again |
| `AF step degree`, `AE length-1 velocity` | one note (two messages). Velocity 0 = the note is gone |

## The EUC and Taxis pages

`AD index value` is one number of what the page shows. Only changes are sent, at most 3 every 20 ms while playing (8 when stopped). 0–7 and 16–23 mean the same on both pages (list in `grid/p_pages.lua`); the rest is listed at `state` in `grid/p_eupage.lua` and `grid/p_taxpage.lua`. A new tab on the Taxis page clears everything first, on both sides. Ignore `AD 0 0`: that's the clock's leftovers.

## Things to know

- **CC 79 and 113–116 are off limits:** the Tulip uses them for its own tempo and arpeggiator, on every channel.
- **The Tulip's Python never sees MIDI clock,** so the grid sends its step as CC 117.
- **Each clock byte from the grid arrives with leftover zeros,** which the Tulip reads as "note 0, velocity 0" on whatever channel spoke last. Ignore note 0 everywhere.
- **The grid can queue 16 MIDI messages at once.** So state goes out at most 6 per redraw, and notes 3 at a time between steps. Eight tracks all changing notes on the same step already use about 19, so very dense songs may drop one.
- **The Tulip hears one USB MIDI device at a time** (the first one it finds). With the grid plugged in, the EM-K9 has to go somewhere else, like the iPad.
- Tracks 2–5 go out the Tulip's MIDI jack (`FORWARD` in `petri.py`): notes only, no clock.

## Test on a computer

`python3 tools/tulip_test.py shots` runs the real grid code and the real Tulip app together and saves pictures of the screen (needs `pip install lupa pillow`). `tools/euclid_picture.py` and `tools/taxis_picture.py` do the same for the two pages.  `tools/tulip_speed.py` estimates how long the screens take to draw.
