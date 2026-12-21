# Petri engines manual

How each engine thinks, then every function: what it does, the steps, a picture, and something to try.

**How to read the steps.** Rows count from the top (1–8), keys from the left (1–16). "Row 3, key 5" is the third row down, fifth key over. Yellow numbers in the pictures match the numbers in the text. Every setting on the grid is also a box on the Companion App: tap its right half for more, its left half for less.

This matches grid firmware test 3 and the Companion App (the Petri app on the iPad, or Petri in the browser) of December 21, 2026.

## 1. What an engine is

An engine decides **when a track plays and which notes**. The instrument (a synth, the drum kit) only makes the sound.

Each of the 8 tracks has one engine at a time. Switching keeps everything: the other engines' notes and settings wait where you left them.

![Four engines feed one track, the track feeds the instrument](img/manual/f01_engines.png)

| Engine | You decide | It decides | Good for |
|---|---|---|---|
| **Biblion** | Every note | Nothing | Melodies, bass lines, anything exact |
| **Euclid** (EUC) | How many notes, and the rules | Where they go | Rhythms, arpeggios, things that move |
| **Taxis** (TAX) | Chords, drum lanes, chances | The order and the luck | Chords, drums, parts that never quite repeat |
| **Response** (RSP) | What you play live | The reply | Jamming |

**Give a track an engine**

1. Press the track's key: row 8, keys 1–8.
2. **Hold** the engine's page key for about a second: row 8, key 9 (Biblion), 10 (Euclid) or 11 (Taxis). Its page opens and it plays the track.

A quick tap on a page key only opens the page to look at: the track keeps its engine. (Tapping the bright one again opens SET.) Other ways to make an engine active: row 7, key 14 (Biblion), 15 (Euclid) or 16 (Taxis), or change a setting on a Euclid page, or on Taxis' CHORD, MULTI, STOCH or MATRIX tab.

On the Companion App: tap BIBLION, EUCLID or TAXIS at the top, then MAKE ACTIVE.

**How to read the pictures of notes**

![One bar of 16 steps: tall is loud, wide is long](img/manual/f02_read.png)

A bar has 4 beats and 16 steps, so one step is a 16th note. Petri's clock counts 6 ticks in a step.

## 2. Biblion: you write every note

### How it works

Biblion is a piano roll. Time goes left to right, pitch goes bottom to top, and the clip loops. It plays exactly what's there, every time.

The grid shows only the notes of your scale, so there are no wrong keys. With a 7-note scale, 7 rows are one octave. The lighter rows are the root note.

![Biblion on the Companion App and the grid](img/manual/s01_biblion.png)

1. The track you're editing
2. A note: bright where it starts, darker while it's held
3. Where the note ends
4. ◀ ▶ move in time
5. ▼ ▲ move in pitch
6. Play and stop
7. The whole clip. The blue frame is what the grid shows. Tap anywhere in it to go there

### Add, lengthen, louder, remove

![The four ways to edit a note](img/manual/s03_edit.png)

1. **Add:** tap an empty key. If Petri is stopped, you hear it.
2. **Longer or shorter:** hold the note and tap a key further right in the same row. That's where it ends.
3. **Louder or softer:** hold the note and tap ▲ or ▼ (row 8, keys 15 and 14). Row 1 shows how loud. Each tap is 12 of 127.
4. **Remove:** tap the note.

**Try it:** put a note on keys 1, 5, 9 and 13 of one row. Make the second and fourth softer. The same notes now have a beat.

### The SET page: scale, length, copy

Press the bright page key (row 8, key 9) once more. It blinks while SET is open. Press it again to close.

![The SET page](img/manual/s02_set.png)

1. **Scale**, for all of Petri (keys 1–14): major, minor, dorian, mixolydian, minor pentatonic, chromatic, phrygian, lydian, locrian, major pentatonic, harmonic minor, melodic minor, blues, whole tone
2. **Root note**, for all of Petri. Row 3 is the white keys, row 2 the black keys
3. **Zoom** (keys 1–3) and **clip length** (keys 6–13: 16 to 128 steps)
4. **Octave** down and up (keys 1–2), **tempo** −5 −1 +1 +5 (keys 5–8), tap tempo (key 10)
5. **Clip:** copy, paste, double (keys 1–3). **Undo, redo** (keys 6–7). **Bar:** copy, paste (keys 10–11). **Clear** (key 16, twice)
6. **Mutes** (keys 1–8) and the **engine** (keys 14–16)

### Zoom and longer clips

Zoom changes how much time a key stands for. The music stays the same.

![Zoom x1, x2 and x4 show 1, 2 or 4 bars](img/manual/f04_zoom.png)

1. Open SET. In row 4, pick a length, for example key 9 (64 steps = 4 bars).
2. In row 4, press key 3 (×4). Close SET. The grid now shows all 4 bars.
3. Place long notes here, then go back to ×1 for the details.

### Turn one bar into a phrase

![Copy a bar, paste it, change one note](img/manual/f05_copybar.png)

1. Write one bar you like.
2. Open SET, row 6, **key 3 (double)**. The clip is twice as long and plays the bar twice.
3. Close SET and press ▶ to go to bar 2.
4. Change one note. Repetition with one surprise is most of what a riff is.

To copy a single bar somewhere else: go to it, SET, row 6 key 10. Go to the other bar, SET, row 6 key 11.

**Undo** goes 5 steps back on each clip: SET, row 6, key 6.

## 3. Euclid: you say how many, it spreads them

### How it works

You give Euclid two numbers: **steps** and **pulses**. It spreads the pulses over the steps as evenly as it can. When they divide evenly you get a straight beat. When they don't, the leftovers make the gaps uneven, and that's where the groove comes from.

![Six rhythms as circles](img/manual/f10_spread.png)

5 pulses in 16 steps can't be even, so the gaps become 4, 3, 3, 3, 3. Many rhythms from around the world are exactly this kind of spread.

Every pulse then passes through the tabs, in this order:

**SHAPE** (when) → **REPEAT** (extra hits) → **GROOVE** (how loud, how long) → **PITCH** and **VOICE** (which notes) → **RANDOM** (small surprises) → **CYCLES** (changes over several rounds)

### The page

![The keys every engine page shares](img/manual/s05_tools.png)

- **1. Tabs:** row 7, keys 1–8. Press the open tab again for its second half. On the Companion App you see both halves at once.
- **2–7. Tool keys:** they're in chapter 6.
- **8. ▼ ▲** change the last setting you touched by 1.

**The keys of a setting**

- Most settings: key 5 = 5. Press the same key again for 16 more, if the setting goes that high.
- Settings that can go below 0: **key 8 is 0**, left is minus, right is plus.
- Note lengths: keys 1–7 are 1/1, 1/2, 1/4, 1/8, 1/16, 1/32, 1/64. Keys 11–15 are triplets: 1/3, 1/6, 1/12, 1/24, 1/48.

### SHAPE (tab 1)

![The SHAPE tab](img/manual/s10_shape.png)

**1–2. Steps and pulses**

1. Row 3: press key 16 for 16 steps.
2. Row 4: press key 5 for 5 pulses.
3. Press play, then try keys 3, 7 and 9 in row 4 while it plays.

**3. Rotate** turns the whole rhythm. The gaps stay the same, only the starting point moves.

![Rotate 0, 1, 2 and 4](img/manual/f11_rotate.png)

1. Row 5: press key 1, 2, 3…
2. Press the lit key again for 0.

**4. Division** is how long one step is. Same rhythm, different speed.

![The same rhythm at four speeds](img/manual/f12_division.png)

1. Row 6: key 4 is half speed (1/8), key 5 is normal (1/16), key 6 is double (1/32).
2. Key 13 (1/12) gives triplets against everyone else's straight beat.

**5. Length** starts over early, without moving the pulses. Fewer steps would spread them again. Length just cuts.

![Length off, 12 and 10](img/manual/f13_length.png)

1. Press tab 1 again for its second half.
2. Row 3: press key 12. Your rhythm now goes around every 12 steps while the other tracks go around every 16. They line up again after 3 bars.
3. Press key 12 again to switch it off.

**6. Retrigger** picks a step where the arpeggio, the phrase and the random pattern start over. Set it to 1 to hear the same melody every round: second half, row 4, key 1.

### Single steps by hand

![Force steps on and off, give one step its own setting](img/manual/s18_step.png)

1. **Force a step on or off:** tap it in rows 1–2. Tap again to give it back to Euclid.
2. **Give one step its own setting:** hold the step, go to any tab and change something. Only that step changes. It turns pale.
3. **Take it back:** hold the step and press CLEAR (row 7, key 13).

### REPEAT (tab 2)

Each pulse can be followed by repeats: rolls, ratchets, echoes.

![The REPEAT tab](img/manual/s11_repeat.png)

**1–2. Repeats and time**

![Repeats 0, 1, 3 and 7](img/manual/f14_repeats.png)

1. Use few pulses, for example 2 in 16, so there's room.
2. Row 3: key 1 is no repeats, key 2 is one, key 4 is three.
3. Row 4: how far apart. Key 5 = 1/16, key 6 = 1/32, key 14 = 1/24 (a triplet roll).

A new pulse always cuts off the last one's repeats, so it never piles up.

**3–4. Pace and offset**

![Pace speeds up or slows down, offset fades in or out](img/manual/f15_pace.png)

- **Pace** (row 5) changes the gaps. Right of key 8 the repeats get faster, like a dropped ball. Left, they slow down.
- **Offset** (row 6) changes the loudness. Right gets louder, left fades out like an echo.

**Try it:** 1 pulse, 7 repeats, time 1/16, offset key 2. That's a delay effect without a delay.

### GROOVE (tab 3)

![The GROOVE tab](img/manual/s12_groove.png)

**1–3. Velocity, accent, groove.** Velocity is the normal loudness. Groove is a pattern of strong and weak steps. Accent is how much that pattern matters. With accent at 0, the groove does nothing.

![The eight groove patterns with accent +7](img/manual/f16_groove.png)

1. Row 3: velocity. Key 12 is about 95.
2. Row 4: accent. Try key 13 (+5). Left of key 8, weak and strong trade places.
3. Row 5: groove. Keys 1–4 are the drum feels. Keys 9–12 are fall, V, wave and beat.

**4. Sustain** is how long notes are held.

![Sustain 25, 100 and 200 percent](img/manual/f18_sustain.png)

Row 6: key 8 is 100 %, until the next step. Key 2 is short and dry. Key 16 is 200 % and notes overlap, good for pads.

**5–6. Timing and delay** move notes off the grid.

![Straight, swing, reversed swing, and everything late](img/manual/f17_timing.png)

1. Press tab 3 again for its second half.
2. Row 3: **timing**. Keys 9–11 are a gentle swing: every second step comes late.
3. Row 4: **delay** moves the whole track later, 1 tick a key. Two or three ticks on a snare makes it lazy.

**7. Chance** is how likely each pulse is to play. Second half, row 5: key 16 is always, key 8 is half the time.

### PITCH (tab 4)

![The PITCH tab](img/manual/s13_pitch.png)

**1. The note pool** is the set of notes Euclid may use. Every key in rows 3–6 is a note of your scale. Each row starts on the root, an octave above the row below it, and runs on up the scale across all 16 keys, so the same note can show on two rows. ▼ ▲ show other octaves. How the pool is played is decided on the VOICE tab.

1. Row 5, key 1 (the root) is already on. Add keys 3 and 5: that's a chord.
2. Tap a note again to take it out. With an empty pool the track is silent.

Press tab 4 again for the rest:

- **2. Transpose** (row 3) moves every note up or down the scale.
- **3. Harmony** (row 4) moves only every second note of the pool. One key changes the chord.
- **4–5. Scale and root** (rows 5–6) are for all of Petri, the same as on SET.

### VOICE (tab 5)

![The VOICE tab](img/manual/s14_voice.png)

**1. Voicing** plays the same notes in another order. Each step up takes the lowest note and puts it an octave higher. Each step down takes the highest and puts it an octave lower.

![Six voicings of one chord](img/manual/f20_voicing.png)

**2. Style** is how the pool gets played: all at once, or one at a time.

![The six styles, with 3 notes in the pool and voicing 2](img/manual/f19_styles.png)

1. Row 4: keys 1–3 play chords, keys 9–11 play one note at a time.
2. Voicing (row 3) means something else in each style:

| Style | What voicing does |
|---|---|
| chord, notes | Turns the chord over |
| chord ramp | How many times it turns over, one step at a time |
| chord climb, arp climb | How many octaves it climbs |
| arp | How many notes it runs past the chord |

**3–4. Range and phrase** make a melody out of it. Phrase is a shape, range is how tall it is. With range at 0 (key 8) the phrase does nothing.

![The eight phrase shapes](img/manual/f21_phrase.png)

1. Row 5: range, for example key 15 (+7).
2. Row 6: phrase. Keys 1–4 are chord moves in 4 parts. With range +7, key 1 is the classic 1, 4, 5, 1. Keys 9–12 are saw, triangle, wave and pulse.

**5. Phrase time** is how long one round of the shape takes. Second half, row 3: keys 1–5 are 16, 8, 4, 2 and 1 bars.

**Try it:** pool 1, 3, 5. Style chord, 2 pulses, sustain key 16, range +7, phrase key 1. Euclid is now playing a chord progression.

### RANDOM (tab 6)

![The RANDOM tab](img/manual/s15_random.png)

Random in Petri isn't a new dice roll each time. Euclid keeps a list of 16 random numbers and reads it in a loop. So a surprise comes back, and starts to sound like a decision.

![Random amounts with rate 0, and with rate 9](img/manual/f22_random.png)

1. Leave **rate** (row 3) at 0, key 1. The list stays the same.
2. Set an **amount** for what should vary: velocity, sustain or repeats in rows 4–6. Second half: time, voicing, range and pitch in rows 3–6. Key 8 is none.
3. Don't like it? **RE-ROLL** (row 7, key 11) makes a new list. Press until you do.
4. Raise the **rate** if it should slowly change by itself.

### CYCLES (tab 7)

A cycle is one time around. With 4 cycles, Euclid can do something different every 4th time: a fill.

![Three normal cycles and a fill](img/manual/f23_cycles.png)

![The CYCLES tab](img/manual/s16_cycles.png)

1. Row 4: press key 4 for 4 cycles.
2. Row 3: press key 4 to pick cycle 4. The steps turn gold.
3. Go to any tab and change something, for example PULSES to 11 on tab 1. It only goes into cycle 4.
4. Back on tab 7, press row 3 key 4 again. Changes go into every cycle again.

CLEAR while a cycle is picked removes only that cycle's changes.

### PATTERN (tab 8)

A pattern saves the Euclid, Taxis and Response settings of **all 8 tracks**. Biblion's notes are not in it.

![The PATTERN tab](img/manual/s17_pattern.png)

1. **Save:** row 4, any key. Saving over one takes two presses.
2. **Load:** row 3. While playing, it waits for the next bar.
3. **Chain:** press saved patterns in row 5, in the order you want. Each one plays for a bar, then the next.
4. Row 6 shows the chain.
5. Row 6, key 16 empties it.

For parts longer than a bar, use Taxis' SONG tab.

### AUTO (tab 8, pressed again): settings that move by themselves

Press PATTERN again and the key blinks: rows 3–6 are now **lane A**. Press again for **lane B**, again to get back to the patterns. Each lane moves one setting while the track plays, like an LFO.

![AUTO lane A turning the pattern: rotate, ramp up, 4 bars, depth +7](img/manual/s19_auto.jpg)

| Row | Setting | Keys |
|---|---|---|
| 3 | **What** it moves | 1 rotate, 2 pulses, 3 steps, 4 length, 5 repeats, 6 time, 7 pace, 8 velocity, 9 accent, 10 sustain, 11 timing, 12 chance, 13 transpose, 14 harmony, 15 voicing, 16 range. Tap the lit key again: off |
| 4 | **Shape** | 1 sine, 2 triangle, 3 ramp up, 4 ramp down, 5 square, 6 random (jumps), 7 glide (random, sliding) |
| 5 | **Rate**: one round of the shape | 1 = 32 bars, 2 = 16, 3 = 8, 4 = 4 bars, 5 = 2, 6 = 1 bar, 7 = 1/2, 8 = 1/4, 9 = 1/8, 10 = 1/16 |
| 6 | **Depth**: how far | key 8 = 0 (still), right = more, left = upside down |

**Try it: a pattern that turns.**

1. Give the track 16 steps and 3 pulses (SHAPE tab).
2. Press PATTERN twice. Row 3, key 1 (rotate). Row 4, key 3 (ramp up). Row 5, key 4 (4 bars). Row 6, key 15 (depth 7).
3. Play. The pulses walk once around the circle every 4 bars, on the grid and the screen.

Lane B on velocity (row 3, key 8) with a sine over 2 bars makes it breathe. Depth below 0 turns a shape upside down. The lanes don't change the setting itself: stop, and it's back where you put it.

## 4. Taxis: chords, lanes and chance

### How it works

Taxis is several small sequencers in one. The tabs come in two kinds:

- **Four that play the track:** CHORD, MULTI, STOCH and MATRIX. One at a time. Changing something on a tab makes that one play.
- **Four that help whatever plays:** TRIGS works on Biblion's notes. ARP and LFO work on every engine. SONG works on all 8 tracks.

### TRIGS (tab 1): rules for Biblion's steps

TRIGS makes a Biblion loop less of a loop. Each step can have its own rule.

![The TRIGS tab](img/manual/s20_trigs.png)

1. Write some notes in Biblion first, then open TAX, tab 1. Tap a step in rows 1–2. Steps with rules turn cyan.
2. **Chance** (row 3): key 16 is always, key 8 is half the time.
3. **Repeats** (row 4): the note is hit 2 to 8 times inside its step.
4. **When** (row 5): which times around it plays.
5. **Velocity** (row 6): key 8 is no change, right is louder.
6. **Late** (second half, row 3): key 1 is on time. Each key is one tick later.

![Which times around a note plays](img/manual/f30_when.png)

When has 14 keys:

| Keys | Meaning |
|---|---|
| 1 | Always |
| 2, 3 | Only the first time, or every time but the first |
| 4, 5 | 1 of 2, 2 of 2 |
| 6, 7, 8 | 1 of 3, 2 of 3, 3 of 3 |
| 9–12 | 1 of 4 up to 4 of 4 |
| 13, 14 | Only if the last WHEN came true, or only if it didn't |

![Repeats and late](img/manual/f31_trigs.png)

**Try it:** give the last note of a bass line "4 of 4" and 3 repeats. Every fourth time, the loop ends with a little roll.

### CHORD (tab 2): a progression

Up to 16 chords, played one after another. Each chord is a **root** (a note of your scale) and a **type** (which notes go on top). Petri only stacks notes of your scale, so a triad on the 1st note of C minor is C minor, and on the 6th note it's G♯ (A♭) major. The chords fit together by themselves.

![The CHORD tab](img/manual/s21_chord.png)

1. Row 1: pick a chord. When stopped, you hear it.
2. **Root** (row 3): key 1 is silence. Key 2 is the 1st note of the scale, key 3 the 2nd, up to key 8.
3. **Type** (row 4): keys 1–10.
4. **Inversion** (row 5): key 8 is none.
5. **Length** (row 6): how many units it lasts, 1–8.

![The ten chord types](img/manual/f32_chords.png)

![Inversions of a C minor chord](img/manual/f33_inversion.png)

Inversions make chord changes smooth: if the next chord is far away, turn it over until its notes are close to the last one.

Second half, for all chords:

- **6. Unit** (row 3): what length 1 means. Key 1 is a whole bar, key 2 half a bar.
- **7. How many** (row 4): chords before it starts over.
- **8. Strum** (row 5): the notes come one after another, like a guitar.
- **9. Velocity** (row 6).

![Four chords, plain and strummed](img/manual/f34_progression.png)

**Try it:** press RE-ROLL on this tab for a random progression, always in your scale.

### MULTI (tab 3): eight drum lanes

Each lane is one drum (or one note of the scale) with **its own number of steps, speed and chance**.

![The MULTI tab](img/manual/s22_multi.png)

**1–3.** Each row is a lane. Tap steps on and off. Rows 6 to 1 are lanes 1 to 6. ▲ shows lanes 7 and 8.

**Lanes of different lengths** are the trick here. A 12-step lane against a 16-step lane drifts, and they meet again after 3 bars. You write one bar and hear three.

![Four lanes that start over at different times](img/manual/f35_lanes.png)

1. Press tab 3 again. Row 1, keys 1–8: pick the lane (4). Keys 9–16 mute lanes. Row 2 shows its steps.
2. **Steps** (5, row 3): try 12 for the hi-hat.
3. **Speed** (6, row 4): what one step is. **Chance** (7, row 5). **Repeats** (8, row 6).
4. Press tab 3 once more. **Velocity** (row 3) and **fill** (9, row 4).

**Fill** adds evenly spread hits to the ones you tapped, like a small Euclid for that lane.

![Your taps, a fill, both together, and chance](img/manual/f36_fill.png)

### STOCH (tab 4): a melody from chance

You don't write notes here. You say **how often each note may come up**, and Taxis makes a loop from that.

![The STOCH tab](img/manual/s23_stoch.png)

1. Rows 3–6: each column is a note of your scale. Higher is more often. Think of raffle tickets: if C has 4 and G has 2, C comes up twice as often. A note with none never plays.
2. Row 1 is the loop. Tap a key for a new note in that place.
3. **RE-ROLL** makes a whole new loop.

![Frozen, notes drift, rhythm drifts, never the same](img/manual/f38_stoch.png)

The loop repeats, and each time around a few places can change. Press tab 4 again:

- **4. New rhythm** (row 3): how many lengths and rests change each round. Key 1 is none.
- **5. New notes** (row 4): the same for pitches. Both on key 1: the loop is frozen.
- **6. Octaves** (row 5): 1–4.
- **7. Shortest** (row 6) and **8. Longest** (third part, row 3): the note lengths it may pick.
- **9. How many** (third part, row 4): notes in the loop. Also there: **gate** (row 5) and **rests** (row 6, key 1 is no rests).

**Try it:** RE-ROLL until you like the loop, then set new rhythm and new notes to 0. You found a riff. PRINT (row 7, key 12) writes it into Biblion.

### MATRIX (tab 5): eight lanes make one melody

Usually a step holds everything: note, loudness, length. Matrix takes that apart. The **trig** lane only says "now". Each other lane adds one part of the note, and every lane runs at its own length and speed.

![Four lanes and the notes they make](img/manual/f39_matrix.png)

The note lane here has 5 steps and the trigs go around in 16. So the same 5 notes land on different beats every time, and it takes 5 bars to repeat.

![The MATRIX tab](img/manual/s24_matrix.png)

1. Row 1, keys 1–8: pick a lane.
2. Rows 2–6: its values, low to high. In the trig lane any key in a column switches that step on or off. In the note lane, press the same key again for 5 notes higher.
3. RE-ROLL fills the lane with random values.

| Key | Lane | What it does |
|---|---|---|
| 1 | trig | Plays or doesn't |
| 2 | note | Which note of the scale |
| 3 | random | Up to this many notes higher, by chance |
| 4 | velocity | How loud |
| 5 | octave | Middle is normal, 2 down to 2 up |
| 6 | gate | How long |
| 7 | chance | Top is always |
| 8 | repeats | 1 to 5 hits |

Press tab 5 again for the lane's **steps** (4), **speed** (5), **direction** (6: forward, backward, there and back, random) and **fill** (7, only for the trig lane).

**Try it:** trig lane: RE-ROLL. Note lane: RE-ROLL, then steps 5. Velocity lane: RE-ROLL, then steps 7.

### ARP (tab 6): chords become runs

The arp catches the notes a track is holding and plays them one at a time. It works on Biblion, Euclid and Taxis.

![The six arp patterns](img/manual/f40_arp.png)

![The ARP tab](img/manual/s25_arp.png)

1. **Pattern** (row 3): key 1 is off, keys 2–7 as in the picture.
2. **Speed** (row 4): key 5 is 16ths, key 6 is 32nds.
3. **Octaves** (row 5): 1–4.
4. **Gate** (row 6): key 8 is full length, less is shorter.

The arp needs long notes. In Biblion, hold a chord for a whole bar. In Taxis, use the CHORD tab.

### LFO (tab 7): a knob that turns itself

An LFO is a number that goes up and down in time with the music. Petri sends it to your synth as a MIDI control change (CC), as if you were turning a knob.

![The six LFO shapes](img/manual/f41_lfo.png)

![The LFO tab](img/manual/s26_lfo.png)

1. **Shape** (row 3): key 1 is off.
2. **Speed** (row 4): keys 1–8 are 16, 8, 4, 2 and 1 bars, 2 beats, 1 beat and 1/8.
3. **Depth** (row 5): how far it swings.
4. **CC number** (row 6): which knob. Get close with a key, then ▼ ▲ for the exact number. 74 is the filter on many synths. Your synth's manual has the list.
5. **Center** (second half, row 3): the middle it swings around.

### SONG (tab 8): patterns in order

![A song of four slots](img/manual/f42_song.png)

![The SONG tab](img/manual/s27_song.png)

1. **Save** your patterns (row 4). They hold all 8 tracks' engine settings, but not Biblion's notes.
2. Row 1: pick a **slot**.
3. Row 5: the **pattern** for that slot. Only saved ones light up. Press it again to empty the slot.
4. Row 6: how many **bars**.
5. Row 2, key 1: **song on**. It plays the slots from left to right, then starts over.

## 5. Response: you play, Petri answers

**The Companion App works out the answers,** so Response only answers while it's connected. On the grid alone it only lets you play. Try it now in Petri in the browser: press **Play with Petri**.

### How it works

Musicians trade phrases: one plays a call, the other a response. Petri listens until you stop, then makes an answer out of **your own notes**: your rhythm, moved and reshaped, always in the scale.

![Your turn, a pause, Petri's turn](img/manual/f50_turns.png)

### Play with it

![The Response page](img/manual/s30_response.png)

1. Row 1 shows whose turn it is. Cyan is yours, magenta is Petri's.
2. Rows 2–6 are a keyboard in your scale. One key right is the next note. One row up is 3 notes higher.
3. **NOW:** answer right away.
4. **AGAIN:** the last answer once more.
5. **HUSH:** stop.

6 to 9 are the four main settings. They're below.

**Steps**

1. Choose a track. Open SET (press the bright page key again), then row 7, key 13, twice.
2. Press play. Petri only listens while it's playing.
3. Play a short phrase in rows 2–6, then stop.
4. After the silence, Petri answers on the next bar.

### The four styles (6)

![Answer, echo, canon and counter on the same phrase](img/manual/f51_styles.png)

- **Answer:** starts like you did, but comes home to the root note.
- **Echo:** plays it back. Change it with interval and shape.
- **Canon:** follows you while you keep playing, like a round.
- **Counter:** plays a second line at the same time, mostly moving the other way.

### Shape (9)

![Kept, upside down, backward, both](img/manual/f52_shape.png)

The other settings: **wait** (7) is how many silent steps end your turn. **Interval** (8) moves the answer up or down the scale: 2 is a third, 4 a fifth. **Density** adds or removes notes. **Resolve** is how surely it ends on the root. **Variation** is how much is left to chance. **Register** moves it by octaves.

## 6. The tool keys every engine page has

They're always in row 7. See the picture at the start of chapter 3.

### FOLLOW (key 9): fit the chords

One track plays chords with Taxis' CHORD tab. A Euclid or Taxis track with FOLLOW on moves each note to the nearest note of the chord that's playing.

![The same arpeggio without and with FOLLOW](img/manual/f60_follow.png)

1. Set up a chord track (Taxis, CHORD).
2. Go to another track with Euclid or Taxis and press key 9.
3. Press play. Change the chords: the other track changes with them.

It doesn't work on Biblion's notes or on the drum kit.

### TEMP (key 10): try something, then take it back

1. Hold TEMP.
2. Change anything: pulses, repeats, chords.
3. Let go. Everything jumps back.

Good for fills and breaks, live.

### RE-ROLL (key 11): new random

On Euclid it makes a new random list. You only hear it if an amount on the RANDOM tab isn't 0. On Taxis it depends on the tab: new chords, a new drum lane, a new melody or a new matrix lane.

### PRINT (key 12): turn it into notes

PRINT writes what the engine plays into Biblion and switches the track to Biblion. Now you can edit every note.

1. Find something you like with Euclid or Taxis.
2. Press key 12.
3. Fix the notes by hand. The old Biblion notes come back with undo.

It writes up to 8 bars, in whole steps. Fast repeats and small timing shifts are rounded to the nearest step before.

### CLEAR (key 13): start fresh

Press twice. It empties this engine's settings on this track and gives the track back to Biblion. While you hold a step or have a cycle picked, it only clears that.

### Engine (keys 14–16)

Biblion, Euclid, Taxis. The bright one plays the track.

## 7. Build a song with all of it

Four tracks, about 15 minutes. Pick C minor on SET first, or any scale you like.

**Track 6: drums with MULTI**

1. Press track 6, then TAX, then tab 3.
2. Row 6 (lane 1): keys 1, 5, 9, 13. Row 5 (lane 2): keys 5 and 13.
3. Row 4 (lane 3): every second key, 1 to 15. Press tab 3 again, row 1 key 3, then row 3 key 12. That lane now drifts against the others.
4. Press play.

**Track 3: chords**

1. Press track 3. You're still on the Taxis page. Press tab 2. Four chords are already there.
2. Press tab 2 again: strum (row 5), key 3. That also makes the chords play.
3. Want smoother changes? Press tab 2 until the chords' own settings are back, pick chord 2 in row 1, then inversion (row 5) key 7.

**Track 4: an arpeggio that follows**

1. Press track 4, EUC, tab 4. Row 5, key 1 is already on. Add keys 3 and 5.
2. Tab 1: 8 pulses (row 4, key 8). Tab 5: style arp (row 4, key 10), voicing (row 3) key 10.
3. Press FOLLOW (row 7, key 9).
4. Tab 6: velocity (row 4) key 12. Press RE-ROLL until it feels good.

**Track 1: a bass line with Biblion**

1. Press track 1, then row 8 key 9. Press ▼ until you're low enough.
2. Put a root note on keys 1 and 11, and one more note on key 15.
3. Press TAX, tab 1. Tap step 15, then row 5 key 5 (2 of 2). It plays every second time.

**Make it a song**

1. Save it all as pattern 1: tab 8, row 4 key 1.
2. Make a thinner version: press track 4, tab 1, row 4 key 3 (3 pulses). Then TAX, row 4 key 2: that's pattern 2.
3. Slot 1, the quiet start: row 1 key 1, row 5 key 2 (pattern 2), row 6 key 4 (4 bars).
4. Slot 2, the full thing: row 1 key 2, row 5 key 1, row 6 key 8.
5. Row 2, key 1: song on. Press play.

Biblion's notes and the mutes stay the same in all patterns.
