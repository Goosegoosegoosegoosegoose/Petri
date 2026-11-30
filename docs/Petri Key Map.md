# Petri Grid Key Map (draft v0.1)

The FREEPOET Grid is 16 columns × 8 rows. Coordinates are 1-based as in iii: x = 1–16 from left to right, y = 1–8 from top to bottom (the boot animation is written the same way).

```
        x: 1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
y=1  hi    ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   ┐
y=2        ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   │
y=3        ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   │ piano roll
y=4        ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   │ 7 pitch rows × 16 columns
y=5        ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   │
y=6        ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   │
y=7  lo    ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   ┘
y=8       ▶  ●  ⇧  ░  T1 T2 T3 T4 T5 T6 T7 T8 ◀  ▶  ▼  ▲     control row
```

## Piano roll (rows 1–7)

- **Rows = pitch.** Higher notes are at the top. In a scale (the default), the 7 rows show exactly one octave of a 7-note scale, like the Deluge's scale mode. In chromatic mode, the rows are 7 neighboring semitones.
- **Columns = time.** At the default zoom, one column = one 16th, so the 16 columns show one bar.
- **Root note rows** get a faint background glow so you can always find your place, as on the Deluge.

### Gestures

| Gesture | Result |
|---|---|
| Tap an empty key | Add a note one column long, velocity 100 |
| Tap a note's first key | Remove it |
| Hold a note's first key + tap a key further right in the same row | Set the note's length to end at that key |
| Hold an empty key + tap a key further right in the same row | Add a note spanning both keys |
| Hold a note's first key + tap a key in another row, or to its left in the same row | Move the note there (it keeps its length). To move a note later in its own row, move it up a row and back down. |
| ⇧ + tap a note | Cycle velocity: 40 → 80 → 127 |
| Tap a note's tail (not its first key) | Nothing, so a tap meant for something else can't destroy a long note |

Every gesture is a request to the iPad (see [[Petri Protocol]]). The key lights up when the iPad confirms.

## Control row (row 8)

| Key | Tap | With ⇧ held |
|---|---|---|
| x1 ▶ | Play / stop | Continue from where it stopped |
| x2 ● | Record on / off | Hold 1 s: clear the selected track |
| x3 ⇧ | Shift (hold) | — |
| x4 ░ | Live mode on / off: rows 1–7 play notes for the selected track instead of editing | Scale picker (see below) |
| x5–x12 T1–T8 | Select track | Mute / unmute track |
| x13 ◀ | Scroll back one screen (1 bar at default zoom) | Zoom out |
| x14 ▶ | Scroll forward one screen | Zoom in |
| x15 ▼ | Scroll pitch down one row | Octave down |
| x16 ▲ | Scroll pitch up one row | Octave up |

**Zoom levels** (ticks per column; 4 ticks = one 16th): 1 (1/64), 2 (1/32), **4 (1/16, default)**, 8 (1/8), 16 (1/4). Zoomed out, a column holding any note start lights at full brightness.

**Scale picker** (⇧ + x4, then let go of both): row 1 x1–x12 picks the root (C to B), row 2 x1–x8 picks the scale (chromatic, major, minor, dorian, mixolydian, minor pentatonic, major pentatonic, blues). Tap x4 again to go back.

## Lights

Every light works with plain brightness (0–15), so the layout works even if the grid color test shows no per-key color.

| What | Brightness | With color (if `grid_led_rgb` works) |
|---|---|---|
| Note start | 15 | Track color, full |
| Note tail | 7 | Track color, dim |
| Playhead column (empty keys) | 3 | White, dim |
| Root note row background | 1 | Track color, very dim |
| Empty key | 0 | Off |
| ▶ while playing / stopped | 15 / 4 | Green |
| ● while recording / off | blink 15 / 4 | Red |
| ⇧ while held / not held | 15 / 2 | White |
| ░ while on / off | 15 / 2 | Yellow |
| Selected track | 15 | Its color, full |
| Track with notes / empty / muted | 6 / 2 / blink 2 | Its color, dim |
| Nav keys | 3, flash 15 at the edge of the pattern | Blue |

Track colors (one per track): orange, green, blue, pink, yellow, cyan, purple, white. The colors are kept dim for the same reason as the boot animation: the grid's power limit.

## Open questions

- Does tapping the selected track again do something useful (e.g. show all tracks overlaid, Deluge style)?
- A 7-row piano roll is small. Later, try ⇧ + double-tap ▲ to switch to a "drum" layout where each row is one Alecto voice.
- Would a velocity row be better than ⇧ + tap?
