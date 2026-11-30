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

The grid has per-key brightness (0–15) and one whole-grid color, `grid_color(r, g, b)` (see [[Grid Color Test]]). So every key is drawn with brightness, and the color of the whole grid shows the selected track.

| What | Brightness |
|---|---|
| Note start | 15 |
| Note tail | 7 |
| Playhead column (empty keys) | 3 |
| Root note row background | 1 |
| Empty key | 0 |
| ▶ while playing / stopped | 15 / 4 |
| ● while recording / off | blink 15 / 4 |
| ⇧ while held / not held | 15 / 2 |
| ░ while on / off | 15 / 2 |
| Selected track | 15 |
| Track with notes / empty / muted | 6 / 2 / blink 2 |
| Nav keys | 3, flash 15 at the edge of the pattern |

**Grid color:**
- The whole grid takes the selected track's color: T1 orange, T2 green, T3 blue, T4 pink, T5 yellow, T6 cyan, T7 purple, T8 white.
- While recording, the whole grid is red. It goes back to the track color when recording stops.
- Keep colors a bit dim (as in the boot animation) so the power limiter stays happy with many keys lit.

## Open questions

- Does tapping the selected track again do something useful (e.g. show all tracks overlaid, Deluge style)?
- A 7-row piano roll is small. Later, try ⇧ + double-tap ▲ to switch to a "drum" layout where each row is one Alecto voice.
- Would a velocity row be better than ⇧ + tap?
