-- taxis_test.lua: checks the Taxis page (p_taxpage.lua) and its engine (p_taxis.lua)
-- with real key presses. Run like sim_test.lua, which its fake grid comes from.
ALL_PARTS = true
local f = io.open("tools/sim_test.lua"); local src = f:read("a"); f:close()
src = src:sub(1, src:find("\n%-+ editing")) .. [[
return press, down, up, color, rgb, check, function() return fails, checks end]]
local press, down, up, color, rgb, check, result = load(src, "=fake")()

local function notes(ticks)      -- plays and returns { tick, note, velocity, channel }
  local log, offs = {}, 0
  midi_note_on = function(n, v, ch) log[#log + 1] = { tick, n, v, ch } end
  midi_note_off = function() offs = offs + 1 end
  start(false)
  for _ = 1, ticks do clock_tick() end
  stop()
  return log, offs
end
local function tabkey(i, part)
  if gtab.tax ~= i then press(i, 7) end
  while glayer ~= (part or 1) do press(i, 7) end
end
local function value(id) return PAGES.tax.get(id) end

press(K_TAX, 8)
check(gpage == "tax" and tracks[1].tax == nil and tracks[1].eng == nil, "the Taxis key opens the page and changes nothing")
check(color(1, 7) == rgb(PAGES.tax.tabs[1].c), "the open tab is bright")

-- TRIGS on Biblion
set_note(1, 0, 14, 1, 100); set_note(1, 4, 14, 2, 100)
press(5, 1)                          -- pick step 5
press(4, 4)                          -- 4 repeats
check(value(2) == 4 and tracks[1].tax.trg[4][2] == 4 and tracks[1].eng == nil, "trig repeats set on step 5, Biblion still plays")
check(color(5, 1) ~= rgb(TRACK_RGB[1]), "a step with a trig setting has its own color")
local log, offs = notes(96)
check(#log == 5 and log[2][1] == 24 and log[3][1] == 25 and offs == 5, "step 5 repeats 4 times (" .. #log .. " notes, " .. offs .. " ends)")
press(1, 4); press(4, 5)             -- 1 repeat, condition 4 = first of every 2
log = notes(192)
check(#log == 3, "a 1-of-2 condition plays every other time (" .. #log .. ")")
press(2, 5); check(#notes(192) == 3, "first time only")
press(3, 5); check(#notes(192) == 3, "not the first time")
press(1, 5); press(8, 3)
check(value(1) == 8, "chance 8 of 16")
local n = #notes(96 * 40)
check(n > 45 and n < 75, "half the notes of that step play (" .. n .. " of 80)")
press(16, 3); press(6, 6) ; press(13, 6)
check(value(4) == 5, "velocity + 5")
check(notes(48)[2][3] == 127, "which makes it louder")
tabkey(1, 2); press(4, 3)
check(value(5) == 3 and notes(48)[2][1] == 27, "late by 3 ticks")
press(K_NAV_U, 8); check(value(5) == 4, "up nudges the last setting")
tracks[1].tax = nil

-- CHORD
tabkey(2); down(3, 1); up(3, 1)
check(tracks[1].eng == nil, "picking a chord doesn't switch the engine")
press(8, 3)                          -- key 8 = degree 7
check(value(9) == 7 and tracks[1].eng == "tax" and tracks[1].tax.mode == 2, "setting a chord's root makes CHORD play")
log, offs = notes(96 * 4)
check(#log == 12 and offs == 12, "4 chords of 3 notes (" .. #log .. ")")
check(log[1][1] == 0 and log[4][1] == 96, "a bar each")
press(2, 4); check(#notes(96 * 4) == 13, "chord 3 is now a 7th")
press(9, 5); check(value(11) == 1, "inversion 1")
do local got = {}; tax_chord(1, tax(1), 1, 0, 24, function(_, _, d) got[#got + 1] = d end); check(#got == #(function() local a = {}; tax_chord(1, { p = tax(1).p, cs = { {} } }, 1, 0, 24, function(_, _, d) a[#a + 1] = d end); return a end)(), "an inversion keeps every note: " .. #got) end
tabkey(2, 2); press(3, 5); check(value(15) == 2, "strum 2")
log = notes(90); check(log[2][1] == 2 and log[3][1] == 4, "strummed notes follow 2 ticks apart")

-- FOLLOW: track 2's notes move to the chord
press(2, 8)
check(cur == 2 and gpage == "tax", "another track keeps the page open")
press(9, 7); check(tracks[2].follow, "follow on")
tabkey(4); press(1, 7 - 1); press(1, 6)
check(tracks[2].eng == nil or tracks[2].tax.mode == 4, "stochastic")
local x2 = tax(2); x2.mode = 4; tracks[2].eng = "tax"; x2.w = { [2] = 4 }
log = notes(90)
local bad = 0
for _, e in ipairs(log) do if e[4] == 2 and e[1] > 0 then
  local pc = e[2] % 12; if pc ~= 0 and pc ~= 3 and pc ~= 7 then bad = bad + 1 end end end
check(bad == 0, "track 2 only plays notes of track 1's chord (" .. bad .. " others)")
press(9, 7); tracks[1].mute = true

-- STOCH
check(gtab.tax == 4, "still on STOCH")
x2.w = { 0, 0, 0, 0, 0, 0, 0 }
press(3, 4); check(x2.w[3] == 3, "note 3 comes up 3 of 4")
tabkey(4, 2); press(1, 3); press(1, 4)
check(value(25) == 0 and value(26) == 0, "no changes")
press(11, 7)
local a, b = notes(400), notes(400)
local same = #a == #b
for i = 1, math.min(#a, #b) do same = same and a[i][1] == b[i][1] and a[i][2] == b[i][2] end
check(same and #a > 4, "with changes at 0 the loop repeats exactly (" .. #a .. " notes)")
for _, e in ipairs(a) do same = same and e[2] % 12 == 3 end
check(same, "only the one note with a chance")

-- MULTI, on the drum kit
tracks[2].mute = true
press(6, 8); tabkey(3)
press(1, 6); press(5, 6); press(3, 4)
check(tracks[6].tax.mode == 3 and tracks[6].tax.lb[1] == 17 and tracks[6].tax.lb[3] == 4, "taps set lane steps")
log = notes(96)
check(#log == 3 and log[1][2] == 36 and log[2][2] == 38, "lane 1 = kit voice A, lane 3 = C")
tabkey(3, 2); press(3, 1); check(tax_lane3 == 3, "pick lane 3")
press(4, 3); press(6, 4)
check(value(18) == 4 and value(19) == 6, "lane 3: 4 steps of 1/32")
check(#notes(96) == 2 + 8, "it runs at its own length and speed")
tabkey(3, 3); press(3, 4); check(value(23) == 3, "Euclidean fill")
press(11, 1); check(tracks[6].tax.ln[3].m, "lane 3 muted")
check(#notes(96) == 2, "and silent")

-- MATRIX
tracks[6].mute = true
press(3, 8); tabkey(5)
press(1, 2); press(5, 6)
check(tracks[3].tax.mode == 5 and tracks[3].tax.mv[1][1] == 1 and tracks[3].tax.mv[1][5] == 1, "trigs on")
press(2, 1); press(5, 4); check(tracks[3].tax.mv[2][5] == 2, "note lane")
press(5, 4); check(tracks[3].tax.mv[2][5] == 7, "tap again = 5 notes up")
log = notes(96)
check(#log == 2 and log[2][2] > log[1][2], "two notes, the second higher")
tabkey(5, 2); press(3, 3); check(value(34) == 3, "note lane 3 steps long")
press(1, 1); check(value(34) == 16, "the trig lane keeps its own")
press(11, 7); check(next(tracks[3].tax.mv[1]) ~= nil, "re-roll")
for d = 1, 4 do
  tax_setsub(tracks[3].tax.ml, 2, 36, d)
  for at = 0, 200 do local s = mx_step(tracks[3].tax, 2, at); if s < 1 or s > 3 then check(false, "direction " .. d .. " stays inside") end end
end

-- ARP and LFO on Biblion
press(1, 8)
tracks[1].tax, tracks[1].eng, tracks[1].mute, tracks[3].mute, tracks[6].mute = nil, nil, nil, true, true
tracks[1].notes = {}
for _, d in ipairs({ 14, 16, 18 }) do set_note(1, 0, d, 16, 100) end
if gpage ~= "tax" then press(K_TAX, 8) end
tabkey(6); press(2, 3)
check(value(41) == 1 and tracks[1].eng == nil, "arp up, Biblion still plays")
log, offs = notes(96)
check(#log == 16 and offs == 16, "a held chord becomes 16ths (" .. #log .. "/" .. offs .. ")")
check(log[1][2] < log[2][2] and log[2][2] < log[3][2] and log[4][2] == log[1][2], "going up")
press(2, 5); log = notes(96); check(log[4][2] == log[1][2] + 12, "2 octaves")
press(7, 3); check(#notes(12) == 12, "whole chord each time")
press(1, 3); check(#notes(96) == 3, "arp off")
tabkey(7); press(2, 3)
local seen = {}
midi_cc = function(c, v, ch) if c == 74 and ch == 1 then seen[v] = true end end
notes(192); local k = 0 for _ in pairs(seen) do k = k + 1 end
check(k > 10, "the LFO moves CC 74 (" .. k .. " values)")
press(1, 3)

-- patterns and song
tabkey(8)
press(1, 4); check(pats[1] and pat == 1, "pattern 1 saved")
tracks[1].mute = nil
tabkey(2); press(4, 3); tabkey(8); press(2, 4)
press(1, 1); press(1, 5); press(1, 6); press(2, 1); press(2, 5); press(2, 6)
check(song[1][1] == 1 and song[1][2] == 1 and song[2][1] == 2 and song[2][2] == 2, "two song slots")
press(1, 2); check(song_on, "song on")
notes(97); check(pat == 2, "bar 2 plays pattern 2")
press(1, 2)
press(1, 3); check(pat == 1 and tracks[1].eng == nil, "loading pattern 1 gives track 1 back to Biblion")
start(false); for _ = 1, 10 do clock_tick() end
press(2, 3); check(pat == 1 and pat_next == 2, "while playing it waits for the bar")
for _ = 1, 96 do clock_tick() end; check(pat == 2, "and then changes"); stop()

-- tools
tabkey(2)
local before = value(9)
down(10, 7); press(7, 3); check(value(9) ~= before, "TEMP: changed"); up(10, 7)
check(value(9) == before, "and back when you let go")
press(12, 7)
local c = 0 for _ in pairs(tracks[1].notes) do c = c + 1 end
check(gpage == nil and tracks[1].eng == nil and c >= 12, "PRINT writes the chords into Biblion (" .. c .. " notes)")
press(K_TAX, 8); press(13, 7); check(tracks[1].tax, "one tap on CLEAR does nothing"); press(13, 7)
check(tracks[1].tax == nil, "two taps clear it")

-- saving
press(4, 8); tabkey(2); press(3, 1); press(5, 3)
local s = gen_pack(4); save()
tracks[4].tax, tracks[4].eng, pats, song = nil, nil, {}, {}
gen_load()
check(tracks[4].eng == "tax" and tracks[4].tax.cs[3][9] == 4 and pats[2] and song[2][2] == 2, "everything is saved and loaded")
-- patterns live in files: loading one reads it back, also on the bar while playing
check(pats[1] == true and FILES["petri_p1.txt"], "a saved pattern is a file, not memory")
tracks[4].eng = "tax"; pat_store(3); local want = gen_pack(4); save()
pat_recall(1); check(gen_pack(4) ~= want, "pattern 1 is different")
start(false); for _ = 1, 10 do clock_tick() end
pat_pick(3); local reads = 0
local read = fs_read_file
fs_read_file = function(f) reads = reads + 1; if tick % 96 == 0 then reads = 99 end; return read(f) end
for _ = 1, 96 do clock_tick() end
local function same(x, y)              -- the same content, in whatever order it was written
  if type(x) ~= "table" or type(y) ~= "table" then return x == y end
  for k, v in pairs(x) do if not same(v, y[k]) then return false end end
  for k in pairs(y) do if x[k] == nil then return false end end
  return true
end
check(same(load("return " .. gen_pack(4))(), load("return " .. want)()) and pat == 3 and reads == 1, "pattern 3 comes back, read half a bar early (" .. reads .. ")")
stop(); fs_read_file = read
FILES["petri_p2.txt"] = nil; local was = pat
fs_read_file = function(f) return f ~= "petri_p2.txt" and read(f) or nil end
pat_recall(2); check(pat == was, "a missing pattern file changes nothing"); fs_read_file = read
-- the engine keys: row 7, 14-16, on both pages and the SET page
if gpage ~= "tax" then press(K_TAX, 8) end
if cur == 5 then press(4, 8) end
press(5, 8); if gpage ~= "tax" then press(K_TAX, 8) end
tracks[5].eng, tracks[5].notes = nil, {}; set_note(5, 0, 14, 1, 100)
press(15, 7); check(tracks[5].eng == "eu" and gpage == "eu", "EUC key: Euclid plays, its page opens")
check(color(15, 7) == rgb(GC.eu) and color(14, 7) ~= rgb(GC.piano), "and only its key is bright")
press(15, 7); check(tracks[5].eng == "eu", "pressing it again doesn't switch it off")
press(16, 7); check(tracks[5].eng == "tax" and gpage == "tax" and gtab.tax == tracks[5].tax.mode, "TAX key")
press(3, 7); if gtab.tax ~= 3 then press(3, 7) end
press(16, 7); check(tracks[5].tax.mode == 3, "TAX key on a tab: that machine plays")
press(14, 7); check(tracks[5].eng == nil and gpage == nil and get_note(5, 0, 14), "BIB key: back to Biblion, notes still there")
press(K_BIB, 8); press(15, 7); check(tracks[5].eng == "eu" and settings, "the SET page has the same keys and stays open")
check(color(15, 7) == rgb(GC.eu), "lit on the SET page")
check(page_of(K_TAX) == "tax" and color(K_EUC, 8) == rgb(C.set) or color(K_EUC, 8) == rgb(C.set_on), "now EUC's page key closes SET")
press(K_EUC, 8); check(gpage == "eu" and not settings, "closing it shows that engine's page")
press(K_BIB, 8); check(gpage == nil and tracks[5].eng == "eu", "leaving EUC only changes the view")
check(color(1, 7) == rgb(dim(TRACK_RGB[5], 0.3)), "roll notes are faint while another engine plays")
press(K_BIB, 8); press(14, 7); check(settings, "still SET"); press(14, 7); check(not settings, "the engine in use again closes SET"); check(tracks[5].eng == nil and gpage == nil, "and back to Biblion from SET")

midi_note_on, midi_note_off = function() end, function() end   -- (don't keep a log)
pcall(collectgarbage, "generational")   -- Lua 5.4 is very slow the other way
-- every key on every part of every tab, playing: no errors
start(false)
for t = 1, 8 do tracks[t].mute = false; press(t, 8); if gpage ~= "tax" then press(K_TAX, 8) end
  if overview then press(1, 1); press(K_TAX, 8) end
  for i = 1, 8 do for part = 1, #PAGES.tax.tabs[i] do
    tabkey(i, part)
    for y = 1, 6 do for x = 1, 16 do press(x, y); if x % 3 == 0 then clock_tick() end end end
    for x = 10, 13 do press(x, 8) end
    gen_knob(3, 1); gen_knob(6, -1)
    midi_tx = function() end; for _ = 1, 60 do draw(); gen_state() end
  end end end
for _ = 1, 800 do clock_tick() end
stop()
check(true, "no errors")
-- hold TAX: the track plays Taxis
select_track(5); set_engine(nil); gen_open(nil); settings = false
local t0 = get_time
down(K_TAX, 8); check(gpage == "tax" and tracks[5].eng == nil, "TAX tapped: only opens the page")
get_time = function() return t0() + 1 end; page_hold(); up(K_TAX, 8); get_time = t0
check(tracks[5].eng == "tax" and gpage == "tax" and not settings, "TAX held: the track plays Taxis")

local fails, checks = result()
print(checks .. " checks, " .. fails .. " failed")
os.exit(fails == 0 and 0 or 1)
