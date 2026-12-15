# Petri Response mode (draft: call and response)

**You play the call live** (LinnStrument, nanoKEY or the grid). **Petri plays the response**, built from what you play. Like trading phrases with a jam partner, or playing a second voice alongside you. **All four styles are in scope.**

## Where it runs
The Response engine runs **on the Tulip**, not the grid: it has far more memory than the grid's 32 KB script limit and ~200 KB of RAM, the live instrument plugs in there anyway (hub), and Python is better suited to the phrase analysis. The grid shows what's happening (colors, whose turn) and keeps its own clock; the Tulip follows that clock and sends the response as MIDI (or CV).

## Two families

**Taking turns** (you play, then Petri answers):

| Style | What happens |
|---|---|
| **Answer** | Same rhythm feel, but it resolves: lands on the root or a chord tone where the call ended "in the air". |
| **Echo** | Repeats the call with changes: transposed, reversed, inverted, thinned out or sped up. |

**Playing together** (Petri plays while you play):

| Style | What happens |
|---|---|
| **Canon** | Your line comes back a beat or bar later, transposed, overlapping you, like a round. |
| **Counterpoint** | A second line that moves against yours in real time: contrary motion, mostly 3rds and 6ths, no parallel 5ths/octaves, stays in the scale. |

## How a phrase is caught (taking turns)
- Petri records the call's notes (pitch, timing, velocity), quantized to the clock.
- **End of a phrase**, whichever comes first:
  - a gap of silence (e.g. half a bar, adjustable)
  - a set call length (1, 2 or 4 bars)
  - a tap on a "respond now" key
- Petri answers from the next beat or bar.
- If you start playing again during the response: **polite** stops and listens, **overlap** keeps going underneath you.

## How playing together works
- **Canon:** each note you play is scheduled again after the delay, transposed by the interval. Simple and tight.
- **Counterpoint:** on each note you play, Petri picks its own note from the scale using the rules (move the opposite way, prefer 3rds/6ths, avoid parallel 5ths/octaves, stay in its register). It can answer note-for-note, or with fewer notes (holding while you move) via Density.

## Knobs (Tulip encoders, page lights green)

| Knob | Turn | Push + turn |
|---|---|---|
| 1 | **Style** (Answer, Echo, Canon, Counterpoint) | — |
| 2 | **Wait:** silence that ends a phrase (turns) / **Delay** (Canon) | **Call length** in bars |
| 3 | **Interval:** transpose (3rd, 5th, octave, …) | **Shape:** keep, invert, reverse |
| 4 | **Density:** fewer / same / more notes | **Rhythm:** keep, shift, double/half time |
| 5 | **Resolve:** how strongly it lands on the root (Answer) / how strict the rules are (Counterpoint) | — |
| 6 | **Variation:** randomness each time | — |
| 7 | **Register:** octave of the response | — |
| 8 | **Polite / overlap** | **Output:** which track's channel/synth answers |

## Grid
- **Call and response in two colors** on the piano roll: call bright, response in a contrasting color (or a split view, call on top, response below).
- A clear **"listening" vs "answering"** light so you always know whose turn it is (playing-together styles show both lit).
- Respond-now key; capture key (keeps the last call + response as a normal Roll clip).

## Build order
1. Tulip catches live phrases (silence / bar / respond-now) and plays them back — the plumbing.
2. **Echo** (transpose, reverse, invert): simplest transformations.
3. **Canon** (delay + interval): first playing-together style.
4. **Answer** (resolution to root/chord tones).
5. **Counterpoint** (rule-based real-time second voice).
6. Grid colors for call/response, capture to a Roll clip.

## Open questions
- Which synth answers by default? (one of the Petri tracks' channels)
- Where the live instrument plugs in: the hub on the Tulip (test pending).
