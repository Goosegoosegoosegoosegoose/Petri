-- petri_boot.lua: Petri boot animation for a 16x8 grid running iii
-- Wipes Petri in from the left, flaps his wings while the organisms
-- twinkle, then clears the grid. Press any key to skip.
-- Uses per-key color if the firmware has grid_led_rgb(x, y, r, g, b),
-- otherwise falls back to brightness levels.
-- Upload with diii:  u petri_boot.lua

local ROWS = {
  "........C.......",
  ".........CHHKK..",
  "WW........N.....",
  "..WWW....BB.WWWW",
  ".....WWWBBBWW...",
  ".........BB.....",
  "...DoDDDcDDpDD..",
  "....DDDDDDDDD...",
}

-- wings-up frame for rows 2-5
local FLAP = {
  [2] = "WW.......CHHKK.W",
  [3] = "..WW......N..WW.",
  [4] = "....WW...BB.WW..",
  [5] = "......WWBBBW....",
}

-- brightness (0-15) for plain grids
local LEVEL = { C=15, H=10, K=15, N=8, B=10, W=6, D=4, o=15, c=15, p=15 }

-- colors for RGB grids (kept dim so the power limiter stays happy)
local COLOR = {
  C={217,116,74}, H={134,176,153}, K={239,231,212}, N={134,176,153},
  B={134,176,153}, W={110,154,132}, D={220,231,235},
  o={255,113,206}, c={1,205,254}, p={185,103,255},
}
local DIM = 0.35

local has_rgb = (grid_led_rgb ~= nil)
local step = 0
local m

local function px(x, y, ch, boost)
  boost = boost or 1
  if has_rgb then
    local c = COLOR[ch]
    local f = DIM * boost
    grid_led_rgb(x, y, math.floor(c[1]*f), math.floor(c[2]*f), math.floor(c[3]*f))
  else
    grid_led(x, y, math.min(15, math.floor(LEVEL[ch] * boost)))
  end
end

local function draw(reveal_cols, wings_up, twinkle)
  grid_led_all(0)
  for y = 1, 8 do
    local row = ROWS[y]
    if wings_up and FLAP[y] then row = FLAP[y] end
    for x = 1, math.min(16, reveal_cols) do
      local ch = row:sub(x, x)
      if ch ~= "." then
        local boost = 1
        if (ch == "o" or ch == "c" or ch == "p") and twinkle then
          boost = ((x + step) % 3 == 0) and 1.4 or 0.5
        end
        px(x, y, ch, boost)
      end
    end
  end
  grid_refresh()
end

local function finish()
  if m then m:stop() end
  grid_led_all(0)
  grid_refresh()
end

local function tick()
  step = step + 1
  if step <= 16 then
    draw(step, false, false)                         -- wipe in
  elseif step <= 48 then
    local up = (math.floor((step - 17) / 4) % 2 == 1) -- flap every 4 ticks
    draw(16, up, true)
  elseif step <= 60 then
    draw(16, false, true)                            -- settle
  else
    finish()
  end
end

event_grid = function(x, y, z)
  if z == 1 and step <= 60 then
    step = 61
    finish()
  end
end

grid_led_all(0)
grid_refresh()
m = metro.init(tick, 0.08)
m:start()
