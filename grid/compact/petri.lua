-- petri.lua (compact build: comments removed; full version in the repo)
pcall(collectgarbage, "incremental", 110, 400)
local run = require or fs_run_file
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
load_pattern()
clamp_view()
grid_intensity(BRIGHTNESS)
blinker = metro.init(function()
  pulse = not pulse
  if clear_armed and get_time() - clear_armed > 2 then clear_armed = nil end
  if dirty and not playing and get_time() - last_edit > 1.5 then save() end
  draw()
end, 0.3)
blinker:start()
draw()
info()
print(HAS_RGB and "petri: per-key RGB on" or "petri: stock firmware, using the 16-level palette")
