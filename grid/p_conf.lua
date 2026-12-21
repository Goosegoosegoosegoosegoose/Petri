-- p_conf.lua: Petri settings and colors. Part of petri.lua (see that file).
-- This is the file to edit for tempo, scales, kit tracks and colors.

---------------------------------------------------------------- settings
BPM         = 120
BRIGHTNESS  = 8      -- whole-grid brightness 0-15
CLOCK_OUT   = true   -- send MIDI clock/start/stop when playing
DEFAULT_VEL = 100
BASE_NOTE   = 24     -- the scale's lowest root is ROOT above this (C1)
UNDO_LEVELS = 5      -- how many edits undo remembers
MEM_HIGH    = 195    -- above this many KB (as in mem()), Petri makes room
STATE_OUT   = true   -- send Petri's state as CCs for a display (the Tulip)
STATE_CH    = 16

-- The parts to load. The grid has room for ONE of euclid and taxis to run
-- safely (both together left it restarting, Dec 19). To swap, change both.
PARTS = {
  euclid   = true,    -- EUC
  taxis    = false,   -- Taxis
  response = false,   -- Response: you play, Petri answers
  mixer    = true,    -- the Launch Control XL 3
}

NOTE_NAMES = { "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" }
SCALES = {
  { name = "major",      s = { 0, 2, 4, 5, 7, 9, 11 } },
  { name = "minor",      s = { 0, 2, 3, 5, 7, 8, 10 } },
  { name = "dorian",     s = { 0, 2, 3, 5, 7, 9, 10 } },
  { name = "mixolydian", s = { 0, 2, 4, 5, 7, 9, 10 } },
  { name = "minor pentatonic", s = { 0, 3, 5, 7, 10 } },
  { name = "chromatic",  s = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 } },
  { name = "phrygian",   s = { 0, 1, 3, 5, 7, 8, 10 } },
  { name = "lydian",     s = { 0, 2, 4, 6, 7, 9, 11 } },
  { name = "locrian",    s = { 0, 1, 3, 5, 6, 8, 10 } },
  { name = "major pentatonic", s = { 0, 2, 4, 7, 9 } },
  { name = "harmonic minor", s = { 0, 2, 3, 5, 7, 8, 11 } },
  { name = "melodic minor", s = { 0, 2, 3, 5, 7, 9, 11 } },
  { name = "blues",      s = { 0, 3, 5, 6, 7, 10 } },
  { name = "whole tone", s = { 0, 2, 4, 6, 8, 10 } },
}
ROOT  = 0   -- 0 = C ... 11 = B
SCALE = 2   -- index into SCALES (2 = minor)
-- Kit tracks: track = { note on the bottom row, number of kit rows }
KIT_TRACKS = { [6] = { base = 36, size = 6 } }

---------------------------------------------------------------- colors
-- Each color is rgb(red, green, blue, stock-firmware palette level).
-- Red/green/blue are 0-255. Change them freely. (Each color is stored as
-- one number, which takes far less memory than a table.)
local function rgb(r, g, b, l) return (r << 24) | (g << 16) | (b << 8) | l end
TRACK_RGB = {
  rgb(255, 0, 0, 2),   -- 1 red
  rgb(255, 110, 0, 3),   -- 2 orange
  rgb(255, 230, 0, 4),   -- 3 yellow
  rgb(0, 255, 40, 5),   -- 4 green
  rgb(0, 230, 255, 6),   -- 5 cyan
  rgb(0, 50, 255, 7),   -- 6 blue
  rgb(160, 0, 255, 8),   -- 7 purple
  rgb(255, 0, 150, 9),   -- 8 pink
}
C = {
  off     = rgb(0, 0, 0, 0),
  white   = rgb(255, 255, 255, 15),   -- held key, playhead on a note
  tail    = rgb(70, 70, 70, 10),   -- held part of a note, playhead
  band    = rgb(34, 34, 34, 1),   -- root-note rows
  band5   = rgb(12, 12, 12, 1),   -- 5th rows
  nav     = rgb(70, 100, 170, 13),   -- navigation keys (steel blue)
  set     = rgb(230, 150, 40, 11),   -- while the SET page is open, your page's key
  set_on  = rgb(255, 210, 120, 15),   -- blinks between these two (amber)
  bib     = rgb(230, 230, 230, 15),   -- Biblion's key
  play    = rgb(0, 200, 0, 12),   -- play key
  scale   = rgb(60, 0, 110, 8),   -- scale choices
  scale_on= rgb(190, 90, 255, 14),   -- current scale
  whitek  = rgb(80, 80, 80, 10),   -- root picker: white keys
  blackk  = rgb(20, 30, 90, 7),   -- root picker: black keys
  root_on = rgb(255, 190, 0, 4),   -- current root
  view    = rgb(0, 70, 70, 6),   -- zoom / clip length choices
  view_on = rgb(80, 255, 255, 6),   -- current zoom / length
  muted   = rgb(10, 10, 10, 1),   -- muted track
  tempo   = rgb(60, 140, 0, 5),   -- tempo nudge keys (lime)
  tap     = rgb(170, 255, 40, 5),   -- tap tempo key
  clip    = rgb(255, 120, 70, 3),   -- copy / paste / double, bar copy / paste (peach)
  undo    = rgb(120, 120, 255, 7),   -- undo / redo (periwinkle)
  danger  = rgb(255, 0, 0, 2),   -- clear clip (red, tap twice)
}

---------------------------------------------------------------- layout
ZOOMS   = { 1, 2, 4 }
LENGTHS = { 16, 32, 48, 64, 80, 96, 112, 128 }   -- settings row 4, keys 6-13
NT, COLS, ROWS = 8, 16, 7
MAX_LEN = 128
OV_STEPS = 8   -- overview page: steps per key (16 keys x 8 = 128 steps)
OV_REVERSE = true  -- overview page: track 8 on top, track 1 on the bottom

-- toolbar keys (row 8)
K_BIB, K_EUC, K_TAX = 9, 10, 11   -- the pages. The one you're on again = SET
HOLD_ACTIVE = 0.8                  -- hold a page key this long (seconds): its engine plays the track
K_NAV_L, K_NAV_R, K_NAV_D, K_NAV_U = 12, 13, 14, 15
K_PLAY = 16
K_ENGINE = 14          -- row 7, also on the SET page: Biblion, EUC, Taxis
K_RSP = 13             -- row 7, only on the SET page: Response
CUE_TIME = 1.2   -- seconds the bar map / octave meter stays up after a nav key

-- settings page, row 5: octave (1-2), tempo (5-8 nudge, 10 tap)
K_OCT_D, K_OCT_U = 1, 2
TEMPO_KEYS = { [5] = -5, [6] = -1, [7] = 1, [8] = 5 }
K_TAP = 10
-- settings page, row 6: clip (1-3), undo (6-7), bar (10-11), clear (16)
K_COPY, K_PASTE, K_DOUBLE = 1, 2, 3
K_UNDO, K_REDO = 6, 7
K_BCOPY, K_BPASTE = 10, 11
K_CLEAR = 16

P_LOADED = P_LOADED or {}
P_LOADED.conf = true
