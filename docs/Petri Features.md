# Petri: feature scope

Where Petri is headed: a piano roll sequencer on the FREEPOET Grid, with the Tulip CC as its screen, knobs and CV. Tiers go from "next up" to "someday". Move things around freely; this is a wish list, not a contract.

**Design rule:** per-key color is required (one-tint displays don't work for the user). Every kind of control gets its own color zone so whole groups can be found at a glance, and each page shows only what's needed while playing.

**Hardware:** FREEPOET Grid (iii mode) + Tulip CC with the M5Stack 8-Encoder unit and PaHub, 4 Mabee DACs for CV (Alecto, Gentle Wham), and the EM-K9 for fixed performance knobs.

## Already working (petri.lua on the grid)
- 8 tracks, one MIDI channel each; 7-row piano roll + toolbar row
- Color zones: tracks (each its own color, matching its notes), navigation (steel blue), SET (amber), play (green), with dark gaps between groups
- Settings page (tap SET): scale (purple), root picked on a piano layout, zoom and clip length (cyan), octave, mutes
- Root-note rows and 5th rows have faint background bands as landmarks
- Scales (major, minor, dorian, mixolydian, pentatonic, chromatic) and root note
- Scroll, octave jumps, zoom (1, 2 or 4 steps per key), clip length per track up to 128 steps, so tracks can run at different lengths (polymeter)
- Note length and velocity; track mute
- Drum kit tracks (fixed note per row), e.g. track 6 → Gentle Wham A–F
- Own clock with MIDI clock out, or follows incoming MIDI clock
- Patterns save on the grid when stopped
- Per-key RGB with the `grid_led_rgb` firmware (flashed and working); falls back to the 16-color calibration palette on stock firmware
- Sends its state (scale, root, track, page, zoom, BPM, clip length, playing, bar page, bottom row) as CCs 100–110 on channel 16 for a display
- Tulip CV out (`tulip/petri/petri_cv.py`): Alecto triggers and Gentle Wham voices
- Split into five files (`petri.lua` loads `p_conf`, `p_core`, `p_draw`, `p_keys`), each well under the 32 KB upload limit
- Notes stored as packed numbers instead of tables: about 8x less memory per note, so big songs fit
- Copy, paste, double and clear a clip (SET page, row 6); clear takes two taps
- Undo and redo, 8 edits deep, for notes, lengths, clip tools and clip length
- Tempo on the grid: −5, −1, +1, +5 bpm and tap tempo (SET page, row 5)
- Copy / paste one bar at a time (SET page, row 6, keys 10–11)
- **Tulip app** (`tulip/petri/`, run with `run('petri')`): the selected track's whole clip, key, BPM and bar on screen, a name on every SET page key, 8 knobs (or screen taps) for tempo, track, bar, rows, scale, root, zoom and length, CV out, and tracks 2–5 to the MIDI jack
- Navigation cues: a bar map on row 1 after ◀ ▶ or an overview jump, an octave meter on column 16 after ▼ ▲
- Overview page: all 8 tracks at once, half a bar per key; tap to jump there (tap the selected track again)
- Desktop test harness (`tools/sim_test.lua`) that runs Petri against a fake grid
- Separate scripts: `grid/loopygrid.lua` (Loopy Pro controller), petri_link (grid ↔ Mozaic link test)

## Tier 1: next up
- **Tulip screen as Petri's display:** a live legend of what each color zone does, plus scale and root names, track names, BPM, a bigger piano roll / clip overview, and Euclid parameters. Reads the state CCs the grid already sends.
- **Tulip encoders:** the 8-Encoder unit as Petri's knobs (Euclid parameters first), with knob lights in page colors
- **EM-K9:** fixed performance knobs (e.g. pulses for tracks 1–8, swing), on its own MIDI channel
- **Euclid mode (T-1 style):** any track can generate its rhythm and melody from Steps, Pulses, Rotate, Repeats, Voicing, Range and more, set on the Tulip's 8 encoders. Full spec in `docs/Euclid Mode.md`
- **Response mode (call and response):** you play live, Petri answers or plays along: Answer, Echo, Canon and Counterpoint. Runs on the Tulip. Full spec in `docs/Response Mode.md`
- **Scale view:** a chromatic view with in-scale notes lit and out-of-scale notes dark, to learn scale shapes
- **Live record:** play from the grid, nanoKEY or LinnStrument while playing, quantized into the clip

## Tier 2: sequencer depth
- **Clips and song view:** several clips per track, launch them like a clip grid, and scenes across tracks
- **Arranger:** chain scenes into a song
- **Note probability and iterance** (play every 2nd/4th loop), **ratchets** and **nudge** for Roll tracks (Euclid has its own)
- **Velocity row / note editor:** see and edit velocity, probability and length for the held note
- **Per-track settings:** MIDI channel, transpose, swing, track mode (Roll / Kit / Euclid)
- **Automation lanes:** record knob moves per clip (for synths over MIDI, and for CV via the Tulip)
- **Arpeggiator and chord helpers** in live mode

## Tier 3: iPad and more CV
- **iPad piano roll** that mirrors the grid, with edits on either side staying in sync (the Petri link protocol)
- **More CV:** pitch CV + gate to the Hades, modulation outs from automation lanes

## On hold: the looper side
- One grid, two modes (Petri and loopygrid), shared clock with Loopy Pro, resampling Petri clips into loops

## Someday
- **More generative tools:** randomize/mutate a Roll clip, Euclid Cycles (parameter changes per loop)
- **Scope/visuals:** waveform or level display on the grid or the Tulip
- **Share it:** clean up and post Petri for other FREEPOET Grid owners
