-- p_conf.lua: Petri settings and colors. Part of petri.lua (see that file). (compact build: comments removed; full version in the repo)
BPM         = 120
BRIGHTNESS  = 8
CLOCK_OUT   = true
DEFAULT_VEL = 100
BASE_NOTE   = 24
UNDO_LEVELS = 8
STATE_OUT   = true
STATE_CH    = 16
NOTE_NAMES = { "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B" }
SCALES = {
  { name = "major",      s = { 0, 2, 4, 5, 7, 9, 11 } },
  { name = "minor",      s = { 0, 2, 3, 5, 7, 8, 10 } },
  { name = "dorian",     s = { 0, 2, 3, 5, 7, 9, 10 } },
  { name = "mixolydian", s = { 0, 2, 4, 5, 7, 9, 10 } },
  { name = "pentatonic", s = { 0, 3, 5, 7, 10 } },
  { name = "chromatic",  s = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11 } },
}
ROOT  = 0
SCALE = 2
KIT_TRACKS = { [6] = { base = 36, size = 6 } }
TRACK_RGB = {
  { 255,   0,   0, 2 },
  { 255, 110,   0, 3 },
  { 255, 230,   0, 4 },
  {   0, 255,  40, 5 },
  {   0, 230, 255, 6 },
  {   0,  50, 255, 7 },
  { 160,   0, 255, 8 },
  { 255,   0, 150, 9 },
}
C = {
  off     = {   0,   0,   0,  0 },
  white   = { 255, 255, 255, 15 },
  tail    = {  70,  70,  70, 10 },
  band    = {  34,  34,  34,  1 },
  band5   = {  12,  12,  12,  1 },
  nav     = {  70, 100, 170, 13 },
  set     = { 230, 150,  40, 11 },
  set_on  = { 255, 210, 120, 15 },
  play    = {   0, 200,   0, 12 },
  scale   = {  60,   0, 110,  8 },
  scale_on= { 190,  90, 255, 14 },
  whitek  = {  80,  80,  80, 10 },
  blackk  = {  20,  30,  90,  7 },
  root_on = { 255, 190,   0,  4 },
  view    = {   0,  70,  70,  6 },
  view_on = {  80, 255, 255,  6 },
  muted   = {  10,  10,  10,  1 },
  tempo   = {  60, 140,   0,  5 },
  tap     = { 170, 255,  40,  5 },
  clip    = { 255, 120,  70,  3 },
  undo    = { 120, 120, 255,  7 },
  danger  = { 255,   0,   0,  2 },
}
ZOOMS   = { 1, 2, 4 }
LENGTHS = { 16, 32, 48, 64, 80, 96, 112, 128 }
NT, COLS, ROWS = 8, 16, 7
MAX_LEN = 128
OV_STEPS = 8
K_NAV_L, K_NAV_R, K_NAV_D, K_NAV_U = 10, 11, 12, 13
K_SET, K_PLAY = 15, 16
K_OCT_D, K_OCT_U = 1, 2
TEMPO_KEYS = { [5] = -5, [6] = -1, [7] = 1, [8] = 5 }
K_TAP = 10
K_COPY, K_PASTE, K_DOUBLE = 1, 2, 3
K_UNDO, K_REDO = 6, 7
K_CLEAR = 16
P_LOADED = P_LOADED or {}
P_LOADED.conf = true
