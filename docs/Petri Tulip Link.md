# Petri Tulip Link

How the grid and the Tulip talk: every message, both ways. Most of it is on **MIDI channel 16** over USB; the live mixer uses channel 15 and Response channels 13 and 14. Grid side: `grid/p_link.lua` (and `send_state` in `p_core.lua`). Tulip side: `tulip/petri/petri.py`. This replaces the older `Petri Protocol.md` draft, where the iPad owned the pattern. Here **the grid owns everything**; the Tulip only shows it and asks for changes.

## Tulip → grid

| CC | Value | Meaning |
|---|---|---|
| 50 | 1 = "I know nothing yet, send everything", 2 = "still here" | hello, every 2 s. After 6 s without one, the grid stops sending notes |
| 51 | 1 play/stop, 2 mute, 3 copy bar, 4 paste bar, 5 undo, 6 redo, 7 double, 8 SET page, 9 next page (Biblion, EUC, Taxis, Response), 10 make this page's engine the active one, 11–18 tab 1–8, 19 tap tempo, 20 play the chosen pattern, 21 the tab's other half | pushes and taps |
| 52–59 | 64 + clicks turned (63 = one down, 65 = one up) | tempo, track, left/right (bar or tab), up/down (rows or the last setting), scale, root, page, pattern |
| 60–67 | the same | the open EUC, Taxis or Response tab's 8 settings |
| 68, 69 | (y − 1) × 16 + x − 1 | press a key of the grid, let go of it: taps on the SET map, the track list, steps, notes, chords and so on |

**The live mixer, on channel 15:** CC = job × 8 + track − 1. Jobs: 0 notes (0–17), 1 repeat (0–4), 2 swing (0–3), 3 shorten (0–7), 4 mute (0 off, 1 on, 2 the other way), 5 select the track.

While a note is held on the grid, everything except tempo and play waits.

## Grid → Tulip

| Message | Meaning |
|---|---|
| CC 50 = 3, or 2 | answer to every hello. 2 = the link just started, so the Tulip sends the mixer levels again. 1 = an older `p_link.lua` without messages 68 and 69 |
| CC 60, 61, 62 | pattern chosen with the knob, playing, waiting (0 = none) |
| CC 100 scale (1–6), 101 root (0–11), 102 track (1–8) | sent when they change |
| CC 103 page | 0 Biblion, 1 SET page, 2 overview, 3 EUC, 4 Taxis, 5 Response |
| CC 104 zoom (1–3), 107 clip length ÷ 16, 108 playing | |
| CC 105, 106 | bpm ÷ 128, bpm mod 128 |
| CC 109 page on screen (from 1), 110 scale degree on the bottom row | |
| CC 118, 119 | mutes of tracks 1–7 (one bit each); 119: 1 = track 8 muted, 2 = outside clock, 4 = clip copied, 8 = bar copied, 16 = EUC is the track's engine, 32 = Taxis is, both = Response is. 64 = Response is loaded |
| CC 117 | step that's playing in the selected track's clip (on EUC and Taxis: of what's on screen, 127 = none) |
| CC 111 = track, then notes, then CC 112 = number of notes mod 128 | the selected track's whole clip. If the count is wrong, the Tulip asks again |
| `AF step degree`, `AE length-1 velocity` | one note (two messages). Velocity 0 = the note is gone |

## The EUC and Taxis pages

`AD index value` is one number of what the page shows. Only changes are sent, at most 3 every 20 ms while playing (8 when stopped). 0–7 and 16–23 mean the same on both pages (list in `grid/p_pages.lua`); the rest is listed at `state` in `grid/p_eupage.lua` and `grid/p_taxpage.lua`. A new tab on the Taxis page clears everything first, on both sides. Ignore `AD 0 0`: that's the clock's leftovers.

## Response

The Tulip works out the answers (`petri_answer.py`) and sends them about a beat early. The grid plays them on its own clock (`p_resp.lua`). Everything is on channel 14, except the first line (channel 13).

| Grid → Tulip | Meaning |
|---|---|
| `AC row velocity` | a key on the grid's keyboard. Velocity 0 = let go |
| `BD 1–15 value` | a setting (64 added if it can go below 0), in the order of `RP` in `p_resp.lua`. All are sent after a hello, then only changes |
| `BD 24 step` | the step, 0–127, while playing |
| `BD 25 n` | 1 NOW, 2 AGAIN, 3 HUSH, 4 PRINT, 5 a new answer |
| `BD 26 track` | the track that answers, 0 = none |

| Tulip → grid | Meaning |
|---|---|
| `BD 1 ticks` | the length of the notes that follow. 0 = hold it until `BD 6` |
| `ED low high` | when: clock ticks since the start, mod 768 (8 bars) |
| `9D row velocity` | a note with that time and length. If the time has passed, it plays at once |
| `BD 2` | stop answering and forget what's waiting |
| `BD 3 n` | whose turn: 0 yours, 1 hearing you, 2 answering, 3 together |
| `BD 4 bars` … `BD 5` | PRINT: the notes in between are a clip. Times and lengths are in steps |
| `BD 6` | end the held note |

Rows are counted in notes of the scale, so both sides always agree on the key.

## Things to know

- **CC 79 and 113–116 are off limits:** the Tulip uses them for its own tempo and arpeggiator, on every channel.
- **The Tulip's Python never sees MIDI clock,** so the grid sends its step as CC 117.
- **Each clock byte from the grid arrives with leftover zeros,** which the Tulip reads as "note 0, velocity 0" on whatever channel spoke last. Ignore note 0 everywhere.
- **The grid can queue 16 MIDI messages at once.** So state goes out at most 6 per redraw, and notes 3 at a time between steps. Eight tracks all changing notes on the same step already use about 19, so very dense songs may drop one.
- **The Tulip hears one USB MIDI device at a time** (the first one it finds). Another controller goes into the MIDI IN jack, which the Tulip can tell apart from USB.
- Tracks 2–5 go out the Tulip's MIDI jack (`FORWARD` in `petri.py`): notes only, no clock.

## Test on a computer

`python3 tools/tulip_test.py shots` runs the real grid code and the real Tulip app together and saves pictures of the screen (needs `pip install lupa pillow`). `tools/euclid_picture.py` and `tools/taxis_picture.py` do the same for the two pages.  `tools/touch_audit.py` taps everything on every page that looks like a button (694 checks). `tools/response_test.py` checks Response, `tools/parts_test.py` every mix of parts. `tools/tulip_speed.py` estimates how long the screens take to draw.
