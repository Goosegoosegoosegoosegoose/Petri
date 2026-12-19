-- mix_test.lua: the live mixer (grid/p_mix.lua), through the messages the Tulip
-- sends. Run from the repo root:  lua5.4 tools/mix_test.lua [compact]
ALL_PARTS = true
local src = io.open("tools/euclid_test.lua"):read("a")
src = src:sub(1, src:find("%-%-%-[^\n]*opening, looking") - 1)
src = src:gsub("OFFS = OFFS %+ 1", "OFFS = OFFS + 1; offs[#offs + 1] = { tick, n, v, ch }")
  :gsub("local LED, now", "LED, now")
  :gsub("function midi_note_off%(%)", "offs = {}\nfunction midi_note_off(n, v, ch)")
local check, play, at, notes, press, ticks, result = load(src ..
  "\nreturn check, play, at, notes, press, ticks, function() return checks, fails end", "=head")()

check(P_LOADED.mix, "it loads")
local function mixer(job, t, v) event_midi(0xBE, job * 8 + t - 1, v) end
local function where(list) local a = {} for i, e in ipairs(list) do a[i] = e[1] // 6 end return table.concat(a, " ") end
local function lens()         -- how long every note was held, in ticks
  local a, used = {}, {}
  for _, e in ipairs(log) do
    for i, o in ipairs(offs) do
      if not used[i] and o[2] == e[2] and o[4] == e[4] and o[1] > e[1] then a[#a + 1] = o[1] - e[1]; used[i] = true; break end
    end
  end
  return table.concat(a, " ")
end
local real_play = play
play = function(n) offs = {}; return real_play(n) end

------------------------------------------------ Biblion
for s = 0, 15 do set_note(1, s, 14, 1, 100) end
check(#play(96) == 16 and next(mix) == nil, "nothing changed: 16 notes")
for v, want in pairs({ [16] = "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15", [8] = "0 2 4 6 8 10 12 14",
                       [4] = "0 4 8 12", [2] = "0 8", [1] = "0", [0] = "" }) do
  mixer(0, 1, v)
  check(where(play(96)) == want, "notes at " .. v)
end
mixer(0, 1, 17); check(next(mix) == nil and #play(96) == 16, "back up: untouched")
mixer(2, 1, 2); check(at(play(24)) == "0 8 12 20", "swing: every second 16th 2 ticks late")
mixer(2, 1, 0)
for s = 0, 15 do if s % 4 > 0 then set_note(1, s, 14, nil) end end
for s = 0, 12, 4 do set_note(1, s, 14, 4, 90) end
check(at(play(96)) == "0 24 48 72" and lens() == "24 24 24 24", "four long notes")
mixer(3, 1, 4); play(96); check(lens() == "12 12 12 12", "half as long")
mixer(3, 1, 7); play(96); check(lens() == "3 3 3 3", "an eighth")
mixer(3, 1, 0)
mixer(1, 1, 1); check(at(play(48)) == "0 3 24 27", "x2"); check(lens() == "2 2 2 2", "... and they don't overlap")
mixer(1, 1, 2); check(at(play(24)) == "0 2 4", "x3")
mixer(1, 1, 3); check(at(play(24)) == "0 3 6 9", "x4")
mixer(1, 1, 4); check(at(play(24)) == "0 2 4 6 8 10", "x6")
for s = 0, 3 do set_note(1, s, 14, 1, 90) end
mixer(1, 1, 3); check(at(play(24)) == "0 3 6 9 12 15 18 21", "repeats never pile up on the next note")
set_note(1, 1, 16, 1, 90); check(at(play(12)) == "0 3 6 6 9 9", "... another note's repeats go on")
mixer(1, 1, 0); set_note(1, 1, 16, nil)
check(next(mix) == nil, "all the way back")
-- trigs (Taxis' first tab) go through it too
tax(1).trg = { [0] = tax(1).trg[0] }
press(1, 8); if overview then press(1, 1) end
tracks[1].tax.trg[0] = { [2] = 2 }; tracks[1].tax.trg[0] = 0
tracks[1].tax = nil

------------------------------------------------ EUC
tracks[2].eng = "eu"; eu(2).p[1], eu(2).p[2] = 16, 16
tracks[1].mute = true
check(#play(96) == 16, "EUC: 16 pulses")
mixer(0, 2, 4); check(where(play(96)) == "0 4 8 12", "thinned")
mixer(0, 2, 17); mixer(2, 2, 3); check(at(play(24)) == "0 9 12 21", "swing")
mixer(2, 2, 0); mixer(1, 2, 1); check(at(play(12)) == "0 3 6 9", "repeats")
mixer(0, 2, 0); check(#play(192) == 0, "silent")
mixer(0, 2, 17); mixer(1, 2, 0)
eu(2).p[4] = 6; local n = #play(96)      -- 1/32
mixer(0, 2, 16); check(n == 32 and #play(96) == 16, "in-between notes go first")
mixer(0, 2, 17); tracks[2].eng = nil

------------------------------------------------ Taxis, arpeggiator
tracks[3].eng = "tax"; local x = tax(3); x.mode = 2; x.cs = { { [9] = 1 } }; x.p[41], x.p[42] = 1, 5
local a = play(96)
mixer(0, 3, 4); local b = play(96)
check(#a > 8 and #b > 0 and #b <= 4, "the arp's notes are thinned: " .. #a .. " -> " .. #b)
mixer(0, 3, 17); mixer(1, 3, 1); check(#play(96) == 2 * #a, "and repeated")
mixer(1, 3, 0)
local was = #play(96); tracks[3].tax.p[41] = 0; local chords = #play(96)
mixer(1, 3, 1); check(#play(96) == 2 * chords and was == #a, "chords repeat")
mixer(1, 3, 0); tracks[3].eng = nil

------------------------------------------------ mute, select, odd values
tracks[1].mute = false
mixer(4, 4, 2); check(tracks[4].mute, "mute: the other way"); mixer(4, 4, 2); check(not tracks[4].mute, "and back")
mixer(4, 4, 1); mixer(4, 4, 1); check(tracks[4].mute, "mute on"); mixer(4, 4, 0); check(not tracks[4].mute, "off")
mixer(5, 7, 1); check(cur == 7, "select")
mixer(0, 1, 127); mixer(1, 1, 127); mixer(2, 1, 127); mixer(3, 1, 127); check(#play(96) > 0, "too high a number is fine")
for j = 0, 3 do mixer(j, 1, j == 0 and 17 or 0) end
event_midi(0xBE, 127, 1); check(next(mix) == nil, "unknown jobs do nothing")
mixer(1, 1, 4); start(false); ticks(4); stop(); log = {}; start(false); ticks(1)
check(#log == 1, "stop forgets the repeats"); stop(); mixer(1, 1, 0)
tracks[1].notes = {}; set_note(1, 0, 14, 4, 90); tracks[2].eng = "eu"; mixer(0, 2, 4)
press(2, 8); if gpage ~= "eu" then press(K_EUC, 8) end
press(12, 7); local c = 0; for _ in pairs(tracks[2].notes) do c = c + 1 end
check(tracks[2].eng == nil and c >= 16, "PRINT writes the engine's own notes, not the mixer's: " .. c)
-- everything at once, on all 8 tracks, for a while
for t = 1, 8 do for j = 0, 3 do mixer(j, t, ({ [0] = 12, 4, 3, 2 })[j]) end
  for s = 0, 15 do set_note(t, s, 14 + s % 3, 2, 90) end; tracks[t].mute = false end
log, offs = {}, {}; start(false)
for _ = 1, 2000 do clock_tick() end
stop()
local on = {}
for _, e in ipairs(log) do on[e[4] * 128 + e[2]] = true end
check(#log > 5000 and #offs >= #log, "every note ends: " .. #log .. " on, " .. #offs .. " off")

local checks, fails = result()
print(checks .. " checks, " .. fails .. " failed")
os.exit(fails == 0 and 0 or 1)
