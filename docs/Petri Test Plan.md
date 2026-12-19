# Petri test plan: split files + grid essentials

Testing the Dec 15, 2026 batch on the real grid: Petri split into five files, copy / paste / double / clear, undo / redo, tempo keys and tap tempo, the overview page, and the new memory-saving note storage. Takes about 30 minutes. Tick each box; anything that fails, note what happened and send it to Claude.

These already pass in a desktop simulation of the grid (`lua5.4 tools/sim_test.lua`, 57 checks). This plan is for what only the hardware can show: colors, feel, timing and memory.

## 1. Upload (grid plugged into the PC, diii open)

Uploading fails while Petri is running: the running script fills the grid's memory (diii shows `memory allocation fail!` and a flood of errors). Switch to a script that runs nothing first.

- [ ] Upload `grid/compact/idle.lua` (tiny, so it uploads even while Petri runs).
- [ ] `first("idle.lua")`, then unplug and replug. One key lights (bottom left); diii says `idle: nothing running`.
- [ ] Upload `p_conf.lua`, `p_core.lua`, `p_draw.lua`, `p_keys.lua`, then **`petri.lua` last**. Each should say `compiled ok` and `file written`.
- [ ] `first("petri.lua")`, then unplug and replug. It starts showing your saved pattern.
- [ ] diii says `petri: per-key RGB on`, no `couldn't load` message.
- [ ] `gc()` then `mem()`: ______ KB (it was 93 before; up to about 115 is fine).

## 2. Old things still work

- [ ] Your saved notes from before are there, on the right tracks.
- [ ] Add a note, remove it, set a length (hold + tap right), change velocity (hold + ▼ / ▲).
- [ ] Play: notes sound in AUM, the playhead moves, PLAY flashes on the beat.
- [ ] Settings page: scale, root, zoom, clip length and mutes all work as before.

## 3. Undo / redo (SET page, row 6, periwinkle keys 6 and 7)

- [ ] Main page: add three notes. Open SET. Tap UNDO three times: the notes disappear one by one (go back to the main page to look).
- [ ] Tap REDO: they come back.
- [ ] When there's nothing left to undo, the UNDO key is dim.
- [ ] Undo switches to the track the edit was on, if it's a different one.

## 4. Copy, paste, double (SET page, row 6, peach keys 1–3)

- [ ] Track 1 with some notes: SET, tap COPY (key 1). PASTE (key 2) lights up.
- [ ] Select track 2 (toolbar), tap PASTE: track 2 now has track 1's clip, same length.
- [ ] Tap DOUBLE (key 3): track 2's clip is twice as long, the second half a copy of the first.
- [ ] At 128 steps, DOUBLE is dim and does nothing.
- [ ] UNDO takes back the double, then the paste.

## 5. Clear (SET page, row 6, key 16, red)

- [ ] Tap CLEAR once: it blinks, nothing is cleared yet.
- [ ] Wait more than 2 seconds: it stops blinking (disarmed).
- [ ] Tap it twice quickly: the track is cleared.
- [ ] UNDO brings the notes back.

## 6. Tempo (SET page, row 5, lime keys)

- [ ] Keys 5–8 change the tempo by −5, −1, +1, +5 while playing; you can hear it.
- [ ] TAP (key 10) flashes on the beat while playing.
- [ ] Tap TAP four times in time with something: the tempo follows. diii shows the new bpm.
- [ ] Following an outside clock (press play in AUM with the grid stopped): the tempo keys go dim.

## 7. Overview page

- [ ] On the main page, tap the selected track's key again: the whole grid shows all 8 tracks, one per row.
- [ ] Each track's notes show in its color; past the end of its clip is dark.
- [ ] While playing, a light moves along each row.
- [ ] Tap a key: you land on that track at that point, back on the main page.
- [ ] Can you tell at a glance where each track has notes? (Note for Claude: too bright, too dim, colors clear?)

## 8. Memory under load

- [ ] Fill several tracks with lots of notes (paste + double helps: 128-step clips on 4 or more tracks).
- [ ] Play for 5 minutes while editing. No crash or reboot.
- [ ] `gc()` then `mem()`: ______ KB.

## 9. Navigation cues and bar copy / paste (Dec 17)

- [ ] On a 64-step track, press ▶: a bright block moves along row 1.
- [ ] Press ▲ a few times: column 16 gains a key at each new octave.
- [ ] Show bar 1, tap SET, tap BAR COPY (row 6, key 10). Tap ▶, then BAR PASTE (key 11). Bar 2 now has the same notes.
- [ ] Bars 3 and 4 didn't change.
- [ ] UNDO takes the paste away.

## 10. Tulip: install and link (Dec 17)

Before you start: update the Tulip (`tulip.upgrade()`), upload all the grid files including the new `p_link.lua`, and leave other MIDI devices off the Tulip's hub.

- [ ] On the Tulip, with Wi-Fi on, type these three lines:
  ```
  u = 'https://raw.githubusercontent.com/Goosegoosegoosegoosegoose/Petri/main/tulip/'
  tulip.url_save(u + 'install.py', 'install.py')
  execfile('install.py')
  ```
- [ ] `run('petri')`: the Petri picture shows for 3 seconds (tap to skip). Then the screen says "Looking for the grid...", then shows the track, key and BPM within a few seconds.
- [ ] Tap notes on the grid: they appear on the Tulip.
- [ ] Press play: the grey line follows the music.
- [ ] Press the bright page key again (SET): it blinks amber, and the Tulip names every key.
- [ ] BIBLION, EUCLID and TAXIS at the top of the Tulip's screen open those pages. The filled-in one again opens SET.
- [ ] On the Tulip, tap a scale on the SET page, a track in the track list (tap the TRACK box), a step on EUC, and a drum step on Taxis' MULTI tab. Each does what the same key on the grid does.
- [ ] Tap the right half of the TEMPO box on the Tulip: the BPM goes up.
- [ ] Tap the notes on the Tulip (Biblion page): the blue frame, and so the grid, goes to that bar. Tap above or below the frame: the rows move too.

## 11. Tulip: knobs

Unplug the Tulip's power first. PaHub on the Tulip's I2C jack, knobs on PaHub port 4.

- [ ] The line above the boxes says "knobs: on", and the knob lights match the boxes on Biblion.
- [ ] One click of the TEMPO knob = 1 BPM. If it's 2 BPM, or takes 2 clicks, change `STEPS` in `petri_knobs.py`.
- [ ] Turning right goes up. If not, set `FLIP = True`.
- [ ] Pushes do what the boxes say. The jobs stay the same on EUC and Taxis (7 = tab, 8 = last setting).

## 12. Tulip: CV and MIDI out

- [ ] The line above the boxes shows how many DACs were found.
- [ ] Track 7 and 8 notes trigger the Alecto; track 6 plays the Gentle Wham.
- [ ] Tracks 2–5 play a synth plugged into the Tulip's MIDI out, on channels 2–5.

When it all works, make it open at power-up: type `import petri; petri.at_power_up()` while Petri is running (`petri.at_power_up(False)` stops that). If it fails 3 times in a row, it waits for you to type `run('petri')`.

## Send to Claude

- The two `mem()` numbers.
- Anything that failed, and what you saw.
- How the new color zones (lime tempo, peach clip, periwinkle undo, red clear) read at a glance.

## 13. EUC and Taxis pages (both open and work on the real grid and Tulip, Dec 19)

EUC and Taxis are on, Response is off (`PARTS` in `p_conf.lua`): all three don't fit. By computer it peaks at 198 KB with an empty song and 220 KB with 1,000 notes, of 228.

1. Safe mode, then upload the files in `grid/compact/` (`petri.lua` last). `p_resp.lua` isn't needed. Replug.
2. In diii, look for error lines, then type `gc()` and write down the number.
3. If the grid restarts by itself or diii says "out of memory": safe mode, set `euclid = false` in `p_conf.lua`, and upload that file again.
4. Press key 10 (EUC), then key 2 in row 4. Press play. Does it keep steady time?
5. Press key 11 (Taxis) on track 6, then the orange tab, and tap some drum steps.
6. With that going, type `mem()` again.
7. Load your old song. Is it still right?
8. Tulip: install again, then open both pages. Do the circle and the lanes draw fast enough?

## 14. Launch Control XL 3 (new Dec 18, only run on a computer)

Connect it as in `docs/Launch Control XL 3.md`, with mode 16.

- [ ] Moving a fader shows its track on the Tulip. Is it the right track and job for all 8 columns?
- [ ] One press of a lower button mutes. If it takes two, set `TOGGLE = True`.
- [ ] Upper buttons choose the track.
- [ ] Do Track, Page and Play do anything?
- [ ] While playing, pull a fader down and turn up REPEAT. Does the timing stay steady?
- [ ] Any hum?
- [ ] `mem()` again.

## 15. Response (new Dec 18, only run on a computer)

It's off by default. In `p_conf.lua`, set `response = true` and `euclid = false`, and upload that file and `p_resp.lua`. Needs the Tulip with the new files (`tulip/install.py`). Keys are in `docs/Response Mode.md`.

- [ ] SET, row 7 key 13 twice: the keyboard shows. Press play: row 1 turns cyan.
- [ ] Play a phrase and stop. Petri answers on the next bar.
- [ ] Is it in time with the other tracks?
- [ ] STYLE counter: does the second note come fast enough, or do you hear a gap?
- [ ] STYLE canon, WAIT 16: does it stay in time?
- [ ] PRINT, then undo.
- [ ] A MIDI keyboard in the MIDI IN jack: does it answer? Is there a delay on your own notes?
- [ ] Do notes ever hang?
- [ ] `mem()` again.
