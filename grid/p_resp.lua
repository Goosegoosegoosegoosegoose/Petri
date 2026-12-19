-- p_resp.lua: Response, Petri's fourth engine: you play, Petri answers.
-- Part of petri.lua (see that file). The key map is in "docs/Response Mode.md".
--
-- The Tulip works out the answers (petri_answer.py): it has far more memory.
-- This file is the grid's side: a keyboard to play on, whose turn it is, the
-- settings, and playing the answers on time, through the mixer and mutes like
-- any other notes. One track at a time can answer.
--
-- PLAY tab: row 1 = whose turn (cyan = yours, magenta = Petri's, the bright
--   key is the beat), rows 2-6 = the keyboard, 3 notes of the scale up per row.
-- Row 7: 1 PLAY (again: its settings)  2 MORE  4 NOW  5 AGAIN  6 HUSH
--
-- Messages, all on channel 14 but the first (docs/Petri Tulip Link.md):
--   to the Tulip    AC  row, velocity    a key on the keyboard (0 = let go)
--                   BD  1-16 setting + 64 if it can go below 0
--                       24 step 0-127, 25 command, 26 the track that answers
--   from the Tulip  ED  when, 14 bits    BD 1 = length in ticks, 0 = until told
--                   9D  row, velocity    a note, with that time and length
--                   BD  2 hush, 3 whose turn, 4 / 5 a printed clip, 6 end a held note

local YOU, ANS = rgb(0, 230, 255, 6), rgb(255, 40, 255, 8)
GC.rsp = ANS
RP = {
  sp(1, 4, 1),    -- 1 style: answer, echo, canon, counterpoint
  sp(1, 32, 8),   -- 2 wait (canon: delay), in 16ths
  sp(-7, 7, 0),   -- 3 interval, notes of the scale
  sp(0, 3, 0),    -- 4 shape: keep, upside down, backwards, both
  sp(-4, 4, 0),   -- 5 density
  sp(0, 8, 6),    -- 6 resolve (counterpoint: how strict)
  sp(0, 8, 2),    -- 7 variation
  sp(-3, 3, 0),   -- 8 register, octaves
  sp(0, 4, 0),    -- 9 call length: off, 1, 2, 4, 8 bars
  sp(0, 3, 0),    -- 10 rhythm: keep, off the beat, half speed, double speed
  sp(0, 1, 1),    -- 11 manners: plays on, stops when you play
  sp(0, 1, 1),    -- 12 answers on the next beat, the next bar
  sp(0, 8, 0),    -- 13 your sound: 0 = the same track, 1-8
  sp(-4, 4, 0),   -- 14 loudness
  sp(0, 4, 2),    -- 15 keyboard octave
}
local function wake(r) r.p = with_defaults(r.p, RP); return r end
local function rsp(t)
  local tr = tracks[t or cur]
  if not tr.rsp then tr.rsp = wake({ p = {} }) end
  return tr.rsp
end
-- the track that answers
local function who() for t = 1, NT do if tracks[t].eng == "rsp" then return t end end end
local function you(t) local s = rsp(t).p[13]; return s > 0 and s or t or cur end
local function tell(cc, v) if link_on then midi_tx(0xBD, cc, v) end end

---------------------------------------------------------------- answers, on time
local e_at, e_ev = {}, {}      -- waiting: tick; row | velocity << 7 | length << 14
local ans = {}                 -- row -> the tick its light goes out
local turn = 0                 -- 0 your turn, 1 hearing you, 2 answering, 3 together
local at, gate, print_to = 0, 6, nil

function resp_clear(t)         -- note_off_all calls this
  if t and tracks[t].eng ~= "rsp" then return end
  e_at, e_ev, ans = {}, {}, {}
end

local function run(t, now, emit)
  if t ~= who() then return end
  if now % 6 == 0 then tell(24, now // 6 % 128) end
  for i = #e_at, 1, -1 do
    if e_at[i] <= now then
      local v, n = e_ev[i], #e_at
      e_at[i], e_ev[i] = e_at[n], e_ev[n]
      e_at[n], e_ev[n] = nil, nil
      local len = v >> 14
      if len == 0 then len = 8000 end          -- held until the Tulip says so
      emit(t, now, v & 127, v >> 7 & 127, len)
      ans[v & 127] = now + len
    end
  end
end

function resp_midi(b1, b2, b3)
  local t = who()
  if b1 == 0xED then at = b2 | b3 << 7
  elseif b1 == 0x9D then
    if print_to then print_to[at << 7 | b2] = gate | b3 << 8
    elseif t and playing and #e_at < 100 then
      local wait = (at - tick) % 768           -- times wrap around after 8 bars
      e_at[#e_at + 1] = tick + (wait > 640 and 0 or wait)
      e_ev[#e_ev + 1] = b2 | b3 << 7 | gate << 14
    end
  elseif b2 == 1 then gate = b3
  elseif b2 == 2 then if t then note_off_all(t) end
  elseif b2 == 3 then turn = b3; draw()
  elseif b2 == 4 and t then                    -- a printed clip, b3 bars long
    push_undo(t); print_to = {}
    tracks[t].len = clamp(b3, 1, 8) * 16
  elseif b2 == 5 and print_to and t then
    note_off_all(t)
    tracks[t].notes, tracks[t].eng, print_to = print_to, nil, nil
    changed(); link_dirty = true
    if gpage == "rsp" then gen_open(nil) end
    draw()
    ps("track %d: your call and the answer are in Biblion", t)
  elseif b2 == 6 and t then
    for i = 1, #e_ev do if e_ev[i] >> 14 == 0 then e_ev[i] = e_ev[i] | 3 << 14 end end
    for d, e in pairs(ans) do if e > tick + 2000 then ans[d] = nil end end
    gen_cut(t)
  end
end

ENG.rsp = { get = rsp, wake = wake, length = function() return 96 end, run = run }

---------------------------------------------------------------- the keyboard
local down = {}                -- keys being held: key -> row, note << 8, track << 16
local lit = {}                 -- row -> how many keys hold it

local function key_row(x, y)   -- which note of the scale is this key?
  if KIT_TRACKS[you()] then return x <= 6 and 13 + x or nil end
  local n = #SCALES[SCALE].s
  return rsp().p[15] * n + (6 - y) * (n > 7 and 5 or n < 7 and 2 or 3) + x - 1
end

-- a key is let go, whichever page is open by then. True if it was playing
function resp_up(x, y)
  local h = down[kid(x, y)]
  if not h then return false end
  local d = h & 255
  down[kid(x, y)], lit[d] = nil, lit[d] > 1 and lit[d] - 1 or nil
  if not lit[d] then
    midi_note_off(h >> 8 & 255, 0, h >> 16)
    if link_on then midi_tx(0xAC, d, 0) end
  end
  return true
end

local function key(x, y, z)
  local k = kid(x, y)
  if y == 1 or z == 0 or down[k] then return end
  local d, c = key_row(x, y), you()
  local n = d and d < 128 and note_for(c, d)
  if not n then return end
  if tracks[cur].eng ~= "rsp" then set_engine("rsp") end
  if not link_on then ps("Response needs the Tulip: it works out the answers") end
  gsel = nil
  down[k], lit[d] = d | n << 8 | c << 16, (lit[d] or 0) + 1
  midi_note_on(n, DEFAULT_VEL, c)
  if link_on then midi_tx(0xAC, d, DEFAULT_VEL) end
end

local function bar()           -- row 1: whose turn it is
  for x = 1, 16 do
    local c = (turn == 2 or turn == 3 and x % 2 == 0) and ANS or YOU
    if not playing then c = dim(C.play, pulse and 0.5 or 0.1)     -- press play first
    elseif gstep % 16 ~= x - 1 then c = dim(c, turn == 0 and 0.1 or 0.35) end
    led(x, 1, c)
  end
end
local function keys(y1, y2)
  local c = you()
  local n, kit = #SCALES[SCALE].s, KIT_TRACKS[c]
  local color = TRACK_RGB[c]
  for y = y1, y2 do
    for x = 1, 16 do
      local d, q = key_row(x, y), C.off
      if d and note_for(c, d) then
        q = dim(color, (kit or d % n == 0) and 0.35 or 0.08)
        if lit[d] then q = YOU
        elseif (ans[d] or 0) > tick and playing then q = ANS end
      end
      led(x, y, q)
    end
  end
end

---------------------------------------------------------------- the page
-- NOW: answer what you've played so far. AGAIN: the last answer once more.
-- HUSH: stop answering. (Row 11, NEW: a different answer to the same call.)
local TOOLS = { [4] = 1, [5] = 2, [6] = 3 }
local function touch() set_engine("rsp"); changed() end

PAGES.rsp = {
  eng = 3, spec = RP,
  tabs = {
    { c = YOU, { full = true, key = key, draw = function() bar(); keys(2, 6) end,
                 nav = function(d)   -- the setting you just touched, or else the octave
                   local id = gsel or 15
                   gen_set(id, rsp().p[id] + d)
                 end }, 1, 5 },
    { c = rgb(255, 190, 0, 4), 9, 13 },
  },
  top = function() bar(); keys(2, 2) end,
  topkey = key,
  tool = function(i, press)    -- keys 3-8 of row 7: their color, or a press
    if press then if TOOLS[i] then tell(25, TOOLS[i]) end return end
    if i == 4 then return dim(ANS, turn == 1 and 1 or 0.3)
    elseif i == 5 then return dim(ANS, 0.3)
    elseif i == 6 then return dim(C.danger, turn > 1 and 1 or 0.3) end
    return C.off
  end,
  can_nav = function() return false end,
  nav = function() end,
  pos = function() return playing and gstep % 16 or nil end,
  get = function(id) return rsp().p[id] end,
  set = function(id, v) rsp().p[id] = v; touch() end,
  reroll = function() tell(25, 5) end,
  print = function() tell(25, 4) end,
  state = function() end,
}

-- Every setting goes to the Tulip, whichever page is open. True if it sent any.
local sent, seen, seen_at = {}, nil, nil
function resp_state(again)
  if again then sent, seen = {}, nil; return end
  local t = who()
  local r = t and rsp(t)
  if r == seen and last_edit == seen_at then return false end
  local n = 0
  local function put(cc, v)
    if sent[cc] ~= v and n < 3 then sent[cc] = v; n = n + 1; tell(cc, v) end
  end
  put(26, t or 0)
  if r then
    for i = 1, #RP do put(i, r.p[i] + ((RP[i] & 31) < 8 and 64 or 0)) end
  end
  if n == 0 then seen, seen_at = r, last_edit end
  return n > 0
end

P_LOADED.resp = true
