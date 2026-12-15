# Petri Euclid mode (draft, after the Torso T-1)

Any Petri track can switch from piano roll to **Euclid**. Instead of placing notes, you set a few parameters and the track generates the rhythm and melody, T-1 style.

## Hardware split
- **Encoders (T-1 knobs):** the M5Stack 8-Encoder unit on the Tulip (through the PaHub I2C multiplexer). 8 knobs, each with a push button and its own RGB light. Turn a knob to change a parameter. **Push and turn** to change its second parameter, like the T-1's secondary functions. The unit's switch flips between the two knob pages (Shape and Pitch), and the knob lights change color to show which page is active.
- **EM-K9:** fixed performance knobs that never change job, e.g. Pulses for tracks 1–8 and swing, on their own MIDI channel.
- **Tulip screen:** labels and values for all 8 knobs on the current page, plus the selected track's pattern drawn large.
- **Grid:** the pattern, step edits, the pitch pool, tracks and transport, in color zones.
- **Path:** knobs → Tulip → MIDI CCs to the grid, which runs the Euclid engine. The grid sends its state back so the Tulip screen stays in sync.
- **Fallback:** without the Tulip, the grid's settings page can set the main values with rows used as 16-step faders.

## Track modes
- **Roll:** today's piano roll.
- **Kit:** today's drum rows (e.g. track 6 → Gentle Wham).
- **Euclid:** generated. Works for melodies (pitch pool + voicing) and for drums (one note, e.g. Alecto triggers on tracks 7–8).
- **Print:** copies what a Euclid track is playing into a Roll clip, so you can hand-edit a happy accident.

## Knob page 1: Shape (knob lights cyan)

| Knob | Turn | Push + turn |
|---|---|---|
| 1 | **Steps** 1–64 | **Division** (1/32 … 1/4, triplets) |
| 2 | **Pulses** 0–Steps | **Rotate** (shift the start point) |
| 3 | **Repeats** 0–15 (note repeater, ratchets on each pulse) | **Time:** gap between repeats |
| 4 | **Pace:** repeats speed up or slow down ("bouncing ball") | — |
| 5 | **Sustain:** note length | — |
| 6 | **Probability:** chance each pulse plays | **Timing / swing** |
| 7 | **Accent:** velocity variation | **Groove:** which steps get the accents |
| 8 | **Velocity:** base velocity | — |

## Knob page 2: Pitch (knob lights purple)

| Knob | Turn | Push + turn |
|---|---|---|
| 1 | **Voicing:** order the pool is played in (up, down, up-down, inversions, random) | **Style:** voicing variations |
| 2 | **Range:** how far the melody wanders, up or down | **Phrase:** shape of that movement (ramp, triangle, cadence, random) |
| 3 | **Octave** of the pool | — |
| 4 | **Random:** how much the track mutates each cycle | **Rate:** how often it mutates |
| 5–8 | spare for later (Cycles, MIDI channel, CV out) | — |

## Grid in Euclid mode
- **Rows 1–2:** the pattern, up to 32 steps. Pulses in the track's color, empty steps dark, playhead white. Tap a step to force it on or off (step edit).
- **Rows 5–7:** **pitch pool**, one octave per row (bottom = lowest), one key per scale note. Tap notes to add or remove them from the pool, like the T-1's Pitch chord. Root notes have a gold outline color when not in the pool.
- **Row 8:** the normal toolbar (tracks, navigation, SET, play). The settings page gets **Re-roll** (new random variation; with the SET page open, a second key snaps back to the saved version), **Print to Roll**, and **Mode** (Roll / Kit / Euclid).
- **Overview** (later): all 8 tracks' rhythms at once, one row per track.

## Later
- **Cycles:** parameter changes per loop (T-1 "Cycles", 16 cycles × 16 steps = 256 steps)
- **Pattern banks and chaining**
- **Conditional / fill steps**
- **CV out per Euclid track through the Tulip:** Alecto triggers, Gentle Wham, pitch CV to the Hades

## Build order
1. Rhythm only on the grid: Steps, Pulses, Rotate, the pattern rows, one note per track. Ready for the Alecto and Gentle Wham.
2. Tulip: read the 8 encoders, send them as CCs, show labels and values on the screen.
3. Repeats, Time, Pace, Sustain, Probability, Accent.
4. Pitch page: pool on the grid, Voicing, Range/Phrase.
5. Random, re-roll, Print to Roll, Overview.
6. Cycles.
