-- euclid_test.lua: checks the EUC page and engine on a desktop Lua with a
-- fake grid, through real key presses. Run from the repo root:
--   lua5.4 tools/euclid_test.lua [compact]
local DIR = (arg[1] == "compact") and "grid/compact/" or "grid/"
local LED, now, log, FILES, sent, CC = {}, 0, {}, {}, {}, {}
function grid_led_rgb(x, y, r, g, b) LED[x * 100 + y] = r << 16 | g << 8 | b end
function grid_led() end
function grid_refresh() end
function grid_intensity() end
function midi_note_on(n, v, ch) log[#log + 1] = { tick, n, v, ch } end
OFFS = 0
function midi_note_off() OFFS = OFFS + 1 end
function midi_cc(cc, v) CC[cc] = v end
function midi_tx(a, b, c) if a == 0xAD then sent[b] = c end end
METROS = {}
metro = { init = function(f, t)
  local m = { f = f, time = t, start = function(s) s.on = true end, stop = function(s) s.on = false end }
  METROS[#METROS + 1] = m
  return m
end }
function get_time() return now end
function ps() end
function fs_write_file(f, d) FILES[f] = d end
function fs_remove_file() end
function fs_read_file(f)
  if FILES[f] then return FILES[f] end
  local h = io.open(DIR .. f); if not h then return nil end
  local s = h:read("a"); h:close(); return s
end
local real_print = print
print = function() end
dofile(DIR .. "petri.lua")
print = real_print

local checks, fails = 0, 0
local function check(ok, what)
  checks = checks + 1
  if not ok then fails = fails + 1; print("FAIL: " .. what) end
end
local function down(x, y) event_grid(x, y, 1) end
local function up(x, y) event_grid(x, y, 0) end
local function press(x, y) down(x, y); up(x, y) end
local function lit(x, y) return LED[x * 100 + y] or 0 end
local function col(c) return c >> 8 end
local function ticks(n) for _ = 1, n do clock_tick() end end
local function play(n)
  log = {}; start(false); ticks(n); stop()
  table.sort(log, function(a, b) return a[1] * 128 + a[2] < b[1] * 128 + b[2] end)
  return log
end
local function at(l) local a = {} for i, e in ipairs(l) do a[i] = e[1] end return table.concat(a, " ") end
local function notes(l) local a = {} for i, e in ipairs(l) do a[i] = e[2] end return table.concat(a, " ") end
local function wipe() press(13, 7); press(13, 7) end
local function wait(s) now = now + s; blinker.f() end

---------------------------------------------------------------- opening, looking
check(P_LOADED.eupage, "the page loads")
press(K_EUC, 8)
check(gpage == "eu", "key 14 opens the page")
for i = 1, 8 do press(i, 7); press(i, 7); draw() end
check(tracks[1].eng == nil, "looking around doesn't switch the engine on")
press(1, 7)
if glayer == 2 then press(1, 7) end
local c1 = col(TRACK_RGB[1])
check(lit(1, 1) == c1 and lit(5, 1) == c1 and lit(2, 1) ~= c1 and lit(2, 1) ~= 0, "starts with 4 pulses in 16")
check(lit(1, 2) == 0, "past the last step is dark")

---------------------------------------------------------------- SHAPE
press(5, 4)
check(eu(1).p[2] == 5 and tracks[1].eng == "eu", "pulses fader; a change switches the engine on")
check(at(play(96)) == "0 24 42 60 78", "5 pulses in 16: " .. at(log))
check(OFFS >= #log, "every note ends")
press(4, 4); press(2, 5)
check(at(play(96)) == "12 36 60 84", "rotate 2 moves them by 2 steps: " .. at(log))
press(2, 5); check(eu(1).p[3] == 0, "the same key again, 16 steps: back to 0")
press(4, 4); check(eu(1).p[2] == 0, "same for pulses"); press(4, 4)
press(16, 3); press(4, 4); check(eu(1).p[1] == 32 and eu(1).p[2] == 20, "32 steps: 16 more")
press(4, 4); press(4, 4); press(16, 3); press(16, 3); press(16, 3)
check(eu(1).p[1] == 16 and eu(1).p[2] == 4, "and back")
press(4, 6)
check(eu(1).p[4] == 4, "division 1/8")
check(at(play(192)) == "0 48 96 144", "1/8 is half as fast")
press(13, 6); check(eu(1).p[4] == 10, "triplets on keys 11-15")
press(9, 6); check(eu(1).p[4] == 10, "the gap between does nothing")
press(5, 6); press(K_NAV_U, 8); check(eu(1).p[4] == 6, "up nudges the last setting")
press(K_NAV_D, 8); check(eu(1).p[4] == 5, "down brings it back")
press(1, 7); check(glayer == 2, "tab again = second half")
press(12, 3); check(eu_loop(eu(1), 1) == 12, "length cuts the loop")
check(at(play(96)) == "0 24 48 72", "12-step loop")
press(12, 3); check(eu(1).p[5] == 0, "length off again")
press(1, 7)
press(16, 3); press(16, 3); check(eu(1).p[1] == 48, "48 steps")
press(K_NAV_R, 8); check(lit(1, 2) == 0 and lit(1, 1) ~= 0, "right shows steps 33-48")
press(K_NAV_L, 8); check(lit(1, 2) ~= 0, "left goes back")
eu(1).p[1] = 16

---------------------------------------------------------------- steps
press(3, 1)
check(eu(1).ov[2] == 1, "tap an empty step: forced on")
check(at(play(96)) == "0 12 24 48 72", "it plays")
press(3, 1); check(eu(1).ov[2] == nil, "tap again: automatic")
press(1, 1); check(eu(1).ov[0] == 2 and at(play(96)) == "24 48 72", "tap a pulse: forced off")
press(1, 1)
press(3, 7); down(5, 1); press(16, 3); up(5, 1)
check(eu(1).lock[4][17] == 127 and eu(1).p[17] == 95 and not eu(1).ov[4], "hold a step + fader = that step only")
play(96); check(log[2][3] == 127 and log[1][3] == 95, "the step plays louder")
down(5, 1); press(13, 7); up(5, 1)
check(not eu(1).lock[4] and tracks[1].eu, "hold a step + CLEAR takes its settings away")
down(5, 1); now = now + 1; up(5, 1)
check(not eu(1).ov[4], "a long hold without a change does nothing")
down(5, 1); press(K_EUC, 8); check(settings, "the EUC key again: SET"); up(5, 1); now = now + 5; press(K_EUC, 8); check(not settings and gpage == "eu", "and back"); press(5, 1)
check(eu(1).ov[4] == 2, "leaving the page with a step held is harmless")
press(5, 1)

---------------------------------------------------------------- REPEAT, GROOVE
press(2, 7); press(3, 3); press(7, 4)
check(eu(1).p[9] == 2 and eu(1).p[10] == 7, "2 repeats, 1/64")
check(at(play(24)) == "0 1 3", "repeats follow the pulse: " .. at(log))
press(16, 3); press(5, 4)
play(96); check(#log == 16, "endless repeats stop at the next pulse: " .. #log)
press(1, 3); press(3, 7); press(3, 7); press(16, 4)
eu(1).p[2] = 16; play(96)
check(#log == 14 and log[1][1] == 15, "a long delay doesn't eat notes (" .. #log .. ")")
press(1, 4); press(15, 3); play(96)
check(log[2][1] == 9 and log[3][1] == 12, "timing pushes every second step late: " .. at(log))
press(8, 3); eu(1).p[2] = 4
press(1, 5); n = 0
for _ = 1, 40 do n = n + #play(96) end
check(n > 0 and n < 40, "chance 1 in 16: " .. n .. " of 160")
press(16, 5)

---------------------------------------------------------------- PITCH, VOICE
press(4, 7)
check(lit(1, 5) == col(rgb(170, 40, 255, 8)), "the start note is lit in the pool")
press(3, 5); press(5, 5)
check(notes(play(6)) == "48 51 55", "three pool notes = a chord: " .. notes(log))
press(K_NAV_U, 8); check(lit(1, 6) ~= 0 and lit(1, 6) == col(rgb(170, 40, 255, 8)), "up shows the octave above")
press(K_NAV_D, 8)
press(10, 5); check(#play(6) == 4 and lit(3, 4) == lit(10, 5) and lit(3, 4) ~= 0, "keys past the scale go on up; the same note lights on both rows")
press(3, 4); check(#play(6) == 3, "pressing its twin takes it out again")
press(4, 7); press(10, 3); check(notes(play(6)) == "51 55 58", "transpose 2 scale steps")
press(8, 3); press(1, 5); check(SCALE == 1, "scale"); press(2, 5)
press(6, 6); check(ROOT == 5, "root"); press(1, 6)
check(ROOT == 0 and SCALE == 2, "back to C minor")
press(5, 7); press(10, 4)
check(eu(1).p[34] == 5, "style 5 is on key 10")
check(notes(play(96)) == "48 51 55 48", "one note at a time, up: " .. notes(log))
press(10, 3); check(notes(play(144)) == "48 51 55 60 63 48", "voicing 2 goes 2 notes past: " .. notes(log))
press(6, 3); check(notes(play(144)) == "55 51 48 43 39 55", "below 0 goes down: " .. notes(log))
press(8, 3); press(1, 4)
press(15, 5); press(9, 6); press(5, 7); press(5, 3); press(5, 7)
check(eu(1).p[36] == 5 and eu(1).p[37] == 5, "saw phrase, one beat long")
press(8, 5)

---------------------------------------------------------------- RANDOM
press(6, 7); press(15, 4)
local function vels() local a = {} for i, e in ipairs(play(96)) do a[i] = e[3] end return table.concat(a, " ") end
local v1 = vels()
check(v1 == vels(), "random stays the same at rate 0")
press(11, 7)
check(v1 ~= vels(), "re-roll makes a new one: " .. v1)
press(8, 4)

---------------------------------------------------------------- CYCLES
press(7, 7); press(2, 4); check(eu(1).p[49] == 2, "2 cycles")
press(2, 3); press(1, 7); press(8, 4)
check(eu(1).cyc[2][2] == 8 and eu(1).p[2] == 4, "with cycle 2 picked, changes go there")
play(192); check(#log == 12 * 3, "4 then 8 pulses: " .. #log)
press(13, 7); check(not eu(1).cyc[2] and tracks[1].eu, "CLEAR empties the picked cycle only")
press(7, 7); press(2, 3); press(8, 8 - 1)
press(7, 7); press(5, 3); press(1, 7); press(5, 4)
check(eu(1).p[2] == 5, "unpicked: changes go everywhere again"); press(4, 4)
press(7, 7); press(1, 4)

---------------------------------------------------------------- PATTERN
press(8, 7); press(1, 4); check(pats[1] and pat == 1, "save pattern 1")
press(1, 7); press(7, 4); press(8, 7); press(2, 4)
press(1, 4); check(pats[1][1]:find("7") ~= nil and pat == 2, "saving over a used one asks first")
now = now + 3; press(1, 4); check(pat == 2, "two slow taps don't count"); now = now + 3
start(false); ticks(10); press(1, 3); check(pat == 2 and pat_next == 1, "loading waits for the bar")
ticks(90); check(pat == 1 and eu(1).p[2] == 4, "and then happens"); stop()
press(1, 5); press(2, 5); press(1, 5); check(#chain == 3, "chain of 3")
start(false); local seq = {}
for i = 1, 4 do ticks(96); seq[i] = pat end
stop(); check(table.concat(seq) == "1211", "the chain plays: " .. table.concat(seq))
press(16, 6); check(#chain == 0, "clear the chain")
press(1, 3)

---------------------------------------------------------------- tools
press(1, 7); down(10, 7); press(9, 4); check(eu(1).p[2] == 9, "TEMP: changes count while held")
up(10, 7); check(eu(1).p[2] == 4, "and are undone after")
save(); eu(1).p[2] = 1; eu(1).pool = { [32] = 1 }; gen_load()
check(eu(1).p[2] == 4 and eu(1).pool[34] and tracks[1].eng == "eu", "settings survive a restart")
eu(1).p = { }; FILES["petri_gen.txt"] = nil; save(); gen_load()
check(eu(1).p[1] == 16, "all start values survive too")
press(2, 8); check(gpage == "eu" and tracks[2].eng == nil, "the page stays for the next track")
press(K_BIB, 8); check(gpage == nil, "key 9: Biblion")
press(1, 8); check(gpage == "eu", "a Euclid track opens on its page")
start(false); ticks(9); press(14, 7); check(gpage == nil, "BIB key"); press(K_EUC, 8); press(15, 7); log = {}; ticks(87)
check(at(log) == "24 24 24 48 48 48 72 72 72", "switched on mid-bar it stays in time: " .. at(log)); stop()
press(6, 8); press(K_BIB, 8); press(K_EUC, 8)
press(4, 7); press(4, 7); press(4, 7)
press(2, 5); press(1, 5); tracks[1].mute = true; check(notes(play(6)) == "37", "a kit track picks kit notes: " .. notes(log))
tracks[1].mute = false
press(1, 8); press(12, 7)
check(tracks[1].eng == nil and gpage == nil and next(tracks[1].notes), "print gives Biblion")
press(K_EUC, 8); press(1, 7)
press(5, 4); wipe(); check(tracks[1].eu == nil or eu(1).p[2] == 4, "CLEAR twice starts the page over")
check(tracks[1].eng == nil, "and the track is back on Biblion")

---------------------------------------------------------------- the Tulip
event_midi(0xBF, 50, 1)
local function link(n)
  for _ = 1, n or 40 do
    now = now + 0.02
    if now % 2 < 0.02 then event_midi(0xBF, 50, 2) end
    for _, m in ipairs(METROS) do if m.on and m ~= blinker and m ~= clk then m.f() end end
  end
  blinker.f()
end
link(80)
check(CC[103] == 3 and sent[0] == 1 and sent[9] == 16 and sent[17] == 4, "the Tulip gets the page")
check(sent[24] == 0x11, "and the pulses: " .. tostring(sent[24]))
event_midi(0xBF, 61, 67); link(); check(eu(1).p[2] == 7 and sent[17] == 7, "box 2 turns the pulses")
event_midi(0xBF, 51, 14); link(); check(sent[0] == 4 and sent[16] == 64, "a tab from the Tulip")
event_midi(0xBF, 51, 11); down(2, 1); link(); check(sent[13] == 2, "held step"); up(2, 1); press(2, 1)
link(); check(sent[34] == 2, "forced step: " .. tostring(sent[34]))

---------------------------------------------------------------- everything at once
math.randomseed(7)
for t = 1, 8 do
  press(t, 8); if gpage ~= "eu" then press(K_EUC, 8) end
  overview = false
  for _ = 1, 400 do
    local x, y = math.random(16), math.random(7)
    if not (y == 7 and (x == 12 or x == 16)) then
      down(x, y); if math.random(3) == 1 then press(math.random(16), math.random(6)) end; up(x, y)
    end
  end
  if gpage ~= "eu" then gen_open("eu") end
  set_engine("eu")
end
log, OFFS = {}, 0
chain = {}; play(96 * 8)
local bad = 0
for _, e in ipairs(log) do if e[2] < 0 or e[2] > 127 or e[3] < 1 or e[3] > 127 or e[2] % 1 ~= 0 then bad = bad + 1 end end
check(#log > 0 and bad == 0, "random settings on all tracks: " .. #log .. " notes, " .. bad .. " bad")
save(); gen_load()

---------------------------------------------------------------- AUTO lanes
select_track(2); gen_open("eu"); press(1, 7); if glayer == 2 then press(1, 7) end
press(1, 4); eu(2).p[1], eu(2).p[3] = 16, 0          -- 16 steps, 1 pulse
press(8, 7); if glayer == 1 then press(8, 7) end
check(gtab.eu == 8 and glayer == 2, "PATTERN tapped again: AUTO lane A")
press(1, 3); press(3, 4); press(4, 5); press(15, 6)  -- rotate, ramp up, 4 bars, depth 7
local e2 = eu(2)
check(e2.p[57] == 1 and e2.p[58] == 3 and e2.p[59] == 4 and e2.p[60] == 7, "lane A: rotate, ramp up, 4 bars, +7")
playing = true
tick = 0; check(eu_get(e2, 3) == 0, "rotate at the start: 0")
tick = 192; check(eu_get(e2, 3) == 8, "half way: 8 (" .. eu_get(e2, 3) .. ")")
tick = 288; check(eu_get(e2, 3) == 12, "3/4 of the way: 12")
check(eu_get(e2, 3, nil, nil, true) == 0 and PAGES.eu.get(3) == 0, "the page still shows the setting as set")
tick = 380; check(eu_get(e2, 3) == 0, "then round to the start again")
playing = false; check(eu_get(e2, 3) == 0, "stopped: nothing moves")
press(8, 7); check(glayer == 3, "again: lane B")
press(2, 3); press(5, 4); press(6, 5); press(15, 6)  -- pulses, square, 1 bar, +7
playing = true
tick = 10; check(eu_get(e2, 2) == 16, "square up: pulses up to all 16 steps")
tick = 60; check(eu_get(e2, 2) == 0, "square down: no pulses")
for sh = 1, 7 do
  e2.p[62] = sh
  local lo, hi = 99, -99
  for t = 0, 3000, 7 do local w = eu_wave(sh, 6, t, 61); lo = math.min(lo, w); hi = math.max(hi, w) end
  check(lo >= -1.001 and hi <= 1.001 and hi - lo > 0.5, "shape " .. sh .. " stays in -1..1 and moves")
end
playing = false
press(1, 3); check(e2.p[61] == 1 and e2.p[57] == 1, "lane B: tap another 'what'")
press(1, 3); check(e2.p[61] == 0, "tap the lit one again: lane off")
-- it plays: velocity, square over 2 bars: loud bar, soft bar
e2.p[57], e2.p[58], e2.p[59], e2.p[60] = 8, 5, 5, -3
local l = {}
for _, n in ipairs(play(192)) do if n[4] == 2 then l[#l + 1] = n end end
check(#l == 2 and l[1][3] < 95 and l[2][3] > 95, "velocity lane, depth -3: soft bar, then loud bar (" .. (l[1] and l[1][3] or "-") .. ", " .. (l[2] and l[2][3] or "-") .. ")")
save(); gen_load()
check(eu(2).p[57] == 8 and eu(2).p[60] == -3, "lanes survive a restart")
e2 = eu(2); e2.p[57] = 0
select_track(1)

---------------------------------------------------------------- hold a page key
select_track(4); set_engine(nil); gen_open(nil); settings = false
down(K_EUC, 8); check(gpage == "eu" and tracks[4].eng == nil, "a short press only opens the page")
wait(0.3); check(tracks[4].eng == nil, "not yet")
wait(0.6); check(tracks[4].eng == "eu", "held: the track plays Euclid")
up(K_EUC, 8); check(gpage == "eu" and not settings, "letting go doesn't open SET")
press(K_EUC, 8); check(settings, "a short press on the page you're on: SET")
press(K_EUC, 8); check(not settings, "and back")
local tp = page_of(K_TAX)    -- Taxis, if this test loaded it
if PAGES[tp] then down(K_TAX, 8); wait(1); up(K_TAX, 8); check(tracks[4].eng == tp and gpage == tp, "hold the third page key: its engine plays") end
down(K_BIB, 8); wait(1); up(K_BIB, 8); check(tracks[4].eng == nil and gpage == nil, "hold BIB: back to Biblion")

collectgarbage(); collectgarbage()
print(checks .. " checks, " .. fails .. " failed")
