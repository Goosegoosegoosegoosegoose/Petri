-- sim_test.lua: runs Petri on a desktop Lua 5.4 with a fake iii grid and
-- checks the main gestures. Run from the repo root:
--   lua5.4 tools/sim_test.lua            (full files in grid/)
--   lua5.4 tools/sim_test.lua compact    (compact builds in grid/compact/)

local DIR = (arg[1] == "compact") and "grid/compact/" or "grid/"

---------------------------------------------------------------- fake iii
LEDS = {}
local now = 0
local midi_log = {}
local store = {}
local quiet = true
function grid_led_rgb(x, y, r, g, b) LEDS[x * 100 + y] = { r, g, b } end
function grid_led(x, y, z) LEDS[x * 100 + y] = { z, z, z } end
function grid_refresh() end
function grid_intensity() end
function midi_note_on(n, v, ch) midi_log[#midi_log + 1] = { "on", n, v, ch } end
function midi_note_off(n, v, ch) midi_log[#midi_log + 1] = { "off", n, v, ch } end
CCS = {}
function midi_cc(cc, v, ch) CCS[cc] = v end
function midi_tx(b) end
metro = { init = function(f, t) return { f = f, time = t, start = function(s) s.on = true end,
                                          stop = function(s) s.on = false end } end }
function pset_init() end
function pset_write(i, d) store[i] = d end
function pset_read(i) return store[i] end
function get_time() return now end
PRINTED = {}
function ps(fmt, ...) local s = string.format(fmt, ...); PRINTED[#PRINTED + 1] = s; if not quiet then print(s) end end
require = function(f) return dofile(DIR .. f) end
FILES = {}
function fs_write_file(f, d) FILES[f] = d; return true end
function fs_remove_file(f) FILES[f] = nil; return true end
function fs_read_file(f)
  if FILES[f] then return FILES[f] .. "\0\255junk" end
  local h = io.open(DIR .. f); if not h then return false end
  local s = h:read("a"); h:close(); return s .. "\0\255junk after the end\n)"
end

local function press(x, y) event_grid(x, y, 1); event_grid(x, y, 0) end
local function down(x, y) event_grid(x, y, 1) end
local function up(x, y) event_grid(x, y, 0) end
local function last() return PRINTED[#PRINTED] end
local function count_notes(t)
  local n = 0
  for _ in pairs(tracks[t].notes) do n = n + 1 end
  return n
end
local function color(x, y) local c = LEDS[x * 100 + y]; return c and (c[1] .. "," .. c[2] .. "," .. c[3]) end
local function rgb(c) return ((c >> 24) & 255) .. "," .. ((c >> 16) & 255) .. "," .. ((c >> 8) & 255) end

local fails, checks = 0, 0
local function check(cond, what)
  checks = checks + 1
  if not cond then fails = fails + 1; print("FAIL: " .. what) end
end

---------------------------------------------------------------- boot
FILES["pset_petri_1.lua"] = "return {[\"bpm\"]=12,[\"n\"]={[1]=,}}"   -- what the old save wrote
function fs_file_size(f) return FILES[f] and #FILES[f] or 0 end
dofile(DIR .. "petri.lua")
check(FILES["pset_petri_1.lua"] == nil and BPM == 120, "old broken save file is cleared, Petri starts fresh")
for t = 1, NT do tracks[t].notes = {}; tracks[t].len = 16; tracks[t].mute = false end
BPM, ROOT, SCALE = 120, 0, 2; set_bpm(120, true)
check(P_LOADED.conf and P_LOADED.core and P_LOADED.draw and P_LOADED.keys, "all parts load")
check(cur == 1 and not settings and not overview, "starts on the main page, track 1")

---------------------------------------------------------------- editing
press(1, 7)                       -- add a note at step 0, bottom row
check(count_notes(1) == 1, "tap adds a note")
check(color(1, 7) == rgb(TRACK_RGB[1]), "note drawn in track 1 color")
press(3, 5)
check(count_notes(1) == 2, "second note")
press(1, 7)                       -- tap the note: remove
check(count_notes(1) == 1, "tap a note removes it")
down(3, 5); press(6, 5); up(3, 5) -- hold + tap right: length
check(get_note(1, 2, view_deg + 2) == 4, "hold + tap right sets length 4")
down(3, 5)
check(color(13, 1) == rgb(TRACK_RGB[1]) and color(14, 1) == rgb(C.off), "holding a note: velocity meter shows 13 of 16 keys (vel 100)")
press(K_NAV_U, 8)
check(color(15, 1) == rgb(TRACK_RGB[1]) and color(16, 1) == rgb(C.off), "meter grows to 15 keys at vel 112")
up(3, 5)
check(color(1, 1) ~= rgb(TRACK_RGB[1]) or get_note(1, 0, view_deg + 6), "meter gone after letting go")
check(select(2, get_note(1, 2, view_deg + 2)) == 112, "hold + up raises velocity")

---------------------------------------------------------------- undo / redo
check(#undo_st == 5, "each press made an undo step (" .. #undo_st .. ")")
undo()                            -- undo velocity press
check(select(2, get_note(1, 2, view_deg + 2)) == 100, "undo restores velocity")
undo()                            -- undo length
check(get_note(1, 2, view_deg + 2) == 1, "undo restores length")
redo()
check(get_note(1, 2, view_deg + 2) == 4, "redo brings length back")
undo(); undo(); undo(); undo()    -- length, remove, 2nd add, 1st add
check(count_notes(1) == 0, "undo all the way back to empty")
undo()
check(last() == "nothing to undo", "undo with nothing left says so")
redo(); redo()
check(count_notes(1) == 2, "redo twice")
press(5, 1)                       -- a new edit clears redo
check(#redo_st == 0, "new edit clears redo")

---------------------------------------------------------------- settings page
press(K_BIB, 8)
check(settings, "the Biblion key again opens SET")
check(#SCALES == 14 and color(14, 1) == rgb(C.scale) and color(15, 1) ~= rgb(C.scale), "14 scales on row 1")
press(14, 1); check(SCALE == 14 and deg_note(1) - deg_note(0) == 2 and deg_note(6) - deg_note(0) == 12, "whole tone: 6 notes, steps of 2")
press(13, 1); check(SCALE == 13 and deg_note(3) - deg_note(0) == 6, "blues has the flat fifth")
press(2, 1); check(SCALE == 2, "back to minor")
check(color(K_BIB, 8) == rgb(C.set) or color(K_BIB, 8) == rgb(C.set_on), "and is amber while it's open")
check(color(K_COPY, 6) == rgb(C.clip), "copy key lit")
check(color(K_PASTE, 6) ~= rgb(C.clip), "paste dim before copying")
press(K_COPY, 6)
check(clip_buf and #clip_buf.a == 3, "copy took 3 notes")
check(color(K_PASTE, 6) == rgb(C.clip), "paste lit after copy")

view_deg = 10                     -- track 1 scrolled down 4 rows
press(K_COPY, 6)
view_deg = 14
press(2, 8)                       -- select track 2 (settings stay open)
check(cur == 2 and settings, "track 2 selected on settings page")
press(K_PASTE, 6)
check(count_notes(2) == 3, "paste into track 2")
check(view_deg == 10, "paste shows the rows the clip was copied from")
press(K_DOUBLE, 6)
check(tracks[2].len == 32 and count_notes(2) == 6, "double: 32 steps, 6 notes")
check(get_note(2, 18, tracks[2].view + 2) ~= nil, "doubled notes moved by 16")
press(K_UNDO, 6)
check(tracks[2].len == 16 and count_notes(2) == 3, "undo the double")

press(K_CLEAR, 6)
check(clear_armed ~= nil and count_notes(2) == 3, "first CLEAR tap only arms")
press(K_CLEAR, 6)
check(count_notes(2) == 0 and clear_armed == nil, "second CLEAR tap clears")
press(K_UNDO, 6)
check(count_notes(2) == 3, "undo the clear")
press(K_CLEAR, 6); press(K_COPY, 6)
check(clear_armed == nil and count_notes(2) == 3, "another key disarms CLEAR")
press(K_CLEAR, 6); now = now + 3; blinker.f()
check(clear_armed == nil, "CLEAR disarms after 2 s")

-- length keys are undoable
press(13, 4)
check(tracks[2].len == 128, "length key sets 128")
check(color(K_DOUBLE, 6) ~= rgb(C.clip), "double dim at 128 steps")
press(K_DOUBLE, 6)
check(tracks[2].len == 128, "double does nothing at 128")
press(K_UNDO, 6)
check(tracks[2].len == 16, "undo the length change")

---------------------------------------------------------------- tempo
press(7, 5)
check(BPM == 121, "+1 bpm")
press(8, 5)
check(BPM == 126, "+5 bpm")
press(5, 5); press(6, 5)
check(BPM == 120, "-5 and -1 bpm")
check(math.abs(clk.time - 60 / (120 * 24)) < 1e-9, "clock rate follows bpm")
now = 100; press(K_TAP, 5)
check(BPM == 120, "one tap changes nothing")
now = 100.5; press(K_TAP, 5)
check(BPM == 120, "two taps 0.5 s apart = 120")
now = 100.9; press(K_TAP, 5)
now = 101.3; press(K_TAP, 5)
check(BPM == 138, "4 taps over 1.3 s = 138 (got " .. BPM .. ")")
now = 105; press(K_TAP, 5)
now = 105.6; press(K_TAP, 5)
check(BPM == 100, "a gap over 2 s starts a fresh count: 0.6 s = 100 (got " .. BPM .. ")")
external = true
press(7, 5)
check(BPM == 100, "tempo keys do nothing on external clock")
external = false

press(K_BIB, 8)
check(not settings, "SET closes settings")

---------------------------------------------------------------- overview
press(1, 8)                       -- select track 1
check(cur == 1 and not overview, "track 1 selected")
press(1, 8)                       -- tap again: overview
check(overview, "tap selected track again opens overview")
check(color(1, 8) == rgb(TRACK_RGB[1]), "overview: track 1 (bottom row) note at steps 0-7")
check(color(1, 7) == rgb(TRACK_RGB[2]), "overview: track 2 on row 7")
check(color(3, 8) == rgb(C.off), "overview: past track 1's 16 steps is dark")
press(2, 7)                       -- jump: track 2 (row 7), step 8
check(not overview and cur == 2 and view_step == 0, "overview tap jumps to track 2 (page 0)")
tracks[3].len = 64
press(3, 8); press(3, 8)
press(5, 6)                       -- track 3 (row 6), step 32
check(cur == 3 and view_step == 32, "overview jump to step 32 (got " .. view_step .. ")")

check(cue == "bar", "overview jump shows the bar map")

---------------------------------------------------------------- navigation cues
-- track 3: 64 steps = 4 pages, 4 keys each; on page 3 (step 32)
check(color(9, 1) == rgb(TRACK_RGB[3]) and color(12, 1) == rgb(TRACK_RGB[3]), "bar map: page 3 of 4 is keys 9-12")
check(color(8, 1) == rgb(dim(TRACK_RGB[3], 0.1)) and color(13, 1) == rgb(dim(TRACK_RGB[3], 0.1)), "bar map: other pages faint")
check(CCS[109] == 3 and CCS[110] == view_deg, "CC 109 = page 3, CC 110 = bottom row")
press(K_NAV_R, 8)
check(color(13, 1) == rgb(TRACK_RGB[3]) and color(12, 1) ~= rgb(TRACK_RGB[3]), "right: page 4 bright")
check(CCS[109] == 4, "CC 109 follows")
now = now + 1; blinker.f()
check(cue == "bar", "bar map still up after 1 s")
now = now + 0.3; blinker.f()
check(cue == nil and color(13, 1) ~= rgb(TRACK_RGB[3]), "bar map gone after 1.3 s")
tracks[3].len = 48; press(K_NAV_L, 8)
check(color(16, 1) == rgb(C.off) and color(15, 1) == rgb(TRACK_RGB[3]) and color(10, 1) ~= rgb(TRACK_RGB[3]), "3 pages: 5 keys each, key 16 dark")
zoom_i = 3; press(K_NAV_L, 8)
check(color(1, 1) == rgb(TRACK_RGB[3]) and color(16, 1) == rgb(TRACK_RGB[3]), "one page: the whole row is bright")
zoom_i = 1; tracks[3].len = 128
for _ = 1, 9 do press(K_NAV_R, 8) end
check(color(15, 1) == rgb(TRACK_RGB[3]) and color(14, 1) ~= rgb(TRACK_RGB[3]), "8 pages: 2 keys each, stops on the last")
tracks[3].len = 64; view_deg = 13
press(K_NAV_U, 8)                 -- bottom row = degree 14 of C minor = C3
check(cue == "oct" and color(16, 5) == rgb(C.nav) and color(16, 4) == rgb(C.off), "octave meter: C3 lights 3 keys")
press(K_NAV_D, 8)                 -- Bb2
check(color(16, 6) == rgb(C.nav) and color(16, 5) == rgb(C.off), "one row down: octave 2")
for _ = 1, 20 do press(K_NAV_D, 8) end
check(view_deg == 0 and color(16, 7) == rgb(C.nav) and color(16, 6) == rgb(C.off), "lowest row: octave 1")
for _ = 1, 60 do press(K_NAV_U, 8) end
check(color(16, 1) == rgb(C.nav), "highest rows: the whole column")
view_deg = 14; press(K_NAV_D, 8); press(K_NAV_U, 8)
down(1, 4)
check(cue == nil and color(16, 7) ~= rgb(C.nav), "pressing a note hides the cue")
press(K_NAV_U, 8)
check(cue == nil, "up while holding a note is velocity, no octave meter")
up(1, 4); undo()
press(6, 8); press(K_NAV_U, 8)    -- kit track, bottom row = note 37
check(color(16, 6) == rgb(C.nav) and color(16, 5) == rgb(C.off), "kit track: note 37 is octave 2")
press(1, 8)
check(cue == nil, "changing track hides the cue")
press(3, 8)                       -- back to track 3
tracks[6].view = 14; tracks[3].len = 64

---------------------------------------------------------------- bar copy / paste
do
  local t3 = tracks[3]
  t3.notes = {}; t3.len = 64; view_step = 0; view_deg = 14
  set_note(3, 0, 14, 2, 100); set_note(3, 12, 40, 8, 77)   -- one off screen, ringing past the bar
  set_note(3, 14, 14, 6, 90)                               -- rings into bar 2
  set_note(3, 20, 15, 1, 60); set_note(3, 33, 14, 1, 61)   -- bars 2 and 3
  press(K_BIB, 8)
  check(color(K_BCOPY, 6) == rgb(C.clip) and color(K_BPASTE, 6) ~= rgb(C.clip), "bar paste dim before copying")
  press(K_BPASTE, 6)
  check(count_notes(3) == 5, "bar paste does nothing before a copy")
  press(K_BCOPY, 6)
  check(#bar_buf.a == 3 and color(K_BPASTE, 6) == rgb(C.clip), "bar copy takes bar 1's 3 notes, off-screen rows too")
  check(color(1, 1) == rgb(TRACK_RGB[3]) and color(5, 1) == rgb(dim(TRACK_RGB[3], 0.1)), "settings page shows the bar map")
  press(K_NAV_R, 8)
  check(view_step == 16 and color(5, 1) == rgb(TRACK_RGB[3]), "right on the settings page: map moves to bar 2")
  press(K_BPASTE, 6)
  check(get_note(3, 16, 14) == 2 and get_note(3, 20, 15) == nil, "paste replaces bar 2")
  local l, v = get_note(3, 28, 40)
  check(l == 4 and v == 77, "pasted note ends at the bar line, keeps its velocity")
  check(get_note(3, 14, 14) == 2 and get_note(3, 12, 40) == 8, "earlier note is cut only where a pasted one starts")
  check(get_note(3, 33, 14) == 1 and get_note(3, 0, 14) == 2, "other bars untouched")
  undo()
  check(count_notes(3) == 5 and get_note(3, 14, 14) == 6 and get_note(3, 20, 15) == 1, "undo the bar paste")
  now = now + 2; blinker.f()
  check(color(SCALE, 1) == rgb(C.scale_on), "scales come back on row 1")
  -- paste 1 bar while zoomed out: only its own 16 steps change
  zoom_i = 2; view_step = 32; press(K_BPASTE, 6)
  check(get_note(3, 32, 14) == 2 and get_note(3, 33, 14) == nil, "zoomed out: the first bar on screen is replaced")
  set_note(3, 50, 20, 1, 100); undo()
  -- copy 2 bars, paste at zoom 1: only the bar on screen changes
  set_note(3, 50, 20, 1, 99)
  view_step = 0; press(K_BCOPY, 6)
  check(bar_buf.w == 32, "zoomed out: copies 2 bars")
  zoom_i = 1; view_step = 32; press(K_BPASTE, 6)
  check(get_note(3, 50, 20) == nil or get_note(3, 50, 20) == 1, "paste stays on screen")
  check(get_note(3, 46, 14) == 2 and get_note(3, 52, 15) == nil, "2-bar copy into 1 bar: only the first bar, cut at its end")
  -- an empty bar clears a bar
  view_step = 48; tracks[3].notes = {}; set_note(3, 1, 14, 1, 100)
  press(K_BCOPY, 6); view_step = 0; press(K_BPASTE, 6)
  check(count_notes(3) == 0, "pasting an empty bar clears the bar")
  press(K_BIB, 8)
  t3.notes = {}
end

---------------------------------------------------------------- playback
press(1, 8)
for i = 1, #midi_log do midi_log[i] = nil end
press(K_PLAY, 8)
check(playing, "play starts")
for i = 1, 6 * 16 do clk.f() end
local ons = 0
for _, m in ipairs(midi_log) do if m[1] == "on" and m[4] == 1 then ons = ons + 1 end end
check(ons == 3, "one bar plays track 1's 3 notes (got " .. ons .. ")")
press(K_PLAY, 8)
check(not playing, "play stops")

---------------------------------------------------------------- saving
now = now + 10; blinker.f()
check(FILES[SONG_FILE] ~= nil and not dirty, "pattern saved when stopped")
local n1, n2, len3 = count_notes(1), count_notes(2), tracks[3].len
for t = 1, NT do tracks[t].notes = {}; tracks[t].len = 16 end
load_pattern()
check(count_notes(1) == n1 and count_notes(2) == n2 and tracks[3].len == len3, "pattern loads back")
-- a big song: 8 tracks x 128 steps x 4 notes, saved and loaded
for t = 1, NT do
  tracks[t].len = 128
  for st = 0, 127 do for d = 14, 17 do set_note(t, st, d, 1 + st % 3, 60 + d) end end
end
collectgarbage(); collectgarbage()
local before = collectgarbage("count")
local peak = before
local stepper = function() local m = collectgarbage("count"); if m > peak then peak = m end end
if debug then debug.sethook(stepper, "", 200) end
save()
if debug then debug.sethook() end
print(string.format("save of 4096 notes: file %.1f KB, peak extra memory %.1f KB", #FILES[SONG_FILE] / 1024, peak - before))
for t = 1, NT do tracks[t].notes = {} end
load_pattern()
check(count_notes(8) == 512 and select(2, get_note(8, 127, 17)) == 77, "big song loads back exactly")

---------------------------------------------------------------- memory
collectgarbage(); collectgarbage()
local kb = collectgarbage("count")
-- a busy song: 8 tracks x 64 notes, then fill the undo history
for t = 1, NT do
  tracks[t].len = 128
  for i = 0, 63 do set_note(t, i * 2, 14 + (i % 7), 1, 100) end
end
for i = 1, UNDO_LEVELS do push_undo(1 + i % NT) end
clip_buf = pack(1)
collectgarbage(); collectgarbage()
local kb2 = collectgarbage("count")
print(string.format("memory: %.1f KB after boot, %.1f KB with 512 notes + full undo + clipboard", kb, kb2))

print(string.format("%d checks, %d failed", checks, fails))
if os then os.exit(fails == 0 and 0 or 1) end
