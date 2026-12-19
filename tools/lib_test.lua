-- lib_test.lua: Petri with the firmware's own lib.lua, as on the grid:
--   lua32 tools/lib_test.lua path/to/lib.lua      (see mem32.lua for lua32)
local sets, open, say = {}, io.open, print
function metro_set(i, t, n) sets[#sets + 1] = { i, t }; sets[i .. ""] = t end
function fs_read_file(f) local h = open("grid/compact/" .. f, "rb"); if h then local s = h:read("a"); h:close(); return s end end
function fs_write_file() end function fs_remove_file() end function grid_led_rgb() end function grid_refresh() end
function grid_intensity() end function grid_led() end
local tx = 0
function midi_tx() tx = tx + 1 end
local clock = 0
function get_time() clock = clock + 0.01; return clock end
local h = open(arg[1]); local s = h:read("a"); h:close(); load(s)()
local big = metro_event
print = function() end
ALL_PARTS = true
assert(load(fs_read_file("petri.lua")))()
local fails = 0
local function check(ok, what) if not ok then fails = fails + 1; say("FAIL: " .. what) end end
check(metro_event ~= big and slew == nil and midi_to_msg == nil, "the big helpers are gone")
for _, f in ipairs({ "first", "mem", "ls", "rm", "gc", "ps", "pt", "midi_note_on", "midi_cc", "event_midi", "event_grid" }) do check(_G[f], f .. " is still there") end
check(sets["1"] == 0 and sets["2"] and sets["2"] > 0 or sets["1"], "timers set")
local id; for i = 1, 4 do if sets[i .. ""] == 0.3 then id = i end end
check(id, "the blinker runs"); local p = pulse; metro_event(id, 1); check(pulse ~= p, "and blinks")
start(false); local c; for i = 1, 4 do if math.abs((sets[i .. ""] or 0) - 60 / (BPM * 24)) < 1e-6 then c = i end end
check(c, "the clock runs"); local t = tick; metro_event(c, 1); check(tick == t + 1, "and ticks")
set_bpm(150); check(math.abs(sets[c .. ""] - 60 / (150 * 24)) < 1e-6, "a new tempo while playing"); stop(); check(sets[c .. ""] == 0, "stop")
set_bpm(90); check(sets[c .. ""] == 0, "a new tempo doesn't start it"); start(false); check(math.abs(sets[c .. ""] - 60 / (90 * 24)) < 1e-6, "it starts with the new one")
metro_event(12, 1)
event_midi(0xBF, 50, 1); check(link_on, "the link answers"); for i = 1, 4 do if sets[i .. ""] == 0.02 then metro_event(i, 1) end end
check(mix_set and resp_midi and PAGES.eu and PAGES.tax and PAGES.rsp, "all parts loaded")
say(fails == 0 and "lib.lua: all good" or fails .. " failed"); 
