-- mem32.lua: how much memory Petri takes on the grid. Run it with the grid's
-- own Lua, built as a 32-bit program, and the number is what mem() shows there:
--   lua32 tools/mem32.lua [notes] [files to leave out, like p_resp,p_mix, or -]
--     [play] [folder]
-- (Build it from FreepoetOfficial/FREEPOET-GRID, firmware/freepoet_iii/lua:
--   pip install ziglang; python3 -m ziglang cc -target x86-linux-musl -O2 \
--   -std=gnu99 -DLUA_USE_C89 -o lua32 [every .c but luac, onelua, ltests] -lm)
local NOTES, SKIP = tonumber(arg[1] or 0), {}
for f in (arg[2] or ""):gmatch("[^,]+") do SKIP[f .. ".lua"] = true end
local DIR = arg[4] or "grid/compact/"
local open, FILES = io.open, {}
function fs_read_file(f)
  if FILES[f] then return FILES[f] end
  local h = not SKIP[f] and open(DIR .. f, "rb")
  if h then local s = h:read("a"); h:close(); return s end
end
function fs_write_file(f, d) FILES[f] = d end
function grid_led_rgb() end function grid_led() end function grid_refresh() end function grid_intensity() end
function midi_note_on() end function midi_note_off() end function midi_cc() end function midi_tx() end
metro = { init = function(f, t) return { f = f, time = t, start = function() end, stop = function() end } end }
local clock = 0
function get_time() clock = clock + 0.01; return clock end
function metro_set() end function ps() end function fs_remove_file() end
local say = print
print = function() end
local extra = open("/home/claude/fpgrid/firmware/freepoet_iii/iii/lua/lib.lua")   -- the firmware's own helpers
if extra then local s = extra:read("a"); extra:close(); s = s:gsub("function mem%(%).-end", ""); pcall(load(s)) end
print = function() end ps = function() end
local function kb() collectgarbage() collectgarbage() return collectgarbage("count") end
local b0 = kb()
if chip then chip(true) end
ALL_PARTS = true               -- SKIP says what to leave out
assert(load(fs_read_file("petri.lua")))()
collectgarbage("param", "pause", 100)
for i = 1, NOTES do tracks[i % 8 + 1].notes[(i // 8 % 128) << 7 | i % 60] = 1 | 100 << 8 end
local idle = kb()
say(string.format("%-28s empty %.0f, Petri idle %.0f KB", "without " .. (arg[2] or "nothing"), b0, idle))
if arg[3] == "play" then       -- the highest it gets while playing, with every engine going
  for t, p in ipairs({ "eu", "tax", "eu", "tax", "eu", "tax", "eu", "rsp" }) do
    if PAGES and PAGES[p] then cur = t; set_engine(p) end
  end
  if tracks[2].tax then tracks[2].tax.mode = 2 end
  link_on = true
  local top = 0
  start(false)
  for i = 1, 3000 do
    if i % 400 == 1 and gen_open then gen_open(({ "eu", "tax", "rsp" })[i // 400 % 3 + 1]) end
    clock_tick()
    if gpage then gen_state() end
    top = math.max(top, collectgarbage("count"))
    if i % 15 == 0 then collectgarbage("step") end
  end
  say(string.format("  playing: up to %.0f KB", top))
  if chip then local n, top = chip(true); say(string.format("  with malloc's own share: up to %.0f KB", top)) end
end
