# petri_pages.py - what the Tulip's EUC, Taxis and Response screens share: the tab bar,
# the 8 setting boxes and the numbers the grid sends. petri.py calls it;
# the screens themselves are petri_euclid.py, petri_taxis.py and
# petri_response.py.
#
# A screen is a module with:
#   TITLE, COLOR
#   TABS    8 x (name, color, 8 setting names (None = no such setting))
#   here(tab, i, part)  optional: is setting i on the grid's faders now?
#                      Without it: the first 4 in part 1, the others in part 2
#   value(tab, i, v)   what setting i (0-7) shows for the number v
#   bar(tab, i)        (lowest, highest) of setting i, for its level bar
#   draw(p, gx, parts) the middle of the screen, y 136 to 404. parts = which
#                      numbers changed (a set), or None = draw everything
#   step(p, gx, old, new)   the playhead moved (-1 = not playing)

import petri_draw as gfx

gx = {}             # the grid's numbers (see "To the Tulip" in p_pages.lua)
changed = set()     # which ones changed since the last drawing
page = 0            # whose numbers these are: 3 = EUC, 4 = Taxis, 5 = Response
step = -1
drawn_step = -1
_mods = {}
FILES = {3: "petri_euclid", 4: "petri_taxis", 5: "petri_response"}
TOP, BOTTOM = 136, 404      # the middle of the screen

def load():
    """Loads the screens. Only works while Petri starts: the Tulip is in Petri's
    folder then, and leaves it right after."""
    for n in FILES:
        try:
            _mods[n] = __import__(FILES[n])
        except Exception as e:
            print("petri: %s.py doesn't load: %r" % (FILES[n], e))

def mod(n):
    """The screen for page 3, 4 or 5, or None."""
    return _mods.get(n)

def take(i, v):
    """A number from the grid. Runs in the MIDI callback, so it's quick."""
    if gx.get(i) != v:
        if i == 0 and page != 3:       # EUC keeps its numbers on every tab
            gx.clear()
        gx[i] = v
        changed.add(i)

def opened(n):
    global page, drawn_step
    drawn_step = -1
    if n != page:
        page = n
        gx.clear()
        changed.clear()

def G(i, default=0):
    return gx.get(i, default)

def bits(first, count):
    """A row of on/off numbers: 7 to a message."""
    return [bool(G(first + i // 7) >> (i % 7) & 1) for i in range(count)]

def head(p, m):
    """The right of the normal header: the pages, engine, pattern, flags."""
    gfx.wipe(640, 0, 264, 92)
    p.page_keys()
    on = G(2) == page - 2              # the button: tap it to use this engine
    c = p.col(m.COLOR)
    gfx.bg_rect(644, 50, 200, 24, c, 1 if on else 0)
    gfx.bg_str("ACTIVE ENGINE" if on else "MAKE ACTIVE", 644, 50,
               p.ink(m.COLOR) if on else p.WHITE, p.SMALL, 200, 24)
    s = "pattern %d" % G(4) if G(4) else ""
    if G(5):
        s += "  next %d" % G(5)
    if G(6) & 2:
        s += "  follows chords"
    if G(6) & 1:
        s = "TEMP: let go to undo"
    p.text(s, 644, 90, p.GREY, p.SMALL)
    p.play_sign(860)

def there(n, i, push):
    """Is there something in box i of page n? push = its bottom part, a tab."""
    m = mod(n)
    if m is None:
        return False
    return bool(m.TABS[i][0] if push else m.TABS[G(0, 1) - 1][2][i])

def tabs(p, m):
    """The tab keys, in the same order and colors as row 7 of the grid."""
    for i, t in enumerate(m.TABS):
        x, on = i * 128, G(0, 1) == i + 1
        gfx.wipe(x, 98, 128, 32)
        if not t[0]:
            continue
        if on:
            p.box(x + 3, 98, 122, 30, p.col(t[1]))
        else:
            p.box(x + 3, 124, 122, 4, p.col(t[1]))
        gfx.bg_str(t[0], x, 98, p.ink(t[1]) if on else p.WHITE, p.MID, 128, 28)

def box(p, m, i):
    """One of the 8 settings: name, value, level. Bright top = on the grid's
    faders right now."""
    tab = G(0, 1) - 1
    t = m.TABS[tab]
    x, y = i * 128, p.KY
    gfx.wipe(x, y, 128, 168)
    push = m.TABS[i]
    if push[0]:
        p.box(x + 4, y + 122, 120, 40, p.col(push[1]) if i == tab else p.LINE)
        gfx.bg_str(push[0], x, y + 122, p.ink(push[1]) if i == tab else p.WHITE, p.SMALL, 128, 40)
    name = t[2][i]
    if not name:
        return
    c = p.col(t[1])
    v = G(16 + i)
    lo, hi = m.bar(tab, i)
    here = m.here(tab, i, G(3, 1)) if hasattr(m, "here") else G(3, 1) == (1 if i < 4 else 2)
    p.box(x + 4, y, 120, 8 if here else 2, c)
    if G(1) == i + 1:
        gfx.bg_rect(x + 2, y + 10, 124, 106, p.WHITE)
    p.text(name, x + 8, y + 30, p.WHITE, p.SMALL)
    s = m.value(tab, i, v - 64 if lo < 0 else v)
    gfx.bg_str(s, x, y + 36, p.WHITE, p.BIG if len(s) < 7 else p.MID, 128, 40)
    if lo < 0:
        v -= 64
    w = 108
    p.box(x + 10, y + 92, w, 10, p.LINE)
    a = (0 - lo) * w // (hi - lo) if lo < 0 else 0
    b = max(0, min(w, (v - lo) * w // max(1, hi - lo)))
    if lo >= 0:
        b = max(4, b)
    p.box(x + 10 + min(a, b), y + 92, max(4, abs(b - a)), 10, c)

def draw(p, parts):
    """Draws what changed. parts = petri.py's set of changed screen parts."""
    global drawn_step
    m = mod(page)
    if m is None:
        if "all" in parts:
            p.text("This page needs %s.py in the Companion App." % FILES.get(page, "?"),
                   60, 240, p.WHITE, p.MID)
        return
    every = "all" in parts or 0 in changed
    ch = set(changed)
    changed.clear()
    if every or "head" in parts or ch & {2, 4, 5, 6, 7}:
        head(p, m)
    if every:
        tabs(p, m)
    for i in range(8):
        if every or 16 + i in ch or 1 in ch or 3 in ch:
            box(p, m, i)
    rest = {i for i in ch if i > 8 or i in (1, 3, 4, 5)} | ({"main"} & parts)
    if every:
        gfx.wipe(0, TOP - 4, 1024, BOTTOM - TOP + 8)
        gfx.fresh = True               # what's below doesn't have to clear it again
        m.draw(p, gx, None)
        gfx.fresh = False
        drawn_step = -1
    elif rest:
        m.draw(p, gx, rest)
        drawn_step = -1
    new = step if p.S(108) else -1
    if new != drawn_step:
        m.step(p, gx, drawn_step, new)
        drawn_step = new
