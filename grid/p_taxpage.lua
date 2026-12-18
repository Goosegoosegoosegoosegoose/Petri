-- p_taxpage.lua: the Taxis page: what its keys do and show. Part of petri.lua
-- (see that file). The layout is in p_pages.lua, the engine in p_taxis.lua.
--
--   tab 1 TRIGS   rows 1-2 the piano roll's steps: tap one, then set it on
--                 the faders. Works while the piano roll plays.
--   tab 2 CHORD   row 1 chords: tap one to pick it (you hear it when stopped)
--   tab 3 MULTI   rows 1-6 drum lanes x 16 steps (up / down for lanes 7-8)
--                 parts 2-3: row 1 pick a lane (9-16 mute it), row 2 its steps
--   tab 4 STOCH   row 1 the loop (tap = a new one there), rows 3-6 how often
--                 each scale note comes up. Parts 2-3: settings
--   tab 5 MATRIX  row 1 pick a lane, rows 2-6 its 16 values. Part 2: settings
--   tab 6 ARP, tab 7 LFO   settings; they work on whatever the track plays
--   tab 8 SONG    row 1 slots, row 2 key 1 song on / off, row 3 load a
--                 pattern, row 4 save one, row 5 the slot's pattern, row 6 bars
-- Changing something on tabs 2-5 makes that mode play the track.

local x0                       -- start values, for tracks without Taxis settings
local function X() return tracks[cur].tax or x0 end
local step, chord, slot, view, low = 0, 1, 1, 0, 1    -- what's picked / scrolled
local heard = {}               -- the chord sounding under a finger
x0 = tax_new()

local function use(mode)       -- this mode plays the track now
  local x = tax(cur)
  if x.mode ~= mode then
    x.mode = mode
    note_off_all(cur); gen_reset(cur)
  end
  gen_switch("tax", true)
  changed()
  return x
end

local TRIG, CHD, MUL, STO, MAT = rgb(0, 220, 255, 6), rgb(170, 60, 255, 8), rgb(255, 120, 0, 3),
  rgb(255, 0, 130, 9), rgb(0, 80, 255, 7)
local ARP, LFO, SONG = rgb(170, 255, 0, 5), rgb(255, 210, 0, 4), rgb(0, 255, 110, 5)
-- matrix lanes: trig, note, random, velocity, octave, gate, chance, repeats
local LANE = { rgb(255, 255, 255, 15), CHD, rgb(255, 0, 130, 9), rgb(170, 255, 0, 5),
  rgb(0, 80, 255, 7), rgb(0, 220, 255, 6), rgb(255, 210, 0, 4), rgb(255, 120, 0, 3) }

---------------------------------------------------------------- rows 1-2
local function blank(y1, y2) for y = y1, y2 do for x = 1, 16 do led(x, y, C.off) end end end
local function live(mode) return playing and tracks[cur].eng == "tax" and X().mode == mode end
local function roll_at() return playing and not tracks[cur].eng and gstep % tracks[cur].len or nil end

local function top_roll(pick)
  local tr, on = tracks[cur], {}
  for k in pairs(tr.notes) do on[nk_step(k)] = true end
  local at, f = roll_at(), tr.eng and 0.3 or 1     -- dim: the roll isn't playing
  for i = 0, 31 do
    local s = view + i
    local c = C.off
    if s < tr.len then
      c = on[s] and dim(TRACK_RGB[cur], f) or C.band5
      if X().trg[s] then c = dim(TRIG, on[s] and f or 0.3) end
      if s == at then c = C.white elseif pick and s == step and pulse then c = C.white end
    end
    led(i % 16 + 1, i // 16 + 1, c)
  end
end
local function top_chords(pick)
  local x = X()
  local at = live(2) and tracks[cur].rt.i
  for i = 1, 16 do
    local c = C.off
    if i <= x.p[14] then c = dim(CHD, tax_sub(x.cs, i, 9) == 0 and 0.1 or 0.6)
    elseif pick then c = dim(CHD, 0.04) end
    if i == at then c = C.white elseif pick and i == chord then c = pulse and C.white or CHD end
    led(i, 1, c)
  end
  blank(2, 2)
end
local function lane_row(y, l, c)
  local x = X()
  local len, n = tax_sub(x.ln, l, 18), DIV[tax_sub(x.ln, l, 19)]
  local at = live(3) and (tick * 2 // n) % len
  local mute = x.ln[l] and x.ln[l].m
  for s = 0, 15 do
    local q = C.off
    if s < len then
      local tap = (x.lb[l] or 0) >> s & 1 == 1
      q = tap and dim(c, mute and 0.15 or 1) or lane_on(x, l, s) and dim(c, mute and 0.1 or 0.45)
          or s % 4 == 0 and C.band or C.band5
      if s == at then q = (tap or lane_on(x, l, s)) and C.white or C.tail end
    end
    led(s + 1, y, q)
  end
end
local function top_lanes()
  local x = X()
  for l = 1, 8 do
    led(l, 1, l == tax_lane3 and (pulse and C.white or MUL) or dim(MUL, 0.2))
    led(l + 8, 1, x.ln[l] and x.ln[l].m and C.muted or TRACK_RGB[l])
  end
  lane_row(2, tax_lane3, MUL)
end
local function top_loop()
  local x = X()
  local at = live(4) and tracks[cur].rt.i
  for i = 1, 16 do
    local e = x.buf[i]
    local c = i <= x.p[30] and dim(STO, (e and e < 16) and 0.1 or e and 1 or 0.3) or C.off
    led(i, 1, i == at and C.white or c)
  end
  blank(2, 2)
end
local function matrix_at(l) return live(5) and mx_step(X(), l, tick) end
local function matrix_lanes()
  for l = 1, 8 do led(l, 1, l == tax_lane5 and (pulse and C.white or LANE[l]) or dim(LANE[l], 0.25)) end
  for i = 9, 16 do led(i, 1, C.off) end
end
local function top_matrix()
  matrix_lanes()
  local x, l = X(), tax_lane5
  local at = matrix_at(l)
  for s = 1, 16 do
    local v = mx_val(x, l, s) - MX[l][1]
    led(s, 2, s > tax_sub(x.ml, l, 34) and C.off or s == at and C.white
        or dim(LANE[l], 0.08 + 0.9 * v / (MX[l][2] - MX[l][1])))
  end
end

---------------------------------------------------------------- own pages
local function near_lane(y) return low + 6 - y end
local multi = { full = true,
  draw = function() for y = 1, 6 do lane_row(y, near_lane(y), TRACK_RGB[near_lane(y)]) end end,
  key = function(kx, y, z)
    if z == 0 then return end
    local l = near_lane(y)
    tax_lane3 = l
    if kx > tax_sub(X().ln, l, 18) then return end
    local x = use(3)
    x.lb[l] = (x.lb[l] or 0) ~ 1 << (kx - 1)
  end,
  nav = function(d) low = clamp(low + d, 1, 3) end,
}
local chances = {                -- columns = scale notes, 0-4 high
  draw = function()
    local x, ns = X(), #SCALES[SCALE].s
    for i = 1, 16 do
      local w = i <= ns and (x.w[i] or 0) or 0
      for y = 3, 6 do
        led(i, y, i > ns and C.off or 7 - y <= w and (i == 1 and C.root_on or STO) or dim(STO, 0.06))
      end
    end
  end,
  key = function(i, y, z)
    if z == 0 or i > #SCALES[SCALE].s then return end
    local x, w = use(4), 7 - y
    x.w[i] = (x.w[i] ~= w) and w or 0
  end,
}
local matrix = { full = true,
  draw = function()
    matrix_lanes()
    local x, l = X(), tax_lane5
    local at, len, c = matrix_at(l), tax_sub(x.ml, l, 34), LANE[l]
    for s = 1, 16 do
      local v = mx_val(x, l, s) - MX[l][1]
      local n, bank = v % 5 + 1, v // 5
      if l == 1 then n = v * 5 end
      for y = 2, 6 do
        local q = C.off
        if s <= len then
          q = 7 - y <= n and dim(c, 0.3 + 0.35 * (l == 2 and bank or 2)) or s == at and C.tail or C.band5
          if s == at and 7 - y <= n then q = C.white end
        end
        led(s, y, q)
      end
    end
  end,
  key = function(s, y, z)
    if z == 0 then return end
    if y == 1 then if s <= 8 then tax_lane5 = s; gsel = nil end return end
    local l = tax_lane5
    if s > tax_sub(X().ml, l, 34) then return end
    local x = use(5)
    local old, new = mx_val(x, l, s), 6 - y + MX[l][1]
    if l == 1 then new = 1 - old
    elseif l == 2 and old % 5 == new then new = (old + 5) % 15 end   -- tap again = 5 notes up
    x.mv[l] = x.mv[l] or {}
    for i = 1, 16 do if x.mv[l][i] == nil then x.mv[l][i] = mx_val(x, l, i) end end
    x.mv[l][s] = new
  end,
}
local songs = { full = true,
  draw = function()
    local s = song[slot]
    for i = 1, 16 do
      local c = dim(SONG, song[i] and 0.6 or 0.06)
      if i == song_pos() then c = C.white elseif i == slot then c = pulse and C.white or SONG end
      led(i, 1, c)
      led(i, 2, i == 1 and (song_on and C.play or dim(C.play, 0.2)) or C.off)
      local used = pats[i] and 0.4 or 0.05
      led(i, 3, i == pat and GC.follow or (i == pat_next and pulse) and C.white or dim(GC.follow, used))
      led(i, 4, (pat_sure(i) and pulse) and C.white or dim(C.clip, pats[i] and 0.6 or 0.15))
      led(i, 5, s and s[1] == i and SONG or dim(SONG, used))
      led(i, 6, s and (i == s[2] and LFO or i < s[2] and dim(LFO, 0.3)) or dim(LFO, s and 0.06 or 0))
    end
  end,
  key = function(i, y, z)
    if z == 0 then return end
    local s = song[slot]
    if y == 1 then slot = i
    elseif y == 2 then if i == 1 then song_on = not song_on end
    elseif y == 3 then pat_pick(i)
    elseif y == 4 then pat_save(i)
    elseif y == 5 then
      if s and s[1] == i then song[slot] = nil
      elseif pats[i] then song[slot] = { i, s and s[2] or 4 } end
      changed()
    elseif s then s[2] = i; changed() end
  end,
}

---------------------------------------------------------------- the page
local TOPS = { top_roll, top_chords, top_lanes, top_loop, top_matrix }
local function tab() return gtab.tax end
local function top_tab()           -- ARP and LFO show whatever plays the track
  local t = tab()
  if t < 6 then return t end
  return tracks[cur].eng == "tax" and X().mode or 1
end

-- where a setting lives: its table and which item of it
local function place(x, id)
  if id < 9 then return x.trg, step
  elseif id < 13 then return x.cs, chord
  elseif id > 17 and id < 24 then return x.ln, tax_lane3
  elseif id > 33 and id < 40 then return x.ml, tax_lane5 end
end

local function quiet()
  for _, n in ipairs(heard) do midi_note_off(n, 0, cur) end
  heard = {}
end

PAGES.tax = {
  eng = 2, spec = OP,
  tabs = {
    { c = TRIG, 1, 5 }, { c = CHD, 9, 13 }, { c = MUL, multi, 18, 22 }, { c = STO, chances, 25, 29 },
    { c = MAT, matrix, 34 }, { c = ARP, 41 }, { c = LFO, 49, 53 }, { c = SONG, songs },
  },
  get = function(id)
    if id == 17 then return tax_lane3 elseif id == 33 then return tax_lane5
    elseif id == 57 then return slot
    elseif id > 57 then return song[slot] and song[slot][id - 57] or sp_def(OP, id) end
    local tbl, i = place(X(), id)
    if tbl then return tax_sub(tbl, i, id) end
    return X().p[id]
  end,
  set = function(id, v)
    if id == 17 then tax_lane3 = v return
    elseif id == 33 then tax_lane5 = v return
    elseif id == 57 then slot = v return
    elseif id == 58 then song[slot] = pats[v] and { v, song[slot] and song[slot][2] or 4 } or nil return
    elseif id == 59 then if song[slot] then song[slot][2] = v end return end
    local mode = (id - 1) // 8 + 1
    local x = (mode > 1 and mode < 6) and use(mode) or tax(cur)
    local tbl, i = place(x, id)
    if tbl then tax_setsub(tbl, i, id, v) else x.p[id] = v end
    if id == 41 and v == 0 then note_off_all(cur) end
  end,
  top = function() TOPS[top_tab()](tab() < 6) end,
  topkey = function(kx, y, z)
    local t = tab()
    if z == 0 then quiet() return end
    if t == 1 then
      local s = view + (y - 1) * 16 + kx - 1
      if s < tracks[cur].len then step = s end
    elseif y == 1 and t == 2 then
      chord = kx
      if not playing then
        quiet()
        tax_chord(cur, X(), kx, 0, 1, function(_, _, d, v)
          local n = note_for(cur, d)
          if n then midi_note_on(n, v, cur); heard[#heard + 1] = n end
        end)
      end
    elseif t == 3 then
      if y == 1 and kx <= 8 then tax_lane3 = kx
      elseif y == 1 then
        local ln = tax(cur).ln
        local l = ln[kx - 8] or {}
        l.m = not l.m or nil
        ln[kx - 8] = next(l) and l or nil
        changed()
      else multi.key(kx, low + 6 - tax_lane3, 1) end
    elseif t == 4 and y == 1 and kx <= X().p[30] then tax_event(use(4), kx)
    elseif t == 5 and y == 1 and kx <= 8 then tax_lane5 = kx end
  end,
  can_nav = function()
    local t = tab()
    return t == 2 or t == 3 or t == 5 or t == 8 or (t ~= 4 and tracks[cur].len > 32)
  end,
  nav = function(d)
    local t = tab()
    if t == 2 then chord = clamp(chord + d, 1, 16)
    elseif t == 3 then tax_lane3 = clamp(tax_lane3 + d, 1, 8)
    elseif t == 5 then tax_lane5 = clamp(tax_lane5 + d, 1, 8)
    elseif t == 8 then slot = clamp(slot + d, 1, 16)
    else view = clamp(view + d * 32, 0, (tracks[cur].len - 1) // 32 * 32) end
  end,
  -- picking a Taxis track opens the tab of the mode that plays it
  show_mode = function() if tab() < 6 then gtab.tax, glayer = X().mode, 1 end end,
  live = function() return X().mode end,
  switch = function()
    local t = tab()
    if t > 1 and t < 6 and not (tracks[cur].eng == "tax" and X().mode == t) then use(t)
    else gen_switch("tax") end
  end,
  reroll = function()
    local t = tab()
    if t > 1 and t < 6 then tax_reroll(use(t), t) end
  end,
  pos = function()
    local t, x, m = top_tab(), X(), tracks[cur].rt
    if t == 1 then return roll_at()
    elseif not live(t) then return nil
    elseif t == 3 then return (tick * 2 // DIV[tax_sub(x.ln, tax_lane3, 19)]) % tax_sub(x.ln, tax_lane3, 18)
    elseif t == 5 then return mx_step(x, tax_lane5, tick) - 1 end
    return m.i and m.i - 1
  end,
  -- for the Tulip: 9 mode, 10 what's picked, 11 first step shown / 32, 12 the
  -- track's length / 16, then what the tab shows (docs/Petri Tulip Link.md)
  state = function(put)
    local t, x, tr = tab(), X(), tracks[cur]
    put(9, x.mode); put(12, tr.len // 16)
    if t == 1 then
      put(10, step % 64); put(11, view // 32); put(13, step // 64)
      local on = {}
      for k in pairs(tr.notes) do on[nk_step(k)] = true end
      for i = 0, 4 do
        local a, b = 0, 0
        for j = 0, 6 do
          local s = view + i * 7 + j
          if i * 7 + j < 32 then
            if on[s] then a = a | 1 << j end
            if x.trg[s] then b = b | 1 << j end
          end
        end
        put(24 + i, a); put(29 + i, b)
      end
    elseif t == 2 then
      put(10, chord)
      for i = 1, 16 do
        put(22 + i * 2, tax_sub(x.cs, i, 9) | (tax_sub(x.cs, i, 11) + 3) << 3)
        put(23 + i * 2, tax_sub(x.cs, i, 10) | (tax_sub(x.cs, i, 12) - 1) << 4)
      end
    elseif t == 3 then
      put(10, tax_lane3)
      for l = 1, 8 do
        local b = 0
        for s = 0, 15 do if lane_on(x, l, s) then b = b | 1 << s end end
        put(21 + l * 3, b & 127); put(22 + l * 3, b >> 7 & 127)
        put(23 + l * 3, b >> 14 | ((x.ln[l] and x.ln[l].m) and 4 or 0))
        put(47 + l, tax_sub(x.ln, l, 18))
      end
    elseif t == 4 then
      for i = 1, 12 do put(23 + i, x.w[i] or 0) end
      for i = 1, 16 do local e = x.buf[i] or 0; put(35 + i, e >> 4); put(51 + i, e & 15) end
    elseif t == 5 then
      put(10, tax_lane5)
      for l = 1, 8 do
        for s = 1, 16 do
          if l == 2 then put(87 + s, mx_val(x, l, s))
          elseif s % 2 == 0 then
            put(23 + (l - 1) * 8 + s // 2, mx_val(x, l, s - 1) | mx_val(x, l, s) << 3)
          end
        end
        put(104 + l, tax_sub(x.ml, l, 34))
      end
    elseif t == 8 then
      put(10, slot); put(59, song_on and 1 or 0); put(60, song_pos())
      for i = 1, 16 do
        local s = song[i]
        put(23 + i, s and s[1] or 0); put(39 + i, s and s[2] or 0)
      end
      for i = 0, 2 do
        local b = 0
        for j = 1, 7 do if pats[i * 7 + j] then b = b | 1 << (j - 1) end end
        put(56 + i, b)
      end
    end
  end,
}

P_LOADED.taxpage = true
