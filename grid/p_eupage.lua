-- p_eupage.lua: the EUC page, after the Torso T-1. Part of petri.lua (see
-- that file). The layout and tools are in p_pages.lua, the engine in
-- p_euclid.lua, the key map in "docs/Euclid Mode.md".
--
-- rows 1-2: the steps. Bright = plays, blinking = you forced it on (bright)
--   or off (faint), pale = has settings of its own. Tap = force on / off, tap
--   again = automatic. Hold a step and change a setting = only that step.

local hold, hold_t, used, hold_at -- step being held, on which track, changed yet?
local seen = 0                    -- when the page was last drawn
local pg = 0                      -- steps 1-32 or 33-64
local ec = {}                     -- track -> the cycle being edited (nil = all)
local oct = 1                     -- pool: the octave on row 6
local CYC, POOL, PAT = rgb(255, 180, 0, 4), rgb(170, 40, 255, 8), rgb(30, 90, 255, 7)

local function touch() set_engine("eu"); changed() end
local function edit_cycle()
  local c = ec[cur]
  if c and c > eu().p[49] then c = nil; ec[cur] = nil end
  return c
end
local function running() return playing and tracks[cur].eng == "eu" and tracks[cur].rt.idx end
-- the cycle on rows 1-2: the one being edited, else the one playing
local function shown() return edit_cycle() or (running() and tracks[cur].rt.cycle + 1) or 1 end
local function pos()
  if running() and tracks[cur].rt.cycle + 1 == shown() then return tracks[cur].rt.idx end
end
-- settings a single step can have: not the shape, scale, root or the rate
local function lockable(id) return id > 8 and id ~= 27 and id ~= 28 and id ~= 41 and id < 49 end
local function put_in(tbl, i, id, v)
  local s = tbl[i] or {}
  s[id] = v
  tbl[i] = s
end

local function top()
  local now = get_time()
  if now - seen > 0.9 or hold_t ~= cur then hold = nil end   -- let go while away
  seen = now
  local e, cyc = eu(), shown()
  local steps, loop, at = eu_get(e, 1, cyc), eu_loop(e, cyc), pos()
  if pg * 32 >= steps then pg = 0 end
  local full = TRACK_RGB[cur]
  local none = edit_cycle() and dim(CYC, 0.14) or dim(full, 0.1)   -- gold = one cycle
  local pale = rgb((255 + (full >> 24 & 255)) // 2, (255 + (full >> 16 & 255)) // 2,
                   (255 + (full >> 8 & 255)) // 2, 15)
  for k = 0, 31 do
    local s, c = pg * 32 + k, C.off
    if s < steps then
      local on, forced = eu_step_on(e, s, cyc), e.ov[s]
      c = on and full or none
      if on and e.lock[s] then c = pale end
      if forced and pulse then c = dim(full, 0.3) end
      if forced and not pulse and not on then c = C.off end
      if s >= loop then c = dim(c, 0.2) end
      if s == at then c = on and C.white or C.tail end
      if s == hold then c = C.white end
    end
    led(k % 16 + 1, k // 16 + 1, c)
  end
end

local function topkey(x, y, z)
  local e, s = eu(), pg * 32 + (y - 1) * 16 + x - 1
  if z == 1 then
    if hold and hold ~= s or s >= eu_get(e, 1, shown()) then return end
    hold, hold_t, used, hold_at = s, cur, false, get_time()
  elseif hold == s then
    hold = nil
    if not used and get_time() - hold_at < 0.6 then   -- a tap
      if e.ov[s] then e.ov[s] = nil
      else e.ov[s] = eu_step_on(e, s, shown()) and 2 or 1 end
      touch()
    end
  end
end

---------------------------------------------------------------- PITCH: the pool
-- Rows 3-6: each row starts on the root, an octave above the row under it,
-- and runs on up the scale for all 16 keys, so a note can show twice (both
-- light together). Up / down = octaves.
local function ns() return KIT_TRACKS[cur] and 7 or #SCALES[SCALE].s end
local function at(x, y)              -- the pad's octave and scale note
  local n = ns()
  local a = (oct + 6 - y) * n + x - 1
  return a // n, a % n
end
local pool = {
  draw = function()
    local e, kit = eu(), KIT_TRACKS[cur]
    for y = 3, 6 do
      for x = 1, 16 do
        local o, i = at(x, y)
        local c = C.off
        local m = note_for(cur, gen_deg(cur, o, i))
        if m then
          if e.pool[o << 4 | i] then c = POOL
          elseif kit then c = dim(POOL, (m >= kit.base and m < kit.base + kit.size) and 0.2 or 0.05)
          elseif i == 0 then c = dim(C.root_on, 0.25)
          else c = dim(POOL, 0.12) end
        end
        led(x, y, c)
      end
    end
  end,
  key = function(x, y, z)
    if z == 0 then return end
    local o, i = at(x, y)
    if not note_for(cur, gen_deg(cur, o, i)) then return end
    local e, k = eu(), o << 4 | i
    e.pool[k] = not e.pool[k] and 1 or nil
    touch()
  end,
  nav = function(d) oct = clamp(oct + d, 0, 4) end,
}

---------------------------------------------------------------- CYCLES
local cycles = {
  draw = function()
    local e, pick = eu(), edit_cycle()
    local now = running() and tracks[cur].rt.cycle + 1
    for x = 1, 16 do
      local c = C.off
      if x <= e.p[49] then
        c = dim(CYC, e.cyc[x] and 0.5 or 0.12)
        if x == now then c = C.tail end
        if x == pick then c = pulse and C.white or CYC end
      end
      led(x, 3, c)
      led(x, 4, x == e.p[49] and CYC or dim(CYC, x < e.p[49] and 0.3 or 0.06))
      led(x, 5, C.off); led(x, 6, C.off)
    end
  end,
  key = function(x, y, z)
    if z == 0 then return end
    if y == 3 and x <= eu().p[49] then
      ec[cur] = edit_cycle() ~= x and x or nil
      ps(ec[cur] and "changes go into cycle %d only" or "changes go into every cycle", x)
    elseif y == 4 then gen_set(49, x) end
  end,
  nav = function(d) gen_set(49, eu().p[49] + d) end,
}

---------------------------------------------------------------- PATTERN
-- row 3 load, row 4 save, row 5 add to the chain, row 6 the chain, 16 clears it
local patterns = {
  draw = function()
    local inc = {}
    for _, p in ipairs(chain) do inc[p] = true end
    for x = 1, 16 do
      local has = pats[x]
      local c = has and dim(PAT, 0.4) or dim(PAT, 0.06)
      if x == pat then c = PAT end
      if x == pat_next then c = pulse and C.white or PAT end
      led(x, 3, c)
      led(x, 4, (pat_sure(x) and pulse) and C.white or dim(C.clip, has and 0.6 or 0.12))
      led(x, 5, inc[x] and CYC or has and dim(CYC, 0.25) or C.off)
      led(x, 6, x <= #chain and (chain[x] == pat and CYC or dim(CYC, 0.4)) or C.off)
    end
    led(16, 6, dim(C.danger, #chain > 0 and 0.6 or 0.12))
  end,
  key = function(x, y, z)
    if z == 0 then return end
    if y == 3 then pat_pick(x)
    elseif y == 4 then pat_save(x)
    elseif y == 5 and pats[x] and #chain < 15 then chain[#chain + 1] = x; changed()
    elseif y == 6 and x == 16 then chain = {}; changed() end
  end,
}

---------------------------------------------------------------- to the Tulip
-- 9 steps  10 loop length  11 cycle being edited (0 = all)  12 cycle playing
-- 13 held step (from 1)  14 pool: lowest octave on the grid  15 how many cycles
-- 24-33 steps that play, 34-43 forced, 44-53 with their own settings (7 a number)
-- 54-60 the pool's 4 octaves, 12 bits each  61-63 patterns in use
-- 64-66 cycles with changes  67 chain length  68-82 the chain
local bits = {}
local b_edit, b_cyc, b_e, b_oct   -- what the bits were worked out from
local function bit(first, i, on)
  local k = first + i // 7
  if i % 7 == 0 then bits[k] = 0 end
  if on then bits[k] = bits[k] | 1 << i % 7 end
end
local function state(put)
  local e, cyc = eu(), shown()
  if b_edit ~= last_edit or b_cyc ~= cyc or b_e ~= e or b_oct ~= oct then
    b_edit, b_cyc, b_e, b_oct = last_edit, cyc, e, oct
    local n = eu_get(e, 1, cyc)
    for s = 0, 69 do
      bit(24, s, s < n and eu_step_on(e, s, cyc))
      bit(34, s, e.ov[s]); bit(44, s, e.lock[s])
    end
    for k = 0, 63 do                      -- the pool keys as on rows 3-6, for the screen
      local o, i = at(k % 16 + 1, k // 16 + 3)
      bit(84, k, e.pool[o << 4 | i])
    end
    for i = 0, 15 do bit(61, i, pats[i + 1]); bit(64, i, e.cyc[i + 1]) end
  end
  put(9, eu_get(e, 1, cyc)); put(10, eu_loop(e, cyc)); put(11, edit_cycle() or 0)
  put(12, running() and tracks[cur].rt.cycle + 1 or 0); put(13, hold and hold + 1 or 0)
  put(14, oct); put(15, e.p[49])
  for i = 24, 66 do put(i, bits[i]) end
  for i = 84, 93 do put(i, bits[i]) end
  put(67, #chain)
  for i, p in ipairs(chain) do put(67 + i, p) end
end

---------------------------------------------------------------- the page
PAGES.eu = {
  eng = 1, keep = true, spec = EP, top = top, topkey = topkey, pos = pos, state = state,
  tabs = {
    { c = rgb(0, 220, 255, 6), 1, 5 },        -- SHAPE
    { c = rgb(255, 110, 0, 3), 9 },           -- REPEAT
    { c = rgb(150, 255, 0, 5), 17, 21 },      -- GROOVE
    { c = POOL, pool, 25 },                   -- PITCH
    { c = rgb(255, 0, 200, 9), 33, 37 },      -- VOICE
    { c = rgb(255, 30, 60, 2), 41, 45 },      -- RANDOM
    { c = CYC, cycles },                      -- CYCLES
    { c = PAT, patterns, 57, 61 },            -- PATTERN, AUTO lane A, lane B
  },
  can_nav = function() return eu_get(eu(), 1, shown()) > 32 end,
  nav = function(d) pg = (d > 0 and eu_get(eu(), 1, shown()) > 32) and 1 or 0 end,
  get = function(id)
    if id == 49 then return eu().p[49] end
    if id > 49 then return eu().p[id] end            -- AUTO: one for the whole track
    local v = eu_get(eu(), id, edit_cycle(), hold_t == cur and hold or nil, true)
    return id == 2 and math.min(v, eu_get(eu(), 1, edit_cycle(), nil, true)) or v
  end,
  set = function(id, v)
    if id == 27 then SCALE = v; clamp_view(); return
    elseif id == 28 then ROOT = v; clamp_view(); return end
    local e, c = eu(), edit_cycle()
    if id > 49 then e.p[id] = v; touch(); return end
    local n = eu_get(e, 1, c, nil, true)
    if v > n and (id == 2 or id == 3 or id == 5) then   -- no more than the steps;
      v = (v - eu_get(e, id, c, nil, true) == 16) and 0 or n       -- the same key again = 0
    end
    used = true
    if hold and hold_t == cur and lockable(id) then put_in(e.lock, hold, id, v)
    elseif c and id ~= 49 then put_in(e.cyc, c, id, v)
    else e.p[id] = v end
    touch()
  end,
  reroll = function() eu_reroll(cur); touch() end,
  clear = function()      -- a held step's or the edited cycle's own settings
    local e, c = eu(), edit_cycle()
    if hold and hold_t == cur then used = true; e.lock[hold] = nil; return true end
    if c and e.cyc[c] then e.cyc[c] = nil; return true end
  end,
}

P_LOADED.eupage = true
