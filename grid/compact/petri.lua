-- petri.lua (compact build: comments removed; full version in the repo)
pcall(collectgarbage, "incremental")
if pcall(collectgarbage, "param", "pause", 100) then
  pcall(collectgarbage, "param", "stepsize", 32)
  pcall(collectgarbage, "param", "stepmul", 3200)
else
  pcall(collectgarbage, "incremental", 100, 400)
end
local STRIP = true
local function compile(file)
  if petri_code then
    local f = petri_code(file:match("^(.*)%.lua$"))
    if f then return f end
  end
  local src = fs_read_file and fs_read_file(file)
  if not src then return nil end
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
local code = {}
local function run(file)
  local f = code[file]
  code[file] = nil
  if not f then return (require or fs_run_file)(file) end
  return f()
end
if metro_set then
  for i = 1, 12 do metro_set(i, 0) end
  local events = {}
  metro_event = function(i, stage) if events[i] then events[i](stage) end end
  metro = { init = function(f, time)
    local id, on = #events + 1, false
    events[id] = f
    return setmetatable({
      start = function(_, t) time, on = t or time, true; metro_set(id, time, -1) end,
      stop = function() on = false; metro_set(id, 0) end,
    }, { __newindex = function(_, k, v)
      if k == "time" then time = v; if on then metro_set(id, time) end end
    end })
  end }
  for _, name in ipairs({ "midi_out", "midi_tx_many", "msg_to_midi_tx", "midi_to_msg", "slew",
      "pset_init", "pset_write", "pset_read", "pset_delete", "pset_slot", "pset_name", "_quote",
      "linlin", "wrap", "round", "clamp" }) do _G[name] = nil end
end
pcall(collectgarbage)
P_LOADED = {}
local function need(part)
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
local skip = {}
for name, files in pairs({ euclid = "euclid eupage", taxis = "taxis taxpage", response = "resp", mixer = "mix" }) do
  if PARTS and not PARTS[name] and not ALL_PARTS then
    for part in files:gmatch("%a+") do skip[part] = true end
  end
end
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
for _, part in ipairs({ "core", "taxpage", "taxis", "gen", "pages", "eupage", "draw", "euclid",
    "keys", "resp", "link", "mix" }) do
  if not skip[part] then prepare(part) end
end
for _, part in ipairs({ "core", "draw", "keys" }) do
  if not need(part) then return end
  pcall(collectgarbage)
end
local function extra(part)
  if skip[part] then return false end
  local ok, err = pcall(run, "p_" .. part .. ".lua")
  if not ok and P_LOADED.gen then print("petri: no p_" .. part .. ".lua " .. tostring(err or "")) end
  pcall(collectgarbage)
  return ok and P_LOADED[part]
end
if extra("gen") then
  extra("mix")
  if extra("pages") then
    if extra("euclid") then extra("eupage") end
    if extra("taxis") then extra("taxpage") end
    extra("resp")
  end
end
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
  if started and get_time() - started > 3 then
    started = nil
    if not ALL_PARTS and not petri_code then pcall(fs_write_file, TRY, "0") end
  end
  make_room()
  if page_hold then page_hold() end
  collectgarbage("step")
  if clear_armed and get_time() - clear_armed > 2 then clear_armed = nil end
  if dirty and not playing and get_time() - last_edit > 1.5 then save() end
  draw()
end, 0.3)
blinker:start()
draw()
info()
print(HAS_RGB and "petri: per-key RGB on" or "petri: stock firmware, using the 16-level palette")
