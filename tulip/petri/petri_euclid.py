# petri_euclid.py - the Tulip's screen for the grid's EUC page (after the
# Torso T-1). petri_pages.py draws the tabs and the 8 settings; this file says
# what they're called and draws the middle: the steps as a circle and in rows
# of 16 like the grid, and below that the note pool, cycles or patterns.

import math, petri_pages
import petri_draw as gfx

TITLE, COLOR = "EUCLID", (60, 255, 150)
CYC = (255, 180, 0)
DIVS = ("1/1", "1/2", "1/4", "1/8", "1/16", "1/32", "1/64", "1/3", "1/6", "1/12", "1/24", "1/48")
REPS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 16, 24, 32, 48, 64)
NOTES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")

# name, color, the 8 settings, what's on the grid's faders (first / second half)
TABS = (
    ("SHAPE", (0, 220, 255), ("STEPS", "PULSES", "ROTATE", "DIVISION", "LENGTH", "RETRIGGER", None, None), 1, 1),
    ("REPEAT", (255, 110, 0), ("REPEATS", "TIME", "PACE", "OFFSET", None, None, None, None), 1, None),
    ("GROOVE", (150, 255, 0), ("VELOCITY", "ACCENT", "GROOVE", "SUSTAIN", "TIMING", "DELAY", "CHANCE", None), 1, 1),
    ("PITCH", (190, 90, 255), ("TRANSPOSE", "HARMONY", "SCALE", "ROOT", None, None, None, None), None, None),
    ("VOICE", (255, 0, 200), ("VOICING", "STYLE", "RANGE", "PHRASE", "PHRASE TIME", None, None, None), 1, 1),
    ("RANDOM", (255, 50, 80), ("RATE", "VELOCITY", "SUSTAIN", "REPEATS", "TIME", "VOICING", "RANGE", "PITCH"), 1, 1),
    ("CYCLES", CYC, ("HOW MANY", None, None, None, None, None, None, None), None, None),
    ("PAT / AUTO", (30, 90, 255), ("A: WHAT", "A: SHAPE", "A: RATE", "A: DEPTH",
                                  "B: WHAT", "B: SHAPE", "B: RATE", "B: DEPTH"), 1, 1),
)
# PAT / AUTO: tap it again for lane A, again for lane B. What a lane moves:
AUTO_T = ("rotate", "pulses", "steps", "length", "repeats", "time", "pace", "velocity",
          "accent", "sustain", "timing", "chance", "transpose", "harmony", "voicing", "range")
AUTO_SHAPES = ("sine", "triangle", "ramp up", "ramp down", "square", "random", "glide")
AUTO_RATES = ("32 bars", "16 bars", "8 bars", "4 bars", "2 bars", "1 bar", "1/2", "1/4", "1/8", "1/16")

def here(tab, i, part):
    """Is box i on the grid's faders now? On PAT / AUTO: part 2 = A, 3 = B."""
    if tab == 7:
        return part == (2 if i < 4 else 3)
    return part == (1 if i < 4 else 2)
PM = (-7, 7)
BARS = (((1, 64), (0, 64), (0, 63), (1, 12), (0, 64), (0, 16)),
        ((0, 15), (1, 12), PM, PM),
        ((1, 127), PM, (1, 8), (1, 16), PM, (0, 15), (1, 16)),
        (PM, PM, (1, 14), (0, 11)),
        (PM, (1, 6), PM, (1, 8), (1, 5)),
        ((0, 15), PM, PM, PM, PM, PM, PM, PM),
        ((1, 16),), ((0, 16), (1, 7), (1, 10), PM, (0, 16), (1, 7), (1, 10), PM))
# lists of words for settings that aren't amounts: tab * 8 + setting
WORDS = {3: DIVS, 9: DIVS,
         18: ("drum 1", "drum 2", "drum 3", "drum 4", "fall", "V", "wave", "beat"),
         26: ("major", "minor", "dorian", "mixo", "m.pent", "chrom", "phryg", "lyd", "locr",
              "M.pent", "harm", "melod", "blues", "whole"),
         33: ("chord", "chord ramp", "chord climb", "notes", "arp", "arp climb"),
         35: ("cadence 1", "cadence 2", "cadence 3", "cadence 4", "saw", "triangle", "wave", "pulse"),
         36: ("16 bars", "8 bars", "4 bars", "2 bars", "1 bar"),
         57: AUTO_SHAPES, 61: AUTO_SHAPES, 58: AUTO_RATES, 62: AUTO_RATES}
# one line about each setting, shown when it's touched
HELP = {
    0: "How many steps the pattern has.",
    1: "How many of the steps play. They're spread as evenly as possible.",
    2: "Moves the pulses along the steps.",
    3: "How long one step is. 1/3 to 1/48 are triplets.",
    4: "Starts over after this many steps, without moving the pulses.",
    5: "On this step, arpeggio and phrase start from the beginning.",
    8: "Extra notes after every pulse.",
    9: "The time between repeats.",
    10: "Repeats speed up (+) or slow down (-), like a bouncing ball.",
    11: "Repeats get louder (+) or softer (-).",
    16: "How loud the notes are.",
    17: "How much louder the groove's strong steps are (- = softer).",
    18: "Which steps are strong.",
    19: "How long notes are held. 100 % = until the next step.",
    20: "Swing: every second step late (+), or every first one (-).",
    21: "Moves the whole track later. 6 ticks = a 16th.",
    22: "How likely each pulse is to play.",
    24: "Moves all notes up or down the scale.",
    25: "Moves every second note of the pool up or down the scale.",
    26: "The scale, for all of Petri.",
    27: "The root note, for all of Petri.",
    32: "Puts the lowest (+) or highest (-) notes an octave over.",
    33: "Whole chords or one note at a time, and how voicing moves them.",
    34: "How far the melody wanders.",
    35: "The shape it wanders in.",
    36: "How long one round of that shape takes.",
    40: "How fast the random pattern changes. 0 = it stays the same.",
    56: "What lane A moves while it plays. Tap the lit key again: off.",
    57: "Lane A's shape. Ramps go one way, random jumps, glide slides.",
    58: "How long one round of lane A's shape takes.",
    59: "How far lane A moves it. - = upside down. 0 = still.",
    60: "What lane B moves while it plays. Tap the lit key again: off.",
    61: "Lane B's shape. Ramps go one way, random jumps, glide slides.",
    62: "How long one round of lane B's shape takes.",
    63: "How far lane B moves it. - = upside down. 0 = still.",
    41: "Random loudness.", 42: "Random note length.", 43: "Random repeats.",
    44: "Random time between repeats.", 45: "Random voicing.",
    46: "Random phrase range.", 47: "Random notes of the scale.",
}

def bar(tab, i):
    b = BARS[tab]
    return b[i] if i < len(b) else (0, 1)

def value(tab, i, v):
    k = tab * 8 + i
    if k in (56, 60):
        return AUTO_T[v - 1] if 0 < v <= len(AUTO_T) else "off"
    if k in WORDS:
        return WORDS[k][max(1, min(len(WORDS[k]), v)) - 1]
    if k == 27:
        return NOTES[v % 12]
    if k in (4, 5, 8, 21) and v == 0:
        return "off"
    if k == 8:
        return str(REPS[v & 15])
    if k == 5:
        return "step %d" % v
    if k == 21:
        return "%d tick%s" % (v, "" if v == 1 else "s")
    if k == 19:
        return "%d %%" % (v * 100 // 8)
    if k == 22:
        return "%d %%" % (v * 100 // 16)
    if k == 40:
        return "%d %%" % (v * 100 // 15)
    if bar(tab, i)[0] < 0:
        return "%+d" % v if v else "0"
    return str(v)

# ------------------------------------------------------------ the steps
CX, CY, CR = 138, 270, 112       # the circle
PX, PY, PH = 290, 140, 108       # the rows of steps, 16 to a row like the grid
CW = 45                          # width of one grid column
DY = 262                         # below: pool, cycles, patterns or help
now = -1                         # the step that's playing
old = {}                         # step -> what's drawn for it
shown = 0                        # how many steps are on screen
middle = None

def bit(gx, first, i):
    return gx.get(first + i // 7, 0) >> (i % 7) & 1

def look(gx, s):
    """What step s looks like, as one number."""
    return (bit(gx, 24, s) | bit(gx, 34, s) << 1 | bit(gx, 44, s) << 2 | (s == now) << 3
            | (s + 1 == gx.get(13, 0)) << 4 | (s >= gx.get(10, 0)) << 5)

def paint(p, gx, s):
    f = look(gx, s)
    if old.get(s) == f:
        return
    old[s] = f
    n = shown
    rgb = p.TRACK_RGB[p.track() - 1]
    plays, forced, own, cut = f & 1, f & 2, f & 4, f & 32
    c = p.col(rgb, 0.4 if cut else 1) if plays else p.BLACK
    if f & 8:
        c = p.WHITE if plays else p.GREY
    on_c = p.WHITE if c == p.BLACK or cut else p.ink(rgb)
    if f & 8:
        on_c = p.BLACK
    # in the circle
    a = 6.2831853 * s / n - 1.5707963
    x, y = int(CX + CR * math.cos(a)), int(CY + CR * math.sin(a))
    r = max(3, min(13, int(CR * 2.6 / n)))
    gfx.bg_circle(x, y, r, c if c != p.BLACK else p.LINE, 1)
    if not plays and not f & 8 and r > 5:
        gfx.bg_circle(x, y, r - 2, p.BLACK, 1)
    # in the rows
    rows = (n + 15) // 16
    h = PH // max(2, rows)
    x, y = PX + s % 16 * CW, PY + s // 16 * h
    edge = p.WHITE if f & 16 else p.LINE if not plays else c
    p.box(x + 1, y + 1, CW - 3, h - 3, edge)
    if c == p.BLACK or f & 16:
        p.box(x + 4, y + 4, CW - 9, h - 9, c)
    if s % 4 == 0:                     # the beats, so you can count
        p.box(x + 1, y + h - 2, CW - 3, 2, p.GREY)
    mx, my = x + CW // 2 - 1, y + h // 2 - 1
    if forced:                         # + forced on, - forced off
        p.box(mx - 7, my - 1, 15, 3, on_c)
        if plays:
            p.box(mx - 1, my - 7, 3, 15, on_c)
    if own:                            # a corner: this step has its own settings
        p.box(x + CW - 15, y + 5, 8, 8, p.col(CYC) if on_c == p.WHITE else p.BLACK)

def steps(p, gx, every):
    global shown, middle
    n = gx.get(9, 0)
    if every:
        shown = 0                      # nothing is on the screen now
    if n < 1:                          # the numbers are still on their way
        return
    if shown != n:
        shown = n
        old.clear()
        middle = None
        gfx.wipe(0, 136, 276, 268)
        gfx.wipe(PX, PY, 16 * CW, PH + 2)
    for s in range(n):
        paint(p, gx, s)
    m = (sum([bit(gx, 24, s) for s in range(n)]), gx.get(11, 0), gx.get(12, 0), gx.get(15, 1))
    if m != middle:
        middle = m
        gfx.wipe(CX - 70, CY - 46, 140, 92)
        gfx.bg_str("%d / %d" % (m[0], n), CX - 70, CY - 40, p.WHITE, p.BIG, 140, 40)
        if m[1]:
            gfx.bg_str("cycle %d only" % m[1], CX - 70, CY + 2, p.col(CYC), p.SMALL, 140, 20)
        elif m[3] > 1:
            gfx.bg_str("%d cycles" % m[3], CX - 70, CY + 2, p.GREY, p.SMALL, 140, 20)
        if m[2] and m[3] > 1:
            gfx.bg_str("playing %d" % m[2], CX - 70, CY + 22, p.GREY, p.SMALL, 140, 20)

# ------------------------------------------------------------ below the steps
def cell(p, col, y, h, label, c, full, frame=0, strong=True):
    """One grid key: full = filled with the color c, else an outline."""
    x = PX + col * CW
    k = p.col(c) if strong else p.LINE
    p.box(x + 1, y + 1, CW - 3, h - 3, p.WHITE if frame else k)
    inner = k if full else p.BLACK
    e = 4 if frame else 2
    p.box(x + e, y + e, CW - 1 - 2 * e, h - 1 - 2 * e, inner)
    gfx.bg_str(label, x, y, p.ink(c) if full and strong else p.WHITE if strong else p.GREY,
                 p.SMALL, CW - 1, h - 2)

def draw_pool(p, gx):
    c = TABS[3][1]
    kit = p.KIT_TRACKS.get(p.track())
    n = 7 if kit else len(p.SCALES[max(1, min(len(p.SCALES), p.S(100, 2))) - 1][1])
    for row in range(4):
        o = gx.get(14, 1) + 3 - row
        for i in range(n):
            note = p.note_for(o * n + i)
            if note is None:
                continue
            s = p.note_name(note)
            if kit and kit[0] <= note < kit[0] + kit[1]:
                s = chr(65 + note - kit[0])
            on = bit(gx, 54, (3 - row) * 12 + i)
            cell(p, i, DY + row * 35, 35, s, c if on or i else p.GOLD, on)
    x = PX + (n * CW) + 16
    i = gx.get(1, 0)
    if n < 12 and i and 23 + i in HELP:
        p.text(TABS[3][2][i - 1], x, DY + 26, p.col(c), p.SMALL)
        p.text(HELP[23 + i], x, DY + 50, p.WHITE, p.SMALL)
    elif n < 12:
        for i, s in enumerate(("The notes to play.", "Keys = notes of the scale,", "rows = octaves.",
                               "Up / down: other octaves.")):
            p.text(s, x, DY + 26 + i * 24, p.WHITE if i == 0 else p.GREY, p.SMALL)

def draw_cycles(p, gx):
    n, pick = gx.get(15, 1), gx.get(11, 0)
    for i in range(16):
        there = i < n
        cell(p, i, DY, 40, str(i + 1), CYC, i + 1 == pick, i + 1 == gx.get(12, 0), there)
        if there and bit(gx, 64, i):
            p.box(PX + i * CW + 12, DY + 32, CW - 25, 4, p.BLACK if i + 1 == pick else p.WHITE)
    if pick:
        p.text("Changes on every tab go into cycle %d only. Tap it again for all." % pick,
               PX, DY + 66, p.col(CYC), p.SMALL)
    else:
        p.text("Changes go into every cycle. Tap a cycle to change only that one.",
               PX, DY + 66, p.WHITE, p.SMALL)
    p.text("White frame = playing. White line = it has changes. CLEAR empties the picked one.",
           PX, DY + 90, p.GREY, p.SMALL)
    p.text("The row below on the grid sets how many cycles there are.", PX, DY + 114, p.GREY, p.SMALL)

def draw_patterns(p, gx):
    c = TABS[7][1]
    for i in range(16):
        used = bit(gx, 61, i)
        cell(p, i, DY, 40, str(i + 1), c, i + 1 == gx.get(4, 0), i + 1 == gx.get(5, 0), used)
    n = gx.get(67, 0)
    p.text("CHAIN", PX, DY + 60, p.col(CYC), p.SMALL)
    for i in range(min(n, 15)):
        k = gx.get(68 + i, 0)          # not buttons, so just numbers
        gfx.bg_str(str(k), PX + i * CW, DY + 66, p.WHITE if k == gx.get(4, 0) else p.col(CYC), p.MID, CW, 32)
    if not n:
        p.text("empty: the pattern repeats", PX + 70, DY + 60, p.GREY, p.SMALL)
    p.text("Tap one to load it, or an empty one to save. Row 5 on the grid adds to the chain, red empties it.",
           PX, DY + 124, p.GREY, p.SMALL)

def draw_help(p, gx):
    i = gx.get(1, 0)
    t = gx.get(0, 1) - 1
    if i and t * 8 + i - 1 in HELP:
        p.text(TABS[t][2][i - 1], PX, DY + 30, p.col(TABS[t][1]), p.MID)
        p.text(HELP[t * 8 + i - 1], PX, DY + 56, p.WHITE, p.MID)
    else:
        p.text("Tap a step: play it or not. Hold it on the grid and change a setting: only that step.",
               PX, DY + 30, p.WHITE, p.SMALL)
    y = DY + 104
    for x, s in ((0, "forced on"), (150, "forced off"), (310, "has its own settings")):
        if x < 300:
            p.box(PX + x, y - 1, 15, 3, p.WHITE)
        if x == 0:
            p.box(PX + 6, y - 7, 3, 15, p.WHITE)
        if x == 310:
            p.box(PX + x + 4, y - 4, 8, 8, p.col(CYC))
        p.text(s, PX + x + 24, y + 6, p.GREY, p.SMALL)

def below(p, gx):
    gfx.wipe(PX - 4, DY - 4, 1024 - PX + 4, 404 - DY + 4)
    t = gx.get(0, 1)
    if t == 4:
        draw_pool(p, gx)
    else:
        f = {7: draw_cycles, 8: draw_patterns}.get(t, draw_help)
        if t == 8 and gx.get(3, 1) > 1:     # AUTO lanes: the help line
            f = draw_help
        f(p, gx)

# which numbers the lower part shows, by tab (help: the setting touched)
BELOW = {4: lambda i: i in (1, 3, 14) or 54 <= i < 61,
         7: lambda i: i in (11, 12, 15) or 64 <= i < 67,
         8: lambda i: i in (1, 3, 4, 5) or 61 <= i < 64 or i > 66}

def draw(p, gx, parts):
    global now
    now = petri_pages.step if p.S(108) else -1
    if parts is None or "main" in parts:
        steps(p, gx, True)
        below(p, gx)
        return
    nums = [i for i in parts if isinstance(i, int)]
    if [i for i in nums if 8 < i < 54 and i != 14]:
        steps(p, gx, False)
    f = BELOW.get(gx.get(0, 1), lambda i: i == 1)
    if [i for i in nums if f(i)]:
        below(p, gx)

def touch(p, gx, x, y):
    """A tap in the middle of the screen: presses the key that does the same."""
    t, n, s = gx.get(0, 1), gx.get(9, 0), -1
    i, r = (x - PX) // CW, (y - DY) // 35
    far = math.sqrt((x - CX) ** 2 + (y - CY) ** 2)
    if 0 <= i < 16 and PY <= y < PY + PH:            # the rows of steps
        s = (y - PY) // (PH // max(2, (n + 15) // 16)) * 16 + i
    elif x < PX - 8 and CR - 36 < far < CR + 30 and n:  # the circle
        s = int((math.atan2(y - CY, x - CX) + 7.8539816) / 6.2831853 * n + 0.5) % n
    if s >= 0:
        if s < n:
            if n > 32:                 # the half of the steps that's on the grid
                p.press_key(p.RIGHT if s > 31 else p.LEFT, 8)
            p.press_key(s % 16 + 1, s // 16 % 2 + 1)
    elif not 0 <= i < 16 or r < 0:
        return
    elif t == 4 and r < 4:             # the note pool
        k = 7 if p.KIT_TRACKS.get(p.track()) else len(p.SCALES[max(1, min(len(p.SCALES), p.S(100, 2))) - 1][1])
        if i < k and p.note_for((gx.get(14, 1) + 3 - r) * k + i) is not None:
            p.open_part(1, gx.get(3, 1), 2)
            p.press_key(i + 1, 3 + r)
    elif t == 7 and y < DY + 44 and i < gx.get(15, 1):
        p.press_key(i + 1, 3)
    elif t == 8 and y < DY + 44:
        p.pattern_tap(i, bit(gx, 61, i))

def step(p, gx, was, new):
    global now
    was, now = now, new
    for s in (was, new):
        if 0 <= s < shown:
            paint(p, gx, s)
