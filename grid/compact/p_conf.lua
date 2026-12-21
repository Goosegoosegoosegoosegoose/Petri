-- p_conf.lua: Petri settings and colors. Part of petri.lua (see that file). (compact build: comments removed; full version in the repo)
BPM         = 120
BRIGHTNESS  = 8
CLOCK_OUT   = true
DEFAULT_VEL = 100
BASE_NOTE   = 24
UNDO_LEVELS = 5
MEM_HIGH    = 195
STATE_OUT   = true
STATE_CH    = 16
PARTS = {
  euclid   = true,
  taxis    = false,
  response = false,
  mixer    = true,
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
ROOT  = 0
SCALE = 2
KIT_TRACKS = { [6] = { base = 36, size = 6 } }
local function rgb(r, g, b, l) return (r << 24) | (g << 16) | (b << 8) | l end
TRACK_RGB = {
  rgb(255, 0, 0, 2),
  rgb(255, 110, 0, 3),
  rgb(255, 230, 0, 4),
  rgb(0, 255, 40, 5),
  rgb(0, 230, 255, 6),
  rgb(0, 50, 255, 7),
  rgb(160, 0, 255, 8),
  rgb(255, 0, 150, 9),
}
C = {
  off     = rgb(0, 0, 0, 0),
  white   = rgb(255, 255, 255, 15),
  tail    = rgb(70, 70, 70, 10),
  band    = rgb(34, 34, 34, 1),
  band5   = rgb(12, 12, 12, 1),
  nav     = rgb(70, 100, 170, 13),
  set     = rgb(230, 150, 40, 11),
  set_on  = rgb(255, 210, 120, 15),
  bib     = rgb(230, 230, 230, 15),
  play    = rgb(0, 200, 0, 12),
  scale   = rgb(60, 0, 110, 8),
  scale_on= rgb(190, 90, 255, 14),
  whitek  = rgb(80, 80, 80, 10),
  blackk  = rgb(20, 30, 90, 7),
  root_on = rgb(255, 190, 0, 4),
  view    = rgb(0, 70, 70, 6),
  view_on = rgb(80, 255, 255, 6),
  muted   = rgb(10, 10, 10, 1),
  tempo   = rgb(60, 140, 0, 5),
  tap     = rgb(170, 255, 40, 5),
  clip    = rgb(255, 120, 70, 3),
  undo    = rgb(120, 120, 255, 7),
  danger  = rgb(255, 0, 0, 2),
}
ZOOMS   = { 1, 2, 4 }
LENGTHS = { 16, 32, 48, 64, 80, 96, 112, 128 }
NT, COLS, ROWS = 8, 16, 7
MAX_LEN = 128
OV_STEPS = 8
OV_REVERSE = true
K_BIB, K_EUC, K_TAX = 9, 10, 11
HOLD_ACTIVE = 0.8
K_NAV_L, K_NAV_R, K_NAV_D, K_NAV_U = 12, 13, 14, 15
K_PLAY = 16
K_ENGINE = 14
K_RSP = 13
CUE_TIME = 1.2
K_OCT_D, K_OCT_U = 1, 2
TEMPO_KEYS = { [5] = -5, [6] = -1, [7] = 1, [8] = 5 }
K_TAP = 10
K_COPY, K_PASTE, K_DOUBLE = 1, 2, 3
K_UNDO, K_REDO = 6, 7
K_BCOPY, K_BPASTE = 10, 11
K_CLEAR = 16
P_LOADED = P_LOADED or {}
P_LOADED.conf = true
