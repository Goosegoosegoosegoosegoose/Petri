-- petri.lua
-- Piano roll sequencer for the FREEPOET 8x16 grid (iii mode).
-- The grid holds the patterns, draws the piano roll and sends MIDI notes
-- over USB. Track 1 plays on MIDI channel 1, track 2 on channel 2, etc.
--
-- FILES: Petri is split into five files so each fits the 32 KB upload
-- limit. Upload all five, then run first("petri.lua") once.
--   petri.lua   this file: starts everything
--   p_conf.lua  settings and colors (edit this one)
--   p_core.lua  engine: notes, clock, saving, undo, clip tools, tempo
--   p_draw.lua  drawing
--   p_keys.lua  what every key does
--
-- COLOR ZONES: every kind of control has its own color, so you can find a
-- whole group at a glance instead of memorizing pads.
--
-- MAIN PAGE
--   rows 1-7   piano roll: each row is a note of the scale (top = highest),
--              each column a step. Notes are in the track's color.
--              Root-note rows have a faint white band, 5th rows a fainter one.
--   row 8      toolbar:
--     1-8      TRACKS, each in its own color (= the color of its notes).
--              Tap the selected track again for the OVERVIEW page.
--     9        (dark gap)
--     10-13    NAVIGATION, steel blue: left, right, down, up
--     14       (dark gap)
--     15       SET, amber: tap to open / close the settings page
--     16       PLAY, green: play / stop, flashes white on the beat
--
-- SETTINGS PAGE (tap SET; the toolbar stays the same)
--   row 1      SCALE, purple: major, minor, dorian, mixolydian, pentatonic,
--              chromatic. The current one is bright.
--   rows 2-3   ROOT, laid out like a piano: row 3 = C D E F G A B (white keys),
--              row 2 = C# D# _ F# G# A# (black keys). Current root is gold.
--   row 4      VIEW, cyan: keys 1-3 zoom (1, 2, 4 steps per key);
--              keys 6-13 clip length (16, 32 ... 128 steps)
--   row 5      OCTAVE, steel blue: key 1 down, key 2 up
--              TEMPO, lime: keys 5-8 = -5, -1, +1, +5 bpm;
--              key 10 = TAP (tap it in time, 2 to 4 taps)
--   row 6      CLIP, peach: key 1 copy, 2 paste, 3 double (copies the
--              clip onto its end, twice as long)
--              UNDO, periwinkle: key 6 undo, 7 redo
--              CLEAR, red: key 16, tap twice to clear the track
--   row 7      MUTES: keys 1-8, track color = playing, dark = muted
--   Keys that can't do anything right now are dim.
--
-- OVERVIEW PAGE (tap the selected track's key again)
--   Every row is a track (row 8 = track 8), every key 8 steps (half a bar).
--   Track color = notes start there, faint = empty, dark = past the clip.
--   Tap any key to jump there on the main page.
--
-- EDITING
--   tap an empty key        add a note (you hear it when stopped)
--   tap a note              remove it
--   hold a note, tap a key further right in its row   set its length
--   hold a note, press down / up                      velocity down / up
--   Every edit can be undone (SET page, key 6), up to UNDO_LEVELS edits.
--
-- CLOCK
--   Play runs the grid's own clock at BPM and sends MIDI clock, start and
--   stop, so apps on the iPad can follow it. If the grid receives MIDI
--   start + clock instead, it follows that (tempo keys go dim).
--
-- DRUM KIT TRACKS
--   Tracks listed in KIT_TRACKS ignore the scale: each row sends a fixed
--   note. Track 6 sends notes 36-41 on its bottom six rows, one per
--   Gentle Wham voice (A-F, via the Tulip). Kit rows have a faint band.
--
-- FIRMWARE: with the RGB firmware (FP-Grid-260826-rgb) every key gets its
-- exact color. On stock firmware it falls back to the 16-level palette.
--
-- Patterns save themselves on the grid whenever it's stopped.
--
-- REPL helpers:
--   bpm(110)    set tempo         info()      show tempo, scale, root
--   clear()     clear this track  clear(3)    clear track 3
--   undo()      undo an edit      redo()      redo it
--   colors()    show the colors   redraw()    back to normal
--   bright(n)   brightness 0-15   rgb_on()    true if per-key RGB works

-- Lua normally waits until memory doubles before cleaning up; on the grid
-- that can run out of RAM. Clean up early and often instead.
pcall(collectgarbage, "incremental", 110, 400)

local run = require or fs_run_file
P_LOADED = {}
for _, part in ipairs({ "conf", "core", "draw", "keys" }) do
  local file = "p_" .. part .. ".lua"
  local ok, err = pcall(run, file)
  if not ok or not P_LOADED[part] then
    print("petri: couldn't load " .. file .. " (is it uploaded?) " .. tostring(err or ""))
    return
  end
  pcall(collectgarbage)   -- free the memory used to read the file
end

load_pattern()
clamp_view()
grid_intensity(BRIGHTNESS)
blinker = metro.init(function()
  pulse = not pulse
  if clear_armed and get_time() - clear_armed > 2 then clear_armed = nil end
  if dirty and not playing and get_time() - last_edit > 1.5 then save() end
  draw()
end, 0.3)
blinker:start()
draw()
info()
print(HAS_RGB and "petri: per-key RGB on" or "petri: stock firmware, using the 16-level palette")
