"""manual_figures.py: the pictures that explain the engines, for the manual. The notes
in them come from the real engine code. Run from the repo root:
    python3 tools/manual_figures.py OUTDIR
"""
import sys
OUTDIR = sys.argv[1]; sys.argv = sys.argv[:1]
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
exec(src.replace('DIR = "grid/compact/"', 'DIR = "grid/"'))
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, 'tools'); import greek
os.makedirs(OUTDIR, exist_ok=True)
L.execute('dofile = nil; math.randomseed(4); local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
L.execute('''
NOTES = {}
function COLLECT(eng, ticks)
  local out, keep = {}, drop_waiting
  tracks[1].eng = eng; gen_reset(1)
  drop_waiting = function(_, from) for i = #out, 1, -1 do if out[i][1] >= from then table.remove(out, i) end end end
  for at = 0, ticks - 1 do ENG[eng].run(1, at, function(_, a, d, v, g) out[#out + 1] = { a, d, math.floor(v), g } end) end
  drop_waiting = keep; tracks[1].eng = nil
  return out
end
function PLAY(ticks)        -- everything track 1 really plays, with the clock running
  local out = {}
  local on = midi_note_on
  midi_note_on = function(n, v, ch) if ch == 1 then out[#out + 1] = { tick, n, v, 5 } end end
  stop(); start(false); out = {}; tick = 0
  for _ = 1, ticks do clock_tick() end
  stop(); midi_note_on = on
  return out
end
tracks[1].len = 16
''')
def lua(s): return L.execute(s)
def get(expr): return [tuple(x.values()) for x in L.eval(expr).values()]
def eu(setup, ticks=96):
    lua("tracks[1].eu = nil; local e = eu(1); " + setup)
    return get("COLLECT('eu', %d)" % ticks)
def tax(setup, ticks=96):
    lua("tracks[1].tax = nil; local x = tax(1); " + setup)
    return get("COLLECT('tax', %d)" % ticks)

# ------------------------------------------------------------ drawing
B, W, G, D = (14, 13, 12), (245, 243, 238), (170, 166, 158), (62, 60, 57)
RED, ORA, YEL, GRN, CYA, BLU, PUR, PNK = (255, 60, 50), (255, 130, 30), (255, 225, 0), (60, 235, 100), (0, 220, 255), (90, 140, 255), (190, 110, 255), (255, 70, 170)
MINT, LIME, GOLD, MAG = (60, 255, 150), (170, 255, 0), (255, 190, 0), (255, 90, 255)
# Greek style (tools/greek.py): Herolith titles, a hand-drawn font, recolored at save
GREEKFONT = os.path.expanduser("~/.fonts/Herolith-Regular.ttf")
F = lambda n: ImageFont.truetype(GREEKFONT if os.path.exists(GREEKFONT) else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", n)
R_ = lambda n: ImageFont.truetype(os.path.expanduser("~/.fonts/PatrickHand-Regular.ttf"), int(n * 1.15))
class Fig:
    def __init__(s, h, w=1400): s.i = Image.new("RGB", (w, h), B); s.d = ImageDraw.Draw(s.i); s.w, s.h = w, h
    def t(s, x, y, txt, c=W, n=28, a="lm", f=F): s.d.text((x, y), txt, font=f(n), fill=c, anchor=a)
    def box(s, x, y, w, h, c, line=None, r=6): s.d.rounded_rectangle((x, y, x + w, y + h), r, fill=c, outline=line, width=4 if line else 0)
    def arrow(s, x0, y0, x1, y1, c=G):
        s.d.line((x0, y0, x1, y1), fill=c, width=5)
        a = math.atan2(y1 - y0, x1 - x0)
        s.d.polygon([(x1, y1)] + [(x1 - 20 * math.cos(a + k), y1 - 20 * math.sin(a + k)) for k in (0.45, -0.45)], fill=c)
    def save(s, n):
        p = os.path.join(OUTDIR, n + ".png"); s.i.save(p); greek.greekify(p); print(n, s.i.size)
X0 = 330                               # labels are left of this
def ruler(f, x, y, w, h, ticks, step=6):
    for k in range(0, ticks + 1, step):
        c = G if k % 96 == 0 else D
        xx = x + k * w / ticks
        f.d.line((xx, y, xx, y + h), fill=c if k % 24 == 0 else (36, 35, 33), width=4 if k % 96 == 0 else 2)
def strip(f, y, label, notes, ticks, c=RED, h=70, sub=None, x=X0, step=6, heights=True):
    """One row: boxes as wide as the note is long and as tall as it is loud."""
    w = f.w - x - 40
    ruler(f, x, y, w, h, ticks, step)
    f.d.line((x, y + h, x + w, y + h), fill=D, width=3)
    for a, dg, v, g_ in sorted(notes):
        if 0 <= a < ticks:
            hh = int(h * (v / 127 if heights else 0.85)); x1 = x + a * w / ticks
            f.d.rectangle((x1 + 2, y + h - hh, min(x + w, max(x1 + 9, x1 + g_ * w / ticks - 2)), y + h), fill=c)
    f.t(24, y + h / 2 - (16 if sub else 0), label, W, 28)
    if sub: f.t(24, y + h / 2 + 20, sub, G, 22, f=R_)
def roll(f, y, label, notes, ticks, c=RED, h=150, sub=None, lo=None, hi=None, x=X0, step=6, w=None, names=True):
    """Pitch against time: high notes on top."""
    w = w or f.w - x - 40
    ds = [n[1] for n in notes] or [14]
    lo, hi = min(ds) if lo is None else lo, max(ds) if hi is None else hi
    n = hi - lo + 1; rh = h / n
    f.d.rectangle((x, y, x + w, y + h), fill=(22, 21, 20))
    for k in range(n):
        if (lo + k) % 7 == 0: f.d.rectangle((x, y + h - (k + 1) * rh, x + w, y + h - k * rh), fill=(40, 38, 46))
    ruler(f, x, y, w, h, ticks, step)
    for a, dg, v, g_ in notes:
        if 0 <= a < ticks:
            x1 = x + a * w / ticks; yy = y + h - (dg - lo + 1) * rh
            f.d.rectangle((x1 + 2, yy + 2, min(x + w, max(x1 + 9, x1 + g_ * w / ticks - 2)), yy + max(4, rh - 2)), fill=c)
    if label: f.t(24, y + h / 2 - (16 if sub else 0), label, W, 28)
    if sub: f.t(24, y + h / 2 + 20, sub, G, 22, f=R_)
def circle(f, cx, cy, r, steps, on, c=RED, mid=""):
    for i in range(steps):
        a = 6.2831853 * i / steps - 1.5707963; x, y = cx + r * math.cos(a), cy + r * math.sin(a); q = 15
        f.d.ellipse((x - q, y - q, x + q, y + q), fill=c if i in on else B, outline=c if i in on else G, width=3)
    f.t(cx, cy, mid, W, 34, "mm")
def bars(f, y, n=1, x=X0):
    w = f.w - x - 40
    for k in range(n): f.t(x + w * (k + 0.5) / n, y, "bar %d" % (k + 1), G, 22, "mm", R_)
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MINOR = (0, 2, 3, 5, 7, 8, 10)
def name(dg): return NAMES[MINOR[dg % 7]]
def eu_set(steps, pulses, rot=0): return {i for i in range(steps) if ((i - rot) % steps) * pulses % steps < pulses}

# ------------------------------------------------------------ what an engine is
f = Fig(620)
for i, (n, s, c) in enumerate((("BIBLION", "you write every note", W), ("EUCLID", "you say how many, it spreads them", MINT), ("TAXIS", "chords, drum lanes, chance", ORA), ("RESPONSE", "you play, it answers", MAG))):
    y = 40 + i * 140; f.box(30, y, 500, 110, B, c); f.t(54, y + 38, n, c, 34); f.t(54, y + 80, s, W, 24, f=R_)
    f.d.line((530, y + 55, 660, 310), fill=GRN if i == 1 else D, width=8 if i == 1 else 4)
f.t(590, 590, "one at a time", G, 24, "mm", R_)
f.box(660, 240, 260, 140, B, RED); f.t(790, 290, "TRACK 1", RED, 36, "mm"); f.t(790, 335, "of 8", W, 24, "mm", R_)
f.arrow(920, 310, 1030, 310, W); f.box(1035, 240, 335, 140, B, G); f.t(1202, 290, "INSTRUMENT", W, 34, "mm"); f.t(1202, 335, "Tulip, synth or drums", W, 24, "mm", R_)
f.t(790, 430, "keeps the notes and settings", G, 22, "mm", R_); f.t(790, 460, "of every engine", G, 22, "mm", R_)
f.save("f01_engines")

f = Fig(430)
N = [(0, 14, 110, 6), (24, 14, 60, 6), (48, 14, 110, 24), (84, 14, 30, 6)]
strip(f, 110, "One bar", N, 96, h=170)
for k in range(4): f.t(X0 + (f.w - X0 - 40) * (k + .5) / 4, 60, "beat %d" % (k + 1), W, 26, "mm")
w = f.w - X0 - 40
for k in range(16): f.t(X0 + w * (k + .5) / 16, 92, str(k + 1), G, 20, "mm", R_)
f.t(24, 235, "16 steps", G, 22, f=R_)
f.t(X0 + 10, 320, "tall = loud", W, 24); f.t(X0 + w * .25 + 5, 320, "short = soft", W, 24); f.t(X0 + w * .5 + 5, 320, "wide = long", W, 24)
f.t(24, 385, "In pictures with several rows of notes, high notes are on top.", G, 24, f=R_)
f.save("f02_read")

# ------------------------------------------------------------ Biblion
f = Fig(560)
f.t(X0, 40, "A clip of 4 bars. The blue frame is what the grid's keys show.", W, 26)
ph = [(s * 6, 14 + d_, 100, 10) for s, d_ in ((0, 0), (6, 2), (12, 4), (16, 7), (22, 5), (28, 4), (32, 0), (38, 2), (44, 4), (48, 9), (54, 7), (60, 4))]
for i, (z, b, s) in enumerate(((1, 1, "1 key = 1 step"), (2, 2, "1 key = 2 steps"), (4, 4, "1 key = 4 steps"))):
    y = 80 + i * 155; roll(f, y, "Zoom x%d" % z, ph, 384, h=120, sub=s, lo=13, hi=24, step=24)
    f.d.rectangle((X0 - 3, y + 48, X0 + (f.w - X0 - 40) * b / 4 + 3, y + 112), outline=BLU, width=7)
f.save("f04_zoom")

f = Fig(520)
a = [(0, 14, 100, 10), (24, 16, 100, 10), (48, 18, 100, 22), (84, 16, 100, 8)]
roll(f, 50, "Before", a, 192, h=110, sub="1 bar, 2 free", lo=13, hi=19, step=24); bars(f, 26, 2)
roll(f, 200, "COPY, PASTE", a + [(n[0] + 96, n[1], n[2], n[3]) for n in a], 192, h=110, sub="the same bar again", lo=13, hi=19, step=24)
b = [(n[0] + 96, n[1] + (2 if i == 2 else 0), n[2], n[3]) for i, n in enumerate(a)]
roll(f, 350, "Change one note", a, 192, h=110, sub="now it's a phrase", lo=13, hi=20, step=24)
for n in b:
    x1 = X0 + n[0] * (f.w - X0 - 40) / 192; rh = 110 / 8; yy = 350 + 110 - (n[1] - 13 + 1) * rh
    f.d.rectangle((x1 + 2, yy + 1, x1 + n[3] * (f.w - X0 - 40) / 192 - 2, yy + rh - 1), fill=YEL if n[1] == 20 else RED)
f.save("f05_copybar")

# ------------------------------------------------------------ Euclid
f = Fig(760)
for i, (s, p, t) in enumerate(((16, 4, "four on the floor"), (16, 5, "leans forward"), (16, 7, "busy"), (8, 3, "the 'tresillo'"), (8, 5, "busier, same family"), (12, 5, "rolls in 12"))):
    cx, cy = 235 + i % 3 * 465, 170 + i // 3 * 375
    assert eu_set(s, p) == {k for k in range(s) if L.eval("euclid(%d, %d, 0, %d)" % (s, p, k))}
    circle(f, cx, cy, 118, s, eu_set(s, p), mid="%d in %d" % (p, s)); f.t(cx, cy + 172, t, W, 26, "mm", R_)
f.save("f10_spread")

f = Fig(500)
for i, r in enumerate((0, 1, 2, 4)): strip(f, 30 + i * 115, "Rotate %d" % r, eu("e.p[1], e.p[2], e.p[3] = 16, 5, %d" % r), 96, MINT)
f.save("f11_rotate")
f = Fig(560); bars(f, 26, 2)
for i, (k, n) in enumerate(((4, "1/8"), (5, "1/16"), (6, "1/32"), (10, "1/12, triplets"))):
    strip(f, 50 + i * 125, "Division", eu("e.p[1], e.p[2], e.p[4] = 16, 5, %d" % k, 192), 192, MINT, sub=n)
f.save("f12_division")
f = Fig(440); bars(f, 26, 3)
for i, (k, n) in enumerate(((0, "off: all 16 steps"), (12, "12: starts over early"), (10, "10"))):
    strip(f, 50 + i * 125, "Length", eu("e.p[1], e.p[2], e.p[5] = 16, 5, %d" % k, 288), 288, MINT, sub=n)
    if k:
        for q in range(0, 288, k * 6): xx = X0 + q * (f.w - X0 - 40) / 288; f.d.line((xx, 50 + i * 125 - 8, xx, 50 + i * 125 + 70), fill=YEL, width=5)
f.save("f13_length")
f = Fig(620)
for i, (r, t, n) in enumerate(((0, 6, "0"), (1, 5, "1, every 1/16"), (3, 6, "3, every 1/32"), (7, 6, "7, every 1/32"), (3, 11, "3, every 1/24"))):
    strip(f, 30 + i * 115, "Repeats", eu("e.p[2], e.p[9], e.p[10], e.p[20] = 2, %d, %d, 5" % (r, t)), 96, ORA, sub=n)
f.save("f14_repeats")
f = Fig(620)
for i, (p, o, l, n) in enumerate(((0, 0, "Pace 0", "Offset 0"), (6, 0, "Pace +6", "gets faster"), (-6, 0, "Pace -6", "gets slower"), (0, 6, "Offset +6", "gets louder"), (0, -6, "Offset -6", "fades, like an echo"))):
    strip(f, 30 + i * 115, l, eu("e.p[2], e.p[9], e.p[10], e.p[11], e.p[12], e.p[20], e.p[17] = 1, 7, 5, %d, %d, 5, %d" % (p, o, 60 if o > 0 else 110 if o < 0 else 95)), 96, ORA, sub=n)
f.save("f15_pace")
f = Fig(1010)
for i, n in enumerate(("drum 1", "drum 2", "drum 3", "drum 4", "fall", "V", "wave", "beat")):
    strip(f, 30 + i * 120, "Groove: " + n if i > 3 else "Groove: " + n, eu("e.p[2], e.p[17], e.p[18], e.p[19], e.p[20] = 16, 80, 7, %d, 6" % (i + 1)), 96, LIME, h=90)
f.save("f16_groove")
f = Fig(500)
for i, (tm, dl, l, n) in enumerate(((0, 0, "Timing 0", "straight"), (5, 0, "Timing +5", "swing: 2nd steps late"), (-5, 0, "Timing -5", "1st steps late"), (0, 3, "Delay 3", "everything late"))):
    strip(f, 30 + i * 115, l, eu("e.p[1], e.p[2], e.p[4], e.p[20], e.p[21], e.p[22] = 8, 8, 4, 4, %d, %d" % (tm, dl)), 96, LIME, sub=n)
f.save("f17_timing")
f = Fig(380)
for i, (s, n) in enumerate(((2, "2: 25 %"), (8, "8: 100 %"), (16, "16: 200 %, overlaps"))):
    strip(f, 30 + i * 115, "Sustain", eu("e.p[1], e.p[2], e.p[4], e.p[20] = 8, 4, 4, %d" % s), 96, LIME, sub=n)
f.save("f18_sustain")
POOL = "e.pool = {[32] = 1, [34] = 1, [36] = 1}; "
f = Fig(1150)
for i, (n, s) in enumerate((("1 chord", "all notes, every time"), ("2 chord ramp", "turns over, step by step"), ("3 chord climb", "up an octave each time"), ("9 notes", "one after another"), ("10 arp", "runs past the chord"), ("11 arp climb", "higher each round"))):
    roll(f, 30 + i * 185, n, eu(POOL + "e.p[1], e.p[2], e.p[20], e.p[33], e.p[34] = 16, 8, 7, 2, %d" % (i + 1), 192), 192, (255, 60, 220), h=150, sub=s, lo=13, hi=33, step=12)
f.save("f19_styles")
f = Fig(400); f.t(24, 40, "Voicing: the same 3 notes in another order", W, 28)
for i, v in enumerate((-2, -1, 0, 1, 2, 3)):
    x = 70 + i * 222; nn = [n for n in eu(POOL + "e.p[2], e.p[33] = 1, %d" % v) if n[0] == 0]
    for k in range(6, 27):
        y = 330 - (k - 6) * 12; hit = [n for n in nn if n[1] == k]
        f.d.rectangle((x, y, x + 150, y + 11), fill=(255, 60, 220) if hit else (40, 38, 46) if k % 7 == 0 else (24, 23, 22))
        if hit: f.t(x + 158, y + 6, name(k), W, 20)
    f.t(x + 75, 368, "%+d" % v if v else "0", W, 26, "mm")
f.save("f20_voicing")
f = Fig(1030); f.t(24, 36, "Phrase: the shape the notes follow, over 4 bars, with range +7 and one note in the pool", W, 26)
for i, n in enumerate(("cadence 1", "cadence 2", "cadence 3", "cadence 4", "saw", "triangle", "wave", "pulse")):
    x, y = 24 + i % 2 * 690, 75 + i // 2 * 240
    f.t(x, y + 20, "key %d  " % (i + 1 if i < 4 else i + 5) + n, W, 26)
    nn = eu("e.p[2], e.p[20], e.p[35], e.p[36] = 8, 7, 7, %d" % (i + 1), 384); d0 = [k[1] for k in nn]
    roll(f, y + 45, None, nn, 384, (255, 60, 220), h=160, lo=min(min(d0), 7 if i in (3, 6) else 13), hi=max(max(d0), 22), x=x, w=650, step=24)
f.save("f21_phrase")
f = Fig(560); bars(f, 26, 4)
lua("math.randomseed(9)")
for i, (r, a1, a2, l, n) in enumerate(((0, 0, 0, "No random", "every round the same"), (0, 7, 0, "Velocity +7", "rate 0: the same surprise"), (0, 7, 5, "and pitch +5", "rate 0"), (9, 7, 5, "Rate 9", "it keeps changing"))):
    nn = eu("e.p[17] = 70; e.p[2], e.p[20], e.p[41], e.p[42], e.p[48] = 5, 6, %d, %d, %d; e.rnd = {3,-5,6,-2,0,7,-6,2,5,-7,1,4,-3,6,-1,-4}" % (r, a1, a2), 384)
    if i < 2: strip(f, 50 + i * 125, l, nn, 384, PNK, h=100, sub=n, step=24)
    else: roll(f, 50 + i * 125, l, nn, 384, PNK, h=100, sub=n, lo=8, hi=20, step=24)
f.save("f22_random")
f = Fig(290); bars(f, 26, 4)
strip(f, 60, "4 cycles", eu("e.p[2], e.p[49] = 4, 4; e.cyc[4] = {[2] = 11, [17] = 120}", 384), 384, GOLD, h=90, sub="cycle 4 is a fill", step=24)
for k in range(4): f.t(X0 + (f.w - X0 - 40) * (k + .5) / 4, 185, ("cycle %d" % (k + 1)) + (": 11 pulses" if k == 3 else ": 4 pulses"), GOLD if k == 3 else G, 24, "mm")
f.t(24, 245, "After cycle 4 it starts over with cycle 1.", G, 24, f=R_)
f.save("f23_cycles")

# ------------------------------------------------------------ Taxis
f = Fig(820); f.t(24, 40, "WHEN: which times around the clip a note plays", W, 28)
conds = ((1, "always"), (2, "1st time"), (3, "not 1st"), (4, "1 of 2"), (5, "2 of 2"), (6, "1 of 3"), (9, "1 of 4"), (12, "4 of 4"))
lua("for s = 0, 15 do for d = 0, 60 do set_note(1, s, d) end end; set_note(1, 0, 14, 1, 100)")
for k in range(8): f.t(430 + k * 118, 90, "time %d" % (k + 1), G, 22, "mm", R_)
for i, (c, n) in enumerate(conds):
    lua("tracks[1].tax = nil; tax(1).trg[0] = {[3] = %d}" % c)
    hit = {a // 96 for a, *_ in get("PLAY(768)")}
    f.t(24, 145 + i * 84, n, W, 30)
    for k in range(8): f.box(380 + k * 118, 112 + i * 84, 100, 64, CYA if k in hit else B, CYA if k in hit else D)
f.save("f30_when"); print("when", hit)
f = Fig(500)
for i, (r, lt, l, n) in enumerate(((1, 0, "Repeats 1", "as written"), (2, 0, "Repeats 2", ""), (3, 0, "Repeats 3", "a triplet roll"), (1, 4, "Late 4", "4 of 6 ticks late"))):
    lua("tracks[1].tax = nil; for s = 0, 15 do set_note(1, s, 14) end; for s = 0, 12, 4 do set_note(1, s, 14, 1, 100) end; tax(1).trg[4] = {[2] = %d, [5] = %d}" % (r, lt))
    nn = [(a, 14, v, 5 if r == 1 else 6 / r) for a, nt, v, _ in get("PLAY(96)")]
    strip(f, 30 + i * 115, l, nn, 96, CYA, sub=n or None)
f.save("f31_trigs")
f = Fig(560); f.t(24, 40, "The 10 chord types, built on C in C minor. They only use notes of your scale.", W, 28)
for i, n in enumerate(("triad", "7th", "9th", "sus2", "sus4", "6th", "power", "add9", "octave", "1 note")):
    x = 30 + i * 137; nn = {k[1] for k in tax("x.mode = 2; x.cs = {{[10] = %d}}; x.p[14] = 1" % (i + 1)) if k[0] == 0}
    for k in range(14, 24):
        y = 440 - (k - 14) * 37; f.box(x, y, 112, 32, PUR if k in nn else (26, 25, 24), r=4); f.t(x + 56, y + 16, name(k), B if k in nn else D, 22, "mm")
    f.t(x + 56, 500, n, W, 24, "mm"); f.t(x + 56, 532, "key %d" % (i + 1), G, 20, "mm", R_)
f.save("f32_chords")
f = Fig(400); f.t(24, 40, "Inversion: a C minor triad, with notes moved by an octave", W, 28)
for i, v in enumerate((-2, -1, 0, 1, 2)):
    x = 90 + i * 262; nn = {k[1] for k in tax("x.mode = 2; x.cs = {{[11] = %d}}; x.p[14] = 1" % v) if k[0] == 0}
    for k in range(7, 26):
        y = 330 - (k - 7) * 13; f.d.rectangle((x, y, x + 150, y + 11), fill=PUR if k in nn else (40, 38, 46) if k % 7 == 0 else (24, 23, 22))
        if k in nn: f.t(x + 158, y + 6, name(k), W, 20)
    f.t(x + 75, 368, "%+d" % v if v else "0", W, 26, "mm")
f.save("f33_inversion")
f = Fig(560); bars(f, 26, 5)
P_ = "x.mode = 2; x.p[14] = 4; x.cs = {{}, {[9] = 6}, {[9] = 4, [12] = 2}, {[9] = 5}}; "
roll(f, 50, "4 chords", tax(P_, 480), 480, PUR, h=200, sub="lengths 1, 1, 2, 1", step=24)
roll(f, 320, "The same", tax(P_ + "x.p[15] = 7", 480), 480, PUR, h=200, sub="strum 7", step=24)
for k, n in ((0, "C"), (1, "G#"), (2, "F, 2 units"), (4, "G")): f.t(X0 + (f.w - X0 - 40) * k / 5 + 12, 275, n, W, 26)
f.save("f34_progression")
f = Fig(620); bars(f, 26, 4)
for i, (n, taps) in enumerate(((16, "0b1000100010001"), (12, "0b1000100"), (10, "0b100001"), (7, "0b10010"))):
    nn = tax("x.mode = 3; x.lb = {%d}; x.ln = {{[18] = %d}}" % (int(taps, 2), n), 384)
    y = 55 + i * 135; strip(f, y, "Lane, %d steps" % n, nn, 384, (RED, ORA, YEL, GRN)[i], h=80, step=24, sub=("lines up every bar", "lines up after 3 bars", "after 5 bars", "after 7 bars")[i])
    for q in range(0, 384, n * 6): xx = X0 + q * (f.w - X0 - 40) / 384; f.d.line((xx, y - 10, xx, y + 80), fill=W, width=5)
f.t(24, 595, "White line = the lane starts over.", G, 24, f=R_)
f.save("f35_lanes")
f = Fig(500)
for i, (n, st, s) in enumerate((("Your 3 taps", "x.lb = {%d}" % 0b100000010000001, None), ("Fill 5", "x.lb = {}; x.ln = {{[23] = 5}}", "5 even steps"), ("Both", "x.lb = {%d}; x.ln = {{[23] = 5}}" % 0b100000010000001, "taps + fill"), ("Chance 8", "x.lb = {65535}; x.ln = {{[20] = 8}}", "half of 16 steps"))):
    strip(f, 30 + i * 115, n, tax("x.mode = 3; " + st), 96, ORA, sub=s)
f.save("f36_fill")
lua("math.randomseed(21)")
f = Fig(900); f.t(24, 36, "Each row is the same loop, 4 times around (8 notes a round)", W, 28)
for i, (a1, a2, l, n) in enumerate(((0, 0, "0 and 0", "frozen: it repeats"), (0, 6, "New notes 6", "rhythm stays, notes drift"), (6, 6, "Both 6", "rhythm drifts too"), (15, 15, "Both 15", "never the same"))):
    nn = tax("x.mode = 4; x.p[25], x.p[26], x.p[27], x.p[32] = %d, %d, 2, 2; math.randomseed(21)" % (a1, a2), 384)
    roll(f, 70 + i * 205, l, nn, 384, PNK, h=175, sub=n, lo=13, hi=27, step=24)
f.save("f38_stoch")
f = Fig(930)
lua("tracks[1].tax = nil; local x = tax(1); x.mode = 5; x.mv = { {1,0,0,1,0,0,1,0,0,1,0,0,1,0,1,0}, {0,2,4,0,7,4,2,0,0,2,4,0,7,4,2,0}, nil, {5,3,3,4,3,3,5,3,3,4,3,3,5,3,4,3}, {2,2,2,2,3,2,2,2,2,2,2,2,2,2,3,2} }; x.ml = { [2] = {[34] = 5}, [4] = {[34] = 16}, [5] = {[34] = 16} }")
f.t(24, 36, "Four of the eight lanes, and the notes they make together", W, 28)
val = lambda l, s: L.eval("mx_val(tracks[1].tax, %d, %d)" % (l, s + 1)); cw = (f.w - X0 - 40) / 16
for r, (l, n, c, mx, ln) in enumerate(((1, "trig", W, 1, 16), (2, "note", PUR, 14, 5), (4, "velocity", LIME, 5, 16), (5, "octave", BLU, 4, 16))):
    y = 70 + r * 130; f.t(24, y + 35, n, c, 30); f.t(24, y + 72, "5 steps long" if l == 2 else "play or not" if l == 1 else "16 steps long", G, 22, f=R_)
    for s in range(16):
        v = val(l, s % ln); hh = int(84 * (v / mx)) if l != 1 else 84 * v
        f.d.rectangle((X0 + s * cw + 3, y, X0 + (s + 1) * cw - 3, y + 96), fill=(26, 25, 24))
        if hh: f.d.rectangle((X0 + s * cw + 3, y + 96 - hh, X0 + (s + 1) * cw - 3, y + 96), fill=c)
        if l == 2: f.t(X0 + (s + .5) * cw, y + 20, str(v + 1), W, 22, "mm")
    if l == 2:
        for q in range(0, 16, 5): f.d.line((X0 + q * cw, y - 8, X0 + q * cw, y + 104), fill=YEL, width=5)
nn = get("COLLECT('tax', 96)"); f.arrow(X0 + 520, 600, X0 + 520, 640, W)
roll(f, 660, "Result", nn, 96, W, h=230, sub="a trig plays the note", lo=13, hi=30)
f.save("f39_matrix")
f = Fig(1150)
lua("for s = 0, 15 do for d = 0, 60 do set_note(1, s, d) end end; for _, d in ipairs{14, 16, 18} do set_note(1, 0, d, 16, 100) end")
deg = {L.eval("note_for(1, %d)" % k): k for k in range(60)}
for i, n in enumerate(("up", "down", "up + down", "random", "as played", "all")):
    lua("tracks[1].tax = nil; local x = tax(1); x.p[41], x.p[42], x.p[43], x.p[44] = %d, 5, 2, 6; math.randomseed(3)" % (i + 1))
    nn = [(a, deg.get(nt, 14), v, 5) for a, nt, v, _ in get("PLAY(96)")]
    roll(f, 30 + i * 185, n, nn, 96, LIME, h=150, sub="key %d, 2 octaves" % (i + 2), lo=13, hi=26)
f.save("f40_arp")
f = Fig(640); f.t(24, 36, "The 6 LFO shapes: one number going up and down (two rounds each)", W, 28)
for i, n in enumerate(("sine", "triangle", "ramp up", "ramp down", "square", "random")):
    x, y = 24 + i % 3 * 460, 80 + i // 3 * 280; f.t(x, y + 16, "key %d  %s" % (i + 2, n), W, 26); f.box(x, y + 40, 430, 190, (22, 21, 20), r=4); pts = []; rr = (0.6, -0.5, 0.1, -0.9, 0.8, -0.2, 0.4, -0.7)
    for k in range(400):
        p = k / 200 % 1
        v = (math.sin(p * 6.283), 4 * p - 1 if p < .5 else 3 - 4 * p, 2 * p - 1, 1 - 2 * p, 1 if p < .5 else -1, (0.6, -0.5)[k // 200])[i]
        pts.append((x + 15 + k, y + 135 - v * 80))
    f.d.line(pts, fill=YEL, width=6)
f.save("f41_lfo")
f = Fig(330); f.t(24, 36, "Slots:  1 = pattern 1, 4 bars   2 = pattern 2, 2 bars   3 = pattern 1, 8 bars   4 = pattern 3, 4 bars", W, 25)
x = 24
for p, b, c in ((1, 4, GRN), (2, 2, CYA), (1, 8, GRN), (3, 4, GOLD)):
    ww = (f.w - 48) * b / 18; f.box(x, 80, ww - 8, 130, (30, 29, 27), c); f.t(x + ww / 2 - 4, 130, "pattern %d" % p if b > 2 else "pat. %d" % p, c, 28, "mm"); f.t(x + ww / 2 - 4, 172, "%d bars" % b, W, 24, "mm", R_); x += ww
f.arrow(f.w - 40, 250, 40, 250, G); f.t(f.w / 2, 290, "18 bars, then it starts over with slot 1", G, 24, "mm", R_)
f.save("f42_song")

# ------------------------------------------------------------ Response
import random, petri_answer as A
def answer(call, until=800, **s):
    random.seed(1); log = []
    e = A.Answerer(lambda *n: log.append(n), lambda c, v: None, lambda n: None); e.s[A.VARIATION] = 0
    for k, v in s.items(): e.s[getattr(A, k)] = v
    ev = sorted([(a, 1, r) for a, r, l in call] + [(a + l, 0, r) for a, r, l in call])
    for t in range(until):
        for at, on, r in ev:
            if at == t: e.on(t, r, 100) if on else e.off(t, r)
        if t % 2 == 0: e.tick(t)
    out = [(n[0], n[1], 100, n[3]) for n in log]
    if s.get("STYLE") == 4: out = [(a, p, v, (out[i + 1][0] if i + 1 < len(out) else a + 20) - a - 1) for i, (a, p, v, _) in enumerate(out)]
    return out
CALL = [(0, 14, 10), (12, 16, 10), (24, 18, 20), (48, 17, 10), (60, 16, 10), (72, 18, 20)]
YOU, PET = [(a, r, 100, l) for a, r, l in CALL], MAG
def two(f, y, label, sub, ans, ticks, h=165, lo=9, hi=25):
    roll(f, y, label, YOU, ticks, CYA, h=h, sub=sub, lo=lo, hi=hi, step=24); w = f.w - X0 - 40; rh = h / (hi - lo + 1)
    for a, p, v, g_ in ans:
        if a < ticks and lo <= p <= hi: x1 = X0 + a * w / ticks; yy = y + h - (p - lo + 1) * rh; f.d.rectangle((x1 + 2, yy + 1, min(X0 + w, max(x1 + 9, x1 + g_ * w / ticks - 2)), yy + rh - 1), fill=PET)
f = Fig(850); f.t(X0, 30, "cyan = you", CYA, 26); f.t(X0 + 230, 30, "magenta = Petri", PET, 26)
for i, (n, s, kw) in enumerate((("1 Answer", "ends on the root", dict(STYLE=1)), ("2 Echo", "what you played", dict(STYLE=2)), ("3 Canon", "the same, half a bar later", dict(STYLE=3, WAIT=8)), ("4 Counter", "moves against you", dict(STYLE=4)))):
    two(f, 60 + i * 195, n, s, answer(CALL, **kw), 384)
f.save("f51_styles")
f = Fig(850); f.t(X0, 30, "cyan = you", CYA, 26); f.t(X0 + 230, 30, "magenta = Petri, style Echo", PET, 26)
for i, (n, s) in enumerate((("0 keep", "as you played it"), ("1 upside down", "up becomes down"), ("2 backward", "from the end"), ("3 both", ""))):
    two(f, 60 + i * 195, n, s or None, answer(CALL, STYLE=2, SHAPE=i), 384)
f.save("f52_shape")
f = Fig(300)
w = f.w - 60; seg = ((0, 4, "YOUR TURN", "you play", CYA), (4, 2, "QUIET", "WAIT: 8 steps", D), (6, 4, "ANSWERING", "from the next bar or beat", MAG), (10, 3, "YOUR TURN", "", CYA))
for a, b, n, s, c in seg:
    f.box(30 + w * a / 13, 60, w * b / 13 - 8, 130, (30, 29, 27) if c != D else B, c); cx = 30 + w * (a + b / 2) / 13 - 4
    f.t(cx, 108, n, c if c != D else G, 28 if b > 2 else 24, "mm"); f.t(cx, 152, s, W, 22 if b > 2 else 19, "mm", R_)
f.arrow(40, 235, f.w - 40, 235, G); f.t(f.w / 2, 268, "time", G, 22, "mm", R_)
f.save("f50_turns")

# ------------------------------------------------------------ follow
f = Fig(620); bars(f, 26, 4)
ch = tax("x.mode = 2; x.p[14] = 4; x.cs = {{}, {[9] = 6}, {[9] = 4}, {[9] = 5}}", 384)
roll(f, 50, "Taxis chords", ch, 384, PUR, h=130, sub="another track", step=24)
ar = eu("e.pool = {[32] = 1, [33] = 1, [34] = 1, [36] = 1}; e.p[2], e.p[34], e.p[20] = 8, 4, 6", 384)
roll(f, 220, "Euclid", ar, 384, MINT, h=150, sub="FOLLOW off", lo=12, hi=22, step=24)
out = []
for a, p, v, g_ in ar:
    s_ = {n[1] % 7 for n in ch if n[0] // 96 == a // 96}
    out.append((a, next(q for k in range(8) for q in (p - k, p + k) if q % 7 in s_), v, g_))
roll(f, 410, "Euclid", out, 384, MINT, h=150, sub="FOLLOW on", lo=12, hi=22, step=24)
for k, n in enumerate(("C minor", "G# major", "F minor", "G minor")): f.t(X0 + (f.w - X0 - 40) * (k + .5) / 4, 592, n, PUR, 26, "mm")
f.save("f60_follow")
