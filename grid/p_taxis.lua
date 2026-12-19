-- p_taxis.lua: Petri's Taxis engine, modeled on the OXI One. Part of
-- petri.lua (see that file). p_gen.lua plays it, p_pages.lua is its page.
-- Biblion already covers the OXI One's Mono and Poly modes. This adds, 8 settings a tab:
--   tab 1 TRIGS   for each step of Biblion: 1 chance  2 repeats
--                 3 condition  4 velocity  5 late
--   tab 2 CHORD   each chord: 9 root  10 type  11 inversion  12 length
--                 all: 13 unit  14 how many  15 strum  16 velocity
--   tab 3 MULTI   8 drum lanes: 17 lane  18 length  19 speed  20 chance
--                 21 repeats  22 velocity  23 fill
--   tab 4 STOCH   25 new rhythms  26 new notes  27 octaves  28 shortest
--                 29 longest  30 length  31 gate  32 rests (+ note chances)
--   tab 5 MATRIX  8 lanes: 33 lane  34 length  35 speed  36 direction  37 fill
--   tab 6 ARP     41 pattern  42 rate  43 octaves  44 gate
--   tab 7 LFO     49 shape  50 rate  51 depth  52 CC number  53 center
--   tab 8 SONG    57 slot  58 pattern  59 bars
OP = {   -- low, high, start value, kind (1 = note lengths)
  [1] = sp(1, 16, 16), [2] = sp(1, 8, 1), [3] = sp(1, 14, 1), [4] = sp(-7, 7, 0), [5] = sp(0, 5, 0),
  [9] = sp(0, 7, 1), [10] = sp(1, 10, 1), [11] = sp(-3, 3, 0), [12] = sp(1, 8, 1),
  [13] = sp(1, 12, 1, 1), [14] = sp(1, 16, 4), [15] = sp(0, 7, 0), [16] = sp(1, 127, 95),
  [17] = sp(1, 8, 1), [18] = sp(1, 16, 16), [19] = sp(1, 12, 5, 1), [20] = sp(1, 16, 16),
  [21] = sp(1, 8, 1), [22] = sp(1, 127, 95), [23] = sp(0, 16, 0),
  [25] = sp(0, 15, 2), [26] = sp(0, 15, 4), [27] = sp(1, 4, 1), [28] = sp(1, 12, 5, 1),
  [29] = sp(1, 12, 4, 1), [30] = sp(1, 16, 8), [31] = sp(1, 16, 6), [32] = sp(0, 15, 3),
  [33] = sp(1, 8, 1), [34] = sp(1, 16, 16), [35] = sp(1, 12, 5, 1), [36] = sp(1, 4, 1), [37] = sp(0, 16, 0),
  [41] = sp(0, 6, 0), [42] = sp(1, 12, 5, 1), [43] = sp(1, 4, 1), [44] = sp(1, 16, 6),
  [49] = sp(0, 6, 0), [50] = sp(1, 8, 5), [51] = sp(1, 127, 63), [52] = sp(1, 127, 74), [53] = sp(1, 127, 63),
  [57] = sp(1, 16, 1), [58] = sp(0, 16, 0), [59] = sp(1, 16, 4),
}
-- chords as scale steps above the root: triad, 7th, 9th, sus2, sus4, 6th,
-- power, add9, octave, root only
local CHORDS = { { 0, 2, 4 }, { 0, 2, 4, 6 }, { 0, 2, 4, 6, 8 }, { 0, 1, 4 }, { 0, 3, 4 },
  { 0, 2, 4, 5 }, { 0, 4 }, { 0, 2, 4, 8 }, { 0, 7 }, { 0 } }
-- matrix lanes: trig, note, random interval, velocity, octave, gate, chance, repeats
MX = { { 0, 1, 0 }, { 0, 14, 0 }, { 0, 4, 0 }, { 1, 5, 4 }, { 0, 4, 2 }, { 1, 5, 3 }, { 1, 5, 5 }, { 1, 5, 1 } }

local floor, min, max, random = math.floor, math.min, math.max, math.random

-- x.mode  2 chord, 3 multi, 4 stochastic, 5 matrix (= its tab)
-- x.p     track settings      x.trg  roll step -> settings
-- x.cs    chord -> settings   x.ln   drum lane -> settings   x.lb lane -> 16 bits
-- x.w     scale note -> chance 0-4   x.buf  the stochastic loop
-- x.ml    matrix lane -> settings    x.mv   lane -> step -> value
local function wake(x)
  for _, k in ipairs({ "p", "trg", "cs", "ln", "lb", "w", "buf", "ml", "mv" }) do x[k] = x[k] or {} end
  with_defaults(x.p, OP)
  return x
end
function tax_new()
  return wake({ mode = 4, w = { 4, 0, 2, 0, 3, 0, 1 }, cs = { {}, { [9] = 6 }, { [9] = 4 }, { [9] = 5 } } })
end
function tax(t)
  local tr = tracks[t or cur]
  if not tr.tax then tr.tax = tax_new() end
  return tr.tax
end
-- a setting of one step, chord or lane
function tax_sub(tbl, i, id)
  local s = tbl[i]
  local v = s and s[id]
  if v == nil then return sp_def(OP, id) end
  return v
end
function tax_setsub(tbl, i, id, v)
  local s = tbl[i] or {}
  s[id] = v ~= sp_def(OP, id) and v or nil
  tbl[i] = next(s) and s or nil
end

---------------------------------------------------------------- chords
local chord_now = {}      -- scale notes of the chord that's playing
-- moves a note to the nearest one in the chord (the OXI One's Harmonizer)
function follow_chord(t, deg)
  if KIT_TRACKS[t] or next(chord_now) == nil then return deg end
  local ns = #SCALES[SCALE].s
  for d = 0, ns do
    if chord_now[(deg - d) % ns] then return deg - d end
    if chord_now[(deg + d) % ns] then return deg + d end
  end
  return deg
end
function tax_chord(t, x, i, at, ticks, emit)
  local root = tax_sub(x.cs, i, 9)
  if root == 0 then return end
  local ns = KIT_TRACKS[t] and 7 or #SCALES[SCALE].s
  local a, inv = {}, tax_sub(x.cs, i, 11)
  for j, s in ipairs(CHORDS[tax_sub(x.cs, i, 10)]) do a[j] = gen_deg(t, 2, root - 1 + s) end
  for _ = 1, inv < 0 and -inv or inv do
    if inv > 0 then
      local low = table.remove(a, 1)      -- (in one line, #a would be counted too early)
      a[#a + 1] = low + ns
    else table.insert(a, 1, table.remove(a) - ns) end
  end
  chord_now = {}
  for j, d in ipairs(a) do
    chord_now[d % ns] = true
    emit(t, at + (j - 1) * x.p[15], d, x.p[16], max(1, ticks - 1))
  end
end

---------------------------------------------------------------- stochastic
local function pick_note(x)
  local ns, sum = #SCALES[SCALE].s, 0
  for i = 1, ns do sum = sum + (x.w[i] or 0) end
  if sum == 0 then return 0 end
  local r = random(sum)
  for i = 1, ns do
    r = r - (x.w[i] or 0)
    if r <= 0 then return i - 1 + ns * random(0, x.p[27] - 1) end
  end
  return 0
end
-- lengths go from short to long: 1/64 is 7, 1/1 is 1, triplets between
local ORDER = { 7, 12, 6, 11, 5, 10, 4, 9, 3, 8, 2, 1 }
local RANK = {}
for i, d in ipairs(ORDER) do RANK[d] = i end
local function pick_div(x)
  local a, b = RANK[x.p[28]], RANK[x.p[29]]
  if a > b then a, b = b, a end
  return ORDER[random(a, b)]
end
-- one event: length index | (scale step + 1) << 4, 0 for a rest
local function event(x) return pick_div(x) | ((random(15) > x.p[32]) and (pick_note(x) + 1) << 4 or 0) end
function tax_event(x, i) x.buf[i] = event(x) end

---------------------------------------------------------------- matrix
tax_lane5, tax_lane3 = 1, 1      -- the matrix / drum lane being edited
-- RE-ROLL on a tab: new random chords, drum lane, notes or matrix lane
function tax_reroll(x, tab)
  if tab == 2 then
    for i = 1, x.p[14] do x.cs[i] = { [9] = random(7), [10] = random(3) } end
  elseif tab == 3 then
    local b = 0
    for s = 0, 15 do if random(16) <= (s % 4 == 0 and 8 or 4) then b = b | 1 << s end end
    x.lb[tax_lane3] = b
  elseif tab == 4 then for i = 1, 16 do tax_event(x, i) end
  elseif tab == 5 then
    local r, v = MX[tax_lane5], {}
    for s = 1, 16 do v[s] = random(r[1], r[2]) end
    x.mv[tax_lane5] = v
  end
end
-- the value of matrix lane l at this tick
function mx_step(x, l, at)
  local len, dir = tax_sub(x.ml, l, 34), tax_sub(x.ml, l, 36)
  local n = at * 2 // DIV[tax_sub(x.ml, l, 35)]
  if dir == 1 then return n % len + 1
  elseif dir == 2 then return len - n % len
  elseif dir == 3 and len > 1 then
    n = n % (2 * len - 2)
    return (n < len) and n + 1 or 2 * len - 1 - n
  elseif dir == 4 then return random(len) end
  return 1
end
function mx_val(x, l, s)
  local v = x.mv[l] and x.mv[l][s]
  if l == 1 and tax_sub(x.ml, 1, 37) > 0 and not v then
    return euclid(tax_sub(x.ml, 1, 34), min(tax_sub(x.ml, 1, 37), tax_sub(x.ml, 1, 34)), 0, s - 1) and 1 or 0
  end
  return v or MX[l][3]
end

---------------------------------------------------------------- the engine
local function fresh(at, d) return at == 0 or at * 2 // d ~= (at - 1) * 2 // d end
local RUN = {
  [2] = function(t, x, m, at, emit)
    if at < (m.due or 0) then return end
    m.i = (m.i or 0) % x.p[14] + 1
    local ticks = max(1, DIV[x.p[13]] * tax_sub(x.cs, m.i, 12) // 2)
    m.due = at + ticks
    tax_chord(t, x, m.i, at, ticks, emit)
  end,
  [3] = function(t, x, m, at, emit)
    for l = 1, 8 do
      local half = DIV[tax_sub(x.ln, l, 19)]
      if fresh(at, half) then
        local len = tax_sub(x.ln, l, 18)
        local s = at * 2 // half % len
        if lane_on(x, l, s) and not (x.ln[l] and x.ln[l].m) and random(16) <= tax_sub(x.ln, l, 20) then
          local r = tax_sub(x.ln, l, 21)
          for k = 0, r - 1 do
            emit(t, at + k * half // (2 * r), gen_deg(t, 2, l - 1), tax_sub(x.ln, l, 22), max(1, half // (4 * r)))
          end
        end
      end
    end
  end,
  [4] = function(t, x, m, at, emit)
    if at < (m.due or 0) then return end
    m.i = (m.i or 0) % x.p[30] + 1
    local e = x.buf[m.i]
    if not e then tax_event(x, m.i); e = x.buf[m.i] end
    if random(15) <= x.p[25] then e = (e & ~15) | pick_div(x)
      if random(15) <= x.p[32] then e = e & 15 elseif e < 16 then e = e | (pick_note(x) + 1) << 4 end
    end
    if e > 15 and random(15) <= x.p[26] then e = (e & 15) | (pick_note(x) + 1) << 4 end
    x.buf[m.i] = e
    local ticks = max(1, DIV[e & 15] // 2)
    m.due = at + ticks
    if e > 15 then emit(t, at, gen_deg(t, 2, (e >> 4) - 1), random(80, 110), max(1, ticks * x.p[31] // 8)) end
  end,
  [5] = function(t, x, m, at, emit)
    local half = DIV[tax_sub(x.ml, 1, 35)]
    if not fresh(at, half) then return end
    m.i = mx_step(x, 1, at)
    if mx_val(x, 1, m.i) == 0 then return end
    local function lane(l) return mx_val(x, l, mx_step(x, l, at)) end
    if random(5) > lane(7) then return end
    local d = lane(2) + random(0, lane(3)) + (lane(5) - 2) * (KIT_TRACKS[t] and 7 or #SCALES[SCALE].s)
    local r, v, g = lane(8), lane(4) * 25, lane(6)
    for k = 0, r - 1 do
      emit(t, at + k * half // (2 * r), gen_deg(t, 2, d), v, max(1, half * g // (6 * r)))
    end
  end,
}
function lane_on(x, l, s)      -- does drum lane l play step s (from 0)?
  if (x.lb[l] or 0) >> s & 1 == 1 then return true end
  local f, len = tax_sub(x.ln, l, 23), tax_sub(x.ln, l, 18)
  return f > 0 and euclid(len, min(f, len), 0, s)
end
ENG.tax = {
  get = tax,
  wake = wake,
  length = function(t)
    local x = tax(t)
    if x.mode == 2 then
      local n = 0
      for i = 1, x.p[14] do n = n + DIV[x.p[13]] * tax_sub(x.cs, i, 12) // 2 end
      return n
    elseif x.mode == 4 then
      local n = 0
      for i = 1, x.p[30] do n = n + DIV[(x.buf[i] or 5) & 15] // 2 end
      return n
    end
    return 384
  end,
  run = function(t, at, emit) RUN[tracks[t].tax.mode](t, tracks[t].tax, tracks[t].rt, at, emit) end,
}

---------------------------------------------------------------- Biblion trigs
-- Conditions: always, first time only, not the first time, then "time a of
-- every b" (1:2 2:2 1:3 2:3 3:3 1:4 2:4 3:4 4:4), and "the last condition was
-- true" / "wasn't".
local COND = { [4] = { 1, 2 }, [5] = { 2, 2 }, [6] = { 1, 3 }, [7] = { 2, 3 }, [8] = { 3, 3 },
  [9] = { 1, 4 }, [10] = { 2, 4 }, [11] = { 3, 4 }, [12] = { 4, 4 } }
local last = {}         -- track -> was its last condition true
local done = {}         -- track -> step already decided
-- called for every note Biblion plays; true = this took care of it
function gen_roll(t, n, v, len)
  local tr = tracks[t]
  local x = tr.tax
  if not x then return false end
  local s = gstep % tr.len
  local q = x.trg[s]
  if not q and x.p[41] == 0 then return false end
  if done[t] ~= gstep then
    done[t] = gstep
    local c, loop = tax_sub(x.trg, s, 3), gstep // tr.len
    local ok = true
    if c == 2 then ok = loop == 0
    elseif c == 3 then ok = loop > 0
    elseif c == 13 then ok = last[t]
    elseif c == 14 then ok = not last[t]
    elseif c > 3 then ok = loop % COND[c][2] == COND[c][1] - 1 end
    if c > 1 and c < 13 then last[t] = ok end
    done[-t] = ok and random(16) <= tax_sub(x.trg, s, 1)
  end
  if not done[-t] then return true end
  local r = tax_sub(x.trg, s, 2)
  v = clamp(v + tax_sub(x.trg, s, 4) * 8, 1, 127)
  for k = 0, r - 1 do
    gen_later(t, tick + tax_sub(x.trg, s, 5) + k * 6 // r, n, v, (r > 1) and max(1, 6 // r - 1) or len * 6)
  end
  return true
end

---------------------------------------------------------------- arpeggiator
-- With the arp on, the track's notes are held instead of played, and the arp
-- plays them one at a time.
local held_n = {}       -- channel -> { note | velocity << 7 | end tick << 14 }
local arp_i = {}
function arp_clear(ch) if ch then held_n[ch], arp_i[ch] = nil, nil else held_n, arp_i = {}, {} end end
function arp_take(ch, n, v, gate)
  local x = tracks[ch] and tracks[ch].tax
  if not x or x.p[41] == 0 then return false end
  local h = held_n[ch] or {}
  h[#h + 1] = n | (v << 7) | ((tick + gate) << 14)
  held_n[ch] = h
  return true
end
GEN_TICK[#GEN_TICK + 1] = function()
  for ch = 1, NT do
    local h = held_n[ch]
    local x = h and tracks[ch].tax
    if x then
      for i = #h, 1, -1 do if ((h[i] >> 14) - tick) & 0x3ffff > 0x20000 then table.remove(h, i) end end
      local half = DIV[x.p[42]]
      if #h == 0 then held_n[ch], arp_i[ch] = nil, nil
      elseif fresh(tick, half) then
        local a = {}
        for o = 0, x.p[43] - 1 do for _, e in ipairs(h) do a[#a + 1] = (e & 16383) + o * 12 end end
        if x.p[41] ~= 5 then table.sort(a, function(p, q) return p & 127 < q & 127 end) end
        local n, i, k = #a, (arp_i[ch] or -1) + 1, x.p[41]
        arp_i[ch] = i
        if k == 2 then i = n - 1 - i % n                        -- down
        elseif k == 3 and n > 1 then                            -- up and down
          i = i % (2 * n - 2); if i >= n then i = 2 * n - 2 - i end
        elseif k == 4 then i = random(0, n - 1)
        else i = i % n end                                      -- up, as played
        local gate = max(1, half * x.p[44] // 16)
        if k == 6 then for _, e in ipairs(a) do gen_out(ch, e & 127, e >> 7, gate) end   -- whole chord
        elseif a[i + 1] & 127 < 128 then gen_out(ch, a[i + 1] & 127, a[i + 1] >> 7, gate) end
      end
    end
  end
end

---------------------------------------------------------------- LFO -> MIDI CC
local LFO = { 1536, 768, 384, 192, 96, 48, 24, 12 }   -- ticks for one round: 4 bars ... 1/8
local cc_last, hold = {}, {}
GEN_TICK[#GEN_TICK + 1] = function()
  local t = tick % 3 + 1           -- two or three tracks per tick, to spread the messages
  while t <= NT do
    local x = tracks[t].tax
    if x and x.p[49] > 0 then
      local p = (tick % LFO[x.p[50]]) / LFO[x.p[50]]
      local k, y = x.p[49], 0
      if k == 1 then y = math.sin(p * 6.2831853)
      elseif k == 2 then y = p < 0.5 and 4 * p - 1 or 3 - 4 * p
      elseif k == 3 then y = 2 * p - 1
      elseif k == 4 then y = 1 - 2 * p
      elseif k == 5 then y = p < 0.5 and 1 or -1
      else
        if p < 6 / LFO[x.p[50]] or not hold[t] then hold[t] = random(-100, 100) / 100 end
        y = hold[t]
      end
      local v = clamp(round(x.p[53] + y * x.p[51]), 0, 127)
      if cc_last[t] ~= v then cc_last[t] = v; midi_cc(x.p[52], v, t) end
    end
    t = t + 3
  end
end

P_LOADED.taxis = true
