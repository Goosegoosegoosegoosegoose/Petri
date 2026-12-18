# The Taxis page (after the OXI One)

*Taxis* is ancient Greek for order, or a line of battle.

Open it with toolbar key 9 (orange). Press it again for the piano roll. The layout, the tools in row 7 and the way faders work are the same as on the EUC page: see `Euclid Mode.md`.

The piano roll already does what the OXI One's Mono and Poly modes do. This page adds the rest. Tabs 2 to 5 are ways to play the track, one at a time: changing something on one of them makes Taxis the track's engine, with that tab playing. So does the TAX key (row 7, key 16) while that tab is open. Tabs 1, 6, 7 and 8 work on top of whatever plays the track.

## The tabs (row 7)

| Key | Tab | What's on it | Pressed again |
|---|---|---|---|
| 1 cyan | TRIGS | rows 1–2: the piano roll's steps. Tap one, then rows 3–6: chance, repeats, when, velocity | late |
| 2 purple | CHORD | row 1: up to 16 chords. Rows 3–6: root, type, inversion, length | unit, how many, strum, velocity |
| 3 orange | MULTI | rows 1–6: drum lanes, 16 steps each. Up / down shows lanes 7–8 | row 1: lane (keys 1–8), mute (9–16). Length, speed, chance, repeats. Again: velocity, Euclidean fill |
| 4 pink | STOCH | row 1: the loop. Rows 3–6: how often each note of the scale comes up | new rhythms, new notes, octaves, shortest. Again: longest, how many, gate, rests |
| 5 blue | MATRIX | row 1: lane. Rows 2–6: its 16 values | length, speed, direction, fill |
| 6 lime | ARP | pattern, speed, octaves, gate | |
| 7 yellow | LFO | shape, speed, depth, CC number | center |
| 8 green | SONG | see below | |

- **When (TRIGS):** always, first time only, not the first time, then 1 of 2, 2 of 2, 1 of 3 and so on up to 4 of 4, then "if the last one came true" and "if it didn't".
- **Follow (row 7, key 9):** this track's notes move to the nearest note of the chord that's playing. It works for tracks played by EUC or Taxis, not for notes written in the piano roll.
- **MATRIX lanes:** trig, note, random, velocity, octave, gate, chance, repeats. Each runs at its own length, speed and direction. For the note lane, press the same key again for 5 notes higher.
- **RE-ROLL:** new random chords, drum lane, loop or matrix lane, depending on the tab.

## SONG

1. Row 4: save what all 8 tracks are doing as a pattern (twice if it's in use).
2. Row 3: load a pattern. While playing, it waits for the next bar.
3. Row 1: pick a song slot.
4. Row 5: which pattern it plays. Press again to empty the slot. Row 6: for how many bars.
5. Row 2, key 1: song on / off.

Patterns hold EUC and Taxis settings. They don't hold piano rolls. The EUC page uses the same 16 patterns.

## Not the same as the OXI One

- 8 tracks instead of 4 sequencers. A matrix track is one voice.
- The ranges, the conditions list and how random changes are picked are our own.
- No separate modulation lanes, accumulator or roller. The LFO covers simple modulation.
