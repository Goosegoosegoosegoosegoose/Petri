# The Response page: you play, Petri answers

![The Tulip's screen and the grid while Petri answers](img/response.png)

Response is Petri's fourth engine. Play a phrase on the grid or a keyboard, and Petri answers it, or plays a second line along with you. The answers are always in the scale you chose.

The Tulip works out the answers and the grid plays them, so it needs both. One track at a time can answer.

**It's switched off on the grid for now,** to leave room for Taxis. To swap: in `p_conf.lua`, under `PARTS`, set `response = true` and `euclid` or `taxis` to `false`. Then upload `p_conf.lua` and `p_resp.lua`. In the browser version, everything is on.

## Start

1. Choose the track that should answer.
2. Open the SET page (press the bright page key again), then press key 13 in row 7 (magenta) twice. On the Tulip: turn knob 6, or tap the track's name until RESPONSE shows.
3. Press play. Petri only listens while it's playing.
4. When row 1 is cyan, it's your turn: play in rows 2 to 6, then stop.
5. Petri answers on the next bar, and row 1 turns magenta.

Your notes sound on the answering track's instrument. To play a different one, set YOUR SOUND (MORE tab) to its track.

## The four styles

| Style | What Petri does |
|---|---|
| **Answer** | Keeps your rhythm and how you started, but ends on the root |
| **Echo** | Plays back what you played, changed by the settings |
| **Canon** | Repeats each note a little later, while you play on |
| **Counter** | Plays a second line as you play, mostly moving the other way, in 3rds and 6ths |

## The keys

| Keys | What they do |
|---|---|
| Row 1 | Whose turn: cyan = yours, magenta = Petri's, both = together, green and blinking = press play first. The bright key is the beat |
| Rows 2–6 | A keyboard with only the notes of the scale. One key right is the next note, one row up is 3 notes higher. Brighter keys are the root. A drum track shows its six drums |
| Row 7, key 1 | PLAY: the keyboard. Press it again for the first 4 settings (rows 3–6), again for the other 4, and again for the keyboard |
| Row 7, key 2 | MORE: the other settings |
| Row 7, key 4 | NOW: answer right away, on the next beat |
| Row 7, key 5 | AGAIN: the last answer once more |
| Row 7, key 6 | HUSH: stop answering |
| Row 7, key 11 | A new answer to the same phrase |
| Row 7, key 12 | PRINT: your phrase and the answer become notes in Biblion. Undo brings the old notes back |
| Row 8, ▼ ▲ | The last setting you touched. After you play: the keyboard's octave |

The other keys work as on the EUC page.

## The settings

**PLAY**

| Setting | What it does |
|---|---|
| STYLE | One of the four above |
| WAIT | How many steps of silence end your turn (1–32). Canon: how many steps later it follows |
| INTERVAL | Moves the answer up or down, in notes of the scale. 2 = a third, 4 = a fifth |
| SHAPE | Keep, upside down, backward, or both |
| DENSITY | Below 0: fewer notes than you played. Above 0: extra notes in the gaps |
| RESOLVE | Answer: how surely it ends on the root. 4 and up = the root, 1–3 = a note of its chord, 0 = off. Counter: how strict it is |
| VARIATION | How much is left to chance. 0 = the same every time |
| REGISTER | Octaves up or down. Counter: below 0 puts the second line under yours |

**MORE**

| Setting | What it does |
|---|---|
| CALL LENGTH | Any = silence ends your turn. Or Petri takes over after 1, 2, 4 or 8 bars |
| RHYTHM | Keep, an 8th later, half speed or double speed |
| MANNERS | Polite: Petri stops when you start to play. Plays on: it finishes under you |
| ANSWERS ON | The next beat or the next bar |
| YOUR SOUND | The track you play through. 0 = the one that answers |
| LOUDNESS | How loud the answer is, next to you |
| KEYBOARD | The keyboard's octave |

## A keyboard instead of the grid

A MIDI keyboard in the Tulip's MIDI IN jack works too, on any channel. Notes outside the scale sound as you play them, but Petri answers with the nearest note in the scale. The Launch Control XL 3 uses the same jack, so it's one or the other for now.

## Try these

- **Trade bars:** CALL LENGTH 1 bar, MANNERS plays on.
- **A round:** canon, WAIT 16, INTERVAL 4.
- **A harmony that follows you:** counter, VARIATION 0. Hold your notes: the second line holds too.
- **A bass under your tune:** counter, REGISTER −2, DENSITY −3, on a track with a bass sound.
- **Drums:** answer on track 6. It comes home to the first drum.

## Good to know

- Only tested on a computer and in the browser so far.
- A phrase can have 64 notes. PRINT keeps at most the last 8 bars.
- Levels, mutes and the XL 3's faders work on the answers.
- Not built: answering in a different scale than yours, and MPE (slides and pressure).
