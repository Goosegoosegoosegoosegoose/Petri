# KeyStep Pro Integration

KeyStep Pro = the groove (drums + bass, hands-on). Petri = the composition (melodies, chords, arrangement, detailed editing).

## Roles

- **KeyStep Pro:** drum track → Alecto; one or two melodic tracks → Hades bass; tempo and play/stop.
- **Petri (grid + iPad):** melodies and chords → Nymphes, Micromonsta 2, iPad synths; later the Tulip CV outs.

## Clock and transport

The KeyStep Pro is the master clock.

- KeyStep Pro USB → iPad's powered hub (MIDI clock + start/stop).
- Loopy Pro (or the host) follows external MIDI clock from the KeyStep Pro.
- Petri's Mozaic script follows the host's tempo and transport, so Play on the KeyStep Pro starts everything.

## Wiring

| From | To | How |
|---|---|---|
| KeyStep Pro drum gates | Alecto | gate/trigger outs (or MIDI) |
| KeyStep Pro track | Hades | CV pitch + gate (or MIDI) |
| KeyStep Pro | iPad | USB: clock, transport, notes |
| Grid | iPad | USB, iii mode |
| iPad | Nymphes / Micromonsta 2 | via the Electra One Mini |

## MIDI channels

| Ch | Source | Plays |
|---|---|---|
| 1 | Petri track 1 | Nymphes |
| 2 | Petri track 2 | Micromonsta 2 |
| 3–4 | Petri tracks 3–4 | iPad synths / Tulip |
| 10 | KeyStep Pro drums | Alecto |
| 11 | KeyStep Pro track 1 | Hades bass |

## Moving patterns between them (hand-off, not live sync)

Full two-way live sync isn't possible: the KeyStep Pro doesn't share its pattern data over MIDI while running, and its pattern transfer only goes through Arturia's MIDI Control Center in an undocumented format.

- **KeyStep Pro → Petri (reliable):** Petri listens to the KeyStep Pro's USB notes for one loop and captures the pattern onto a grid track.
- **Petri → KeyStep Pro (needs testing):** arm record on a KeyStep Pro track and let Petri play the edited pattern into it for one loop. Notes snap to the KeyStep Pro's step grid; 64 steps max.

Workflow: jam on the KeyStep Pro → capture into Petri → edit on the grid → bounce back into the KeyStep Pro.

## Ideas for later

- **Follow the bass:** Petri transposes its melodies to the KeyStep Pro bass's root note.
- **Record into Petri:** play a line on the KeyStep Pro keys and capture it to a Petri track.
- **Shared sections:** switch KeyStep Pro patterns and Petri scenes together (check the KeyStep Pro MIDI implementation first).

## First tests

1. Clock: press Play on the KeyStep Pro; the Petri link test should start in time.
2. Capture: play a KeyStep Pro bass loop; capture it into Petri.
3. Bounce: set a KeyStep Pro track and Petri to the same channel, arm record on the KeyStep Pro, press Play, send one bar from Petri. Check the notes landed.
