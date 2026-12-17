# Petri Link Protocol (draft v0.1)

> Old draft, not used. The grid and Tulip use [Petri Tulip Link](Petri%20Tulip%20Link.md).

How the grid and the iPad keep one pattern in sync. Version 0.1 uses only plain 3-byte MIDI messages (no SysEx), so it works whether or not iii can send and receive SysEx. Mozaic, a later Swift app and the Tulip can all speak it.

## Core rules

1. **The iPad owns the pattern.** The grid keeps a mirror copy so it can draw, but it never changes that copy by itself.
2. **The grid sends requests.** A key press sends something like "add a note here". The iPad applies it, then sends the same message back as confirmation. The grid updates its mirror and LEDs **only** from messages the iPad sends.
3. **Anything the iPad changes goes out the same way.** Edits from the iPad UI, recording or a pattern load are sent with the same messages, so the grid can't tell (and doesn't need to know) where they came from.
4. **Messages never loop.** The grid never echoes anything back, so there's no feedback loop.
5. **View state stays on each device.** Scroll, zoom, octave and the selected track aren't synced. The grid and the iPad can look at different parts of the pattern.

## Units

- **Tick:** 1/64 note (4 ticks per 16th). Every position and length is in ticks.
- **Pattern length:** up to 16 bars = 1024 ticks (sent as 14 bits, so the format allows up to 16,383).
- **Tracks:** 8 (numbered 0–7 on the wire, 1–8 on screen).
- **A note's identity** is its track + start position + pitch. Two notes can't share all three, so no note IDs are needed.

## Wire format

Everything on the link uses **MIDI channel 16** (CC status `0xBF`). Channels 1–8 carry live notes for tracks 1–8 (see Live play).

### Registers (values only, nothing happens yet)

| CC | Register | Range |
|---|---|---|
| 1 | TRACK | 0–7 |
| 2 | POS_HI | position ÷ 128 |
| 3 | POS_LO | position mod 128 |
| 4 | PITCH | 0–127 |
| 5 | LEN_HI | length ÷ 128 |
| 6 | LEN_LO | length mod 128 |
| 7 | VEL | 1–127 (also used as a general value) |
| 12 | ROOT | 0–11 (C = 0) |
| 13 | SCALE | see Scales |

Registers keep their values until they're changed. **The sender always sets every register a command uses**, right before the command, so a lost value can't cause a wrong edit. Each direction has its own set of registers.

### Commands (CC 20)

The value says what to do with the registers:

| Value | Command | Uses | Sent by |
|---|---|---|---|
| 1 | NOTE_ADD | TRACK, POS, PITCH, LEN, VEL | both |
| 2 | NOTE_REMOVE | TRACK, POS, PITCH | both |
| 3 | NOTE_SET_LEN | TRACK, POS, PITCH, LEN | both |
| 4 | NOTE_SET_VEL | TRACK, POS, PITCH, VEL | both |
| 6 | TRACK_CLEAR | TRACK | both |
| 7 | TRACK_SET_LEN | TRACK, LEN (pattern length in ticks) | both |
| 8 | TRACK_SET_SCALE | TRACK, ROOT, SCALE | both |
| 10 | DUMP_REQUEST | TRACK (127 = all tracks) | grid |
| 11 | DUMP_BEGIN | TRACK | iPad |
| 12 | DUMP_END | TRACK, VEL = note count mod 128 | iPad |
| 30 | HELLO | VEL = protocol version (1) | grid |
| 31 | HELLO_ACK | VEL = protocol version (1) | iPad |

To move a note, send NOTE_REMOVE and then NOTE_ADD. The iPad also sends a NOTE_ADD on top of an existing note (same track, position and pitch) to replace it.

### Transport and playhead (single messages, act right away)

| CC | Meaning | Direction |
|---|---|---|
| 40 | TRANSPORT: 1 = play, 2 = stop, 3 = record on, 4 = record off, 5 = continue | grid → iPad |
| 41 | PLAYHEAD_HI | iPad → grid |
| 42 | PLAYHEAD_LO: the grid moves the playhead when this arrives | iPad → grid |
| 43 | STATE: bit 0 = playing, bit 1 = recording | iPad → grid |

The iPad sends the playhead (41, then 42) once per 16th (every 4 ticks) while playing, and again on stop so the grid can redraw. The host's clock stays the master; the grid never keeps time on its own.

## Conversations

**The grid connects (or reboots):**
```
grid → HELLO(1)
iPad → HELLO_ACK(1), STATE
grid → DUMP_REQUEST(127)
iPad → for each track: DUMP_BEGIN, TRACK_SET_LEN, TRACK_SET_SCALE, NOTE_ADD × n, DUMP_END
```
At DUMP_BEGIN the grid clears its mirror of that track. At DUMP_END it compares the count and sends DUMP_REQUEST for that track again if they don't match.

**A tap on the grid adds a note:**
```
grid → TRACK=2 POS_HI=0 POS_LO=20 PITCH=62 LEN_HI=0 LEN_LO=4 VEL=100, CMD=NOTE_ADD
iPad → (same 8 messages back)
grid → lights the key
```
That's 8 messages, about 3 ms over USB MIDI. It's fast enough that drawing only on confirmation won't feel slow. If it does, the grid can light the key right away and fix it if no confirmation arrives within 100 ms.

## Live play

Note on/off on channels 1–8 from the grid = live notes for tracks 1–8. The iPad plays them through that track's synth. While recording, it also writes them into the pattern and sends NOTE_ADD back to the grid as usual.

## Scales

The SCALE register: 0 = chromatic, 1 = major, 2 = minor, 3 = dorian, 4 = mixolydian, 5 = minor pentatonic, 6 = major pentatonic, 7 = blues. More can be added later without breaking anything.

The scale is stored on the iPad as part of each track, so it survives saves. The grid uses it only to decide which pitch each row shows.

## What each side needs

**Mozaic:**
- In AUM or Loopy Pro, route the grid's MIDI port → Mozaic in, and Mozaic out → the grid's port. Use a separate Mozaic output (or a channel filter) to send tracks 1–8 to the synths.
- Store notes as parallel arrays (`pos`, `pitch`, `len`, `vel`, `track`). Mozaic arrays hold 1024 entries, so that's 1024 notes across all tracks for the prototype.
- Handle link messages in `@OnMidiCC` on channel 16 (channel 15 in Mozaic, which counts from 0). Send with `SendMIDICC 15, cc, value`.
- Mozaic saves its variables with the host project, so the pattern is kept between sessions. In `@OnLoad`, set up the arrays only when they're `Unassigned`, so a reload doesn't wipe the pattern.

**Grid (iii):**
- Mirror the notes in one Lua table per track, keyed by `pos * 128 + pitch`, holding `{len, vel}`.
- Keep a register table for incoming CCs and run the command when CC 20 arrives.
- Redraw only the visible window. Keep the script small; stock iii struggles with scripts over about 32 KB.

## Saved for v0.2

- Undo/redo (the iPad keeps history and sends normal messages to replay it)
- Probability, ratchets and note nudge
- Clip/scene launching in the host
- SysEx bulk dump if the dump over CC turns out to be slow (about 7 messages per note)
