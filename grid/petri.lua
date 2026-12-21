-- petri.lua
-- Piano roll sequencer for the FREEPOET 8x16 grid (iii mode).
-- The grid holds the patterns, draws Biblion and sends MIDI notes
-- over USB. Track 1 plays on MIDI channel 1, track 2 on channel 2, etc.
--
-- FILES: Petri is split into parts so each fits the 32 KB upload limit.
-- Upload them all, then run first("petri.lua") once.
--   petri.lua   this file: starts everything
--   p_conf.lua  settings and colors (edit this one)
--   p_core.lua  engine: notes, clock, saving, undo, clip tools, tempo
--   p_draw.lua  drawing
--   p_keys.lua  what every key does
--   p_link.lua  the link to the Tulip's screen and knobs (optional)
--   The generators (optional; Petri works without them):
--   p_gen.lua, p_pages.lua      what both need: timing, patterns, page layout
--   p_mix.lua                   live mixer (Launch Control XL 3), needs p_gen.lua
--   p_euclid.lua, p_eupage.lua  EUC, a Euclid sequencer after the Torso T-1
--   p_taxis.lua, p_taxpage.lua     Taxis, after the OXI One
--   p_resp.lua                  Response: you play, Petri answers (needs the Tulip)
-- They don't all fit in the grid's memory at once. PARTS in p_conf.lua says
-- which ones to load: Response is off.
--
-- COLOR ZONES: every kind of control has its own color, so you can find a
-- whole group at a glance instead of memorizing pads.
--
-- MAIN PAGE
--   rows 1-7   BIBLION, the piano roll: each row is a note of the scale (top = highest),
--              each column a step. Notes are in the track's color.
--              Root-note rows have a faint white band, 5th rows a fainter one.
--   row 8      toolbar:
--     1-8      TRACKS, each in its own color (= the color of its notes).
--              Tap the selected track again for the OVERVIEW page.
--     9-11     PAGES: Biblion (white), EUC (mint, "docs/Euclid Mode.md"),
--              Taxis (orange, "docs/Taxis Mode.md"). Bright = open. Press the
--              bright one again for the SETTINGS page: it blinks amber while
--              that's open, and takes you back.
--     12-15    NAVIGATION, steel blue: left, right, down, up
--              After left / right (or an overview jump) row 1 shows a bar
--              map for a moment: one block per page, the one on screen is
--              bright. After down / up column 16 shows an octave meter:
--              lit keys from the bottom = the bottom row's octave (1-7).
--     16       PLAY, green: play / stop, flashes white on the beat
--
-- SETTINGS PAGE, also called SET (press the bright page key; the toolbar
-- stays the same)
--   row 1      SCALE, purple: major, minor, dorian, mixolydian, minor
--              pentatonic, chromatic, phrygian, lydian, locrian, major
--              pentatonic, harmonic minor, melodic minor, blues, whole tone.
--              The current one is bright.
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
--              BAR, peach: key 10 copies the bar on screen, key 11 pastes it into the bar on screen
--              (2 or 4 bars when zoomed out). Row 1 shows which bar.
--              CLEAR, red: key 16, tap twice to clear the track
--   row 7      MUTES: keys 1-8, track color = playing, dark = muted
--   Keys that can't do anything right now are dim.
--
-- OVERVIEW PAGE (tap the selected track's key again)
--   Every row is a track: track 8 (pink) on top down to track 1 (red) at
--   the bottom. Every key is 8 steps (half a bar).
--   Track color = notes start there, faint = empty, dark = past the clip.
--   Tap any key to jump there on the main page.
--
-- EDITING
--   tap an empty key        add a note (you hear it when stopped)
--   tap a note              remove it
--   hold a note, tap a key further right in its row   set its length
--   hold a note, press down / up                      velocity down / up
--   while you hold a note, row 1 shows its velocity as a meter: lit keys
--   from the left, 1 = softest, 16 = loudest (row 7 if the note is on row 1)
--   Every edit can be undone (SET page, key 6), up to UNDO_LEVELS (5) edits.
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
-- that runs out of RAM. Clean up all the time instead (pause 100 = start
-- the next cleanup as soon as one ends). The grid runs Lua 5.5, which sets
-- these with "param"; the older call is a fallback for Lua 5.4.
pcall(collectgarbage, "incremental")
if pcall(collectgarbage, "param", "pause", 100) then
  -- small steps: 32 new things, then look at 1024. Less waiting, less garbage
  pcall(collectgarbage, "param", "stepsize", 32)
  pcall(collectgarbage, "param", "stepmul", 3200)
else
  pcall(collectgarbage, "incremental", 100, 400)
end

-- Each file is read, compiled, then stripped of its debug info (line
-- numbers and variable names) before it runs: that saves several KB of
-- memory. Set STRIP = false to get line numbers back in error messages.
local STRIP = true
-- The Petri firmware (firmware/README.md) has the compiled files built in, and
-- runs them from flash, so they take almost no memory. Uploaded p_ files are
-- ignored then; to change settings, upload a my_conf.lua.
local function compile(file)
  if petri_code then
    local f = petri_code(file:match("^(.*)%.lua$"))
    if f then return f end
  end
  local src = fs_read_file and fs_read_file(file)
  if not src then return nil end
  -- an uploaded file can have stray bytes after a 0 byte at its end: drop them
  local z = src:find("\0", 1, true)
  if z then src = src:sub(1, z - 1) end
  local f = load(src, "=" .. file)
  src = nil
  if f and STRIP and string.dump then
    local ok, bin = pcall(string.dump, f, true)
    if ok then
      f = nil
      pcall(collectgarbage)
      f = assert(load(bin, "=" .. file, "b"))
      bin = nil
    end
  end
  pcall(collectgarbage)
  return f
end
local code = {}                 -- compiled files, waiting to run
local function run(file)
  local f = code[file]
  code[file] = nil
  -- if it wouldn't compile, load it the firmware's way (no stripping)
  if not f then return (require or fs_run_file)(file) end
  return f()
end

-- The firmware loads a file of helpers (lib.lua) that takes about 37 KB, and
-- Petri needs hardly any of it. Put a small metro in place of its big one and
-- let the rest go. It's all back after a replug. Needs doing before anything
-- uses metro.
if metro_set then
  for i = 1, 12 do metro_set(i, 0) end         -- stops its own 100 Hz timer too
  local events = {}
  metro_event = function(i, stage) if events[i] then events[i](stage) end end
  metro = { init = function(f, time)
    local id, on = #events + 1, false
    events[id] = f
    return setmetatable({
      start = function(_, t) time, on = t or time, true; metro_set(id, time, -1) end,
      stop = function() on = false; metro_set(id, 0) end,
    }, { __newindex = function(_, k, v)         -- clk.time = ...
      if k == "time" then time = v; if on then metro_set(id, time) end end
    end })
  end }
  for _, name in ipairs({ "midi_out", "midi_tx_many", "msg_to_midi_tx", "midi_to_msg", "slew",
      "pset_init", "pset_write", "pset_read", "pset_delete", "pset_slot", "pset_name", "_quote",
      "linlin", "wrap", "round", "clamp" }) do _G[name] = nil end
end
pcall(collectgarbage)

P_LOADED = {}
local function need(part)       -- Petri can't do without these
  local file = "p_" .. part .. ".lua"
  local ok, err = pcall(run, file)
  if ok and P_LOADED[part] then return true end
  print("petri: couldn't load " .. file .. " (is it uploaded?) " .. tostring(err or ""))
end
local function prepare(part)
  local file = "p_" .. part .. ".lua"
  local ok, f = pcall(compile, file)
  code[file] = ok and f or nil
  pcall(collectgarbage)
end
prepare("conf")
if not need("conf") then return end

if petri_code then
  PARTS = { euclid = true, taxis = true, response = true, mixer = true }
  local mine = fs_read_file("my_conf.lua")
  if mine then
    local f, err = load((mine:gsub("%z.*", "")), "=my_conf.lua")
    if f then f, err = pcall(f) end
    if not f then print("petri: my_conf.lua: " .. tostring(err)) end
  end
end

-- Which parts to leave out: PARTS in p_conf.lua. (ALL_PARTS: on a computer.)
local skip = {}
for name, files in pairs({ euclid = "euclid eupage", taxis = "taxis taxpage", response = "resp", mixer = "mix" }) do
  if PARTS and not PARTS[name] and not ALL_PARTS then
    for part in files:gmatch("%a+") do skip[part] = true end
  end
end
-- The firmware restarts the grid when memory runs out, so a start that fails
-- would repeat forever. Count starts that don't last 3 seconds and leave more
-- out each time: Taxis, then Euclid and the mixer, then the saved song.
-- (Petri's own firmware doesn't restart then, so it needs no counting.)
local TRY, tries = "petri_try.txt", 0
if not ALL_PARTS and not petri_code then
  tries = tonumber((fs_read_file and fs_read_file(TRY) or ""):match("%d+")) or 0
  pcall(fs_write_file, TRY, tostring(math.min(tries + 1, 9)))
  if tries > 0 then
    skip.taxis, skip.taxpage, skip.resp = true, true, true
    print("petri: the last start failed, so Taxis stays off this time")
  end
  if tries > 1 then
    skip.euclid, skip.eupage, skip.mix = true, true, true
    print("petri: it failed twice, so it's only Biblion this time")
  end
end
-- Compiling a big file takes up to 70 KB for a moment, so compile them all
-- before any of them runs, the biggest first, while there's still room.
for _, part in ipairs({ "core", "taxpage", "taxis", "gen", "pages", "eupage", "draw", "euclid",
    "keys", "resp", "link", "mix" }) do
  if not skip[part] then prepare(part) end
end

for _, part in ipairs({ "core", "draw", "keys" }) do
  if not need(part) then return end
  pcall(collectgarbage)
end
-- the engines and the mixer: Petri works without them
local function extra(part)
  if skip[part] then return false end
  local ok, err = pcall(run, "p_" .. part .. ".lua")
  if not ok and P_LOADED.gen then print("petri: no p_" .. part .. ".lua " .. tostring(err or "")) end
  pcall(collectgarbage)
  return ok and P_LOADED[part]
end
if extra("gen") then
  extra("mix")                  -- the live mixer (Launch Control XL 3)
  if extra("pages") then
    if extra("euclid") then extra("eupage") end
    if extra("taxis") then extra("taxpage") end
    extra("resp")               -- Response (needs the Tulip)
  end
end
-- the Tulip link: Petri works without it
if not pcall(run, "p_link.lua") or not P_LOADED.link then
  link_note, link_step = nil, nil
  print("petri: no p_link.lua, so no Tulip screen or knobs")
end
pcall(collectgarbage)

if tries < 3 then
  load_pattern()
  if gen_load then gen_load() end
else print("petri: the saved song isn't loaded, it may be what doesn't fit") end
clamp_view()
grid_intensity(BRIGHTNESS)
-- Nearly out of memory (the grid would restart, and lose what isn't saved):
-- let go of things you can do without, one a second, the least important first.
local room_at = 0
local function make_room()
  if ALL_PARTS or collectgarbage("count") < MEM_HIGH or get_time() - room_at < 1 then return end
  room_at = get_time()
  if #undo_st + #redo_st > 0 then
    undo_st, redo_st = {}, {}
    print("petri: memory is nearly full, so undo starts over")
  elseif pat_files and pat_files() then
    print("petri: memory is nearly full, so the new patterns are saved now")
  elseif clip_buf or bar_buf then
    clip_buf, bar_buf = nil, nil
    print("petri: memory is nearly full, so copy starts over")
  end
end
local started = get_time()
blinker = metro.init(function()
  pulse = not pulse
  if started and get_time() - started > 3 then    -- this start worked
    started = nil
    if not ALL_PARTS and not petri_code then pcall(fs_write_file, TRY, "0") end
  end
  make_room()
  if page_hold then page_hold() end
  collectgarbage("step")   -- keep cleaning up even when nothing is happening
  if clear_armed and get_time() - clear_armed > 2 then clear_armed = nil end
  if dirty and not playing and get_time() - last_edit > 1.5 then save() end
  draw()
end, 0.3)
blinker:start()
draw()
info()
print(HAS_RGB and "petri: per-key RGB on" or "petri: stock firmware, using the 16-level palette")
