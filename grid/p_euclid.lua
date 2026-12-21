-- p_euclid.lua: Petri's Euclid engine, modeled on the Torso T-1. Part of
-- petri.lua (see that file). p_gen.lua plays it, p_pages.lua is its page.
--
-- Every setting is a number in e.p, 8 per tab (so each tab fits the
-- Tulip's 8 knobs):
--   tab 1 SHAPE   1 steps  2 pulses  3 rotate  4 division | 5 length  6 retrigger
--   tab 2 REPEAT  9 repeats  10 time  11 pace  12 offset
--   tab 3 GROOVE  17 velocity  18 accent  19 groove  20 sustain
--                 21 timing  22 delay  23 probability
--   tab 4 PITCH   25 transpose  26 harmony  27 scale  28 root (+ the note pool)
--   tab 5 VOICE   33 voicing  34 style  35 range  36 phrase | 37 phrase rate
--   tab 6 RANDOM  41 rate  42 velocity  43 sustain  44 repeats
--                 45 time  46 voicing  47 range  48 pitch
--   tab 7 CYCLES  49 how many
--   tab 8 PATTERN, then AUTO: two lanes that move a setting while it plays
--                 57 what (0 off)  58 shape  59 rate  60 depth | 61-64 lane B
-- A setting can be different in one cycle (e.cyc) or on one step (e.lock).

-- low, high, start value for each setting, and which keys it uses on a
-- fader (see key_value in p_pages.lua)
EP = {
  [1] = sp(1, 64, 16), [2] = sp(0, 64, 4), [3] = sp(0, 63, 0), [4] = sp(1, 12, 5, 1),
  [5] = sp(0, 64, 0), [6] = sp(0, 16, 0),
  [9] = sp(0, 15, 0), [10] = sp(1, 12, 6, 1), [11] = sp(-7, 7, 0), [12] = sp(-7, 7, 0),
  [17] = sp(1, 127, 95), [18] = sp(-7, 7, 0), [19] = sp(1, 8, 1, 2), [20] = sp(1, 16, 6),
  [21] = sp(-7, 7, 0), [22] = sp(0, 15, 0), [23] = sp(1, 16, 16),
  [25] = sp(-7, 7, 0), [26] = sp(-7, 7, 0), [27] = sp(1, 14, 2), [28] = sp(0, 11, 0),
  [33] = sp(-7, 7, 0), [34] = sp(1, 6, 1, 2), [35] = sp(-7, 7, 0), [36] = sp(1, 8, 1, 2),
  [37] = sp(1, 5, 3),
  [41] = sp(0, 15, 0), [42] = sp(-7, 7, 0), [43] = sp(-7, 7, 0), [44] = sp(-7, 7, 0),
  [45] = sp(-7, 7, 0), [46] = sp(-7, 7, 0), [47] = sp(-7, 7, 0), [48] = sp(-7, 7, 0),
  [49] = sp(1, 16, 1),
  [57] = sp(0, 16, 0), [58] = sp(1, 7, 1), [59] = sp(1, 10, 4), [60] = sp(-7, 7, 0),
  [61] = sp(0, 16, 0), [62] = sp(1, 7, 1), [63] = sp(1, 10, 4), [64] = sp(-7, 7, 0),
}
-- repeats after each pulse; the last one goes on until the next pulse
local REPS = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64 }
-- groove templates: how much accent each 16th gets, 0-9 (4 drum feels)
local GROOVES = { "9364836492648463", "9029302990293029", "9242624292426282", "9137513791375139" }
-- chord moves over 4 bars, in scale steps at full range
local CADENCES = { { 0, 3, 4, 0 }, { 0, 5, 3, 4 }, { 0, 4, 5, 3 }, { 0, -1, -2, -3 } }
local RATES = { 1536, 768, 384, 192, 96 }   -- ticks for one whole phrase

local floor, min, max, random = math.floor, math.min, math.max, math.random

---------------------------------------------------------------- state
-- e.p      settings        e.ov   steps forced on (1) or off (2)
-- e.pool   notes to play: octave << 4 | scale note
-- e.cyc    cycle -> { setting = value }     e.lock  step -> the same
-- e.rnd    the random sequence, 16 steps, -7 to 7
local function wake(e)
  e.p = with_defaults(e.p, EP)
  for _, k in ipairs({ "ov", "cyc", "lock", "pool", "rnd" }) do e[k] = e[k] or {} end
  return e
end
function eu_reroll(t)
  local e = eu(t)
  for i = 1, 16 do e.rnd[i] = random(-7, 7) end
end
-- the track's Euclid settings (made the first time they're needed)
function eu(t)
  local tr = tracks[t or cur]
  if not tr.eu then
    tr.eu = { p = with_defaults({}, EP), ov = {}, pool = { [32] = 1 }, cyc = {}, lock = {}, rnd = {} }
    eu_reroll(t or cur)
  end
  return tr.eu
end

---------------------------------------------------------------- AUTO
-- What a lane can move (its "what" setting picks one): rotate, pulses, steps,
-- length, repeats, time, pace, velocity, accent, sustain, timing, chance,
-- transpose, harmony, voicing, range
local AUTO_T = { 3, 2, 1, 5, 9, 10, 11, 17, 18, 20, 21, 23, 25, 26, 33, 35 }
-- one round of the shape, in ticks: 32 bars, 16, 8, 4, 2, 1, 1/2, 1/4, 1/8, 1/16
local AUTO_LEN = { 3072, 1536, 768, 384, 192, 96, 48, 24, 12, 6 }
local function noise(k) return ((k * 1103515245 + 12345) >> 9 & 1023) / 511.5 - 1 end
-- the shape at tick at: -1 to 1 (the ramps 0 to 1). Shapes: sine, triangle,
-- ramp up, ramp down, square, random steps, random glide
function eu_wave(shape, rate, at, seed)
  local len = AUTO_LEN[rate] or 384
  local k, x = at // len, (at % len) / len
  if shape == 1 then return math.sin(x * 6.2831853)
  elseif shape == 2 then return x < 0.5 and x * 4 - 1 or 3 - x * 4
  elseif shape == 3 then return x
  elseif shape == 4 then return 1 - x
  elseif shape == 5 then return x < 0.5 and 1 or -1
  elseif shape == 6 then return noise(k * 7 + seed) end
  local a, b = noise(k * 7 + seed), noise(k * 7 + 7 + seed)
  return a + (b - a) * (1 - math.cos(x * 3.1415927)) / 2
end
local function automate(e, id, v)
  local steps = e.p[1]
  for l = 57, 61, 4 do
    local d = e.p[l + 3]
    if d ~= 0 and AUTO_T[e.p[l]] == id then
      local lo, hi = sp_of(EP[id])
      local span = (id == 2 or id == 3 or id == 5) and steps or hi - lo
      v = v + round(eu_wave(e.p[l + 1], e.p[l + 2], tick, l) * d * span / 7)
      if id == 3 then v = v % steps                    -- rotate goes round
      elseif id == 2 or id == 5 then v = clamp(v, lo, steps)
      else v = clamp(v, lo, hi) end
    end
  end
  return v
end

-- one setting's value. Scale and root belong to the whole song. While it
-- plays, the AUTO lanes move it (raw = the value as set, for the page).
function eu_get(e, id, cycle, step, raw)
  if id == 27 then return SCALE elseif id == 28 then return ROOT end
  local c = step and e.lock[step]
  local v = c and c[id]
  if v == nil and cycle then c = e.cyc[cycle]; v = c and c[id] end
  if v == nil then v = e.p[id] end
  if playing and not raw and id < 49 and (e.p[57] > 0 or e.p[61] > 0) then v = automate(e, id, v) end
  return v
end

-- does step i (from 0) play?
function eu_step_on(e, i, cycle)
  local o = e.ov[i]
  if o then return o == 1 end
  return euclid(eu_get(e, 1, cycle), eu_get(e, 2, cycle), eu_get(e, 3, cycle), i)
end

function eu_loop(e, cycle)
  local n, cut = eu_get(e, 1, cycle), eu_get(e, 5, cycle)
  return cut > 0 and min(cut, n) or n
end

---------------------------------------------------------------- pitch
local function sorted_pool(e)
  local a = {}
  for k in pairs(e.pool) do a[#a + 1] = k end
  table.sort(a)
  return a
end

-- phrase shape at this moment, -1 to 1 (cadences: scale steps / 7)
local function phrase(shape, rate, at)
  local len = RATES[rate]
  local x = (at % len) / len
  if shape <= 4 then return CADENCES[shape][floor(x * 4) + 1] / 7 end
  if shape == 5 then return x end                                   -- saw
  if shape == 6 then return x < 0.5 and x * 2 or 2 - x * 2 end      -- triangle
  if shape == 7 then return math.sin(x * 6.2831853) end
  return x < 0.5 and 0 or 1                                         -- pulse
end

-- The notes for one pulse, as scale degrees. k = pulses since the start.
local function chord(e, t, g, k, at)   -- at = ticks since the phrase began
  local a = sorted_pool(e)
  local n = #a
  if n == 0 then return a end
  local kit = KIT_TRACKS[t]
  local ns = kit and 7 or #SCALES[SCALE].s
  local har = g(26)
  for i = 1, n do
    local o, s = a[i] >> 4, a[i] & 15
    a[i] = o * ns + min(s, ns - 1) + ((i % 2 == 0) and har or 0)
  end
  local v, style = g(33), g(34)
  local av, dir = v < 0 and -v or v, v < 0 and -1 or 1
  local mono = style > 3
  local kind = (style - 1) % 3          -- 0 fixed, 1 ramp, 2 climb
  -- voicing m: the lowest m notes go up an octave (or the highest go down)
  local function invert(m)
    for i = 1, m do
      local j = (dir > 0) and (i - 1) % n + 1 or n - (i - 1) % n
      a[j] = a[j] + ns * dir
    end
    table.sort(a)
  end
  if kind == 0 then
    invert(av)
    if mono then a = { a[k % n + 1] } end
  elseif kind == 1 then
    if mono then                        -- arpeggio, av notes past the chord
      local i = k % (n + av)
      a = { a[dir > 0 and i % n + 1 or n - i % n] + (i // n) * ns * dir }
    else
      invert(k % (av + 1))
    end
  else                                  -- climb: the whole chord, octave by octave
    local oct = min(av, 4)
    if mono then
      a = { a[k % n + 1] + (k // n % (oct + 1)) * ns * dir }
    else
      for i = 1, n do a[i] = a[i] + (k % (oct + 1)) * ns * dir end
    end
  end
  local move = g(25) + round(g(35) * phrase(g(36), g(37), at))
  for i = 1, #a do a[i] = a[i] + move end
  return a
end

---------------------------------------------------------------- one step
-- Calls emit(tick, degree, velocity, length in ticks) for every note of it.
local function step_notes(e, m, t, at, emit)
  local i, cyc = m.idx, m.cycle + 1
  if eu_get(e, 6, cyc) == i + 1 then    -- retrigger: the moving parts start over
    m.pc, m.t0, m.rpos = 0, at, nil
  end
  m.rpos = (m.rpos or -1) + 1
  local rp = m.rpos % 16
  -- the random sequence changes a little every time around
  local rate = eu_get(e, 41, cyc)
  if rp == 0 and rate > 0 then
    for j = 1, 16 do if random(15) <= rate then e.rnd[j] = random(-7, 7) end end
  end
  if not eu_step_on(e, i, cyc) then return end
  local function g(id) return eu_get(e, id, cyc, i) end
  -- how far random pushes a setting: -7 to 7 at full amount
  local function r(id)
    local amt = g(id)
    if amt == 0 then return 0 end
    return amt * (e.rnd[(rp + id * 3) % 16 + 1] or 0) / 7
  end
  local k = m.pc
  m.pc = k + 1
  if random(16) > g(23) then return end

  local half = DIV[g(4)]
  -- timing: push every second step late (or, below 0, every first one)
  local late = g(22)
  local tm = g(21)
  if (tm > 0 and i % 2 == 1) or (tm < 0 and i % 2 == 0) then
    late = late + round((tm < 0 and -tm or tm) * half / 28)
  end
  local start = at + late

  local tpl = g(19)
  local acc
  if tpl <= 4 then acc = (GROOVES[tpl]:byte(i % 16 + 1) - 48) / 4.5 - 1
  else
    local x = (i % 8) / 8
    if tpl == 5 then acc = 1 - 2 * x
    elseif tpl == 6 then acc = x < 0.5 and 1 - 4 * x or 4 * x - 3
    elseif tpl == 7 then acc = math.cos(x * 6.2831853)
    else acc = (i % 4 == 0) and 1 or -1 end
  end
  local vel = g(17) + g(18) * acc * 6 + r(42) * 6

  -- which notes: voicing, range and pitch can be pushed by random
  local rv, rr, rp_ = round(r(46)), round(r(47)), round(r(48))
  local notes = chord(e, t, function(id)
    if id == 33 then return clamp(g(33) + rv, -7, 7) end
    if id == 35 then return clamp(g(35) + rr, -7, 7) end
    if id == 25 then return g(25) + rp_ end
    return g(id)
  end, k, at - m.t0)

  local reps = REPS[clamp(g(9) + round(r(44)), 0, 15) + 1]
  local gap = DIV[g(10)]
  if g(45) ~= 0 then gap = max(2, round(gap * 2 ^ (r(45) / 4))) end
  local sus = clamp(g(20) + r(43), 0.5, 16) / 8
  local pace, ramp = 1 - g(11) * 0.07, g(12) * 5
  local pos, w = start * 2, gap
  drop_waiting(t, start)                -- a new pulse ends the last one's repeats
  for rep = 0, reps do
    local v = floor(clamp(vel + ramp * rep, 1, 127))
    local len = (reps > 0) and w or half
    local gate = max(1, round(len * sus / 2))
    for j = 1, min(6, #notes) do emit(t, floor(pos / 2), notes[j], v, gate) end
    pos = pos + max(2, w)
    w = w * pace
  end
end

---------------------------------------------------------------- the engine
ENG.eu = {
  get = eu,
  wake = wake,
  length = function(t)
    local e, n = eu(t), 0
    for c = 1, e.p[49] do n = n + eu_loop(e, c) * DIV[eu_get(e, 4, c)] // 2 end
    return n
  end,
  run = function(t, at, emit)
    local e, m = tracks[t].eu, tracks[t].rt
    local d = DIV[eu_get(e, 4, (m.cycle or 0) + 1)]
    local n = at * 2 // d
    if n == (at * 2 - 2) // d then return end        -- not the start of a step
    if not m.idx then
      -- switched on: from step 1 on a bar line, else in step with the song
      m.cycle, m.pc, m.t0 = 0, 0, at
      m.idx = (at % 96 == 0) and -1 or n % eu_loop(e, 1) - 1
    end
    m.idx = m.idx + 1
    if m.idx >= eu_loop(e, m.cycle + 1) then
      m.idx, m.cycle = 0, (m.cycle + 1) % e.p[49]
    end
    step_notes(e, m, t, at, emit)
  end,
}

P_LOADED.euclid = true
