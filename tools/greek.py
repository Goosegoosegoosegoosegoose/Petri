"""greek.py: draws the SOP's pictures in a hand-drawn, ancient Greek style:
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
        text(ctx, "COMPANION APP", W / 2, y0 + sh + 52, 22, (0.55, 0.22, 0.12), "Cinzel", "center", True)
        laurel(pen, W / 2 + 118, y0 + sh + 46)
        laurel(pen, W / 2 - 118, y0 + sh + 46, flip=True)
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
            text(ctx, l, bx - 12, ty, 23, INK, "Patrick Hand", "right"); ty += 26
    if title:
        text(ctx, title, 30, 62, 18, INK, "Cinzel", "left", True)
    surf.write_to_png(out)
    return W, H
