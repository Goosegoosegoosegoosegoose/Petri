-- petri_link.lua: Petri link test v0.1 (grid side)
-- One track, one bar, 7 rows of C major (C4 on the bottom row).
-- Tap a key in rows 1-7 to add or remove a note.
-- The iPad (ipad/petri_link.mozaic) owns the pattern: the grid sends
-- a request and lights a key only when the iPad confirms it.
-- Row 8: x1 = playing light, x16 = link light (tap it to re-link).
-- Upload with diii:  u petri_link.lua

local CH = 16                 -- link channel
local CC_STATUS = 0xB0 + CH - 1
local SCALE = {0, 2, 4, 5, 7, 9, 11}
local BASE = 60

local notes = {}              -- mirror: notes[pos * 128 + pitch] = {len, vel}
local reg = {}                -- registers from the iPad, by CC number
local playhead = -1           -- in ticks; -1 = stopped
local linked = false

local function row_pitch(y)   -- y = 7 is the bottom row
  return BASE + SCALE[8 - y]
end

local function pitch_row(p)
  for y = 1, 7 do
    if row_pitch(y) == p then return y end
  end
  return nil
end

local function r(n) return reg[n] or 0 end

local function send(cc, v) midi_cc(cc, v, CH) end

local function request(cmd, pos, pitch)
  send(1, 0)                             -- track 1
  send(2, math.floor(pos / 128)); send(3, pos % 128)
  send(4, pitch)
  send(5, 0); send(6, 4)                 -- length: one 16th
  send(7, 100)                           -- velocity
  send(20, cmd)
end

local function hello()
  linked = false
  send(7, 1); send(20, 30)               -- HELLO, protocol version 1
end

local function redraw()
  grid_led_all(0)
  if playhead >= 0 then
    local col = math.floor(playhead / 4) % 16 + 1
    for y = 1, 7 do grid_led(col, y, 3) end
  end
  for key, _ in pairs(notes) do
    local pos, pitch = math.floor(key / 128), key % 128
    local y = pitch_row(pitch)
    local x = math.floor(pos / 4) + 1
    if y and x >= 1 and x <= 16 then grid_led(x, y, 15) end
  end
  grid_led(1, 8, playhead >= 0 and 15 or 8)
  grid_led(16, 8, linked and 15 or 5)
  grid_refresh()
end

local function run(cmd)
  local pos = r(2) * 128 + r(3)
  local key = pos * 128 + r(4)
  if cmd == 1 then                         -- NOTE_ADD
    notes[key] = {r(5) * 128 + r(6), r(7)}
  elseif cmd == 2 then                     -- NOTE_REMOVE
    notes[key] = nil
  elseif cmd == 6 or cmd == 11 then        -- TRACK_CLEAR / DUMP_BEGIN
    notes = {}
  elseif cmd == 31 then                    -- HELLO_ACK
    linked = true
    send(1, 127); send(20, 10)             -- DUMP_REQUEST, all tracks
  end
  redraw()
end

function event_midi(b1, b2, b3)
  if b1 ~= CC_STATUS then return end
  reg[b2] = b3
  if b2 == 20 then
    run(b3)
  elseif b2 == 42 then                     -- PLAYHEAD_LO
    playhead = r(41) * 128 + b3
    redraw()
  elseif b2 == 43 then                     -- STATE
    if b3 % 2 == 0 then playhead = -1 end
    redraw()
  end
end

function event_grid(x, y, z)
  if z ~= 1 then return end
  if y <= 7 then
    local pos = (x - 1) * 4
    local pitch = row_pitch(y)
    if notes[pos * 128 + pitch] then
      request(2, pos, pitch)               -- NOTE_REMOVE
    else
      request(1, pos, pitch)               -- NOTE_ADD
    end
  elseif x == 16 then
    hello()
    redraw()
  end
end

redraw()
hello()
