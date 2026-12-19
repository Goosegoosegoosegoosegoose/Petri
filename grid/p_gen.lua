-- p_gen.lua: the part the two generator pages share (EUC, after the Torso T-1,
-- and Taxis, after the OXI One): playing generated notes on time, printing to the
-- Biblion, patterns, the song and saving. Part of petri.lua.
--
-- tracks[t].eng says what plays a track: nil = Biblion, "eu", "tax", "rsp".
-- tracks[t].eu / .tax / .rsp hold the settings, tracks[t].rt where it is right now.

-- 1/1 1/2 1/4 1/8 1/16 1/32 1/64, then triplets 1/3 1/6 1/12 1/24 1/48,
-- in half clock ticks (a quarter note is 24 ticks)
DIV = { 192, 96, 48, 24, 12, 6, 3, 64, 32, 16, 8, 4 }
ENG = {}       -- the engines: ENG.eu, ENG.tax, ENG.rsp
GEN_TICK = {}  -- more to do on every clock tick (arpeggiator, LFO)

local min, max, floor = math.min, math.max, math.floor
function clamp(v, lo, hi) return v < lo and lo or (v > hi and hi or v) end
function round(x) return floor(x + 0.5) end
-- does step i (from 0) get one of the evenly spread pulses?
function euclid(steps, pulses, rotate, i)
  return ((i - rotate) % steps) * pulses % steps < pulses
end
-- A setting's lowest, highest and start value and its kind, as one number
-- (a table for each would take about 5 KB of the grid's memory)
function sp(lo, hi, def, kind) return (lo + 8) | hi << 5 | (def + 8) << 12 | (kind or 0) << 20 end
function sp_of(n) return (n & 31) - 8, n >> 5 & 127, (n >> 12 & 255) - 8, n >> 20 end
-- a settings table that falls back to the start values in def
function with_defaults(p, specs)
  return setmetatable(p or {}, { __index = function(_, id) return sp_def(specs, id) end })
end
function sp_def(specs, id)
  local n = specs[id]
  return n and (n >> 12 & 255) - 8
end
-- the scale step for note i of octave o (kit tracks: their rows)
function gen_deg(t, o, i)
  if KIT_TRACKS[t] then return o * 7 + i end
  return o * #SCALES[SCALE].s + i
end

---------------------------------------------------------------- notes on time
local q_at, q_ev = {}, {}     -- to start: tick; note | vel << 7 | channel-1 << 14 | gate << 18
                              -- (gate: 13 bits. The top bit = the mixer is done with it)
local off_at, off_n = {}, {}  -- to end: tick; note | channel-1 << 7

local function drop(a, b, i)
  local n = #a
  a[i], b[i] = a[n], b[n]
  a[n], b[n] = nil, nil
end

function gen_sound(ch, n, v, gate)
  local key = n | ((ch - 1) << 7)
  for i = #off_n, 1, -1 do
    if off_n[i] == key then midi_note_off(n, 0, ch); drop(off_at, off_n, i) end
  end
  midi_note_on(n, v, ch)
  off_at[#off_at + 1] = tick + gate
  off_n[#off_n + 1] = key
end

-- every note ends up here. The live mixer (p_mix.lua) may change it first
function gen_out(ch, n, v, gate)
  if not (mix_note and mix_note(ch, n, v, gate)) then gen_sound(ch, n, v, gate) end
end

function gen_cut(t)                -- end notes that were to be held until told (p_resp.lua)
  for i = 1, #off_n do
    if (off_n[i] >> 7) + 1 == t and off_at[i] > tick + 2000 then off_at[i] = tick end
  end
end

function drop_rest(t, n)           -- forget the mixer's repeats of this note
  local key = 1 << 13 | (t - 1) << 7 | n     -- top bit, channel, note
  for i = #q_ev, 1, -1 do
    local e = q_ev[i]
    if (e >> 31 & 1) << 13 | (e >> 14 & 15) << 7 | e & 127 == key then drop(q_at, q_ev, i) end
  end
end

function drop_waiting(t, from)     -- from = only notes starting then or later
  for i = #q_ev, 1, -1 do
    if (t == nil or (q_ev[i] >> 14) & 15 == t - 1) and (not from or q_at[i] >= from) then drop(q_at, q_ev, i) end
  end
end

-- queue one note: start tick, scale step, velocity, length in ticks
local function emit(t, at, deg, v, gate)
  if tracks[t].follow and follow_chord then deg = follow_chord(t, deg) end
  local n = note_for(t, deg)
  if n and #q_at < 200 then
    q_at[#q_at + 1] = at
    q_ev[#q_ev + 1] = n | (clamp(floor(v), 1, 127) << 7) | ((t - 1) << 14) | (clamp(gate, 1, 8000) << 18)
  end
end

-- the same for a note that's already worked out (trigs on Biblion; with
-- final, the mixer's repeats and swing)
function gen_later(t, at, n, v, gate, final)
  q_at[#q_at + 1] = at
  q_ev[#q_ev + 1] = n | (v << 7) | ((t - 1) << 14) | (clamp(gate, 1, 8000) << 18) | (final and 1 << 31 or 0)
end

local roll_off_all = note_off_all
function note_off_all(ch)
  for i = #off_n, 1, -1 do
    local c = (off_n[i] >> 7) + 1
    if ch == nil or c == ch then midi_note_off(off_n[i] & 127, 0, c); drop(off_at, off_n, i) end
  end
  drop_waiting(ch)
  if arp_clear then arp_clear(ch) end
  if resp_clear then resp_clear(ch) end
  roll_off_all(ch)
end

local function nothing() end
function gen_tick()            -- every clock tick, after Biblion
  for i = #off_n, 1, -1 do
    if off_at[i] <= tick then
      midi_note_off(off_n[i] & 127, 0, (off_n[i] >> 7) + 1)
      drop(off_at, off_n, i)
    end
  end
  for t = 1, NT do
    local tr = tracks[t]
    if tr.eng then ENG[tr.eng].run(t, tick, tr.mute and nothing or emit) end
  end
  for i = #q_at, 1, -1 do
    if q_at[i] and q_at[i] <= tick then
      local ev = q_ev[i]
      drop(q_at, q_ev, i)
      local ch, n, v, gate = ((ev >> 14) & 15) + 1, ev & 127, (ev >> 7) & 127, ev >> 18 & 8191
      if ev >> 31 & 1 == 1 then gen_sound(ch, n, v, gate)
      elseif not (arp_take and arp_take(ch, n, v, gate)) then gen_out(ch, n, v, gate) end
    end
  end
  for _, f in ipairs(GEN_TICK) do f() end
end

function gen_reset(t) tracks[t].rt = {} end
for t = 1, NT do gen_reset(t) end
local roll_start = start
function start(ext)
  for t = 1, NT do gen_reset(t) end
  roll_start(ext)
end

-- Writes what the engine plays into Biblion (in 16ths) and gives the
-- track back to Biblion, to edit by hand. Undo brings the old notes back.
function gen_print(t)
  local tr = tracks[t]
  if not tr.eng then return end
  local run = ENG[tr.eng].run
  local len = clamp((ENG[tr.eng].length(t) // 6 + 15) // 16 * 16, 16, MAX_LEN)
  push_undo(t)
  note_off_all(t)
  gen_reset(t)
  local notes = {}
  local function take(_, at, deg, v, gate)
    if tr.follow and follow_chord then deg = follow_chord(t, deg) end
    local s = at // 6
    if s < len and deg >= 0 and deg < 128 then
      notes[(s << 7) | deg] = clamp(round(gate / 6), 1, len - s) | (clamp(floor(v), 1, 127) << 8)
    end
  end
  for at = 0, len * 6 - 1 do run(t, at, take) end
  gen_reset(t)
  tr.notes, tr.len, tr.eng = notes, len, nil
  changed()
  link_dirty = true
  ps("track %d printed to Biblion (%d steps)", t, len)
end

---------------------------------------------------------------- saving
-- Settings are written as small Lua tables. Start values aren't written.
local function ser(v)
  if type(v) ~= "table" then return type(v) == "string" and '"' .. v .. '"' or tostring(v) end
  local a, n = {}, #v
  for i = 1, n do a[i] = ser(v[i]) end
  for k, x in pairs(v) do
    if not (math.type(k) == "integer" and k > 0 and k <= n) and (type(x) ~= "table" or next(x) ~= nil) then
      a[#a + 1] = (type(k) == "string" and k or "[" .. k .. "]") .. "=" .. ser(x)
    end
  end
  return "{" .. table.concat(a, ",") .. "}"
end
local function des(s)
  local f = load("return " .. s, "=s", "t", {})
  local ok, v = pcall(f)
  return ok and type(v) == "table" and v or nil
end
function gen_pack(t)
  local tr = tracks[t]
  return ser({ eng = tr.eng, follow = tr.follow, eu = tr.eu, tax = tr.tax, rsp = tr.rsp })
end
function gen_unpack(t, s)
  local d, tr = des(s), tracks[t]
  if not d then return end
  if tr.eng ~= d.eng then note_off_all(t); gen_reset(t) end
  tr.eng, tr.follow = ENG[d.eng] and d.eng, d.follow   -- an engine that is not loaded: Biblion
  for name, e in pairs(ENG) do tr[name] = d[name] and e.wake(d[name]) or nil end
end

---------------------------------------------------------------- patterns, song
-- 16 patterns: the generator settings of all 8 tracks. Biblion notes stay put.
-- Each is a file of its own, to save memory: pats[slot] is true, or the texts
-- themselves until they're saved.
pats, pat, pat_next = {}, nil, nil   -- slot -> see above; playing; queued
chain = {}                           -- patterns to play in turn, a bar each
song, song_on = {}, false            -- slot -> { pattern, bars }
local chain_i, song_i, song_left = 0, 0, 0

function pat_store(slot)
  local a = {}
  for t = 1, NT do a[t] = gen_pack(t) end
  pats[slot], pat = a, slot
  changed()
end
local ready_slot, ready              -- the next pattern, read ahead of time
local function get_ready(slot)
  if slot == ready_slot or pats[slot] ~= true then return end
  local s, a = fs_read_file("petri_p" .. slot .. ".txt"), {}
  for line in (s or ""):gmatch("[^\n\0]+") do
    if #a < NT then a[#a + 1] = line end
  end
  ready_slot, ready = slot, a
end
function pat_recall(slot)
  if not pats[slot] then return end
  get_ready(slot)
  local a = pats[slot] == true and ready or pats[slot]
  if #a < NT then ps("couldn't read pattern %d", slot); return end
  for t = 1, NT do
    note_off_all(t)
    gen_unpack(t, a[t])
    gen_reset(t)
  end
  pat, ready_slot, ready = slot, nil, nil
end
-- half a bar early: read the pattern the next bar needs
local function look_ahead()
  if pat_next then get_ready(pat_next)
  elseif song_on then
    if song_left > 0 then return end
    for i = 1, 16 do
      local s = song[(song_i + i - 1) % 16 + 1]
      if s and pats[s[1]] then
        if s[1] ~= pat then get_ready(s[1]) end
        return
      end
    end
  elseif #chain > 1 then
    local n = chain[chain_i % #chain + 1]
    if n ~= pat then get_ready(n) end
  end
end
GEN_TICK[1] = function() if tick % 96 == 48 then look_ahead() end end
function pat_pick(slot)      -- now when stopped, on the next bar when playing
  if not pats[slot] then return end
  if playing then pat_next = slot else pat_recall(slot); changed() end
end
function next_bar()
  if tick == 0 then chain_i, song_i, song_left = 0, 0, 0 end
  if pat_next then
    pat_recall(pat_next); pat_next = nil
  elseif song_on then
    if song_left == 0 then
      for _ = 1, 16 do
        song_i = song_i % 16 + 1
        local s = song[song_i]
        if s and pats[s[1]] then
          song_left = s[2]
          if s[1] ~= pat then pat_recall(s[1]) end
          break
        end
      end
    end
    song_left = max(0, song_left - 1)
  elseif #chain > 1 then
    chain_i = chain_i % #chain + 1
    if chain[chain_i] ~= pat then pat_recall(chain[chain_i]) end
  end
end
function song_pos() return song_on and playing and song_i or 0 end

-- write patterns that are only in memory to their files. True if there were any
function pat_files()
  local any = false
  for s = 1, 16 do
    if type(pats[s]) == "table" then
      fs_write_file("petri_p" .. s .. ".txt", glue(pats[s], "\n"))
      pats[s], any = true, true
      if ready_slot == s then ready_slot = nil end
    end
  end
  return any
end

local FILE = "petri_gen.txt"
local roll_save = save
function save()
  collectgarbage()                 -- saving needs the most memory of all
  roll_save()
  collectgarbage()
  pat_files()
  local a = { "1" }
  for t = 1, NT do a[#a + 1] = gen_pack(t) end
  local used = {}
  for s = 1, 16 do
    if pats[s] then used[#used + 1] = s end
  end
  a[#a + 1] = ser({ song = song, chain = chain, pats = used })
  fs_write_file(FILE, glue(a, "\n"))
end
function gen_load()
  local s = fs_read_file(FILE)
  if not s then return end
  local n = 0
  for line in s:gmatch("[^\n\0]+") do
    if n > NT then
      local d = des(line) or {}
      song, chain = d.song or {}, d.chain or {}
      for _, p in ipairs(d.pats or {}) do pats[p] = true end
      return
    elseif n > 0 then gen_unpack(n, line) end
    n = n + 1
  end
end

P_LOADED.gen = true
