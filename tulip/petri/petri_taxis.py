# petri_taxis.py - the Tulip's screen for the grid's Taxis page (after the OXI
# One). petri_pages.py draws the tabs and the 8 settings; this file says what
# they're called and draws the middle of the screen.

import math, petri_pages
import petri_draw as gfx

TITLE, COLOR = "TAXIS", (255, 110, 50)
DIVS = ("1/1", "1/2", "1/4", "1/8", "1/16", "1/32", "1/64", "1/3", "1/6", "1/12", "1/24", "1/48")
CONDS = ("always", "1st time", "not 1st", "1 of 2", "2 of 2", "1 of 3", "2 of 3", "3 of 3",
         "1 of 4", "2 of 4", "3 of 4", "4 of 4", "if last", "if not last")
CHORDS = ("triad", "7th", "9th", "sus2", "sus4", "6th", "power", "add9", "octave", "1 note")
MODES = ("", "CHORD", "MULTI", "STOCH", "MATRIX")
LANES = ("trig", "note", "random", "velocity", "octave", "gate", "chance", "repeats")
LANE_RGB = ((255, 255, 255), (190, 90, 255), (255, 0, 130), (170, 255, 0),
            (70, 120, 255), (0, 220, 255), (255, 210, 0), (255, 120, 0))
LOW = (0, 0, 0, 1, 0, 1, 1, 1)         # matrix lanes: lowest value
HIGH = (1, 14, 4, 5, 4, 5, 5, 5)

TABS = (
    ("TRIGS", (0, 220, 255), ("CHANCE", "REPEATS", "WHEN", "VELOCITY", "LATE", None, None, None)),
    ("CHORD", (190, 90, 255), ("ROOT", "TYPE", "INVERSION", "LENGTH", "UNIT", "HOW MANY", "STRUM", "VELOCITY")),
    ("MULTI", (255, 120, 0), ("LANE", "STEPS", "SPEED", "CHANCE", "REPEATS", "VELOCITY", "FILL", None)),
    ("STOCH", (255, 0, 130), ("NEW RHYTHM", "NEW NOTES", "OCTAVES", "SHORTEST", "LONGEST", "HOW MANY", "GATE", "RESTS")),
    ("MATRIX", (70, 120, 255), ("LANE", "STEPS", "SPEED", "DIRECTION", "FILL", None, None, None)),
    ("ARP", (170, 255, 0), ("PATTERN", "SPEED", "OCTAVES", "GATE", None, None, None, None)),
    ("LFO", (255, 210, 0), ("SHAPE", "SPEED", "DEPTH", "CC", "CENTER", None, None, None)),
    ("SONG", (0, 255, 110), ("SLOT", "PATTERN", "BARS", None, None, None, None, None)),
)
PM = (-7, 7)
BARS = (((1, 16), (1, 8), (1, 14), PM, (0, 5)),
        ((0, 7), (1, 10), (-3, 3), (1, 8), (1, 12), (1, 16), (0, 7), (1, 127)),
        ((1, 8), (1, 16), (1, 12), (1, 16), (1, 8), (1, 127), (0, 16)),
        ((0, 15), (0, 15), (1, 4), (1, 12), (1, 12), (1, 16), (1, 16), (0, 15)),
        ((1, 8), (1, 16), (1, 12), (1, 4), (0, 16)),
        ((0, 6), (1, 12), (1, 4), (1, 16)),
        ((0, 6), (1, 8), (1, 127), (1, 127), (1, 127)),
        ((1, 16), (0, 16), (1, 16)))
# the first setting on the grid's faders, for each part of a tab
PARTS = ((0, 4), (0, 4), (9, 1, 5), (9, 0, 4), (9, 1), (0,), (0, 4), (9,))
WORDS = {2: CONDS, 9: CHORDS, 12: DIVS, 18: DIVS, 27: DIVS, 28: DIVS, 34: DIVS, 41: DIVS,
         35: ("forward", "backward", "there+back", "random"), 32: LANES,
         49: ("16 bars", "8 bars", "4 bars", "2 bars", "1 bar", "2 beats", "1 beat", "1/8")}
ARPS = ("off", "up", "down", "up+down", "random", "as played", "all")
WAVES = ("off", "sine", "triangle", "ramp up", "ramp down", "square", "random")
HELP = {
    0: "How likely this step is to play.", 1: "Plays the step's notes this many times.",
    2: "Which times around it plays. 'If last' = only if the last WHEN came true.",
    3: "Louder or softer than the notes were set.", 4: "Plays late. 6 ticks = a 16th.",
    8: "The chord's lowest note, as a step of the scale. 0 = silence.",
    9: "Which notes of the scale are added.", 10: "Moves low notes up (+) or high notes down (-).",
    11: "How many units this chord lasts.", 12: "One unit of length, for all chords.",
    13: "How many chords play before starting over.", 14: "Ticks between the notes, like a strum.",
    16: "The drum lane to set.", 17: "Lanes can have different lengths.",
    19: "How likely each of its steps is.", 20: "Plays every step this many times.",
    22: "Adds this many evenly spread steps (Euclidean) to the ones you tapped.",
    24: "How often a length changes. 0 = the rhythm stays.", 25: "How often a note changes. 0 = the notes stay.",
    26: "How many octaves the notes are picked from.", 29: "How many notes before the loop starts over.",
    30: "How long notes are held. 100 % = until the next one.", 31: "How often there's a rest instead.",
    33: "Lanes can have different lengths, so the result keeps shifting.",
    36: "Evenly spread trigs, where you didn't set any.",
    40: "Plays the notes the track holds one at a time.", 43: "How long each note is held.",
    48: "Moves a control change message by itself.", 50: "How far it moves.", 51: "Which control change.",
    52: "The middle of the movement.",
}

def bar(tab, i):
    b = BARS[tab]
    return b[i] if i < len(b) else (0, 1)

def here(tab, i, part):
    a = PARTS[tab]
    a = a[min(part, len(a)) - 1]
    return a <= i < a + 4

def value(tab, i, v):
    k = tab * 8 + i
    if k in WORDS:
        return WORDS[k][max(1, min(len(WORDS[k]), v)) - 1]
    if k == 40:
        return ARPS[v % 7]
    if k == 48:
        return WAVES[v % 7]
    if k in (0, 19, 30, 43):
        return "%d %%" % (v * 100 // (8 if k in (30, 43) else 16))
    if k in (24, 25, 31):
        return "%d %%" % (v * 100 // 15)
    if k == 8 and v == 0:
        return "rest"
    if k in (22, 36, 57, 4, 14) and v == 0:
        return "none" if k == 57 else "off"
    if k in (4, 14):
        return "%d tick%s" % (v, "" if v == 1 else "s")
    if bar(tab, i)[0] < 0:
        return "%+d" % v if v else "0"
    return str(v)

# ------------------------------------------------------------ drawing
# put() remembers what every part of the picture looked like and only draws
# it again when that changed.
CW = 64                                # one grid key
TY = 140
now = -1                               # the step that's playing
old = {}

def put(key, look, f, *a):
    if old.get(key) != look:
        old[key] = look
        f(*a)

def cell(p, x, y, w, h, label, c, full, frame=False, font=None):
    """A key: filled with color c, or an outline. frame = white edge."""
    p.box(x, y, w - 3, h - 3, p.WHITE if frame else c)
    e = 4 if frame else 2
    inner = c if full else p.BLACK
    p.box(x + e, y + e, w - 3 - 2 * e, h - 3 - 2 * e, inner)
    if label:
        dark = full and (c == p.WHITE or (c >> 2 & 7) > 3)
        gfx.bg_str(label, x, y, p.BLACK if dark else p.WHITE, font or p.SMALL, w - 3, h - 3)

def line(p, key, s, x, y, c=None, w=1000):
    def f():
        gfx.wipe(x, y - 18, w, 24)
        p.text(s, x, y, p.GREY if c is None else c, p.SMALL)
    put(key, s, f)

def on(gx, first, i):
    return gx.get(first + i // 7, 0) >> (i % 7) & 1

def help_line(p, gx, normal, y=398):
    t, i = gx.get(0, 1) - 1, gx.get(1, 0)
    k = t * 8 + i - 1
    if i and k in HELP:
        line(p, "help", "%s: %s" % (TABS[t][2][i - 1], HELP[k]), 8, y, p.WHITE)
    else:
        line(p, "help", normal, 8, y)

def trigs(p, gx):
    c = p.TRACK_RGB[p.track() - 1]
    first = gx.get(11, 0) * 32
    pick = gx.get(10, 0) + gx.get(13, 0) * 64
    n = gx.get(12, 1) * 16
    for i in range(32):
        s = first + i
        note, own = on(gx, 24, i), on(gx, 29, i)
        look = (s, note, own, s == pick, s == now, s < n)
        x, y = i % 16 * CW, TY + i // 16 * 76
        def f():
            if s >= n:
                gfx.wipe(x, y, CW, 76)
                return
            k = p.WHITE if s == now else p.col(c) if note else p.LINE
            cell(p, x, y, CW, 72, str(s + 1), k, note or s == now, s == pick)
            if own:                    # this step has settings
                p.box(x + 12, y + 56, CW - 27, 6, p.WHITE if note and s != now else p.col(TABS[0][1]))
        put(i, look, f)
    line(p, "a", "Tap a step, then set what it does. A line = it has settings."
         if gx.get(2, 0) == 0 else
         "These work on Biblion notes. Another engine plays this track right now.", 8, 326)
    line(p, "b", "Step %d" % (pick + 1), 8, 358, p.col(TABS[0][1]))
    help_line(p, gx, "Left / right: the next 32 steps.")

def chord_name(p, root):
    if root == 0:
        return "rest"
    sc = p.SCALES[max(1, min(len(p.SCALES), p.S(100, 2))) - 1][1]
    r = root - 1
    return p.NOTE_NAMES[(p.S(101) + sc[r % len(sc)]) % 12]

def chords(p, gx):
    c = p.col(TABS[1][1])
    n = gx.get(21, 4)
    for i in range(16):
        a, b = gx.get(24 + i * 2, 24), gx.get(25 + i * 2, 1)
        look = (a, b, i < n, i + 1 == gx.get(10, 1), i == now, p.S(100), p.S(101))
        x, y = i % 8 * 128, TY + i // 8 * 116
        def f():
            gfx.wipe(x, y, 128, 114)
            there = i < n
            k = p.WHITE if i == now else c if there else p.LINE
            cell(p, x, y, 128, 110, "", k, i == now, i + 1 == gx.get(10, 1))
            ink = p.BLACK if i == now else p.WHITE if there else p.GREY
            p.text(str(i + 1), x + 10, y + 24, ink, p.SMALL)
            gfx.bg_str(chord_name(p, a & 7), x, y + 26, ink, p.BIG, 125, 32)
            if a & 7:
                gfx.bg_str(CHORDS[max(1, min(10, b & 15)) - 1], x, y + 58, ink, p.SMALL, 125, 20)
            ln = (b >> 4) + 1
            for j in range(ln):        # its length
                p.box(x + 12 + j * 13, y + 88, 10, 8, ink)
            inv = (a >> 3) - 3
            if inv:
                p.text("%+d" % inv, x + 94, y + 24, ink, p.SMALL)
        put(i, look, f)
    help_line(p, gx, "Tap a chord to pick it. Dots = how long it lasts. "
              "Other tracks can follow these chords (purple key, row 7).")

def lanes(p, gx):
    pick = gx.get(10, 1)
    for l in range(8):
        c = p.TRACK_RGB[l]
        y = TY + (7 - l) * 30          # lane 1 at the bottom, like the kit
        a = [gx.get(24 + l * 3 + j, 0) for j in range(3)]
        n, mute = gx.get(48 + l, 16), a[2] & 4
        def name():
            p.box(0, y, 124, 28, p.WHITE if l + 1 == pick else p.BLACK)
            s = "%d %s" % (l + 1, p.KIT_TRACKS.get(p.track()) and "ABCDEF  "[l] or "")
            p.text(s + (" mute" if mute else ""), 10, y + 20, p.BLACK if l + 1 == pick else p.WHITE, p.SMALL)
        put(("n", l), (l + 1 == pick, mute, p.track()), name)
        for s in range(16):
            hit = a[s // 7] >> (s % 7) & 1
            play = l + 1 == pick and s == now
            def f():
                x = 128 + s * 56
                gfx.wipe(x, y, 56, 30)
                if s < n:
                    k = p.WHITE if play and hit else p.GREY if play else p.col(c, 0.35 if mute else 1) if hit \
                        else p.LINE
                    cell(p, x, y, 56, 30, "", k, hit or play)
                    if not hit and s % 4 == 0:
                        p.box(x + 22, y + 11, 8, 5, p.LINE)
            put((l, s), (hit, play, s < n, mute), f)
    help_line(p, gx, "Tap steps, or a lane's name to pick it. The boxes set that lane's length, speed and the rest.")

def loop(p, gx):
    c = p.col(TABS[3][1])
    sc = p.SCALES[max(1, min(len(p.SCALES), p.S(100, 2))) - 1][1]
    w = 384 // len(sc)
    for i in range(12):
        v = gx.get(24 + i, 0)
        def f():
            if i >= len(sc):
                return
            x = 8 + i * w
            gfx.wipe(x, TY, w, 220)
            for j in range(4):
                p.box(x + 2, TY + 150 - j * 46, w - 6, 40, (p.col(p.GOLD) if i == 0 else c) if j < v else p.LINE)
            gfx.bg_str(p.NOTE_NAMES[(p.S(101) + sc[i]) % 12], x, TY + 194, p.WHITE, p.SMALL, w - 4, 24)
        put(i, (v, p.S(100), p.S(101)), f)
    n = gx.get(21, 8)                  # the loop: boxes as wide as the notes are long
    d = (96, 48, 24, 12, 6, 3, 1.5, 32, 16, 8, 4, 2)
    ev = [(gx.get(36 + i, 0), gx.get(52 + i, 0)) for i in range(16)][:n]
    total = sum([d[max(1, min(12, e[1])) - 1] for e in ev]) or 1
    top = max([e[0] for e in ev] + [7])
    def panel():
        gfx.wipe(420, TY, 604, 222)
        p.text("THE LOOP", 424, TY + 222, p.GREY, p.SMALL)
        for i in range(16):            # its notes are gone too
            old.pop(("e", i), None)
    put("loop", (tuple(ev), total), panel)
    x = 424.0
    for i, (deg, ln) in enumerate(ev):
        dx = d[max(1, min(12, ln)) - 1] * 590 / total
        def note():
            w = max(3, int(dx) - 3)
            if deg:
                p.box(int(x), TY + 196 - int(deg * 184 / top), w, 18, p.WHITE if i == now else c)
            else:
                p.box(int(x), TY + 200, w, 4, p.GREY if i == now else p.LINE)
        put(("e", i), i == now, note)
        x += dx
    help_line(p, gx, "Left: tap how often each note comes up. Right: what's playing. RE-ROLL makes a new loop.")

def matrix(p, gx):
    pick = gx.get(10, 1) - 1
    for l in range(8):
        y = TY + l * 30
        c = LANE_RGB[l]
        n = gx.get(105 + l, 16)
        def name():
            p.box(0, y, 124, 28, p.col(c) if l == pick else p.BLACK)
            p.text(LANES[l], 10, y + 20, p.ink(c) if l == pick else p.WHITE, p.SMALL)
        put(("n", l), l == pick, name)
        for s in range(16):
            if l == 1:
                v = gx.get(88 + s, 0)
            else:
                v = gx.get(24 + l * 8 + s // 2, 0) >> (3 * (s & 1)) & 7
            play = l == pick and s == now
            def f():
                x = 128 + s * 56
                gfx.wipe(x, y, 56, 30)
                if s >= n:
                    return
                p.box(x, y, 53, 27, p.GREY if play else p.LINE)
                h = (v - LOW[l]) * 24 // (HIGH[l] - LOW[l])
                p.box(x, y + 24 - h, 53, 3 + h, p.WHITE if play else p.col(c))
                if l == 1:
                    gfx.bg_str(str(v + 1), x, y, p.WHITE if h < 14 else p.BLACK, p.SMALL, 53, 27)
            put((l, s), (v, play, s < n), f)
    help_line(p, gx, "Tap a step: one higher. Each lane runs on its own. A trig plays a note made from the other lanes.")

def graph(p, pts, c, y0, h):
    """Dots at (0-1, 0-1) across the screen."""
    for x, y in pts:
        p.box(40 + int(x * 900), y0 + h - int(y * h), 8, 8, c)

def arp(p, gx):
    k, octs = gx.get(16, 0), gx.get(18, 1)
    def f():
        gfx.wipe(0, TY - 4, 1024, 236)
        c = p.col(TABS[5][1])
        if not k:
            p.text("The arp is off: notes play as they are.", 40, TY + 60, p.WHITE, p.MID)
            return
        n = 3 * octs
        for s in range(24):
            if k == 2: i = n - 1 - s % n
            elif k == 3: i = s % (2 * n - 2); i = min(i, 2 * n - 2 - i)
            elif k == 4: i = s * s * 5 % n
            elif k == 5: i = (s % n) // 3 * 3 + (0, 2, 1)[s % 3]
            else: i = s % n
            for j in (range(n) if k == 6 else (i,)):
                p.box(40 + s * 39, TY + 170 - j * 170 // n, 34, 170 // n - 3 if n > 5 else 26, c)
        p.text("How a 3-note chord would play.", 40, TY + 224, p.GREY, p.SMALL)
    put("arp", (k, octs), f)
    help_line(p, gx, "Works on whatever plays this track: Biblion, Euclid or Taxis. Held notes become an arpeggio.")

def lfo(p, gx):
    k, depth, cc, mid = gx.get(16, 0), gx.get(18, 0), gx.get(19, 0), gx.get(20, 0)
    def f():
        gfx.wipe(0, TY - 4, 1024, 236)
        if not k:
            p.text("The LFO is off.", 40, TY + 60, p.WHITE, p.MID)
            return
        p.box(40, TY, 900, 2, p.LINE)
        p.box(40, TY + 200, 900, 2, p.LINE)
        p.text("127", 952, TY + 14, p.GREY, p.SMALL)
        p.text("0", 952, TY + 204, p.GREY, p.SMALL)
        lo, hi = 127, 0
        for i in range(112):
            x = i / 56 % 1
            if k == 1: y = math.sin(x * 6.2831853)
            elif k == 2: y = 4 * x - 1 if x < 0.5 else 3 - 4 * x
            elif k == 3: y = 2 * x - 1
            elif k == 4: y = 1 - 2 * x
            elif k == 5: y = 1 if x < 0.5 else -1
            else: y = (i // 7 * 37 % 21 - 10) / 10
            v = max(0, min(127, int(mid + y * depth)))
            lo, hi = min(lo, v), max(hi, v)
            p.box(40 + i * 8, TY + 197 - v * 194 // 127, 8, 6, p.col(TABS[6][1]))
        p.text("Control change %d, from %d to %d" % (cc, lo, hi), 40, TY + 226, p.WHITE, p.SMALL)
    put("lfo", (k, depth, cc, mid), f)
    help_line(p, gx, "Two rounds of the shape. It only runs while Petri is playing.")

def song(p, gx):
    c = p.col(TABS[7][1])
    play = gx.get(60, 0)
    for i in range(16):
        pat, bars = gx.get(24 + i, 0), gx.get(40 + i, 0)
        x = i * CW
        def f():
            gfx.wipe(x, TY, CW, 92)
            k = p.WHITE if i + 1 == play else c if pat else p.LINE
            cell(p, x, TY, CW, 64, str(pat) if pat else "", k, pat or i + 1 == play, i + 1 == gx.get(10, 1), p.BIG)
            if pat:
                gfx.bg_str("%d bar%s" % (bars, "" if bars == 1 else "s"), x, TY + 64, p.WHITE, p.SMALL, CW, 22)
        put(i, (pat, bars, i + 1 == gx.get(10, 1), i + 1 == play), f)
        used = on(gx, 56, i)
        def g():
            cell(p, x, TY + 150, CW, 44, str(i + 1), p.col((190, 90, 255)) if used else p.LINE, i + 1 == gx.get(4, 0))
        put(("p", i), (used, i + 1 == gx.get(4, 0)), g)
    s = gx.get(59, 0)
    line(p, "a", "SONG: " + ("on. Plays the slots from left to right, then starts over. Tap here to switch it off." if s else
                             "off. Tap here to switch it on. Slots show a pattern and how many bars."), 8, TY + 116,
         c if s else p.WHITE)
    line(p, "b", "PATTERNS: tap a purple one to load it, a grey one to save. They hold all 8 tracks' EUC and Taxis settings.",
         8, TY + 140)
    help_line(p, gx, "On the grid, from the top: slots, song on / off, load, save, the slot's pattern, its bars.", 372)

VIEWS = (trigs, chords, lanes, loop, matrix, arp, lfo, song)

def paint(p, gx):
    if 16 in gx or gx.get(0) == 1:
        VIEWS[max(1, min(8, gx.get(0, 1))) - 1](p, gx)

def draw(p, gx, parts):
    global now
    now = petri_pages.step if p.S(108) else -1
    if parts is None:
        old.clear()
    paint(p, gx)

def touch(p, gx, x, y):
    """A tap in the middle of the screen: presses the key that does the same."""
    t, part, y = gx.get(0, 1), gx.get(3, 1), y - TY
    if y < 0:
        return
    if t == 1 and y < 152:
        p.press_key(x // CW + 1, y // 76 + 1)
    elif t == 2 and y < 232:           # held for a moment, so you can hear it
        p.press_key(y // 116 * 8 + x // 128 + 1, 1, 400)
    elif t == 3 and y < 240:
        l, s = 8 - y // 30, (x - 128) // 56
        if x < 128:
            p.turn(60, l - gx.get(10, 1))
        elif s >= gx.get(47 + l, 16):
            return
        elif part > 1:                 # rows 1 and 2: pick the lane, then its step
            p.press_key(l, 1)
            p.press_key(s + 1, 2)
        else:                          # six lanes fit: scroll to the right ones
            p.pushed.append((55, 62 if l < 7 else 66))
            p.press_key(s + 1, (7 if l < 7 else 9) - l)
    elif t == 4 and 12 <= y < 196:
        n = len(p.SCALES[max(1, min(len(p.SCALES), p.S(100, 2))) - 1][1])
        i = (x - 8) // (384 // n)
        if 0 <= i < n:
            p.open_part(1, part, 3)
            p.press_key(i + 1, 3 + (y - 12) // 46)
    elif t == 5 and y < 240:
        l, s = y // 30, (x - 128) // 56
        if x < 128:
            p.press_key(l + 1, 1)
        elif s < gx.get(105 + l, 16):
            v = gx.get(88 + s, 0) if l == 1 else gx.get(24 + l * 8 + s // 2, 0) >> (3 * (s & 1)) & 7
            v = v + 1 if v < HIGH[l] else LOW[l]
            p.open_part(1, part, 2)
            p.press_key(l + 1, 1)
            for _ in range(1 + v // 5 if l == 1 else 1):   # notes: again = 5 higher
                p.press_key(s + 1, 6 - (v % 5 if l == 1 else v - LOW[l]))
    elif t == 8:
        if y < 92:
            p.press_key(x // CW + 1, 1)
        elif y < 126:
            p.press_key(1, 2)
        elif 146 <= y < 198:
            p.pattern_tap(x // CW, on(gx, 56, x // CW))

def step(p, gx, was, new):
    global now
    now = new
    if 0 < gx.get(0, 1) < 6:
        paint(p, gx)
