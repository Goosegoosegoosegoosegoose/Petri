-- petri.lua
-- Piano roll sequencer for the FREEPOET 8x16 grid (iii mode).
-- The grid holds the patterns, draws the piano roll and sends MIDI notes
-- over USB. Track 1 plays on MIDI channel 1, track 2 on channel 2, etc.
--
-- COLOR ZONES: every kind of control has its own color, so you can find a
-- whole group at a glance instead of memorizing pads.
--
-- MAIN PAGE
--   rows 1-7   piano roll: each row is a note of the scale (top = highest),
--              each column a step. Notes are in the track's color.
--              Root-note rows have a faint white band, 5th rows a fainter one.
--   row 8      toolbar:
--     1-8      TRACKS, each in its own color (= the color of its notes)
--     9        (dark gap)
--     10-13    NAVIGATION, steel blue: left, right, down, up
--     14       (dark gap)
--     15       SET, amber: tap to open / close the settings page
--     16       PLAY, green: play / stop, flashes white on the beat
--
-- SETTINGS PAGE (tap SET; the toolbar stays the same)
--   row 1      SCALE, purple: major, minor, dorian, mixolydian, pentatonic,
--              chromatic. The current one is bright.
--   rows 2-3   ROOT, laid out like a piano: row 3 = C D E F G A B (white keys),
--              row 2 = C# D# _ F# G# A# (black keys). Current root is gold.
--   row 4      VIEW, cyan: keys 1-3 zoom (1, 2, 4 steps per key);
--              keys 6-13 clip length (16, 32 ... 128 steps)
--   row 5      OCTAVE, steel blue: key 1 down, key 2 up
--   row 7      MUTES: keys 1-8, track color = playing, dark = muted
--
-- EDITING
--   tap an empty key        add a note (you hear it when stopped)
--   tap a note              remove it
--   hold a note, tap a key further right in its row   set its length
--   hold a note, press down / up                      velocity down / up
--
-- CLOCK
--   Play runs the grid's own clock at BPM and sends MIDI clock, start and
--   stop, so apps on the iPad can follow it. If the grid receives MIDI
--   start + clock instead, it follows that.
--
-- DRUM KIT TRACKS
--   Tracks listed in KIT_TRACKS ignore the scale: each row sends a fixed
--   note. Track 6 sends notes 36-41 on its bottom six rows, one per
--   Gentle Wham voice (A-F, via the Tulip). Kit rows have a faint band.
--
-- FIRMWARE: with the RGB firmware (FP-Grid-260826-rgb) every key gets its
-- exact color from the color tables below. On stock firmware it falls back
-- to the 16-level calibration palette (the 4th number in each color).
--
-- Patterns save themselves on the grid whenever it's stopped.
--
-- REPL helpers:
--   bpm(110)    set tempo         info()      show tempo, scale, root
--   clear()     clear this track  clear(3)    clear track 3
--   colors()    show the colors   redraw()    back to normal
--   bright(n)   brightness 0-15   rgb_on()    true if per-key RGB works

---------------------------------------------------------------- settings
BPM         = 120
BRIGHTNESS  = 8      -- whole-grid brightness 0-15
CLOCK_OUT   = true   -- send MIDI clock/start/stop when playing
DEFAULT_VEL = 100
BASE_NOTE   = 24     -- the scale's lowest root is ROOT above this (C1)

NOTE_NAMES = { "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" }
SCALES = {
  { name = "major",      s = { 0, 2, 4, 5, 7, 9, 11 } },
  { name = "minor",      s = { 0, 2, 3, 5, 7, 8, 10 } },
  { name = "dorian",     s = { 0, 2, 3, 5, 7, 9, 10 } },
  { name = "mixolydian", s = { 0, 2, 4, 5, 7, 9, 10 } },
  { name = "pentatonic", s = { 0, 3, 5, 7, 10 } },
  { name = "chromatic",  s = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 } },
}
ROOT  = 0   -- 0 = C ... 11 = B
-- Kit tracks: track = { note on the bottom row, number of kit rows }
KIT_TRACKS = { [6] = { base = 36, size = 6 } }
SCALE = 2   -- index into SCALES (2 = minor)

---------------------------------------------------------------- colors
-- Each color is { red, green, blue, stock-firmware palette level }.
-- Red/green/blue are 0-255. Change them freely.
TRACK_RGB = {
  { 255,   0,   0, 2 },   -- 1 red
  { 255, 110,   0, 3 },   -- 2 orange
  { 255, 230,   0, 4 },   -- 3 yellow
  {   0, 255,  40, 5 },   -- 4 green
  {   0, 230, 255, 6 },   -- 5 cyan
  {   0,  50, 255, 7 },   -- 6 blue
  { 160,   0, 255, 8 },   -- 7 purple
  { 255,   0, 150, 9 },   -- 8 pink
}
C = {
  off     = {   0,   0,   0,  0 },
  white   = { 255, 255, 255, 15 },   -- held key, playhead on a note
  tail    = {  70,  70,  70, 10 },   -- held part of a note, playhead
  band    = {  34,  34,  34,  1 },   -- root-note rows
  band5   = {  12,  12,  12,  1 },   -- 5th rows
  nav     = {  70, 100, 170, 13 },   -- navigation keys (steel blue)
  set     = { 230, 150,  40, 11 },   -- SET key (amber)
  set_on  = { 255, 210, 120, 15 },   -- SET while the settings page is open
  play    = {   0, 200,   0, 12 },   -- play key
  scale   = {  60,   0, 110,  8 },   -- scale choices
  scale_on= { 190,  90, 255, 14 },   -- current scale
  whitek  = {  80,  80,  80, 10 },   -- root picker: white keys
  blackk  = {  20,  30,  90,  7 },   -- root picker: black keys
  root_on = { 255, 190,   0,  4 },   -- current root
  view    = {   0,  70,  70,  6 },   -- zoom / clip length choices
  view_on = {  80, 255, 255,  6 },   -- current zoom / length
  muted   = {  10,  10,  10,  1 },   -- muted track
}

-- a dimmer version of a color (for the stock palette: the "dim" level).
-- Results are cached so redraws don't create new tables (saves memory).
local dim_cache = {}
local function dim(c, f)
  f = f or 0.25
  local byc = dim_cache[c]
  if not byc then byc = {}; dim_cache[c] = byc end
  local d = byc[f]
  if not d then
    d = { math.floor(c[1] * f), math.floor(c[2] * f), math.floor(c[3] * f), 1 }
    byc[f] = d
  end
  return d
end

ZOOMS = { 1, 2, 4 }
NT, COLS, ROWS = 8, 16, 7
MAX_LEN = 128

-- toolbar keys (row 8)
K_NAV_L, K_NAV_R, K_NAV_D, K_NAV_U = 10, 11, 12, 13
K_SET, K_PLAY = 15, 16

---------------------------------------------------------------- color output
local HAS_RGB = (grid_led_rgb ~= nil)
function rgb_on() return HAS_RGB end

local function led(x, y, c)
  c = c or C.off
  if HAS_RGB then
    grid_led_rgb(x, y, c[1], c[2], c[3])
  else
    grid_led(x, y, c[4])
  end
end

---------------------------------------------------------------- state
tracks = {}
for t = 1, NT do tracks[t] = { len = 16, mute = false, notes = {}, view = 14 } end

cur        = 1      -- selected track
view_step  = 0      -- first step shown (0-based)
zoom_i     = 1
view_deg   = 14     -- scale degree on the bottom row
playing    = false
external   = false  -- following incoming MIDI clock
tick       = 0      -- 24 per quarter note since start
gstep      = -1     -- current 16th-note step since start
on_notes   = {}     -- sounding notes: { n, ch, off }
held       = nil    -- the note key being held
skip_up    = {}     -- key releases to ignore
settings   = false  -- settings page open (SET key)
pulse      = false
dirty      = false
last_edit  = 0
show_levels = false

local function zoom() return ZOOMS[zoom_i] end
local function kid(x, y) return x * 100 + y end

---------------------------------------------------------------- notes
function deg_note(d)
  if d < 0 then return nil end
  local sc = SCALES[SCALE].s
  local n = #sc
  local note = BASE_NOTE + ROOT + (d // n) * 12 + sc[d % n + 1]
  if note > 127 then return nil end
  return note
end

-- the MIDI note a track plays for a row's degree
function note_for(t, d)
  local kit = KIT_TRACKS[t]
  if kit then
    local n = kit.base + d - 14
    if n < 0 or n > 127 then return nil end
    return n
  end
  return deg_note(d)
end

local function clamp_view()
  local n = #SCALES[SCALE].s
  if view_deg < 0 then view_deg = 0 end
  while view_deg > 0 and note_for(cur, view_deg + ROWS - 1) == nil do
    view_deg = view_deg - 1
  end
  local page = COLS * zoom()
  local len = tracks[cur].len
  view_step = (view_step // page) * page
  if view_step >= len then view_step = ((len - 1) // page) * page end
  if view_step < 0 then view_step = 0 end
  return n
end

local function get_note(t, s, d)
  local row = tracks[t].notes[s]
  return row and row[d]
end

local function set_note(t, s, d, nt)
  local notes = tracks[t].notes
  if nt then
    notes[s] = notes[s] or {}
    notes[s][d] = nt
  elseif notes[s] then
    notes[s][d] = nil
    if next(notes[s]) == nil then notes[s] = nil end
  end
  dirty = true
  last_edit = get_time()
end

local function note_off_all(ch)
  for i = #on_notes, 1, -1 do
    local o = on_notes[i]
    if ch == nil or o.ch == ch then
      midi_note_off(o.n, 0, o.ch)
      table.remove(on_notes, i)
    end
  end
end

local function play_note(n, v, ch, off)
  for i = #on_notes, 1, -1 do        -- retrigger: end the old one first
    local o = on_notes[i]
    if o.n == n and o.ch == ch then
      midi_note_off(n, 0, ch)
      table.remove(on_notes, i)
    end
  end
  midi_note_on(n, v, ch)
  on_notes[#on_notes + 1] = { n = n, ch = ch, off = off }
end

---------------------------------------------------------------- saving
pset_init("petri")

function save()
  local d = { bpm = BPM, root = ROOT, scale = SCALE, len = {}, mute = {}, n = {} }
  for t = 1, NT do
    local tr = tracks[t]
    d.len[t] = tr.len
    d.mute[t] = tr.mute and 1 or 0
    for s, row in pairs(tr.notes) do
      for deg, nt in pairs(row) do
        local k = #d.n
        d.n[k + 1] = t; d.n[k + 2] = s; d.n[k + 3] = deg
        d.n[k + 4] = nt.l; d.n[k + 5] = nt.v
      end
    end
  end
  pset_write(1, d)
  dirty = false
end

local function load()
  local d = pset_read(1)
  if not d then return end
  BPM = d.bpm or BPM
  ROOT = d.root or ROOT
  SCALE = d.scale or SCALE
  for t = 1, NT do
    tracks[t].len = (d.len and d.len[t]) or 16
    tracks[t].mute = (d.mute and d.mute[t] == 1) or false
  end
  local n = d.n or {}
  for i = 1, #n, 5 do
    local t, s, deg = n[i], n[i + 1], n[i + 2]
    tracks[t].notes[s] = tracks[t].notes[s] or {}
    tracks[t].notes[s][deg] = { l = n[i + 3], v = n[i + 4] }
  end
  dirty = false
end

---------------------------------------------------------------- clock
local function do_step()
  gstep = tick // 6
  for i = #on_notes, 1, -1 do
    local o = on_notes[i]
    if o.off and o.off <= gstep then
      midi_note_off(o.n, 0, o.ch)
      table.remove(on_notes, i)
    end
  end
  for t = 1, NT do
    local tr = tracks[t]
    if not tr.mute then
      local row = tr.notes[gstep % tr.len]
      if row then
        for deg, nt in pairs(row) do
          local n = note_for(t, deg)
          if n then play_note(n, nt.v, t, gstep + nt.l) end
        end
      end
    end
  end
  draw()
end

local function clock_tick()
  if tick % 6 == 0 then do_step() end
  tick = tick + 1
end

clk = metro.init(function()
  if CLOCK_OUT then midi_tx(0xF8) end
  clock_tick()
end, 60 / (BPM * 24))

local function start(ext)
  note_off_all()
  tick, gstep = 0, -1
  playing, external = true, ext
  if not ext then
    if CLOCK_OUT then midi_tx(0xFA) end
    clk:start(60 / (BPM * 24))
  end
  draw()
end

local function stop()
  if not external then
    clk:stop()
    if CLOCK_OUT then midi_tx(0xFC) end
  end
  playing = false
  note_off_all()
  gstep = -1
  if dirty then save() end
  draw()
end

---------------------------------------------------------------- state out
-- Sends Petri's state as CCs on STATE_CH so a display (the Tulip) can show
-- what's going on: scale, root, track, page, zoom, tempo.
STATE_OUT = true
STATE_CH  = 16
local last_state = {}
local function state_cc(cc, v)
  if last_state[cc] ~= v then
    midi_cc(cc, v, STATE_CH)
    last_state[cc] = v
  end
end
local function send_state()
  if not STATE_OUT then return end
  state_cc(100, SCALE); state_cc(101, ROOT); state_cc(102, cur)
  state_cc(103, settings and 1 or 0); state_cc(104, zoom_i)
  state_cc(105, BPM // 128); state_cc(106, BPM % 128)
  state_cc(107, tracks[cur].len // 16); state_cc(108, playing and 1 or 0)
end

---------------------------------------------------------------- drawing
local function draw_colors()
  -- top row: the main colors; rows 3-6: big blocks of the 8 track colors
  for x = 1, 16 do for y = 1, 8 do led(x, y, C.off) end end
  local list = { C.white, C.tail, C.band, C.nav, C.set, C.set_on, C.play,
                 C.scale, C.scale_on, C.whitek, C.blackk, C.root_on, C.view, C.view_on }
  for i, c in ipairs(list) do led(i, 1, c) end
  for t = 1, NT do
    for y = 3, 6 do led(t * 2 - 1, y, TRACK_RGB[t]); led(t * 2, y, TRACK_RGB[t]) end
  end
  grid_refresh()
end

local function draw_toolbar()
  for t = 1, NT do
    local c = tracks[t].mute and dim(TRACK_RGB[t], 0.12) or TRACK_RGB[t]
    if t == cur and pulse then c = C.white end
    led(t, 8, c)
  end
  led(9, 8, C.off)
  for x = K_NAV_L, K_NAV_U do led(x, 8, C.nav) end
  led(14, 8, C.off)
  led(K_SET, 8, settings and C.set_on or C.set)
  local pc = dim(C.play, 0.35)
  if playing then
    pc = (gstep >= 0 and gstep % 4 == 0) and C.white or C.play
  end
  led(K_PLAY, 8, pc)
end

-- root picker: piano layout. returns pitch class for (x, y) or nil
local BLACK_COLS = { [1] = 1, [2] = 3, [4] = 6, [5] = 8, [6] = 10 }  -- row 2
local WHITE_COLS = { 0, 2, 4, 5, 7, 9, 11 }                          -- row 3
local function root_at(x, y)
  if y == 2 then return BLACK_COLS[x] end
  if y == 3 then return WHITE_COLS[x] end
  return nil
end

local LENGTHS = { 16, 32, 48, 64, 80, 96, 112, 128 }   -- row 4, keys 6-13

local function draw_settings()
  for x = 1, COLS do for y = 1, ROWS do led(x, y, C.off) end end
  -- row 1: scales
  for i = 1, #SCALES do led(i, 1, i == SCALE and C.scale_on or C.scale) end
  -- rows 2-3: root, piano style
  for x = 1, 7 do
    for y = 2, 3 do
      local pc = root_at(x, y)
      if pc then
        local c = (y == 2) and C.blackk or C.whitek
        if pc == ROOT then c = C.root_on end
        led(x, y, c)
      end
    end
  end
  -- row 4: zoom (1-3), clip length (6-13)
  for i = 1, #ZOOMS do led(i, 4, i == zoom_i and C.view_on or C.view) end
  for i, len in ipairs(LENGTHS) do
    local x = i + 5
    local c = C.view
    if len == tracks[cur].len then c = C.view_on
    elseif len < tracks[cur].len then c = dim(C.view_on, 0.5) end
    led(x, 4, c)
  end
  -- row 5: octave down / up
  led(1, 5, C.nav); led(2, 5, C.nav)
  -- row 7: mutes
  for t = 1, NT do
    led(t, 7, tracks[t].mute and C.muted or TRACK_RGB[t])
  end
end

local roll_buf = {}   -- reused every redraw (saves memory)
local function draw_roll()
  local tr = tracks[cur]
  local color = TRACK_RGB[cur]
  local z = zoom()
  local buf = roll_buf

  -- background bands: root rows and 5th rows (kit rows on kit tracks),
  -- nothing past the clip's end
  local kit = KIT_TRACKS[cur]
  for y = 1, ROWS do
    local n = note_for(cur, view_deg + ROWS - y)
    local bg = C.off
    if n then
      if kit then
        if n >= kit.base and n < kit.base + kit.size then bg = C.band end
      else
        local pc = (n - ROOT) % 12
        if pc == 0 then bg = C.band elseif pc == 7 then bg = C.band5 end
      end
    end
    for x = 1, COLS do
      local s0 = view_step + (x - 1) * z
      buf[kid(x, y)] = (s0 < tr.len) and bg or C.off
    end
  end

  -- notes: tails first, then starts on top
  for pass = 1, 2 do
    for s, row in pairs(tr.notes) do
      for deg, nt in pairs(row) do
        local y = ROWS - (deg - view_deg)
        if y >= 1 and y <= ROWS then
          local xs = (s - view_step) // z + 1
          if pass == 1 then
            local xe = (s + nt.l - 1 - view_step) // z + 1
            for x = math.max(1, xs + 1), math.min(COLS, xe) do
              buf[kid(x, y)] = dim(color, 0.3)
            end
          elseif xs >= 1 and xs <= COLS then
            buf[kid(xs, y)] = color
          end
        end
      end
    end
  end

  -- playhead: grey column, notes it's on flash white
  if playing and gstep >= 0 then
    local ps = gstep % tr.len
    if ps >= view_step then
      local px = (ps - view_step) // z + 1
      if px <= COLS then
        for y = 1, ROWS do
          local k = kid(px, y)
          buf[k] = (buf[k] == color) and C.white or C.tail
        end
      end
    end
  end

  if held then buf[kid(held.x, held.y)] = C.white end

  for y = 1, ROWS do
    for x = 1, COLS do led(x, y, buf[kid(x, y)]) end
  end
end

function draw()
  if show_levels then draw_colors(); return end
  if settings then draw_settings() else draw_roll() end
  draw_toolbar()
  grid_refresh()
  send_state()
end

function colors() show_levels = true; draw() end
levels = colors
function redraw() show_levels = false; draw() end

---------------------------------------------------------------- toolbar
local function toolbar(x)
  local page = COLS * zoom()
  if x <= NT then
    tracks[cur].view = view_deg
    cur = x; held = nil
    view_deg = tracks[cur].view
    clamp_view()
    info()
  elseif x == K_NAV_L or x == K_NAV_R then
    if not held then
      view_step = view_step + ((x == K_NAV_R) and 1 or -1) * page
      clamp_view()
    end
  elseif x == K_NAV_D or x == K_NAV_U then
    local dir = (x == K_NAV_U) and 1 or -1
    if held then
      local nt = get_note(cur, held.step, held.deg)
      if nt then
        nt.v = math.max(1, math.min(127, nt.v + dir * 12))
        held.edited = true
        dirty = true; last_edit = get_time()
        ps("velocity %d", nt.v)
      end
    else
      view_deg = view_deg + dir
      clamp_view()
    end
  elseif x == K_SET then
    settings = not settings
    held = nil
  elseif x == K_PLAY then
    if playing then stop() else start(false) end
  end
end

local function changed()
  dirty = true; last_edit = get_time()
end

local function settings_key(x, y)
  if y == 1 and x <= #SCALES then
    SCALE = x; changed(); clamp_view(); info()
  elseif y == 2 or y == 3 then
    local pc = root_at(x, y)
    if pc then ROOT = pc; changed(); clamp_view(); info() end
  elseif y == 4 then
    if x <= #ZOOMS then
      zoom_i = x; clamp_view()
    elseif x >= 6 and x <= 13 then
      tracks[cur].len = LENGTHS[x - 5]; changed(); clamp_view(); info()
    end
  elseif y == 5 and (x == 1 or x == 2) then
    view_deg = view_deg + ((x == 2) and 1 or -1) * #SCALES[SCALE].s
    clamp_view()
  elseif y == 7 and x <= NT then
    tracks[x].mute = not tracks[x].mute
    if tracks[x].mute then note_off_all(x) end
    changed()
  end
end

function info()
  local kind = KIT_TRACKS[cur] and "kit" or (NOTE_NAMES[ROOT + 1] .. " " .. SCALES[SCALE].name)
  ps("%d bpm, track %d: %s (%d steps)", BPM, cur, kind, tracks[cur].len)
end

---------------------------------------------------------------- keys
event_grid = function(x, y, z)
  if y == 8 then
    if z == 1 then toolbar(x) end
    draw()
    return
  end

  if settings then
    if z == 1 then settings_key(x, y) end
    draw()
    return
  end

  local tr = tracks[cur]
  local zm = zoom()
  local k = kid(x, y)
  local deg = view_deg + ROWS - y
  local s0 = view_step + (x - 1) * zm

  if z == 1 then
    if s0 >= tr.len then return end
    local n = note_for(cur, deg)

    if held then
      if held.y == y and x > held.x then            -- set length
        local nt = get_note(cur, held.step, held.deg)
        if nt then
          nt.l = s0 + zm - held.step
          held.edited = true
          changed()
        end
        skip_up[k] = true
      end
      draw(); return
    end

    -- a note starting under this key?
    local found = nil
    for s = s0, s0 + zm - 1 do
      if get_note(cur, s, deg) then found = s; break end
    end

    if found then
      held = { x = x, y = y, step = found, deg = deg, existed = true }
    else
      -- cut short any note whose tail runs under this key
      for s = s0 - 1, math.max(0, s0 - MAX_LEN), -1 do
        local nt = get_note(cur, s, deg)
        if nt then
          if s + nt.l > s0 then nt.l = s0 - s end
          break
        end
      end
      set_note(cur, s0, deg, { l = zm, v = DEFAULT_VEL })
      held = { x = x, y = y, step = s0, deg = deg, existed = false }
      if not playing and n then
        midi_note_on(n, DEFAULT_VEL, cur)
        held.preview = n
      end
    end
  else
    if skip_up[k] then skip_up[k] = nil; draw(); return end
    if held and held.x == x and held.y == y then
      if held.existed and not held.edited then
        set_note(cur, held.step, held.deg, nil)      -- tap a note: remove
      end
      if held.preview then midi_note_off(held.preview, 0, cur) end
      held = nil
    end
  end
  draw()
end

---------------------------------------------------------------- midi in
event_midi = function(b1, b2, b3)
  if b1 == 0xFA or b1 == 0xFB then
    if playing and not external then stop() end
    if b1 == 0xFA or not playing then start(true) end
  elseif b1 == 0xFC then
    if external and playing then stop() end
  elseif b1 == 0xF8 then
    if playing and external then clock_tick() end
  end
end

---------------------------------------------------------------- helpers
function bpm(n)
  BPM = math.max(20, math.min(300, n))
  clk.time = 60 / (BPM * 24)
  dirty = true; last_edit = get_time()
  info()
end

function clear(t)
  t = t or cur
  tracks[t].notes = {}
  note_off_all(t)
  dirty = true; last_edit = get_time()
  draw()
end

function bright(n)
  BRIGHTNESS = math.max(0, math.min(15, n))
  grid_intensity(BRIGHTNESS)
end

---------------------------------------------------------------- go
-- Lua normally waits until memory doubles before cleaning up; on the grid
-- that can run out of RAM. Clean up early and often instead.
pcall(collectgarbage, "incremental", 110, 400)

load()
clamp_view()
grid_intensity(BRIGHTNESS)
blinker = metro.init(function()
  pulse = not pulse
  if dirty and not playing and get_time() - last_edit > 1.5 then save() end
  draw()
end, 0.3)
blinker:start()
draw()
info()
print(HAS_RGB and "petri: per-key RGB on" or "petri: stock firmware, using the 16-level palette")
