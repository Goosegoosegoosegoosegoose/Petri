# Petri Grid Key Map

What every key does in `grid/petri.lua`, as of Dec 19, 2026. The FREEPOET Grid is 16 columns × 8 rows; x = 1–16 left to right, y = 1–8 top to bottom.

Every kind of control has its own **color zone**, so a whole group can be found at a glance. Keys that can't do anything right now are dim.

## Main page

```
        x: 1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
y=1  hi    ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   ┐
 ...                                                         │ Biblion
y=7  lo    ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·   ┘ 7 scale rows × 16 steps
y=8       T1 T2 T3 T4 T5 T6 T7 T8 BIB EUC TAX ◀  ▶  ▼  ▲ ▶   toolbar
```

| Zone | Keys | Color | Tap |
|---|---|---|---|
| Biblion | rows 1–7 | the track's color | see Editing |
| Tracks | row 8, x1–8 | each track's own color | select the track. **Tap the selected track again: overview page** |
| Navigation | row 8, x12–15 | steel blue | ◀ ▶ scroll a page; ▼ ▲ scroll one row (while holding a note: velocity) |
| Biblion | row 8, x9 | white | this page |
| EUC | row 8, x10 | mint | the Euclid page (`Euclid Mode.md`) |
| Taxis | row 8, x11 | orange | the Taxis page (`Taxis Mode.md`). Dark if its files aren't uploaded |
| SET | the bright one of x9–11, again | blinks amber while it's open | open / close the settings page |
| Make active | hold any of x9–11 for about a second | the engine key on row 7 lights | the track plays that page's engine (BIB = Biblion) |
| PLAY | row 8, x16 | green | play / stop; flashes white on the beat |

Rows 1–7 are notes of the scale, highest at the top. Root-note rows have a faint white band, 5th rows a fainter one. Kit tracks (track 6) play a fixed note per row instead, with their kit rows banded.

### Where am I? (navigation cues)

These show for about 1.2 seconds, then the notes come back. Tapping a key on Biblion hides them right away.

| After | You see |
|---|---|
| ◀ / ▶, or a jump from the overview page | **Bar map** on row 1: one block per page. The page on screen is in the track's color, the others are faint |
| ▼ / ▲ (no note held) | **Octave meter** on column 16, steel blue: lit keys from the bottom = the octave of the bottom row (1–7) |

On the settings page, ◀ / ▶ and bar copy / paste show the bar map too.

### Editing

| Gesture | Result |
|---|---|
| Tap an empty key | Add a note (you hear it when stopped) |
| Tap a note | Remove it |
| Hold a note + tap a key further right in its row | Set its length |
| Hold a note + ▼ / ▲ | Velocity down / up by 12 |
| Hold a note (any time) | Row 1 becomes a velocity meter: lit keys from the left, 1 = softest, 16 = loudest (row 7 if the note is on row 1) |

Every edit can be undone from the settings page (up to 8 edits back).

## Settings page, called SET (press the bright page key again)

```
        x: 1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
y=1       S1 S2 S3 S4 S5 S6 S7 S8 S9 S10 S11 S12 S13 S14         scales
y=2       C# D#    F# G# A#                                  root (black keys)
y=3       C  D  E  F  G  A  B                                root (white keys)
y=4       Z1 Z2 Z3       16 32 48 64 80 96 112 128           zoom, clip length
y=5       O- O+       -5 -1 +1 +5    TAP                     octave, tempo
y=6       CP PA DB       UN RE       BC BP             CLR   clip, undo, bar, clear
y=7       M1 M2 M3 M4 M5 M6 M7 M8                            mutes
y=8       (toolbar stays)
```

| Zone | Keys | Color | Tap |
|---|---|---|---|
| Scale | row 1, x1–14 | purple, current one bright | major, minor, dorian, mixolydian, minor pentatonic, chromatic, phrygian, lydian, locrian, major pentatonic, harmonic minor, melodic minor, blues, whole tone |
| Root | rows 2–3 | grey white keys, blue black keys, current root gold | pick the root on a piano layout |
| View | row 4 | cyan, current one bright | x1–3 zoom (1, 2, 4 steps per key); x6–13 clip length 16–128 steps (undoable) |
| Octave | row 5, x1–2 | steel blue | scroll Biblion down / up an octave |
| Tempo | row 5, x5–8 | lime (±1 brighter than ±5) | −5, −1, +1, +5 bpm |
| Tap tempo | row 5, x10 | bright lime, flashes on the beat | tap 2–4 times in time; a pause over 2 s starts a new count |
| Clip | row 6, x1–3 | peach | copy the track's clip; paste it into the selected track (dim until something's copied); double (copies the clip onto its end, dim at 128 steps) |
| Undo | row 6, x6–7 | periwinkle | undo; redo (dim when there's nothing to undo / redo) |
| Bar | row 6, x10–11 | peach | copy the bar on screen; paste it into the bar on screen (dim until a bar's copied). Zoomed out, it's the 2 or 4 bars on screen. Only those steps change, on all rows |
| Clear | row 6, x16 | dim red | tap once: it blinks; tap again within 2 s to clear the track. Undo brings it back |
| Mutes | row 7, x1–8 | track color = playing, dark = muted | mute / unmute |

**Repeat a bar:** show the bar, open SET, tap bar copy (x10), tap ▶ (row 1 shows where you are), tap bar paste (x11). Keep going with ▶ and paste.

Tempo keys go dim when Petri follows an outside MIDI clock.

## Overview page (tap the selected track's key again)

```
        x: 1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
y=1   T8   ■  ■  ■  ■  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·
 ...                                                          one row per track
y=8   T1   ■  ·  ■  ■  ■  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·  ·     (no toolbar)
```

- Track 8 (pink) is on top, track 1 (red) at the bottom. Set `OV_REVERSE = false` in `p_conf.lua` for track 1 on top.
- Each key is 8 steps (half a bar), so a row shows up to 128 steps.
- Track color = notes start there; faint = empty part of the clip; dark = past the clip's end. Muted tracks are dimmer.
- The part of the selected track that's on the main page glows a little brighter.
- The playhead is a grey or white key in each row.
- **Tap any key** to jump there: that track, that point in the clip, back on the main page.

## Colors

All colors live in `grid/p_conf.lua` (`TRACK_RGB` and `C`) and can be changed freely. `colors()` in diii shows them all; `redraw()` goes back.

| Track | Color |
|---|---|
| 1 | red |
| 2 | orange |
| 3 | yellow |
| 4 | green |
| 5 | cyan |
| 6 | blue (kit: Gentle Wham A–F) |
| 7 | purple |
| 8 | pink |

**Biblion** is the piano roll. The full name is *Biblion Hydrauleos*, Greek for "scroll of the water organ".

## Engines (row 7, keys 14–16, on the SET, EUC, Taxis and Response pages)

Each track is played by one engine: 14 white = Biblion, 15 mint = EUC, 16 orange = Taxis. On the SET page, 13 magenta = Response (dark while it's switched off in `p_conf.lua`). The bright one is active. Choosing one opens its page (the SET page stays open). Notes and settings of the others are kept. Biblion notes are faint while another engine plays the track.
