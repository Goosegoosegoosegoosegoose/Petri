"""greek.py (fonts: Herolith, personal-use license, not in the repo; Patrick Hand, OFL; install both in ~/.fonts): draws the SOP's pictures in a hand-drawn, ancient Greek style:
ink lines on papyrus, a pottery palette, a meander border. Used by sop_pictures.py.

render(pads, screen, rows, out): pads = 8 rows x 16 of (r, g, b, label) as the
browser shows them (None = dark); screen = a PIL image of the Companion App or
None; rows = [(first row, last row, "label\\nlines")]."""
import math, random, colorsys, io
import cairocffi as cairo
from PIL import Image

FONTS = "/tmp/fonts/"
PAPER, INK = (0.945, 0.894, 0.784), (0.17, 0.13, 0.09)
# the pottery palette, by hue: terracotta, ochre orange, ochre, olive,
# Aegean, lapis, Tyrian purple, madder rose
POTS = [(0, (0.77, 0.31, 0.16)), (28, (0.85, 0.51, 0.17)), (48, (0.86, 0.68, 0.22)),
        (100, (0.47, 0.55, 0.22)), (180, (0.22, 0.58, 0.58)), (225, (0.20, 0.32, 0.56)),
        (275, (0.42, 0.24, 0.45)), (330, (0.72, 0.29, 0.42))]
MARBLE, STONE = (0.99, 0.965, 0.92), (0.62, 0.58, 0.52)


def pot(rgb):
    """The browser's pad color -> (pottery color, how lit 0-1, kind)."""
    r, g, b = [v / 255 for v in rgb]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    lit = max(r, g, b)
    if s < 0.18:
        return (MARBLE if lit > 0.75 else STONE), lit, "grey"
    deg = h * 360
    best = min(POTS, key=lambda p: min(abs(p[0] - deg), 360 - abs(p[0] - deg)))
    return best[1], lit, "hue"


class Pen:
    """A slightly shaky ink pen."""
    def __init__(self, ctx, seed=1):
        self.c, self.r = ctx, random.Random(seed)

    def j(self, a=1.2):
        return self.r.uniform(-a, a)

    def line(self, pts, w=2.2, col=INK, shake=1.0):
        c = self.c
        c.set_source_rgb(*col); c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        x0, y0 = pts[0]
        c.move_to(x0 + self.j(shake), y0 + self.j(shake))
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(xb - xa, yb - ya) / 18))
            for i in range(1, n + 1):
                t = i / n
                c.line_to(xa + (xb - xa) * t + self.j(shake * 0.7), ya + (yb - ya) * t + self.j(shake * 0.7))
        c.stroke()

    def blob(self, x, y, w, h, rad, shake=1.4):
        """A hand-drawn rounded box path (not stroked)."""
        c = self.c
        pts = []
        for cx, cy, a0 in ((x + w - rad, y + rad, -90), (x + w - rad, y + h - rad, 0),
                           (x + rad, y + h - rad, 90), (x + rad, y + rad, 180)):
            for k in range(5):
                a = math.radians(a0 + k * 22.5)
                pts.append((cx + rad * math.cos(a) + self.j(shake), cy + rad * math.sin(a) + self.j(shake)))
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()

    def box(self, x, y, w, h, rad=8, fill=None, w_=2.2, col=INK, twice=True):
        c = self.c
        if fill:
            self.blob(x + 1, y + 1, w - 2, h - 2, rad, 0.8)
            c.set_source_rgb(*fill); c.fill()
        for k in range(2 if twice else 1):
            self.blob(x, y, w, h, rad, 1.3 + k * 0.4)
            c.set_source_rgb(*col); c.set_line_width(w_ - k * 0.9); c.stroke()

    def hatch(self, x, y, w, h, col, gap=7, w_=1.6):
        c = self.c
        c.save(); self.blob(x + 3, y + 3, w - 6, h - 6, 6, 0.6); c.clip()
        c.set_source_rgb(*col); c.set_line_width(w_)
        k = -h
        while k < w:
            c.move_to(x + k + self.j(0.8), y + h + self.j(0.8)); c.line_to(x + k + h + self.j(0.8), y + self.j(0.8))
            k += gap
        c.stroke(); c.restore()


def text(ctx, s, x, y, size, col=INK, font="Patrick Hand", align="left", bold=False):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    if align == "right": x -= tw + xb
    elif align == "center": x -= tw / 2 + xb
    ctx.set_source_rgb(*col); ctx.move_to(x, y); ctx.show_text(s)
    return tw


def meander(pen, x0, y, x1, size=14, col=(0.55, 0.22, 0.12)):
    """A Greek key band between x0 and x1, centered on y."""
    s = size
    pen.line([(x0, y - s), (x1, y - s)], 2.0, col, 0.6)
    pen.line([(x0, y + s), (x1, y + s)], 2.0, col, 0.6)
    x = x0 + 6
    u = s * 0.5
    while x + 4 * u < x1 - 4:
        pts = [(x, y + u * 1.4), (x, y - u * 1.4), (x + 3 * u, y - u * 1.4), (x + 3 * u, y + u * 0.6),
               (x + u, y + u * 0.6), (x + u, y - u * 0.4), (x + 2 * u, y - u * 0.4)]
        pen.line(pts, 1.8, col, 0.5)
        x += 4 * u


def laurel(pen, x, y, n=6, flip=False, col=(0.40, 0.45, 0.18), size=1.0):
    """A laurel sprig curving up and away from x (left if flip)."""
    d = -1 if flip else 1
    c = pen.c
    stem = [(x + d * i * 10 * size, y - (i * i) * 0.55 * size) for i in range(n + 1)]
    pen.line(stem, 1.8, col, 0.2)
    for i in range(1, n + 1):
        (ax, ay), (bx, by) = stem[i - 1], stem[i]
        ang = math.atan2(by - ay, bx - ax)
        for side in (-1, 1):
            c.save(); c.translate(bx, by); c.rotate(ang + side * 0.75)
            c.move_to(0, 0); c.curve_to(4 * size, -3.5 * size, 10 * size, -2.5 * size, 13 * size, 0)
            c.curve_to(10 * size, 2.5 * size, 4 * size, 3.5 * size, 0, 0); c.restore()
            c.set_source_rgb(*col); c.fill()
    c.save(); c.translate(*stem[-1]); c.rotate(math.atan2(stem[-1][1] - stem[-2][1], stem[-1][0] - stem[-2][0]))
    c.move_to(0, 0); c.curve_to(4, -3.5, 10, -2.5, 13, 0); c.curve_to(10, 2.5, 4, 3.5, 0, 0); c.restore()
    c.set_source_rgb(*col); c.fill()


def paper(ctx, W, H, seed=3):
    ctx.set_source_rgb(*PAPER); ctx.paint()
    r = random.Random(seed)
    for _ in range(int(W * H / 900)):          # fibres and specks
        x, y = r.uniform(0, W), r.uniform(0, H)
        a = r.uniform(0.02, 0.06)
        ctx.set_source_rgba(0.55, 0.42, 0.25, a)
        if r.random() < 0.7:
            ctx.set_line_width(r.uniform(0.4, 1.2)); ang = r.uniform(-0.3, 0.3); L = r.uniform(6, 30)
            ctx.move_to(x, y); ctx.line_to(x + L * math.cos(ang), y + L * math.sin(ang)); ctx.stroke()
        else:
            ctx.arc(x, y, r.uniform(0.6, 2.2), 0, 2 * math.pi); ctx.fill()


def render(pads, screen, rows, out, title=None, seed=7):
    P = 54                                   # one pad + its gap
    G = 250                                  # room for the row labels
    gw, gh = 16 * P + 28, 8 * P + 28
    W = G + gw + 40
    sh = 0
    if screen is not None:
        sw = W - 120
        sh = int(screen.height * sw / screen.width)
    top = 70 + (sh + 90 if screen is not None else 0)
    H = top + gh + 70
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    paper(ctx, W, H, seed)
    pen = Pen(ctx, seed)
    meander(pen, 24, 30, W - 24)
    meander(pen, 24, H - 30, W - 24)
    if screen is not None:                    # the Companion App, on a tablet
        x0, y0 = 60, 74
        pen.box(x0 - 22, y0 - 22, sw + 44, sh + 44, 26, fill=(0.22, 0.18, 0.14), w_=3)
        buf = io.BytesIO(); screen.resize((sw, sh), Image.LANCZOS).save(buf, "PNG"); buf.seek(0)
        img = cairo.ImageSurface.create_from_png(buf)
        ctx.save(); pen.blob(x0, y0, sw, sh, 10, 0.5); ctx.clip()
        ctx.set_source_surface(img, x0, y0); ctx.paint(); ctx.restore()
        pen.box(x0, y0, sw, sh, 10, w_=1.6, twice=False, col=(0.55, 0.22, 0.12))
        tw = text(ctx, "COMPANION APP", W / 2, y0 + sh + 52, 22, (0.55, 0.22, 0.12), "Herolith", "center", True)
        laurel(pen, W / 2 + tw / 2 + 16, y0 + sh + 46)
        laurel(pen, W / 2 - tw / 2 - 16, y0 + sh + 46, flip=True)
    gx, gy = G, top                           # the grid: a clay tablet
    pen.box(gx - 14, gy - 14, gw, gh, 18, fill=(0.90, 0.82, 0.66), w_=3)
    for y in range(8):
        for x in range(16):
            px, py = gx + x * P, gy + y * P
            cell = pads[y][x]
            fill, lit, kind, lab = None, 0, None, None
            if cell:
                fill, lit, kind = pot(cell[:3]); lab = cell[3]
            if not cell or lit < 0.2:
                pen.box(px, py, P - 8, P - 8, 9, fill=PAPER, w_=1.7, twice=False, col=(0.45, 0.37, 0.28))
            elif lit < 0.3:                    # barely lit: an outline in its color
                pen.box(px, py, P - 8, P - 8, 9, fill=PAPER, w_=2.0, twice=False, col=fill)
            elif lit < 0.62:                   # dim: hatched in its color, denser = brighter
                pen.box(px, py, P - 8, P - 8, 9, fill=PAPER, w_=1.8, twice=False, col=fill)
                pen.hatch(px, py, P - 8, P - 8, fill, gap=11 if lit < 0.45 else 6, w_=1.4)
            else:                              # lit: solid
                pen.box(px, py, P - 8, P - 8, 9, fill=fill, w_=2.2)
                if fill == MARBLE:            # the playhead / selected: a dot of gold
                    ctx.arc(px + (P - 8) / 2, py + (P - 8) / 2, 6, 0, 2 * math.pi)
                    ctx.set_source_rgb(0.80, 0.62, 0.20); ctx.fill()
            if lab:
                dark = lit >= 0.62 and fill not in (MARBLE,) and sum(fill) < 1.9
                text(ctx, lab, px + (P - 8) / 2, py + (P - 8) / 2 + 6, 15 if len(lab) < 4 else 12,
                     MARBLE if dark else INK, "Patrick Hand", "center")
    for r0, r1, txt in rows:                  # labels, with a hand-drawn bracket
        y0 = gy + (r0 - 1) * P + 2
        y1 = gy + r1 * P - 10
        bx = gx - 26
        pen.line([(bx + 6, y0), (bx, y0 + 4), (bx, y1 - 4), (bx + 6, y1)], 2.2, INK, 0.6)
        lines = txt.split("\n")
        ty = (y0 + y1) / 2 - (len(lines) - 1) * 13 + 7
        for l in lines:
            text(ctx, l, bx - 12, ty, 21, INK, "Herolith", "right"); ty += 26
    if title:
        text(ctx, title, 30, 62, 18, INK, "Herolith", "left", True)
    surf.write_to_png(out)
    return W, H


def render_panel(screen, out, label="COMPANION APP", seed=11):
    """Just the Companion App (a panel or a page of it), on a tablet."""
    sw = min(1040, screen.width)
    sh = int(screen.height * sw / screen.width)
    W, H = sw + 140, sh + 230
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    paper(ctx, W, H, seed)
    pen = Pen(ctx, seed)
    meander(pen, 24, 30, W - 24)
    meander(pen, 24, H - 30, W - 24)
    x0, y0 = 70, 80
    pen.box(x0 - 22, y0 - 22, sw + 44, sh + 44, 26, fill=(0.22, 0.18, 0.14), w_=3)
    buf = io.BytesIO(); screen.resize((sw, sh), Image.LANCZOS).save(buf, "PNG"); buf.seek(0)
    img = cairo.ImageSurface.create_from_png(buf)
    ctx.save(); pen.blob(x0, y0, sw, sh, 10, 0.5); ctx.clip()
    ctx.set_source_surface(img, x0, y0); ctx.paint(); ctx.restore()
    tw = text(ctx, label, W / 2, y0 + sh + 66, 22, (0.55, 0.22, 0.12), "Herolith", "center", True)
    laurel(pen, W / 2 + tw / 2 + 16, y0 + sh + 60)
    laurel(pen, W / 2 - tw / 2 - 16, y0 + sh + 60, flip=True)
    surf.write_to_png(out)
    return W, H


def render_xl(out, selected=1, muted=(4,), seed=13):
    """The Launch Control XL 3, drawn by hand: 8 columns, one per track."""
    CW, X0 = 108, 250
    W, H = X0 + 8 * CW + 50, 860
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    paper(ctx, W, H, seed)
    pen = Pen(ctx, seed)
    meander(pen, 24, 30, W - 24)
    meander(pen, 24, H - 30, W - 24)
    pen.box(X0 - 30, 70, 8 * CW + 40, H - 150, 22, fill=(0.90, 0.82, 0.66), w_=3)
    tracks = [p[1] for p in POTS]                       # track 1-8 in pottery colors
    rows = [("REPEAT", 130, "knob"), ("SWING", 215, "knob"), ("SHORTEN", 300, "knob"),
            ("NOTES", 470, "fader"), ("TRACK", 640, "button"), ("MUTE", 705, "button")]
    for name, y, kind in rows:
        text(ctx, name, X0 - 50, y + 8, 22, INK, "Herolith", "right")
        for i in range(8):
            cx = X0 + i * CW + CW / 2 - 15
            c = tracks[i]
            if kind == "knob":
                ctx.arc(cx, y, 30, 0, 2 * math.pi); ctx.set_source_rgb(*PAPER); ctx.fill()
                pen.line([(cx + 30 * math.cos(a / 10), y + 30 * math.sin(a / 10)) for a in range(0, 64)], 2.2, INK, 0.6)
                a = math.radians(135 + (60 if name == "REPEAT" and i == 5 else 0))
                pen.line([(cx, y), (cx + 22 * math.cos(a), y + 22 * math.sin(a))], 3, c, 0.3)
            elif kind == "fader":
                pen.box(cx - 7, y - 110, 14, 220, 6, fill=(0.80, 0.72, 0.56), w_=1.8, twice=False)
                top = y - 100 if i != 2 else y - 20
                pen.box(cx - 26, top, 52, 30, 6, fill=c, w_=2.2)
            else:
                lit = (name == "TRACK" and i + 1 == selected) or (name == "MUTE" and i + 1 in muted)
                if lit:
                    pen.box(cx - 36, y - 20, 72, 40, 8, fill=c if name == "TRACK" else (0.55, 0.22, 0.12), w_=2.2)
                else:
                    pen.box(cx - 36, y - 20, 72, 40, 8, fill=PAPER, w_=1.8, twice=False, col=c)
                text(ctx, str(i + 1), cx, y + 8, 20, MARBLE if lit else INK, "Patrick Hand", "center")
    for i in range(8):
        text(ctx, "track %d" % (i + 1), X0 + i * CW + CW / 2 - 15, 770, 18, INK, "Patrick Hand", "center")
    surf.write_to_png(out)
    return W, H


def arrow(pen, pts, col=INK):
    pen.line(pts, 2.2, col, 0.5)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    a = math.atan2(by - ay, bx - ax)
    for s in (-1, 1):
        pen.line([(bx, by), (bx - 13 * math.cos(a + s * 0.45), by - 13 * math.sin(a + s * 0.45))], 2.2, col, 0.3)


def render_map(out, seed=17):
    """How the pages connect: the bottom row opens a page; the engines have tabs;
    patterns make a song."""
    W, H = 1240, 900
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    paper(ctx, W, H, seed)
    pen = Pen(ctx, seed)
    meander(pen, 24, 30, W - 24)
    meander(pen, 24, H - 30, W - 24)
    T = (0.55, 0.22, 0.12)
    def box(x, y, w, h, title, lines, fill=None, tc=INK):
        pen.box(x, y, w, h, 12, fill=fill or (0.97, 0.92, 0.82), w_=2.4)
        text(ctx, title, x + 16, y + 34, 23, tc, "Herolith")
        for i, l in enumerate(lines):
            text(ctx, l, x + 16, y + 64 + i * 25, 20, INK, "Patrick Hand")
    tw = text(ctx, "Every page starts from the bottom row", W / 2, 88, 26, T, "Herolith", "center")
    laurel(pen, W / 2 + tw / 2 + 16, 82); laurel(pen, W / 2 - tw / 2 - 16, 82, flip=True)
    box(40, 116, W - 80, 64, "Bottom row (row 8)", [])
    text(ctx, "tracks 1-8 · BIB · EUC · TAX · arrows · play", 360, 157, 21, INK, "Patrick Hand")
    # the engines' zone
    pen.box(440, 232, W - 470, 236, 16, fill=(0.90, 0.82, 0.66), w_=1.8, twice=False, col=(0.62, 0.52, 0.36))
    for i, l in enumerate(("The shaded four are engines.", "One plays each track. Hold", "its page key to choose it.")):
        text(ctx, l, 44, 462 + i * 26, 20, T, "Patrick Hand")
    arrow(pen, [(318, 470), (432, 440)], T)
    xs = [40, 225, 460, 645, 830, 1015]
    pages = [("Overview", ["same track key", "again: all 8", "tracks at once"], None),
             ("SET", ["lit page key", "again: scale,", "tempo, mutes"], None),
             ("Response", ["SET, row 7,", "key 13: you play,", "it answers"], (0.93, 0.80, 0.80)),
             ("Biblion", ["key 9: you", "write every", "note yourself"], MARBLE),
             ("EUC", ["key 10: pick", "how many, it", "spaces them"], (0.80, 0.90, 0.86)),
             ("Taxis", ["key 11: chords,", "drums, random", "notes"], (0.95, 0.84, 0.70))]
    for x, (t, l, f) in zip(xs, pages):
        box(x, 250, 180, 160, t, l, f)
        if t != "Response":
            arrow(pen, [(x + 90, 182), (x + 90, 246)])
    arrow(pen, [(xs[2] + 90, 182), (xs[2] + 90, 246)])
    # tabs
    box(740, 510, 220, 160, "EUC tabs", ["Shape, Repeat, Groove", "Pitch, Voice, Random", "Cycles, Pat / AUTO"])
    box(985, 510, 215, 160, "Taxis tabs", ["Trigs, Chord, Multi", "Stoch, Matrix, Arp", "LFO, Song"])
    arrow(pen, [(900, 412), (900, 506)])
    arrow(pen, [(xs[5] + 90, 412), (xs[5] + 90, 506)])
    text(ctx, "PRT (print)", 44, 590, 22, INK, "Herolith")
    text(ctx, "turns what an engine plays", 44, 618, 20, INK, "Patrick Hand")
    text(ctx, "into Biblion notes", 44, 642, 20, INK, "Patrick Hand")
    arrow(pen, [(300, 612), (715, 612), (715, 414)])
    box(640, 720, 560, 110, "16 patterns", ["the engine settings of all 8 tracks,", "AUTO lanes too"])
    box(120, 720, 330, 110, "Song", ["patterns in a row (Taxis, tab 8)"])
    arrow(pen, [(850, 672), (850, 716)]); arrow(pen, [(1090, 672), (1090, 716)])
    arrow(pen, [(636, 775), (456, 775)])
    surf.write_to_png(out)
    return W, H


def greekify(path, out=None, seed=5):
    """Recolors a dark picture in the Greek style (dark -> papyrus, light -> ink,
    colors -> pottery) and puts it on papyrus between two meander bands."""
    import numpy as np
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255
    mx, mn = im.max(2), im.min(2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    pots = np.array([p[0] for p in POTS], np.float32)
    cols = np.array([p[1] for p in POTS], np.float32)
    dist = np.abs(h[..., None] - pots); dist = np.minimum(dist, 360 - dist)
    pot = cols[dist.argmin(-1)]
    paper_, ink = np.array(PAPER, np.float32), np.array(INK, np.float32)
    grey = (sat < 0.2)[..., None]
    t = mx[..., None]
    col = np.where(grey, paper_ + (ink - paper_) * t, paper_ + (pot - paper_) * np.minimum(1, t * 1.1))
    pic = Image.fromarray((col * 255).clip(0, 255).astype(np.uint8))
    W, H = pic.width + 60, pic.height + 120
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ctx = cairo.Context(surf)
    paper(ctx, W, H, seed)
    pen = Pen(ctx, seed)
    meander(pen, 20, 28, W - 20)
    meander(pen, 20, H - 28, W - 20)
    buf = io.BytesIO(); pic.save(buf, "PNG"); buf.seek(0)
    ctx.set_source_surface(cairo.ImageSurface.create_from_png(buf), 30, 60); ctx.paint()
    surf.write_to_png(out or path)
