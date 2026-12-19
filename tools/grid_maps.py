"""Draws color maps of Petri's three grid screens as PNGs (via SVG + rsvg-convert).
Colors come from grid/p_conf.lua's values (copied here), brightened with a
gamma curve so dim LED colors still show on screen and paper.
Usage: python3 tools/grid_maps.py OUTDIR
"""
import subprocess, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
K, G = 74, 10            # key size, gap
X0, Y0 = 110, 150         # grid origin
W = X0 + 16 * (K + G) + 40

TRACK = [(255,0,0),(255,110,0),(255,230,0),(0,255,40),(0,230,255),(0,50,255),(160,0,255),(255,0,150)]
TNAME = ["red","orange","yellow","green","cyan","blue","purple","pink"]
C = dict(off=(0,0,0), white=(255,255,255), tail=(70,70,70), band=(34,34,34), band5=(12,12,12),
         nav=(70,100,170), set=(230,150,40), set_on=(255,210,120), play=(0,200,0),
         scale=(60,0,110), scale_on=(190,90,255), whitek=(80,80,80), blackk=(20,30,90),
         root_on=(255,190,0), view=(0,70,70), view_on=(80,255,255), muted=(10,10,10),
         tempo=(60,140,0), tap=(170,255,40), clip=(255,120,70), undo=(120,120,255), danger=(255,0,0))

def dim(c, f): return tuple(int(v * f) for v in c)

def show(c):
    """LED color -> on-paper color: lift dim values the way the eye sees LEDs."""
    if c == (0, 0, 0): return (18, 18, 18)
    return tuple(int(255 * (v / 255) ** 0.5) for v in c)

def hexc(c): return "#%02x%02x%02x" % c

def text_col(c):
    r, g, b = c
    return "#000000" if (0.299 * r + 0.587 * g + 0.114 * b) > 140 else "#ffffff"

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def render(name, title, sub, keys, legend):
    """keys: {(x,y): (color, label)}; legend: [(color, text)]"""
    rows_leg = (len(legend) + 1) // 2
    H = Y0 + 8 * (K + G) + 40 + rows_leg * 56 + 30
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="DejaVu Sans, sans-serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{X0}" y="58" font-size="40" font-weight="bold" fill="#111">{esc(title)}</text>',
         f'<text x="{X0}" y="100" font-size="24" fill="#333">{esc(sub)}</text>']
    # grid body
    s.append(f'<text x="{X0-30}" y="{Y0-24}" font-size="20" font-weight="bold" text-anchor="end" fill="#444">row</text>')
    s.append(f'<rect x="{X0-14}" y="{Y0-14}" width="{16*(K+G)+18}" height="{8*(K+G)+18}" rx="16" fill="#3a3a3a"/>')
    for x in range(1, 17):
        s.append(f'<text x="{X0+(x-1)*(K+G)+K/2}" y="{Y0-24}" font-size="20" font-weight="bold" text-anchor="middle" fill="#444">{x}</text>')
    for y in range(1, 9):
        s.append(f'<text x="{X0-30}" y="{Y0+(y-1)*(K+G)+K/2+8}" font-size="20" font-weight="bold" text-anchor="end" fill="#444">{y}</text>')
    for y in range(1, 9):
        for x in range(1, 17):
            col, lab = keys.get((x, y), (C["off"], ""))
            c = show(col)
            px, py = X0 + (x - 1) * (K + G), Y0 + (y - 1) * (K + G)
            s.append(f'<rect x="{px}" y="{py}" width="{K}" height="{K}" rx="10" fill="{hexc(c)}"/>')
            if lab:
                lines = lab.split("\n")
                fs = 22 if max(len(l) for l in lines) <= 4 else 17
                for i, l in enumerate(lines):
                    ty = py + K / 2 + 8 + (i - (len(lines) - 1) / 2) * (fs + 3)
                    s.append(f'<text x="{px+K/2}" y="{ty}" font-size="{fs}" font-weight="bold" text-anchor="middle" fill="{text_col(c)}">{esc(l)}</text>')
    # legend, two columns
    ly = Y0 + 8 * (K + G) + 40
    colw = (W - X0) // 2
    for i, (col, txt) in enumerate(legend):
        lx = X0 + (i % 2) * colw
        yy = ly + (i // 2) * 56
        c = show(col)
        s.append(f'<rect x="{lx}" y="{yy}" width="40" height="40" rx="8" fill="{hexc(c)}" stroke="#222" stroke-width="2"/>')
        s.append(f'<text x="{lx+54}" y="{yy+29}" font-size="24" fill="#111">{esc(txt)}</text>')
    s.append('</svg>')
    svg = os.path.join(OUT, name + ".svg")
    open(svg, "w").write("\n".join(s))
    subprocess.run(["rsvg-convert", "-w", str(W), svg, "-o", os.path.join(OUT, name + ".png")], check=True)

def toolbar(keys, set_open=False, cur=1):
    for t in range(1, 9):
        keys[(t, 8)] = (TRACK[t-1], f"T{t}")
    for x, l in zip(range(12, 16), ["◀", "▶", "▼", "▲"]):
        keys[(x, 8)] = (C["nav"], l)
    keys[(9, 8)] = (C["set_on"] if set_open else (230, 230, 230), "BIB")
    keys[(10, 8)] = (dim((60, 255, 150), 0.15), "EUC"); keys[(11, 8)] = (dim((255, 90, 30), 0.15), "TAX")
    keys[(16, 8)] = (C["play"], "PLAY")

# ---------------------------------------------------------------- main page
k = {}
red = TRACK[0]
for x in range(1, 17):
    k[(x, 7)] = (C["band"], "")     # root row
    k[(x, 3)] = (C["band5"], "")    # 5th row
for (x, y) in [(1, 7), (5, 5), (9, 7), (13, 4)]:
    k[(x, y)] = (red, "")
k[(11, 3)] = (red, ""); k[(12, 3)] = (dim(red, 0.3), "")
for y in range(1, 8):
    k[(5, y)] = (C["tail"], "")
k[(5, 5)] = (C["white"], "")        # playhead on a note
toolbar(k)
render("screen1_main", "Screen 1: Main page",
       "Rows 1-7 = Biblion (top = highest note). Row 8 = toolbar. Example: track 1 (red) playing.", k,
       [(red, "a note (track's color)"), (dim(red, 0.3), "a note's held part (length)"),
        (C["band"], "faint band = root-note row"), (C["band5"], "fainter band = 5th row"),
        (C["tail"], "grey column = playhead"), (C["white"], "white = playhead on a note / held key"),
        (TRACK[0], "T1-T8 = tracks, each its own color"), (C["nav"], "steel blue = move left/right/down/up"),
        ((230, 230, 230), "BIB, EUC, TAX = pages. Bright one again = SET"), (C["play"], "green = PLAY / stop")])

# ---------------------------------------------------------------- settings page
k = {}
for i, n in enumerate(["maj", "min", "dor", "mix", "pent", "chr"], 1):
    k[(i, 1)] = (C["scale_on"] if i == 2 else C["scale"], n)
for x, n in [(1, "C#"), (2, "D#"), (4, "F#"), (5, "G#"), (6, "A#")]:
    k[(x, 2)] = (C["blackk"], n)
for x, n in enumerate(["C", "D", "E", "F", "G", "A", "B"], 1):
    k[(x, 3)] = (C["root_on"] if n == "C" else C["whitek"], n)
for i, n in enumerate(["x1", "x2", "x4"], 1):
    k[(i, 4)] = (C["view_on"] if i == 1 else C["view"], n)
for i, n in enumerate([16, 32, 48, 64, 80, 96, 112, 128]):
    k[(i + 6, 4)] = (C["view_on"] if n == 16 else C["view"], str(n))
k[(1, 5)] = (C["nav"], "OCT\n−"); k[(2, 5)] = (C["nav"], "OCT\n+")
k[(5, 5)] = (dim(C["tempo"], 0.5), "−5"); k[(6, 5)] = (C["tempo"], "−1")
k[(7, 5)] = (C["tempo"], "+1"); k[(8, 5)] = (dim(C["tempo"], 0.5), "+5")
k[(10, 5)] = (C["tap"], "TAP")
k[(1, 6)] = (C["clip"], "COPY"); k[(2, 6)] = (C["clip"], "PASTE"); k[(3, 6)] = (C["clip"], "DBL")
k[(6, 6)] = (C["undo"], "UNDO"); k[(7, 6)] = (C["undo"], "REDO")
k[(16, 6)] = (dim(C["danger"], 0.4), "CLR")
for t in range(1, 9):
    k[(t, 7)] = (TRACK[t-1], f"M{t}")
toolbar(k, set_open=True)
render("screen2_settings", "Screen 2: Settings page (press the bright page key again)",
       "Bright = what's chosen now. Dim = can't do anything right now. Toolbar stays the same.", k,
       [(C["scale_on"], "purple = scale (row 1)"), (C["root_on"], "piano keys = root note, gold = current (rows 2-3)"),
        (C["view_on"], "cyan = zoom x1/x2/x4, clip length 16-128 (row 4)"), (C["nav"], "steel blue = octave down / up (row 5)"),
        (C["tempo"], "lime = tempo -5 -1 +1 +5 (row 5)"), (C["tap"], "bright lime = TAP tempo (row 5, key 10)"),
        (C["clip"], "peach = COPY, PASTE, DOUBLE (row 6)"), (C["undo"], "periwinkle = UNDO, REDO (row 6)"),
        (C["danger"], "red = CLEAR: tap twice (row 6, key 16)"), (TRACK[0], "M1-M8 = mutes, dark = muted (row 7)")])

# ---------------------------------------------------------------- overview page
k = {}
lens = [16, 32, 64, 32, 128, 16, 48, 64]
notes = {1: [1, 2], 2: [1, 2, 3, 4], 3: [1, 3, 5, 7], 4: [2, 4], 5: [1, 3, 5, 9, 11, 13, 15], 6: [1, 2], 7: [1, 4, 6], 8: [5, 6, 7, 8]}
for t in range(1, 9):
    c, y = TRACK[t-1], 9 - t                # track 8 on top, track 1 at the bottom
    for x in range(1, 17):
        if (x - 1) * 8 < lens[t-1]:
            k[(x, y)] = (dim(c, 0.08), "")
    for x in notes[t]:
        k[(x, y)] = (c, "")
    k[(1, y)] = (c, f"T{t}") if 1 in notes[t] else (dim(c, 0.08), f"T{t}")
for t in range(1, 9):
    y = 9 - t
    px = ((24 % lens[t-1]) // 8) + 1        # playhead at step 24
    k[(px, y)] = (C["white"] if k.get((px, y), (None,))[0] == TRACK[t-1] else C["tail"], k.get((px, y), (0, ""))[1])
render("screen3_overview", "Screen 3: Overview page (tap your track again)",
       "One row per track: track 8 on top, track 1 at the bottom. Each key = 8 steps (half a bar).", k,
       [(TRACK[0], "track color = notes start here"), (dim(TRACK[0], 0.08), "faint = part of the clip, no notes"),
        (C["off"], "dark = past the end of the clip"), (C["tail"], "grey / white = playhead, moving along each row")])
print("ok")
