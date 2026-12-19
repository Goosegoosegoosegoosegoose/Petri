-- room_test.lua: when memory is nearly full, Petri lets go of what it can do
-- without, and saving and loading give the same song back.
--   lua32 tools/room_test.lua path/to/lib.lua      (see mem32.lua for lua32)
local open, FILES, say, clock = io.open, {}, print, 0
function fs_read_file(f) if FILES[f] then return FILES[f] end local h = open("grid/compact/" .. f, "rb"); if h then local s = h:read("a"); h:close(); return s end end
function fs_write_file(f, d) FILES[f] = d end function fs_remove_file() end
function metro_set() end function midi_tx() end function grid_led_rgb() end function grid_led() end
function grid_refresh() end function grid_intensity() end
function get_time() return clock end
local h = open(arg[1]); local s = h:read("a"); h:close(); load(s)()
local fails, n, heard = 0, 0, {}
local function check(ok, what) n = n + 1; if not ok then fails = fails + 1; say("FAIL: " .. what) end end
print = function(x) heard[#heard + 1] = tostring(x) end
local function boot() assert(load(fs_read_file("petri.lua")))() end
local function blink() clock = clock + 1.1; metro_event(3, 1) end
boot()
math.randomseed(3)
for t = 1, 8 do tracks[t].len = 128; for _ = 1, 100 do set_note(t, math.random(0, 127), 10 + math.random(0, 20), math.random(1, 4), math.random(1, 127)) end end
tracks[3].mute = true; set_bpm(147); ROOT, SCALE = 5, 3
for t = 1, 5 do cur = t; set_engine(t % 2 == 0 and "eu" or "tax") end
cur, MEM_HIGH = 1, 1000
for s = 1, 3 do tracks[1].tax.p[16] = 50 + s; pat_store(s) end
push_undo(1); copy_clip(); copy_bar()
start(false)                   -- while playing nothing gets saved
blink(); check(#undo_st == 1 and clip_buf and type(pats[1]) == "table", "with enough memory, everything stays")
MEM_HIGH = 1
blink(); check(#undo_st == 0 and clip_buf and type(pats[1]) == "table", "nearly full: undo goes first")
blink(); check(pats[1] == true and pats[3] == true and FILES["petri_p3.txt"] and clip_buf, "then the new patterns are written to files")
blink(); check(not clip_buf and not bar_buf, "then the copies"); local k = #heard
blink(); blink(); check(#heard == k, "then there's nothing left to say")
MEM_HIGH = 195; stop()
local function canon(v)            -- a table as text, always in the same order
  if type(v) ~= "table" then return tostring(v) end
  local l = {} for k, x in pairs(v) do l[#l + 1] = tostring(k) .. "=" .. canon(x) end table.sort(l)
  return "{" .. table.concat(l, ",") .. "}"
end
local function song()
  local a = { BPM, ROOT, SCALE }
  for t = 1, 8 do
    local l = {} for key, v in pairs(tracks[t].notes) do l[#l + 1] = key .. "=" .. v end table.sort(l)
    a[#a + 1] = tracks[t].len .. tostring(tracks[t].mute) .. tostring(tracks[t].eng) .. canon({ tracks[t].eu, tracks[t].tax, tracks[t].follow }) .. table.concat(l, " ")
  end
  return table.concat(a, "|")
end
save(); local before = song(); check(#FILES["petri_song.txt"] > 3500, "a big song")
boot(); local after = song()
check(after == before, "the same song after a restart")
check(pats[1] and pats[2] and pats[3] and not pats[4], "and its patterns")
pat_recall(2); check(tracks[1].tax.p[16] == 52, "pattern 2 comes back")
for t = 1, 8 do tracks[t].notes = {}; tracks[t].eng, tracks[t].eu, tracks[t].tax = nil, nil, nil end
save(); boot(); local c = 0 for t = 1, 8 do for _ in pairs(tracks[t].notes) do c = c + 1 end end
check(c == 0 and not tracks[1].eng, "an empty song too")
say(n .. " checks, " .. fails .. " failed")
