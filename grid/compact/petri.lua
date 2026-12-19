-- petri.lua (compact build: comments removed; full version in the repo)
pcall(collectgarbage, "incremental")
if pcall(collectgarbage, "param", "pause", 100) then
  pcall(collectgarbage, "param", "stepmul", 800)
else
  pcall(collectgarbage, "incremental", 100, 400)
end
local STRIP = true
local function run(file)
  local src = fs_read_file and fs_read_file(file)
  if not src then return (require or fs_run_file)(file) end
  local z = src:find("\0", 1, true)
  if z then src = src:sub(1, z - 1) end
  local f = load(src, "=" .. file)
  src = nil
  if not f then pcall(collectgarbage); return (require or fs_run_file)(file) end
  if STRIP and string.dump then
    local ok, bin = pcall(string.dump, f, true)
    if ok then
      f = nil
      pcall(collectgarbage)
      f = assert(load(bin, "=" .. file, "b"))
      bin = nil
    end
  end
  pcall(collectgarbage)
  return f()
end
P_LOADED = {}
for _, part in ipairs({ "conf", "core", "draw", "keys" }) do
  local file = "p_" .. part .. ".lua"
  local ok, err = pcall(run, file)
  if not ok or not P_LOADED[part] then
    print("petri: couldn't load " .. file .. " (is it uploaded?) " .. tostring(err or ""))
    return
  end
  pcall(collectgarbage)
end
local function extra(part)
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
  end
end
if not pcall(run, "p_link.lua") or not P_LOADED.link then
  link_note, link_step = nil, nil
  print("petri: no p_link.lua, so no Tulip screen or knobs")
end
pcall(collectgarbage)
load_pattern()
if gen_load then gen_load() end
clamp_view()
grid_intensity(BRIGHTNESS)
blinker = metro.init(function()
  pulse = not pulse
  collectgarbage("step")
  if clear_armed and get_time() - clear_armed > 2 then clear_armed = nil end
  if dirty and not playing and get_time() - last_edit > 1.5 then save() end
  draw()
end, 0.3)
blinker:start()
draw()
info()
print(HAS_RGB and "petri: per-key RGB on" or "petri: stock firmware, using the 16-level palette")
