# petri.py - Petri's screen and knobs on the Tulip CC
#
# Put it on the Tulip with install.py, then:   run('petri')
# To open it at power-up:  import petri; petri.at_power_up()
#
# It shows the selected track's whole clip, the scale, tempo and bar, and what
# every key on the grid's SET page does. Tapping the boxes at the bottom of the
# screen changes the grid, and so do the 8 small knobs (petri_knobs.py: the same
# jobs on every page) and a Launch Control XL 3 (petri_xl.py: the 8 tracks). It
# also starts CV (petri_cv.py) and passes tracks on to the MIDI out jack
# (FORWARD, below).
#
# Messages to and from the grid: docs/Petri Tulip Link.md

import midi, os, sys, tulip
import petri_draw as gfx
try:
    from machine import reset
except ImportError:            # Tulip Web / Desktop
    reset = None
try:
    import petri_cv, petri_knobs
except ImportError:            # Tulip Web / Desktop: no I2C
    petri_cv = petri_knobs = None
try:
    import petri_pages as pages   # the EUC and Taxis screens
except ImportError:
    pages = None
try:
    import petri_response as resp # you play, Petri answers
except ImportError:
    resp = None
try:
    import petri_xl as xl         # Launch Control XL 3 on the MIDI IN jack
except ImportError:
    xl = None
here = sys.modules.get(__name__)   # this file, for the other screens to draw with

# ------------------------------------------------------------ settings
# Petri track -> MIDI channel on the Tulip's MIDI out jack
FORWARD = {2: 2, 3: 3, 4: 4, 5: 5}

# Each track's name on the screen. The browser and iPad versions add its MIDI channel.
TRACK_NAMES = ["Track %d" % (i + 1) for i in range(8)]

# The picture when Petri starts: seconds (0 = none). Tap the screen to skip it.
SPLASH = 3

# Draw for this many milliseconds, then let notes through. Lower = tighter
# timing for CV and the MIDI jack, higher = the screen fills in sooner.
DRAW_MS = 10

# These have to match grid/p_conf.lua
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
SCALES = [("major", (0, 2, 4, 5, 7, 9, 11)), ("minor", (0, 2, 3, 5, 7, 8, 10)),
          ("dorian", (0, 2, 3, 5, 7, 9, 10)), ("mixolydian", (0, 2, 4, 5, 7, 9, 10)),
          ("minor pentatonic", (0, 3, 5, 7, 10)), ("chromatic", tuple(range(12))),
          ("phrygian", (0, 1, 3, 5, 7, 8, 10)), ("lydian", (0, 2, 4, 6, 7, 9, 11)),
          ("locrian", (0, 1, 3, 5, 6, 8, 10)), ("major pentatonic", (0, 2, 4, 7, 9)),
          ("harmonic minor", (0, 2, 3, 5, 7, 8, 11)), ("melodic minor", (0, 2, 3, 5, 7, 9, 11)),
          ("blues", (0, 3, 5, 6, 7, 10)), ("whole tone", (0, 2, 4, 6, 8, 10))]
SHORT = ("major", "minor", "dorian", "mixo", "min.pent", "chrom", "phryg", "lyd", "locr",
         "maj.pent", "harm.min", "mel.min", "blues", "whole")
KIT_TRACKS = {6: (36, 6)}      # track: (note on the bottom row, rows)
ZOOMS = (1, 2, 4)
BASE_NOTE = 24

# ------------------------------------------------------------ colors
TRACK_RGB = ((255, 0, 0), (255, 110, 0), (255, 230, 0), (0, 255, 40),
             (0, 230, 255), (0, 50, 255), (160, 0, 255), (255, 0, 150))
LIME, NAV = (170, 255, 40), (110, 150, 255)
PURPLE, GOLD, CYAN = (190, 90, 255), (255, 190, 0), (80, 255, 255)
PEACH, PERI, RED = (255, 140, 90), (140, 140, 255), (255, 0, 0)
WHITE_RGB = (255, 255, 255)
ENGINES = ("Biblion", "Euclid", "Taxis", "Response")
ENGINE_RGB = ((230, 230, 230), (60, 255, 150), (255, 110, 50), (255, 60, 255))

def col(rgb, f=1):
    return tulip.color(int(rgb[0] * f), int(rgb[1] * f), int(rgb[2] * f))

BLACK, WHITE = 0, 255
GREY = tulip.color(160, 160, 128)       # small labels
LINE = tulip.color(96, 96, 64)          # bar lines, dim frames
BAND = tulip.color(32, 32, 64)          # root rows
GREEN = tulip.color(0, 224, 0)
SMALL, MID, BIG = 5, 1, 18              # Tulip font numbers

# The 8 small knobs: name, color, message to the grid, what a push does, push
# message. Their jobs are the same on every page: 1-4 are for the whole song,
# 5-8 are for getting around.
KNOBS = (
    ("TEMPO", LIME, 52, "tap tempo", 19),
    ("SCALE", PURPLE, 56, "undo", 5),
    ("ROOT", GOLD, 57, "redo", 6),
    ("PATTERN", PERI, 59, "play it", 20),
    ("TRACK", WHITE_RGB, 53, "mute", 2),
    ("PAGE", WHITE_RGB, 58, "SET page", 8),
    ("BAR", NAV, 54, "copy bar", 3),
    ("ROWS", NAV, 55, "paste bar", 4),
)
# On the EUC, Taxis and Response pages, 7 and 8 are the tab and the last setting touched.
# Their pushes there: the tab's other half, nothing
PAGE_PUSH = {3: 21, 4: 0}

# ------------------------------------------------------------ state
app = None          # the UIScreen while Petri is running
on_screen = False   # False while another app is showing
st = {}             # the grid's state, by message number
notes = {}          # the selected track's clip: step * 128 + row: (length, velocity)
filling = None      # the clip arriving now
got = 0             # notes received for it
clip_track = 0      # whose notes these are
where = None        # first half of a note message
step = -1           # playhead
linked = False
new_grid = True     # its p_link.lua takes key presses from this screen
usb = None          # is a USB MIDI device connected? (None: not known)
started = 0         # when Petri started, until it has run for 10 seconds
last_seen = -10000  # when the grid last answered
last_hello = -10000
last_look = 0       # when we last looked for missing knobs
last_tick = 0
gen = 0             # which run of tick() is the live one
turned = {}         # knob turns not sent yet: message: clicks
pushed = []         # pushes not sent yet (values of message 51, or (message, value))
lit = [None] * 8    # the knob lights' colors
pop = None          # shown over the header for a moment: title, value, part, color
pop_end = 0
dirty = set()       # parts of the screen to redraw
drawn_step = -1
touching = False
touched_at = 0      # the last time the touch screen said anything
tapped = None       # the box just tapped: (box, bottom part?, when its frame goes)
untap = None        # a box whose frame has to go. A box is 0-7, or (x, y) on the SET map
set_keys = {}       # the keys on the SET map: (x, y): (label, color, on, dim)
clear_at = -10000   # when its CLEAR was tapped
splash_end = 0      # the start picture stays until then

def S(cc, default=0):
    return st.get(cc, default)

def track():
    return max(1, min(8, S(102, 1)))

def clip_len():
    return max(16, S(107, 1) * 16)

def zoom():
    return ZOOMS[max(1, min(3, S(104, 1))) - 1]

def muted(t):
    return bool(S(119) & 1) if t == 8 else bool(S(118) & (1 << (t - 1)))

def note_for(deg):
    """The MIDI note a row plays on the selected track (None = out of range)."""
    kit = KIT_TRACKS.get(track())
    if kit:
        n = kit[0] + deg - 14
    else:
        sc = SCALES[max(1, min(len(SCALES), S(100, 2))) - 1][1]
        n = BASE_NOTE + S(101) + (deg // len(sc)) * 12 + sc[deg % len(sc)]
    return n if deg >= 0 and 0 <= n < 128 else None

def note_name(n):
    return NOTE_NAMES[n % 12] + str(n // 12 - 1)

# ------------------------------------------------------------ midi
def to_grid(cc, v, status=0xBF):
    global usb, linked
    m = (status, cc, v)
    if hasattr(tulip, "usb_midi_out"):
        there = tulip.usb_midi_out(m) is not False   # False: nothing is connected
        if there != usb:
            usb = there
            if not there:
                linked = False
            if not linked:
                dirty.add("all")
    else:                              # older Tulip software: goes to both ports
        tulip.midi_out(m)

def to_mixer(cc, v):                   # the live mixer: grid/p_mix.lua
    if linked:
        to_grid(cc, v, 0xBE)

def to_jack(m):
    if hasattr(tulip, "trs_midi_out"):
        tulip.trs_midi_out(m)
    else:
        tulip.midi_out(m)

def from_midi(m, port):
    """Every MIDI message comes through here, so it has to be quick."""
    if port == midi.USB:
        from_grid(m)
    elif m[0] < 0xA0:                  # a keyboard: play with Petri
        if resp and len(m) > 2:
            resp.jack(m)
    elif xl:
        xl.take(here, m)

def from_grid(m):
    global where, notes, filling, clip_track, got, step, linked, last_seen, new_grid
    if len(m) < 3:
        return
    b = m[0]
    if b < 0xA0:                       # a note: pass it on
        if m[1]:                       # note 0 = leftovers of the grid's clock
            ch = FORWARD.get((b & 15) + 1)
            if ch:
                to_jack((b & 0xF0 | (ch - 1), m[1], m[2]))
        return
    if b == 0xAF:                      # a note in the clip: where
        where = (m[1] << 7) | m[2]
    elif b == 0xAE:                    # ... its length and velocity
        if where is None:
            return
        d = notes if filling is None else filling
        if m[2]:
            d[where] = (m[1] + 1, m[2])
        elif where in d:
            del d[where]
        where = None
        got += 1
        if filling is None:
            dirty.add("main")
    elif b == 0xAD:                    # a number for the EUC or Taxis screen
        if pages and (m[1] or m[2]):   # 0, 0 = leftovers of the grid's clock
            pages.take(m[1], m[2])
            dirty.add("page")
    elif b == 0xBD:                    # Response: a setting, a step, a command
        if resp:
            resp.take(m[1], m[2])
    elif b == 0xAC:                    # ... a key of the grid's keyboard
        if resp:
            resp.live(m[1], m[2])
    elif b == 0xBF:
        cc, v = m[1], m[2]
        if cc == 117:
            step = v
            if pages:
                pages.step = v if v < 127 else -1
        elif cc == 50:
            last_seen = tulip.ticks_ms()
            if v != 2:                 # 2 = it just started
                new_grid = v == 3
            if v == 2 and xl:          # it just started: its mixer is empty
                xl.resend()
            if not linked:
                linked = True
                dirty.add("all")
        elif cc == 111:                # a whole clip is coming
            filling, got, where = {}, 0, None
            if clip_track != v:
                clip_track = v
                notes.clear()
                dirty.add("main")
        elif cc == 112:
            if filling is not None:
                if got & 127 == v:
                    notes = filling
                    dirty.add("main")
                else:                  # something got lost: ask again
                    to_grid(50, 1)
                filling = None
        elif 60 <= cc <= 62 and st.get(cc) != v:      # patterns
            if cc == 60 and cc in st:
                show("PATTERN", "%d" % v, v / 16, PERI)
            st[cc] = v
            if S(103) < 3:
                dirty.add("knobs")
        elif 100 <= cc <= 119 and st.get(cc) != v:
            st[cc] = v
            if cc in (103, 102):
                if cc == 103 and v > 2 and pages:
                    pages.opened(v)
                if cc == 102 and v != clip_track:
                    notes.clear()      # the new track's clip follows
                dirty.add("all")
            elif cc == 108:
                step = -1
                dirty.update(("head", "main"))
            elif cc in (105, 106):
                dirty.update(("head", "knobs"))
            else:
                dirty.update(("head", "main", "knobs"))

# ------------------------------------------------------------ drawing
# Everything is drawn straight on the background layer, only where something
# changed. Screen: 1024 x 600. The top right corner is left free for Tulip's
# own switch and quit buttons.
RX, RY, RH, ROWS = 64, 104, 14, 21     # the clip: left, top, row height, rows
RW = 896
KY, KW = 432, 128                      # the knob boxes: top, width
PX, PW, PH = 640, 88, 44               # the page keys at the top: left, width, height
LEFT, RIGHT = 12, 13                   # the grid's arrow keys (row 8)

def ink(rgb):
    """Black or white, whichever reads better on this color."""
    return BLACK if rgb[1] > 100 else WHITE

def text(s, x, y, c, font):
    gfx.bg_str(s, x, y, c, font)

def box(x, y, w, h, c):
    gfx.bg_rect(x, y, w, h, c, 1)

def field(label, value, x, w, c=WHITE):
    text(label, x, 24, GREY, SMALL)
    text(value, x, 62, c, BIG)

def show(title, value, part, color):
    """Shows what a knob or fader just did, in the header."""
    global pop, pop_end
    pop = (title, value, part, color)
    pop_end = tulip.ticks_ms() + 1500
    dirty.add("pop")

def draw_pop():
    title, value, part, color = pop
    gfx.bg_rect(236, 0, 398, 92, BLACK, 1)
    text(title, 244, 24, WHITE, SMALL)
    text(value, 244, 60, WHITE, BIG)
    box(244, 72, 370, 14, LINE)
    box(244, 72, max(4, int(370 * part)), 14, col(color))

def draw_head():
    gfx.wipe(0, 0, 900, 92)
    t = track()
    c = col(TRACK_RGB[t - 1], 0.4 if muted(t) else 1)
    gfx.bg_roundrect(8, 6, 216, 80, 10, c, 1)
    i = WHITE if muted(t) else ink(TRACK_RGB[t - 1])
    text("TRACK %d" % t, 22, 42, i, BIG)
    text("MUTED" if muted(t) else "FADER DOWN" if xl and xl.silent(t) else TRACK_NAMES[t - 1],
         22, 70, i, SMALL)
    if pop_end:
        draw_pop()
    else:
        draw_key()
    if S(103) > 2:                     # EUC and Taxis use the rest themselves
        return
    page_keys()
    text(("piano roll", "SET: settings", "all tracks")[S(103)], 644, 76, WHITE, MID)
    play_sign(804)

def play_sign(x):
    """A button: tap it to play or stop."""
    if S(108):
        gfx.bg_triangle(x, 50, x, 90, x + 36, 70, GREEN, 1)
    else:
        box(x, 52, 36, 36, LINE)

def page_keys():
    """BIBLION, EUCLID, TAXIS side by side: tap one to go there. Like keys 9-11 on
    the grid: the bright one is open, and tapping it again opens SET."""
    last = 3 if S(103) == 5 else 2     # Response isn't in the row: shown while it's open
    for i, e in enumerate((0, 1, last)):
        x, c, on = PX + i * PW, ENGINE_RGB[e], S(103) == (0, 3, 4, 5)[e]
        gfx.bg_rect(x, 4, PW - 4, PH - 4, col(c), 1 if on else 0)
        if not on:
            gfx.bg_rect(x + 1, 5, PW - 6, PH - 6, col(c))
        gfx.bg_str(ENGINES[e].upper(), x, 4, ink(c) if on else WHITE, SMALL, PW - 4, PH - 4)

def open_page(i):
    """Page key i (0-2) was tapped."""
    if S(103) == (0, 3, 5 if S(103) == 5 else 4)[i]:
        pushed.append(8)               # the open one: SET
        return
    pushed.append((58, 64 - 9))        # all the way back to Biblion, then ahead
    if i:
        pushed.append((58, 64 + i))

def draw_key():
    t = track()
    if t in KIT_TRACKS:
        field("KEY", "drum kit", 244, 220)
    else:
        field("KEY", "%s %s" % (NOTE_NAMES[S(101) % 12],
              SCALES[max(1, min(len(SCALES), S(100, 2))) - 1][0]), 244, 220, col(PURPLE))
    e = S(119) >> 4 & 3                # what plays this track
    if e and not S(103):               # a button: tap it to use Biblion
        gfx.bg_rect(244, 68, 260, 22, col(ENGINE_RGB[e]))
        gfx.bg_str("%s plays. Tap for Biblion" % ENGINES[e], 244, 68, WHITE, SMALL, 260, 22)
    else:
        text("Engine: " + ENGINES[e], 244, 84, col(ENGINE_RGB[e]), SMALL)
    field("BPM", str(S(105) * 128 + S(106, 120)), 520, 100, col(LIME))
    if S(119) & 2:
        text("outside clock", 520, 84, GREY, SMALL)

def roll_rows():
    """The row (scale degree) at the bottom of the screen's clip."""
    return max(0, S(110, 14) - 7)

def draw_roll_column(s, w, low, playing):
    """One step of the clip: background, notes, playhead."""
    x = RX + s * w
    color = TRACK_RGB[track() - 1]
    for r in range(ROWS):
        deg = low + r
        y = RY + (ROWS - 1 - r) * RH
        c = COLBG[r]
        if playing:
            c = GREY
        hit = cells.get((s << 7) | deg)
        if hit:
            c = (WHITE if playing else col(color)) if hit == 2 else (GREY if playing else col(color, 0.45))
        box(x, y, w, RH, c)
        if hit == 2 and w > 2:         # a gap, so repeated notes stay separate
            box(x, y, 1, RH, BLACK)
    if s % 4 == 0 and not playing:
        gfx.bg_line(x, RY, x, RY + ROWS * RH, WHITE if s % 16 == 0 else LINE)

cells = {}          # what's drawn: step * 128 + row: 1 = held part, 2 = start
COLBG = [0] * ROWS

def draw_window():
    """Outlines the part of the clip that's on the grid's keys."""
    w = RW // clip_len()
    page = 16 * zoom()
    s0 = (S(109, 1) - 1) * page
    n = min(page, clip_len() - s0)
    if n <= 0:
        return
    y = RY + (ROWS - (S(110, 14) - roll_rows()) - 7) * RH
    for i in range(3):
        gfx.bg_rect(RX + s0 * w - i, y - i, n * w + 2 * i, 7 * RH + 2 * i, col(NAV))

def draw_roll():
    global drawn_step
    length, low = clip_len(), roll_rows()
    w = RW // length
    cells.clear()
    for k, (l, v) in notes.items():
        s = k >> 7
        if s >= length:
            continue
        deg = k & 127
        for i in range(s + 1, min(length, s + l)):
            cells.setdefault((i << 7) | deg, 1)
        cells[k] = 2
    kit = KIT_TRACKS.get(track())
    gfx.wipe(0, RY - 4, 1024, ROWS * RH + 30)
    for r in range(ROWS):
        n = note_for(low + r)
        root = False
        if n is not None:
            root = kit[0] <= n < kit[0] + kit[1] if kit else (n - S(101)) % 12 == 0
        COLBG[r] = BAND if root else BLACK
        if root:
            y = RY + (ROWS - r) * RH
            text(chr(65 + n - kit[0]) if kit else note_name(n), 12, y, WHITE, SMALL)
    for r in range(ROWS):              # whole rows at once: far quicker
        box(RX, RY + (ROWS - 1 - r) * RH, length * w, RH, COLBG[r])
    held, start = col(TRACK_RGB[track() - 1], 0.45), col(TRACK_RGB[track() - 1])
    for k, kind in cells.items():
        r = (k & 127) - low
        if 0 <= r < ROWS:
            x, y = RX + (k >> 7) * w, RY + (ROWS - 1 - r) * RH
            box(x, y, w, RH, start if kind == 2 else held)
            if kind == 2 and w > 2:
                box(x, y, 1, RH, BLACK)
    for s in range(0, length, 4):
        x = RX + s * w
        gfx.bg_line(x, RY, x, RY + ROWS * RH, WHITE if s % 16 == 0 else LINE)
    drawn_step = step if S(108) and 0 <= step < length else -1
    if drawn_step >= 0:
        draw_roll_column(drawn_step, w, low, True)
    gfx.bg_rect(RX - 1, RY - 1, length * w + 2, ROWS * RH + 2, LINE)
    draw_window()

def move_playhead():
    global drawn_step
    new = step if S(108) and 0 <= step < clip_len() else -1
    if new == drawn_step:
        return
    w, low = RW // clip_len(), roll_rows()
    old, drawn_step = drawn_step, new
    if old >= 0:
        draw_roll_column(old, w, low, False)
    if new >= 0:
        draw_roll_column(new, w, low, True)
    draw_window()

def key(x, y, label, c, on=False, dim=False):
    """One grid key on the map of the SET page."""
    set_keys[(x, y)] = (label, c, on, dim)
    px, py = 4 + (x - 1) * 64, RY + (y - 1) * 42
    if on:
        box(px, py, 60, 38, col(c))
        gfx.bg_str(label, px, py, ink(c), MID if len(label) < 5 else SMALL, 60, 38)
    else:
        gfx.bg_rect(px, py, 60, 38, LINE if dim else col(c))
        gfx.bg_rect(px + 1, py + 1, 58, 36, LINE if dim else col(c))
        gfx.bg_str(label, px, py, LINE if dim else WHITE, MID if len(label) < 5 else SMALL, 60, 38)

def draw_set_map():
    """The grid's SET page, with a name on every key. Tap them, here or there."""
    set_keys.clear()
    gfx.wipe(0, RY - 4, 1024, ROWS * RH + 30)
    for i, s in enumerate(SHORT):
        key(i + 1, 1, s, PURPLE, S(100, 2) == i + 1)
    for x, n in ((1, 1), (2, 3), (4, 6), (5, 8), (6, 10)):
        key(x, 2, NOTE_NAMES[n], GOLD, S(101) == n)
    for i, n in enumerate((0, 2, 4, 5, 7, 9, 11)):
        key(i + 1, 3, NOTE_NAMES[n], GOLD, S(101) == n)
    for i in range(3):
        key(i + 1, 4, "x%d" % ZOOMS[i], CYAN, S(104, 1) == i + 1)
    for i in range(8):
        key(i + 6, 4, str((i + 1) * 16), CYAN, S(107, 1) == i + 1)
    key(1, 5, "oct -", NAV)
    key(2, 5, "oct +", NAV)
    ext = bool(S(119) & 2)
    for x, s in ((5, "-5"), (6, "-1"), (7, "+1"), (8, "+5"), (10, "TAP")):
        key(x, 5, s, LIME, dim=ext)
    key(1, 6, "copy", PEACH)
    key(2, 6, "paste", PEACH, dim=not S(119) & 4)
    key(3, 6, "dbl", PEACH, dim=clip_len() > 64)
    key(6, 6, "undo", PERI)
    key(7, 6, "redo", PERI)
    key(10, 6, "copy", PEACH)
    key(11, 6, "paste", PEACH, dim=not S(119) & 8)
    key(16, 6, "clear", RED)
    for t in range(1, 9):
        key(t, 7, "mute" if muted(t) else str(t), TRACK_RGB[t - 1], not muted(t))
    for x, e, s in ((13, 3, "RSP"), (14, 0, "BIB"), (15, 1, "EUC"), (16, 2, "TAX")):
        if e == 3 and not S(119) & 64:     # this grid doesn't have Response
            continue
        key(x, 7, s, ENGINE_RGB[e], S(119) >> 4 & 3 == e)
    for s, x, y, c in (("SCALE", 15, 1, PURPLE), ("ROOT", 8, 2, GOLD), ("ZOOM", 4, 4, CYAN),
                       ("CLIP LENGTH", 14, 4, CYAN), ("TEMPO", 11, 5, LIME),
                       ("BAR", 12, 6, PEACH), ("MUTES", 9, 7, WHITE_RGB), ("ENGINE", 12, 7, WHITE_RGB)):
        text(s, 10 + (x - 1) * 64, RY + (y - 1) * 42 + 27, col(c), SMALL)
    text("CLIP", 10 + 3 * 64, RY + 5 * 42 + 27, col(PEACH), SMALL)
    text("UNDO", 10 + 7 * 64, RY + 5 * 42 + 27, col(PERI), SMALL)

def draw_tracks():
    """The overview page: which row is which track."""
    gfx.wipe(0, RY - 4, 1024, ROWS * RH + 30)
    for i in range(8):
        t = 8 - i                      # track 8 on top, like the grid
        y = RY + i * 38
        c = TRACK_RGB[t - 1]
        box(8, y, 70, 34, col(c, 0.4 if muted(t) else 1))
        text(str(t), 34, y + 26, WHITE if muted(t) else ink(c), MID)
        text(TRACK_NAMES[t - 1], 96, y + 26, LINE if muted(t) else WHITE, MID)
        if muted(t):
            text("muted", 330, y + 26, GREY, MID)
        if t == track():
            text("selected", 440, y + 26, col(c) if t != 6 else col(NAV), MID)
    text("Tap a track to go there. On the grid,", 600, RY + 26, GREY, SMALL)
    text("the key also says where in the track.", 600, RY + 50, GREY, SMALL)

def knob_value(i):
    if i == 0:
        return str(S(105) * 128 + S(106, 120))
    if i == 1:
        return SHORT[max(1, min(len(SCALES), S(100, 2))) - 1]
    if i == 2:
        return NOTE_NAMES[S(101) % 12]
    if i == 3:
        return str(S(60) or S(61) or "-")
    if i == 4:
        return str(track())
    if i == 5:
        return ("Biblion", "SET", "all", "EUC", "Taxis", "Response")[min(5, S(103))]
    if i == 6:
        page = 16 * zoom()
        return "%d / %d" % (S(109, 1), (clip_len() + page - 1) // page)
    n = note_for(S(110, 14))
    return note_name(n) if n is not None else "-"

def knob_color(i):
    if i == 4:
        return TRACK_RGB[track() - 1]
    if i == 5:
        return ENGINE_RGB[S(103) - 2 if S(103) > 2 else 0]
    return KNOBS[i][1]

def draw_knob(i):
    name, push = KNOBS[i][0], KNOBS[i][3]
    x, c = i * KW, knob_color(i)
    gfx.wipe(x, KY, KW, 168)
    box(x + 4, KY, KW - 8, 6, col(c))
    text(name, x + 8, KY + 28, WHITE, SMALL)
    s = knob_value(i)
    gfx.bg_str(s, x, KY + 34, WHITE, BIG if len(s) < 7 else MID, KW, 40)
    text("-", x + 14, KY + 102, GREY, BIG)
    text("+", x + KW - 32, KY + 102, GREY, BIG)
    gfx.bg_rect(x + 4, KY + 118, KW - 8, 44, col(c))
    if i == 3 and S(62):               # waiting for the next bar
        push = "next: %d" % S(62)
    gfx.bg_str(push, x, KY + 118, WHITE, SMALL, KW, 40)

def draw_knobs():
    for i in range(8):
        draw_knob(i)

def draw_tap():
    """A white frame around the box you just tapped, so you know it got through."""
    global untap
    if untap is not None:
        if isinstance(untap, tuple):
            if S(103) == 1 and untap in set_keys:
                key(untap[0], untap[1], *set_keys[untap])
        elif S(103) < 3:
            draw_knob(untap)
        elif pages and pages.mod(S(103)):
            pages.box(here, pages.mod(S(103)), untap)
        untap = None
    if tapped and isinstance(tapped[0], tuple):
        if S(103) == 1:
            x, y = 4 + (tapped[0][0] - 1) * 64, RY + (tapped[0][1] - 1) * 42
            for k in range(4):
                gfx.bg_rect(x + k, y + k, 60 - 2 * k, 38 - 2 * k, WHITE)
    elif tapped:
        x, y, h = tapped[0] * KW, KY + (118 if tapped[1] else 8), 44 if tapped[1] else 106
        for k in range(4):
            gfx.bg_rect(x + 3 + k, y + k, KW - 6 - 2 * k, h - 2 * k, WHITE)

WAITING = {
    None: ("Looking for the grid...", ()),
    False: ("The Tulip can't see the grid",
            ("1. Plug in this order: the hub into the Tulip's bottom port, then the hub's",
             "    charger, then the grid. The grid's bottom row has to light up.",
             "2. Still here after 10 seconds? Leave it all plugged in and restart the Tulip.",
             "    It can't find a hub again that was unplugged while it was on.")),
    True: ("The grid is connected, but Petri doesn't answer",
           ("1. Is the grid's bottom row lit? If not, plug it into the PC and type this in diii:",
            '    first("petri.lua")     Then plug it back in here.',
            "2. If it's lit, upload p_link.lua to the grid again.",
            "3. Unplug any other MIDI gear from the hub: the Tulip hears only one.")),
}
RESTART = (60, 400, 440, 84)           # the button

def draw_waiting():
    """No grid: what's wrong, and what to do."""
    box(0, 0, 1024, 600, BLACK)
    title, lines = WAITING[usb]
    text(title, 60, 150, WHITE, BIG)
    for i, s in enumerate(lines):
        text(s, 60, 210 + i * 36, WHITE, MID)
    if reset and usb is False:
        x, y, w, h = RESTART
        box(x, y, w, h, col(GOLD))
        gfx.bg_str("RESTART THE TULIP", x, y, BLACK, BIG, w, h)
        text("The grid keeps your song. Petri opens again by itself,", x, y + 116, GREY, MID)
        text("now and every time the Tulip gets power.", x, y + 146, GREY, MID)

# Opening Petri at power-up: one line in the Tulip's boot.py, which runs this
# little file. It counts the tries and gives up after 3, so that a problem can't
# restart the Tulip forever. After 10 good seconds, tick() sets it back.
BOOT = "execfile('petri/autostart.py')"
AUTO = """# written by petri.py: opens Petri at power-up
import tulip
_f = tulip.root_dir() + 'user/petri/tries'
try:
    with open(_f) as _t: _n = int(_t.read())
except (OSError, ValueError):
    _n = 0
if _n < 3:
    with open(_f, 'w') as _t: _t.write(str(_n + 1))
    tulip.run('petri')
else:
    print("Petri didn't start well 3 times, so it waits for you:  run('petri')")
"""

def forget_tries():
    try:
        os.remove(tulip.root_dir() + "user/petri/tries")
    except OSError:
        pass

def at_power_up(on=True):
    """Opens Petri when the Tulip gets power. at_power_up(False) stops that."""
    user = tulip.root_dir() + "user/"
    try:
        with open(user + "boot.py") as f:
            old = f.read()
    except OSError:
        old = ""
    lines = [l for l in old.split("\n") if l.strip().replace('"', "'") not in ("run('petri')", BOOT)]
    while lines and not lines[-1].strip():
        lines.pop()
    new = "\n".join(lines + ([BOOT] if on else [])) + "\n"
    with open(user + "petri/autostart.py", "w") as f:
        f.write(AUTO)
    if new != old:
        with open(user + "boot.py", "w") as f:
            f.write(new)
    forget_tries()

def restart():
    at_power_up()
    reset()

def status():
    """What's connected, for the line above the knobs."""
    if petri_cv is None:
        return "no I2C on this Tulip: tap the boxes instead"
    n = len(petri_cv.found)
    return "knobs: %s    CV: %s" % ("on" if petri_knobs.ok else "not found, tap the boxes instead",
                                    "%d DACs" % n if n else "no DACs found") + (
        "    XL 3: on" if xl and xl.heard else "")

def redraw():
    draw_parts()
    if linked:
        draw_tap()
    gfx.fresh = False

def draw_parts():
    if not linked:
        if "all" in dirty:
            draw_waiting()
        dirty.clear()
        return
    parts = set(dirty)
    dirty.clear()
    every = "all" in parts
    if every:
        box(0, 0, 1024, 600, BLACK)
        gfx.fresh = True
    if every or "head" in parts:
        draw_head()
    elif "pop" in parts and pop_end:
        draw_pop()
    if S(103) > 2 and pages:           # EUC or Taxis (petri_pages.py)
        pages.draw(here, parts)
        return
    if every or "main" in parts:
        (draw_roll, draw_set_map, draw_tracks)[S(103) if S(103) < 3 else 0]()
        gfx.wipe(0, 408, 1024, 22)
        text(status(), 12, 426, GREY, SMALL)
    elif S(103) == 0:
        move_playhead()
    if every or "knobs" in parts:
        draw_knobs()

# ------------------------------------------------------------ loop
def turn(cc, d):
    """A knob was turned: message cc, d clicks."""
    turned[cc] = turned.get(cc, 0) + d

def turn_box(i, d):
    """Box i (0-7) at the bottom of the screen: a knob, or a tab's setting."""
    turn(60 + i if S(103) > 2 else KNOBS[i][2], d)

def push_box(i):
    pushed.append(11 + i if S(103) > 2 else KNOBS[i][4])

def push_knob(i):
    a = KNOBS[i][4]
    if S(103) > 2:
        a = PAGE_PUSH.get(a, a)
    if a:
        pushed.append(a)

def send_turns():
    """Sends what the knobs did. Turns add up, so a fast spin is one message."""
    if not linked:
        turned.clear()
        del pushed[:]
        return
    sent = 0
    while pushed and sent < 3:
        p = pushed.pop(0)              # a push, or (message, value)
        to_grid(*(p if isinstance(p, tuple) else (51, p)))
        sent += 1
    for cc in list(turned):
        if sent < 3:
            d = max(-63, min(63, turned[cc]))
            turned[cc] -= d
            if not turned[cc]:
                del turned[cc]
            if d:
                to_grid(cc, 64 + d)
                sent += 1
    while xl and xl.again and sent < 4:
        to_mixer(*xl.again.pop())
        sent += 1

def lights():
    """The knob lights: the same colors as the boxes. One change at a time."""
    for i in range(8):
        c = knob_color(i)
        if lit[i] != c:
            lit[i] = c
            petri_knobs.light(i, c)
            return

def look_for_i2c():
    if petri_cv is None:
        return
    if petri_cv.i2c is None:           # it can't be opened right after power-up
        if not petri_cv.setup() and petri_cv.i2c is None:
            return
        dirty.add("main")
    if not petri_knobs.ok:
        if petri_knobs.start():
            lit[:] = [None] * 8
            dirty.add("main")

def tick(my_gen):
    global last_hello, last_look, last_tick, linked, pop_end, tapped, untap, started
    if app is None or my_gen != gen:
        return
    if gfx.jobs and "all" in dirty:    # about to draw everything anyway
        gfx.clear()
    tulip.defer(tick, my_gen, 1 if gfx.jobs else 30)   # first, so an error below can't stop it
    now = tulip.ticks_ms()
    if gfx.jobs and now - last_tick < 25:
        gfx.run(DRAW_MS)
        return
    last_tick = now
    if linked and now - last_seen > 6000:
        linked = False
        dirty.add("all")
    if started and now - started > 10000:
        started = 0
        forget_tries()
    if now - last_hello > 2000:
        last_hello = now
        to_grid(50, 2 if linked and 102 in st else 1)
    if petri_knobs is not None:
        if now - last_look > 5000:
            last_look = now
            look_for_i2c()
        turns, pushes = petri_knobs.read()
        for i in range(8):
            if turns[i]:
                turn(KNOBS[i][2], turns[i])
        for i in pushes:
            push_knob(i)
        if petri_knobs.ok:
            lights()
    if pop_end and now > pop_end:
        pop_end = 0
        dirty.add("head")
    if tapped and now > tapped[2]:
        untap, tapped = tapped[0], None
    send_turns()
    if resp:
        resp.tick()
    if on_screen and now >= splash_end:
        if not gfx.jobs:               # the last drawing is finished
            redraw()
        gfx.run(DRAW_MS)

def go_to(x, y):
    """A tap on the clip: the grid (the blue frame) goes to that bar and those rows."""
    w, length = RW // clip_len(), clip_len()
    if not RX - 10 <= x < RX + length * w + 10:
        return
    s = max(0, min(length - 1, (x - RX) // w))
    deg = roll_rows() + ROWS - 1 - (y - RY) // RH
    bar = s // (16 * zoom()) - (S(109, 1) - 1)
    rows = 0
    if not 0 <= deg - S(110, 14) < 7:  # not on the grid yet: put it in the middle
        rows = max(0, deg - 3) - S(110, 14)
    for cc, d in ((54, bar), (55, rows)):
        turned.pop(cc, None)
        if d:
            turn(cc, d)

def press_key(x, y, hold=0):
    """Presses a key of the grid (x 1-16, y 1-8) and lets go, after hold ms."""
    if not new_grid:
        show("THE GRID", "needs the new p_link.lua", 0, RED)
        return
    k = (y - 1) * 16 + x - 1
    pushed.append((68, k))
    if hold:
        tulip.defer(let_go, k, hold)
    else:
        pushed.append((69, k))

def let_go(k):
    pushed.append((69, k))

def open_part(part, now_open, parts):
    """Opens a part of the open tab. Pressing a tab again opens its next part."""
    for _ in range((part - now_open) % parts):
        pushed.append(21)

def pattern_tap(i, saved):
    """One of the 16 patterns: load it, or save into an empty one."""
    press_key(i + 1, 3 if saved else 4)
    if new_grid:
        show("PATTERN %d" % (i + 1), "loaded" if saved and not S(108) else
             "on the next bar" if saved else "saved", (i + 1) / 16, PERI)

def mark(what, push=False):
    """A white frame around what you tapped, for a moment."""
    global tapped, untap
    if tapped and tapped[0] != what:
        untap = tapped[0]
    tapped = (what, push, tulip.ticks_ms() + 200)

def touch_track():
    """The TRACK box: all tracks, and back."""
    if S(103) == 2 or not new_grid:
        pushed.append((58, 64 - 9) if S(103) == 2 else 9)
        return
    if S(103) == 1:
        pushed.append(8)               # close SET first
    press_key(track(), 8)              # like pressing its key on the grid again

def touch_set(x, y):
    """A key on the SET map."""
    global clear_at
    k = ((x - 4) // 64 + 1, (y - RY) // 42 + 1)
    if k not in set_keys:
        return
    if set_keys[k][3]:                 # dim: say why
        show(*{(2, 6): ("PASTE", "copy a track first", 0, PEACH),
               (3, 6): ("DOUBLE", "128 is the most", 0, PEACH),
               (11, 6): ("PASTE BAR", "copy one first", 0, PEACH)}.get(
                   k, ("TEMPO", "set by the clock", 0, LIME)))
        return
    mark(k)
    press_key(*k)
    if not new_grid:
        return
    if k == (16, 6):
        again = tulip.ticks_ms() - clear_at < 1900
        clear_at = -10000 if again else tulip.ticks_ms()
        show("CLEAR TRACK %d" % track(), "cleared" if again else "tap again", 1 if again else 0.5, RED)
    elif k == (1, 6):
        show("COPY", "track %d" % track(), 1, PEACH)
    elif k == (10, 6):
        show("COPY BAR", "copied", 1, PEACH)

def touch(up):
    """Tap a knob box: left half = down, right half = up, bottom = push. Or tap
    what's in the middle: the clip, a key of the SET map, a track, a step."""
    global touching, touched_at, splash_end
    if up:
        touching = False
        return
    # While your finger is down, this is called again and again. If the "up" got
    # lost, a pause means it's a new touch.
    now = tulip.ticks_ms()
    again = touching and now - touched_at < 300
    touching, touched_at = True, now
    if again:
        return
    if now < splash_end:
        splash_end = 0
        return
    x, y = tulip.touch()[:2]
    if not linked:
        a, b, w, h = RESTART
        if reset and usb is False and a <= x < a + w and b <= y < b + h:
            restart()
        return
    if linked and y < 92 and x < 230:
        touch_track()
        return
    if linked and y < PH + 2 and PX <= x < PX + 3 * PW:
        open_page((x - PX) // PW)      # BIBLION, EUCLID, TAXIS
        return
    if linked and y < 92 and (640 <= x < 850 and S(103) > 2 or
                              x < 510 and not S(103) and S(119) >> 4 & 3):
        pushed.append(10)              # use this page's engine
        return
    if linked and y < 96 and (780 <= x < 870 if S(103) < 3 else 850 <= x < 904):
        pushed.append(1)               # play / stop
        return
    if linked and S(103) > 2 and 92 <= y < 132 and 0 <= x < 1024:
        pushed.append(11 + x // KW)    # a tab
        return
    if linked and not S(103) and RY <= y < RY + ROWS * RH:
        go_to(x, y)                    # the piano roll: move the grid there
        return
    if linked and S(103) == 1 and RY <= y < RY + 7 * 42:
        touch_set(x, y)
        return
    if linked and S(103) == 2 and RY <= y < RY + 8 * 38:
        if x < 590:
            press_key(1, (y - RY) // 38 + 1)   # track 8 on top, like the grid
        return
    if linked and S(103) > 2 and 132 <= y < KY:
        m = pages.mod(S(103)) if pages else None
        if m and hasattr(m, "touch"):
            m.touch(here, pages.gx, x, y)
        return
    if not linked or y < KY or not 0 <= x < 1024:
        return
    i, push = x // KW, y >= KY + 114
    if S(103) > 2 and not (pages and pages.there(S(103), i, push)):
        return                         # an empty place
    mark(i, push)
    if push:
        push_box(i)
    else:
        turn_box(i, 1 if x % KW >= KW // 2 else -1)
    if S(103) < 3:                     # say why if nothing can happen
        if i == 3 and not S(60) and not S(61):
            show("PATTERN", "none saved yet", 0, PERI)
        elif i == 5 and not push and not S(103) and x % KW < KW // 2:
            show("PAGE", "this is the first", 0, WHITE_RGB)
        elif i == 6 and not push and clip_len() <= 16 * zoom():
            show("BAR", "only one here", 1, NAV)
        elif i == 6 and push:
            show("COPY BAR", "copied", 1, PEACH)
        elif i == 7 and push and not S(119) & 8:
            show("PASTE BAR", "copy one first", 0, PEACH)

def activate(screen):
    global on_screen, touching, splash_end
    on_screen, touching = True, False
    gfx.clear()
    picture = screen.app_dir + "/petri_splash.png"
    if splash_end < 0 and tulip.exists(picture):
        tulip.bg_png(picture, 0, 0)
        splash_end = tulip.ticks_ms() + SPLASH * 1000
    else:                              # coming back from another app
        splash_end = 0
        tulip.bg_clear(BLACK)
    tulip.touch_callback(touch)
    dirty.add("all")

def deactivate(screen):
    global on_screen
    on_screen = False
    gfx.clear()
    tulip.touch_callback()
    tulip.bg_clear()

def quit(screen):
    global app
    app = None
    midi.remove_callback(listener)
    if xl:
        xl.stop()
    if petri_cv is not None:
        petri_cv.stop()

def run(screen):
    global app, gen, splash_end, xl, listener, started
    app = screen
    started = tulip.ticks_ms() if reset else 0
    splash_end = -1 if SPLASH else 0
    gen += 1
    screen.activate_callback = activate
    screen.deactivate_callback = deactivate
    screen.quit_callback = quit
    midi.config.show_warnings = False  # channels 2-8 and 16 are Petri's
    if resp:
        resp.petri = here
    if pages:
        pages.load()
    if petri_cv is not None:
        petri_cv.start()
        look_for_i2c()
    try:
        midi.add_callback(from_midi, with_port=True)
        listener = from_midi
        if xl:
            xl.start()
    except TypeError:                  # this software can't tell the jack from USB
        print("petri: run tulip.upgrade() to use the Launch Control XL 3")
        xl = None
        midi.add_callback(from_grid)
        listener = from_grid
    screen.present()
    tulip.defer(tick, gen, 300)
