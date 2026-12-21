# petri_response.py - Response: you play, Petri answers. The grid's keyboard, or
# a MIDI keyboard on the Tulip's MIDI IN jack, comes in here. petri_answer.py
# works out the answer, and the grid (p_resp.lua) plays it, on its own clock.
# Below that: the screen for the grid's Response page (see petri_pages.py).
#
# Messages: "Response" in docs/Petri Tulip Link.md

import midi, tulip
import petri_draw as gfx
import petri_pages as pages
import petri_answer as A
try:
    import petri_cv
except ImportError:                  # Tulip Web / Desktop
    petri_cv = None

petri = None         # petri.py, once it has started us
track = 0            # the track that answers, 0 = none
steps = -1           # 16ths since the start, -1 = stopped
step_at = 0          # when the last one came
step_ms = 125        # how long they take
out = []             # messages waiting for the grid
length = -1          # the note length the grid has now
jack_notes = {}      # (channel, note) from the jack: (row, how it was played)
PER_TICK = 12        # messages at a time, so the grid keeps up

# ------------------------------------------------------------ to the grid
def _note(at, row, vel, long):
    global length
    if long != length:
        length = long
        out.append((0xBD, 1, long))
    at = int(at) % 768
    out.append((0xED, at & 127, at >> 7))
    out.append((0x9D, row, vel))
    if not long:                     # counterpoint: right now
        flush()

def _command(cc, v):
    if cc == 2:                      # stop: forget what wasn't sent yet
        del out[:]
    out.append((0xBD, cc, v))
    if cc != 3:
        flush()

def _turn(n):
    _command(3, n)
    touched()

def flush(most=PER_TICK):
    while out and most:
        m = out.pop(0)
        petri.to_grid(m[1], m[2], m[0])
        most -= 1

def touched():                       # the page has something new to show
    if petri and petri.S(103) == 5:
        pages.changed.add(120)
        petri.dirty.add("page")

engine = A.Answerer(_note, _command, _turn)

# ------------------------------------------------------------ from the grid
def now():
    """The clock right now, in ticks: the last step, and the time since."""
    part = (tulip.ticks_ms() - step_at) * 6 / step_ms
    return steps * 6 + min(8, max(0, part))

def scale():
    engine.scale = petri.SCALES[max(1, min(len(petri.SCALES), petri.S(100, 2))) - 1][1]
    engine.kit = track in petri.KIT_TRACKS

def take(cc, v):
    """A setting, step or command. Runs in the MIDI callback."""
    global steps, step_at, step_ms, track
    if cc == 24:
        t = tulip.ticks_ms()
        last = steps
        if v == 0 and steps % 128 != 127 or steps < 0:   # it just started
            engine.reset()
            steps = v
        else:
            steps += (v - steps) % 128
            if steps - last == 1:
                step_ms = max(40, min(800, (step_ms * 3 + t - step_at) / 4))
        step_at = t
    elif cc == 25 and steps >= 0 or cc == 25 and v == 4:
        scale()
        if v == 1:
            engine.respond(now(), True)
        elif v == 2:
            engine.again(now())
        elif v == 3:
            engine.call = []
            engine.hush()
        elif v == 4:
            keep()
        elif v == 5:
            engine.again(now(), True)
        touched()
    elif cc == 26:
        track = v
        touched()
    elif cc in A.DEFAULTS:
        if cc in (A.INTERVAL, A.DENSITY, A.REGISTER, A.LOUD):
            v -= 64
        if cc == A.STYLE and v != engine.s[cc]:
            if engine.turn > 1:
                engine.hush()
            engine.s[cc] = v
            engine.reset()
        engine.s[cc] = v
        touched()

def stopped():
    """Petri stopped."""
    global steps
    steps = -1
    del out[:]
    engine.reset()
    touched()

def live(row, vel):
    """A key of yours went down (or up: vel 0)."""
    if steps < 0 or not track:
        return
    if vel:
        scale()
        engine.on(now(), row, vel)
    else:
        engine.off(now(), row)
    touched()

def keep():
    """PRINT: your call and the answer, as a clip in Biblion."""
    global length
    c = engine.clip()
    if not c:
        petri.show("RESPONSE", "nothing to print yet", 0, COLOR)
        return
    engine.hush()
    out.append((0xBD, 4, c[0]))
    for at, row, vel, long in c[1]:
        if long != length:
            length = long
            out.append((0xBD, 1, long))
        out.append((0xED, at, 0))
        out.append((0x9D, row, vel))
    out.append((0xBD, 5, 1))

def tick():
    """Every 30 ms or so, from petri.py."""
    if steps >= 0 and not petri.S(108):
        stopped()
    if steps >= 0 and track:
        engine.tick(now())
    flush()

# ------------------------------------------------------------ the MIDI IN jack
def row_of(n):
    """The row nearest to a MIDI note: answers stay in the scale."""
    sc = petri.SCALES[max(1, min(len(petri.SCALES), petri.S(100, 2))) - 1][1]
    n -= petri.BASE_NOTE + petri.S(101)
    best = min(range(len(sc)), key=lambda i: abs(sc[i] - n % 12))
    if 12 + sc[0] - n % 12 < abs(sc[best] - n % 12):
        return (n // 12 + 1) * len(sc)
    return n // 12 * len(sc) + best

def sound(ch, n, v):
    """Plays what you play, on the instrument of the track you chose."""
    t = engine.s[A.SOUND] or track
    if t == 1:
        if ch != 1:                  # the Tulip plays channel 1 by itself
            s = midi.config.get_synth(channel=1)
            if s:
                s.note_on(n, v / 127) if v else s.note_off(n)
    elif t in petri.FORWARD:
        petri.to_jack((0x90 | petri.FORWARD[t] - 1, n, v))
    elif petri_cv:
        petri_cv.petri_cv((0x90 | t - 1, n, v))

def jack(m):
    """A note from a keyboard on the jack, on any channel."""
    if not track:
        return
    ch, n, v = (m[0] & 15) + 1, m[1], m[2] if m[0] & 0xF0 == 0x90 else 0
    kit = petri.KIT_TRACKS.get(engine.s[A.SOUND] or track)
    if v:
        row = n - kit[0] + 14 if kit else row_of(n)
        if kit:                      # any key plays a drum
            row = 14 + (n - kit[0]) % kit[1]
            n = kit[0] + row - 14
        if 0 <= row < 128:
            jack_notes[(ch, m[1])] = (row, n)
            sound(ch, n, v)
            live(row, v)
    else:
        k = jack_notes.pop((ch, n), None)
        if k:
            sound(ch, k[1], 0)
            if all(x[0] != k[0] for x in jack_notes.values()):
                live(k[0], 0)

# ------------------------------------------------------------ the screen
TITLE, COLOR = "RESPONSE", (255, 60, 255)
YOU = (0, 230, 255)
MORE = (255, 190, 0)
NONE = (None,) * 8
TABS = (
    ("PLAY", YOU, ("STYLE", "WAIT", "INTERVAL", "SHAPE", "DENSITY", "RESOLVE", "VARIATION", "REGISTER")),
    ("MORE", MORE, ("CALL LENGTH", "RHYTHM", "MANNERS", "ANSWERS ON", "YOUR SOUND", "LOUDNESS", "KEYBOARD", None)),
    ("", (0, 0, 0), NONE),
    ("NOW", COLOR, NONE), ("AGAIN", COLOR, NONE), ("HUSH", (255, 60, 60), NONE),
    ("", (0, 0, 0), NONE), ("", (0, 0, 0), NONE),
)
PM = (-7, 7)
BARS = (((1, 4), (1, 32), PM, (0, 3), (-4, 4), (0, 8), (0, 8), (-3, 3)),
        ((0, 4), (0, 3), (0, 1), (0, 1), (0, 8), (-4, 4), (0, 4)))
STYLES = ("answer", "echo", "canon", "counter")
WORDS = {3: ("keep", "upside dn", "backward", "both"), 8: ("any", "1 bar", "2 bars", "4 bars", "8 bars"),
         9: ("keep", "off beat", "half", "double"), 10: ("plays on", "polite"), 11: ("beat", "bar")}
HELP = {
    0: "Answer: your opening, but it ends at home. Echo: what you played, changed. "
       "Canon: your notes again, later. Counter: a second line while you play.",
    1: "How long you have to be silent before Petri answers, in 16ths. Canon: how much later it follows.",
    2: "Moves the answer up or down, in notes of the scale. 2 = a third, 4 = a fifth.",
    3: "Turns the answer upside down, or plays it backward.",
    4: "Below 0: fewer notes than you played. Above 0: extra notes in the gaps.",
    5: "Answer: how surely it ends on the root. 0 = not at all. Counter: how strict it is.",
    6: "How much is left to chance. 0 = the same every time.",
    7: "Moves the answer by octaves.",
    8: "Any: silence ends your turn. Otherwise it's Petri's turn after this many bars.",
    9: "Later by an 8th, at half speed or at double speed.",
    10: "Polite: Petri stops when you start to play. Or it plays on under you.",
    11: "When the answer may start.",
    12: "The instrument you play. 0 = the one that answers.",
    13: "How loud the answer is, next to you.",
    14: "The grid's keyboard: higher or lower. The up and down arrows do this too.",
}

def here(tab, i, part):
    return part == (2 if i < 4 else 3) if tab == 0 else part == (1 if i < 4 else 2)

def bar(tab, i):
    b = BARS[tab] if tab < 2 else ()
    return b[i] if i < len(b) else (0, 1)

def value(tab, i, v):
    k = tab * 8 + i
    if k == 0:
        return STYLES[max(1, min(4, v)) - 1]
    if k in WORDS:
        return WORDS[k][max(0, min(len(WORDS[k]) - 1, v))]
    if k == 12:
        return "same" if v == 0 else "track %d" % v
    if k == 13 and v:
        return "%+d %%" % (v * 15)
    if bar(tab, i)[0] < 0:
        return "%+d" % v if v else "0"
    return "off" if k == 5 and v == 0 else str(v)

X, W, H = 344, 672, 124              # the two pictures: yours on top
TOP = (138, 276)

def wrap(s, n):
    lines = [""]
    for w in s.split():
        if len(lines[-1]) + len(w) >= n:
            lines.append("")
        lines[-1] += (" " if lines[-1] else "") + w
    return lines

def banner(p):
    """Whose turn it is."""
    if not track:
        s, c = "NO TRACK", (160, 160, 128)
    elif steps < 0:
        s, c = "PRESS PLAY", (0, 224, 0)
    else:
        s, c = (("YOUR TURN", YOU), ("LISTENING", YOU), ("ANSWERING", COLOR), ("TOGETHER", COLOR))[engine.turn]
    on = steps >= 0 and engine.turn > 0
    if on:
        p.box(8, 138, 320, 56, p.col(c))
    else:
        gfx.wipe(8, 138, 320, 56)
        for i in range(3):
            gfx.bg_rect(8 + i, 138 + i, 320 - 2 * i, 56 - 2 * i, p.col(c))
    gfx.bg_str(s, 8, 138, p.ink(c) if on else p.WHITE, p.BIG, 320, 56)

def words(p, gx):
    """Below it: the setting you touched, or what happens next."""
    gfx.wipe(0, 200, 336, 204)
    sel = gx.get(1, 0)
    k = (gx.get(0, 1) - 1) * 8 + sel - 1
    s = engine.s
    if sel and k in HELP:
        t = HELP[k]
    elif not track:
        t = "Touch a key on the grid, or tap MAKE ACTIVE, and this track answers."
    elif steps < 0:
        t = "Petri has to be playing: its clock keeps the two of you together."
    elif s[A.STYLE] == 3:
        t = "Canon: every note you play comes back %d steps later." % s[A.WAIT]
    elif s[A.STYLE] == 4:
        t = "Counter: hold or play notes, and a second line moves against you."
    else:
        t = "Play something, then stop. After %d steps of silence, Petri answers on the next %s." % (
            s[A.WAIT], "bar" if s[A.START] else "beat")
    for i, line in enumerate(wrap(t, 40)):
        p.text(line, 10, 224 + i * 20, p.WHITE, p.SMALL)
    if track:
        mine = s[A.SOUND] or track
        p.text("You: %s" % p.TRACK_NAMES[mine - 1], 10, 372, p.col(YOU), p.SMALL)
        p.text("Petri: %s" % p.TRACK_NAMES[track - 1], 10, 394, p.col(COLOR), p.SMALL)

def picture(p, i, notes, c, low, high, start, bars):
    """One phrase: time from left to right, high notes on top."""
    y = TOP[i]
    gfx.wipe(X, y, W, H)
    gfx.bg_rect(X, y, W, H, p.LINE)
    for b in range(1, bars):
        gfx.bg_line(X + b * W // bars, y, X + b * W // bars, y + H, p.LINE)
    rows = high - low + 1
    h = max(3, min(14, (H - 34) // rows))
    c = p.col(c)
    for at, row, vel, long in notes:
        x = X + 2 + int((at - start) * (W - 4) / (bars * 96))
        w = max(4, int((long or 6) * (W - 4) / (bars * 96)) - 2)
        if X < x < X + W - 4:
            p.box(x, y + H - 8 - h - (row - low) * (H - 36 - h) // max(1, rows - 1), min(w, X + W - 2 - x), h, c)
    p.text("YOU" if i == 0 else "PETRI", X + 8, y + 18, p.WHITE, p.SMALL)

def pictures(p):
    e = engine
    call = e.call if e.call or e.together() else e.last_call
    answer = e.last_answer if call is not e.call or e.together() else []
    if e.turn == 2 and not e.together():       # plays on while you play again
        answer = e.last_answer
    notes = call + answer
    low = min([n[1] for n in notes] or [14])
    high = max([n[1] for n in notes] or [21])
    for i, (a, c) in enumerate(((call, YOU), (answer, COLOR))):
        if e.together():                       # both on the same time line
            end = max([n[0] for n in notes] or [0])
            start = max(0, int(end) // 96 * 96 - 96)
            bars = 2
        else:
            start = min([n[0] for n in a] or [0]) // 96 * 96
            end = max([n[0] + (n[3] or 6) for n in a] or [0])
            bars = max(1, min(8, -int(-(end - start) // 96)))
        picture(p, i, a, c, low, high, start, bars)

def draw(p, gx, parts):
    if gx.get(0, 1) > 2:
        return
    banner(p)
    if parts is None or parts & {1, 120, "main"}:
        words(p, gx)
    if parts is None or 120 in parts:
        pictures(p)

def step(p, gx, old, new):
    pass
