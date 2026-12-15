-- loopygrid.lua
-- iii script for the FREEPOET 8x16 grid as a Loopy Pro controller.
-- No middleware. Every key sends its own note; Loopy Pro sends its
-- state feedback back on that same note and the grid lights the key.
--
-- COLORS: the FREEPOET grid shows each of its 16 levels as a color you
-- set in its calibration mode. This script treats the levels as a
-- palette (see PALETTE below and the setup guide).
--
-- WHAT THE LIGHTS MEAN
--   off              key not bound (Loopy has never answered it)
--   its own color    bound, its clip/action is off
--   color <-> white  Loopy reports it on (e.g. clip playing)
--   white blinking   you pressed it and Loopy hasn't confirmed yet
--   column 16, rows 1-4: beat counter from Loopy's MIDI clock
--
-- WHICH ITEM GETS WHICH COLOR (change KEY_COLOR below to taste)
--   columns 1-8, rows 1-4  clips: one color per track (column)
--   row 5, columns 1-8     mute   (mint)
--   row 6, columns 1-8     stop   (coral)
--   row 8: col 1 play (lime), col 2 stop all (coral),
--          cols 3-4 undo/redo (sky)
--   any other bound key    lavender
--
-- KEY -> NOTE: note = (row-1)*16 + (column-1), channel CH.
--
-- REPL helpers:
--   levels()      show the 16-color palette (column 1 = level 0)
--   redraw()      back to normal
--   forget()      clear the remembered bound keys
--   bright(n)     set whole-grid brightness 0-15 right now
--   watch(true)   print feedback values (only with diii connected)

---------------------------------------------------------------- settings
CH        = 1      -- channel for key notes (if Loopy shows ch 2, set 0)
SHOW_BEAT = true   -- reserve column 16 rows 1-4 for the beat counter
CONFIRM_TIMEOUT = 4.0  -- seconds a press blinks waiting for Loopy
BRIGHTNESS = 6     -- whole-grid brightness 0-15; colors are scaled by
                   -- (BRIGHTNESS+1)/16, so 6 = a bit under half

-- The palette: what each level should be set to in calibration mode.
-- Names only; the colors themselves live in the grid's calibration.
PALETTE = {
  off = 0,  dim = 1,
  red = 2,  orange = 3, yellow = 4, green = 5,
  cyan = 6, blue = 7,   purple = 8, pink = 9,
  mint = 10, coral = 11, lime = 12, sky = 13, lavender = 14,
  white = 15,
}
local P = PALETTE

TRACK_COLORS = { P.red, P.orange, P.yellow, P.green,
                 P.cyan, P.blue, P.purple, P.pink }

-- each key's own color
function KEY_COLOR(x, y)
  if x <= 8 and y <= 4 then return TRACK_COLORS[x] end
  if x <= 8 and y == 5 then return P.mint end
  if x <= 8 and y == 6 then return P.coral end
  if y == 8 and x == 1 then return P.lime end
  if y == 8 and x == 2 then return P.coral end
  if y == 8 and (x == 3 or x == 4) then return P.sky end
  return P.lavender
end

-- Optional: exact palette color for specific feedback values, e.g.
--   VALUE_LEVEL = { [64] = P.yellow }
VALUE_LEVEL = {}
-- Feedback values that should blink fast in the key's color, e.g.
--   BLINK_VALUES = { [100] = true }
BLINK_VALUES = {}

---------------------------------------------------------------- state
value   = {}   -- value[n] = last feedback value from Loopy (nil = none)
bound   = {}   -- bound[n+1] = 1 if Loopy has ever sent feedback for n
waiting = {}   -- waiting[n] = time the key was pressed, until confirmed
held    = {}   -- held[n] = true while key is down
for i = 1, 128 do bound[i] = 0 end

running     = false
tick        = -1
blink       = false   -- fast toggle, every 0.15 s
pulse       = false   -- slow toggle, every 0.3 s
ticks       = 0
watching    = false
dirty       = false
show_levels = false

local function note(x, y) return (y - 1) * 16 + (x - 1) end
local function is_beat_key(x, y) return SHOW_BEAT and x == 16 and y <= 4 end

---------------------------------------------------------------- saving
pset_init("loopygrid")

local function load()
  local d = pset_read(1)
  if d and d.b then
    for i = 1, 128 do bound[i] = d.b[i] or 0 end
  end
end

-- flash writes can stall briefly: never write while the transport runs
local function save()
  if running then dirty = true; return end
  pset_write(1, { b = bound })
  dirty = false
end

---------------------------------------------------------------- drawing
local function level_for(x, y, n)
  local own = KEY_COLOR(x, y)
  if held[n] then return P.white end
  if waiting[n] then return blink and P.white or P.off end
  local v = value[n]
  if v == nil then
    return (bound[n + 1] == 1) and own or P.off
  end
  if BLINK_VALUES[v] then return blink and own or P.off end
  if VALUE_LEVEL[v] then return VALUE_LEVEL[v] end
  if v == 0 then return own end
  return pulse and P.white or own
end

function draw()
  if show_levels then
    for x = 1, 16 do
      for y = 1, 8 do grid_led(x, y, x - 1) end
    end
    grid_refresh()
    return
  end
  grid_led_all(0)
  for y = 1, 8 do
    for x = 1, 16 do
      if not is_beat_key(x, y) then
        grid_led(x, y, level_for(x, y, note(x, y)))
      end
    end
  end
  if SHOW_BEAT then
    local beat = running and (math.floor(tick / 24) % 4) or -1
    for i = 1, 4 do
      grid_led(16, i, (beat == i - 1) and P.lime or P.dim)
    end
  end
  grid_refresh()
end

function levels() show_levels = true; draw() end
function redraw() show_levels = false; draw() end

function forget()
  for i = 1, 128 do bound[i] = 0; value[i - 1] = nil end
  save(); draw()
end

function bright(n)
  BRIGHTNESS = math.max(0, math.min(15, n))
  grid_intensity(BRIGHTNESS)
end

function watch(on) watching = on and true or false end

---------------------------------------------------------------- keys
event_grid = function(x, y, z)
  if is_beat_key(x, y) then return end
  local n = note(x, y)
  if z == 1 then
    held[n] = true
    waiting[n] = get_time()
    midi_note_on(n, 127, CH)
  else
    held[n] = nil
    midi_note_off(n, 0, CH)
  end
  draw()
end

---------------------------------------------------------------- midi in
local function feedback(n, v)
  if watching then
    ps("feedback: col %d row %d (note %d) value %d",
       n % 16 + 1, math.floor(n / 16) + 1, n, v)
  end
  value[n] = v
  waiting[n] = nil
  if bound[n + 1] ~= 1 then bound[n + 1] = 1; save() end
end

event_midi = function(b1, b2, b3)
  if b1 == 0xF8 then                       -- clock
    if running then
      tick = tick + 1
      if tick % 6 == 0 then draw() end
    end
    return
  elseif b1 == 0xFA then running = true; tick = -1; draw(); return
  elseif b1 == 0xFB then running = true; draw(); return
  elseif b1 == 0xFC then
    running = false
    if dirty then save() end
    draw(); return
  end

  local kind = b1 - (b1 % 16)
  if kind == 0x90 then                     -- note on (vel 0 = off)
    feedback(b2, b3 or 0); draw()
  elseif kind == 0x80 then                 -- note off
    feedback(b2, 0); draw()
  end
end

---------------------------------------------------------------- go
load()
grid_intensity(BRIGHTNESS)
blinker = metro.init(function()
  blink = not blink
  ticks = ticks + 1
  if ticks % 2 == 0 then pulse = not pulse end
  local now = get_time()
  for n, t in pairs(waiting) do
    if now - t > CONFIRM_TIMEOUT then waiting[n] = nil end
  end
  draw()
end, 0.15)
blinker:start()
draw()
