"""tulip_test.py: runs the Tulip app against the real grid code on a computer.

The grid's Lua runs inside Python (pip install lupa pillow), the Tulip's
screen is a picture, and the MIDI between them is real. Run from the repo root:
    python3 tools/tulip_test.py [folder for screenshots]
"""
import math, os, sys, types, importlib
from PIL import Image, ImageDraw, ImageFont
from lupa.lua55 import LuaRuntime

OUT = sys.argv[1] if len(sys.argv) > 1 else None
DIR = "grid/compact/"
now = [10.0]
to_tulip, to_grid, jack, deferred, i2c_log = [], [], [], [], []
fails = checks = 0

def check(ok, what):
    global fails, checks
    checks += 1
    if not ok:
        fails += 1
        print("FAIL:", what)

# ------------------------------------------------------------ the grid
L = LuaRuntime(unpack_returned_tuples=True, encoding="latin-1")
g = L.globals()
fifo = [0]                             # messages waiting in the grid's 16-deep queue
metros, files = [], {}

def midi_tx(a, b=0, c=0):
    if a >= 0xF8:                      # what the firmware really sends for a clock
        fifo[0] += 3
        if a != 0xF8:
            to_tulip.append((a,))
        if status[0]:
            to_tulip.extend([(status[0], 0, 0)] * 3)
        return
    fifo[0] += 1
    worst[0] = max(worst[0], fifo[0])
    status[0] = a
    to_tulip.append((a, b, c))
status, worst = [0], [0]

def read(f):
    if f in files: return files[f]
    try: return open(DIR + f, encoding="latin-1").read()
    except OSError: return None

g.midi_tx = midi_tx
g.fs_read_file, g.fs_write_file = read, lambda f, d: files.__setitem__(f, d)
g.fs_remove_file = lambda f: None
g.get_time = lambda: now[0]
g.add_metro = lambda m: metros.append([m, 0.0])
L.execute('''
LED = {}
function grid_led_rgb(x, y, r, gg, b) LED[x * 100 + y] = r * 65536 + gg * 256 + b end
function grid_led() end function grid_refresh() end function grid_intensity() end
midi_note_on = function(n, v, ch) midi_tx((ch or 1) - 1 + 0x90, n, v) end
midi_note_off = function(n, v, ch) midi_tx((ch or 1) - 1 + 0x80, n, v) end
midi_cc = function(cc, v, ch) midi_tx((ch or 1) - 1 + 0xb0, cc, v) end
metro = { init = function(f, t)
  local m = { f = f, time = t, on = false }
  m.start = function(s, t2) s.on = true; s.time = t2 or s.time end
  m.stop = function(s) s.on = false end
  add_metro(m); return m end }
function ps(fmt, ...) string.format(fmt, ...) end
print = function() end
ALL_PARTS = true
require = function(f) error("no " .. f) end
''')

# ------------------------------------------------------------ the Tulip
img = Image.new("RGB", (1024, 600))
d = ImageDraw.Draw(img)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
fonts = {n: ImageFont.truetype(FONT, s) for n, s in ((5, 13), (1, 16), (18, 25))}
def rgb(p):
    return ((p >> 5) * 255 // 7, ((p >> 2) & 7) * 255 // 7, (p & 3) * 85)
draws = [0]
def bg_rect(x, y, w, h, c, f=0):
    draws[0] += 1
    if w <= 0 or h <= 0: return
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=rgb(c) if f else None, outline=rgb(c))
def bg_str(s, x, y, c, f, w=None, h=None):
    assert isinstance(s, str)
    draws[0] += 1
    if w is None: d.text((x, y), s, rgb(c), fonts[f], anchor="ls")
    else: d.text((x + w / 2, y + h / 2), s, rgb(c), fonts[f], anchor="mm")
touch_at = [0, 0]
T = types.ModuleType("tulip")
T.color = lambda r, gg, b: (r & 0xE0) | (gg & 0xE0) >> 3 | (b & 0xC0) >> 6
T.bg_rect, T.bg_str = bg_rect, bg_str
T.bg_roundrect = lambda x, y, w, h, r, c, f=0: d.rounded_rectangle((x, y, x + w, y + h), r, fill=rgb(c))
T.bg_triangle = lambda a, b, c, e, f, gg, p, fill=0: d.polygon([(a, b), (c, e), (f, gg)], fill=rgb(p))
T.bg_line = lambda a, b, c, e, p, w=1: d.line((a, b, c, e), fill=rgb(p), width=w)
T.bg_clear = lambda c=0: d.rectangle((0, 0, 1024, 600), fill=rgb(c))
T.bg_circle = lambda x, y, r, c, f=0: d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(c) if f else None, outline=rgb(c))
T.ticks_ms = lambda: int(now[0] * 1000)
T.defer = lambda f, a, ms: deferred.append([now[0] + ms / 1000, f, a])
T.exists = os.path.exists
import tempfile
HOME = tempfile.mkdtemp() + "/"; os.makedirs(HOME + "user/petri")
T.root_dir = lambda: HOME
T.bg_png = lambda f, x, y: img.paste(Image.open(f).convert("RGB"), (x, y))
T.touch = lambda: (touch_at[0], touch_at[1], -1, -1, -1, -1)
T.touch_callback = lambda f=None: setattr(T, "tcb", f)
T.usb_midi_out = lambda m: (to_grid.append(tuple(m)), True)[1]
T.trs_midi_out = lambda m: jack.append(tuple(m))
M = types.ModuleType("midi")
M.MIDI_CALLBACKS = set()
M.MIDI_PORT_CALLBACKS, M.TRS, M.USB = set(), 0, 1
M.GLOBAL_MIDI_CC_BINDINGS = {79: 1, 116: 1}
M.add_callback = lambda f, with_port=False: (M.MIDI_PORT_CALLBACKS if with_port else M.MIDI_CALLBACKS).add(f)
M.remove_callback = lambda f: (M.MIDI_PORT_CALLBACKS if f in M.MIDI_PORT_CALLBACKS else M.MIDI_CALLBACKS).remove(f)
def midi_in(m, port):
    for cb in list(M.MIDI_CALLBACKS): cb(m)
    for cb in list(M.MIDI_PORT_CALLBACKS): cb(m, port)
M.config = types.SimpleNamespace(show_warnings=True)

class I2C:                             # PaHub, 4 DACs, 8 knobs
    port = None
    volts = {}
    opened = 0
    def __init__(self, *a, **k): I2C.opened += 1
    def writeto(self, addr, b):
        if addr == 0x41:
            need(); I2C.reg = b[0]
            return
        assert addr == 0x70
        I2C.port = b[0].bit_length() - 1
    def readfrom(self, addr, n):           # the knobs' registers
        assert addr == 0x41; need()
        if I2C.reg < 0x20: return (E.count[I2C.reg // 4] & 0xFFFFFFFF).to_bytes(4, "little")
        return bytes([E.btn[I2C.reg - 0x50]])
    def writeto_mem(self, addr, reg, b):
        if addr == 0x41:
            need(); E.led[(reg - 0x70) // 3] = tuple(b)
            return
        if addr != 0x59 or I2C.port not in (0, 1, 2, 3): raise OSError
        if reg != 1: I2C.volts[(I2C.port, 0 if reg == 2 else 1)] = round((b[0] | b[1] << 8) / 6553.5, 1)
mach = types.ModuleType("machine"); mach.I2C = I2C
resets = []
mach.reset = lambda: resets.append(now[0])
E = types.SimpleNamespace()            # the 8 knobs
E.count, E.btn, E.led, E.there = [7] * 8, [1] * 8, {}, True
def need():
    if I2C.port != 4 or not E.there: raise OSError
for n, m in (("tulip", T), ("midi", M), ("machine", mach)):
    sys.modules[n] = m
sys.dont_write_bytecode = True
sys.path.insert(0, "tulip/petri")
import petri, petri_cv, petri_knobs
_run = petri.run
def left_folder(screen):               # run('petri') only stays in the folder while it starts
    _run(screen)
    if "tulip/petri" in sys.path: sys.path.remove("tulip/petri")
petri.run = left_folder

class Screen:
    app_dir = "tulip/petri"
    def present(self): T.defer(self.activate_callback, self, 200)

# ------------------------------------------------------------ time
lose = [0]                             # drop this many grid messages
def run(sec):
    end = now[0] + sec
    while now[0] < end:
        now[0] += 0.001
        fifo[0] = 0                    # USB empties the queue every millisecond
        for e in metros:
            m, t = e
            if m.on and now[0] - t >= m.time:
                e[1] = now[0]
                m.f()
        while to_grid:
            m = to_grid.pop(0)
            if g.event_midi: g.event_midi(*m)
        for e in [e for e in deferred if e[0] <= now[0]]:
            deferred.remove(e)
            e[1](e[2])
        while to_tulip:
            m = to_tulip.pop(0)
            if lose[0] and m[0] == 0xAF:
                lose[0] -= 1
                continue
            midi_in(m, M.USB)
def press(x, y):
    g.event_grid(x, y, 1); g.event_grid(x, y, 0)
def shot(name):
    if OUT: img.save(os.path.join(OUT, name + ".png"))
def grid_notes(t=None):
    return {k: ((v & 255), v >> 8) for k, v in g.tracks[t or g.cur].notes.items()}
def same(): return petri.notes == grid_notes()
def tap(x, y):
    touch_at[:] = [x, y]; T.tcb(0); T.tcb(1); run(0.2)

# ------------------------------------------------------------ tests
scr = Screen()
petri.run(scr)
run(1)
shot("00_splash")
sky = img.getpixel((5, 5))
check(min(sky) > 130 and not petri.dirty - {"all", "main"}, "the start picture shows first")
run(3); shot("0_waiting")
check(not petri.linked and img.getpixel((5, 5)) == (0, 0, 0), "then the waiting screen")
L.execute('dofile = nil; local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
check(g.P_LOADED.link, "p_link.lua loads")
run(3)
check(petri.linked and g.link_on, "they find each other")
check(petri.S(102) == 1 and petri.S(106) == 120 and petri.S(100) == 2, "track, tempo and scale arrive")
for x, y in ((1, 7), (3, 5), (5, 3), (9, 2), (12, 6)): press(x, y)
run(0.2)
check(len(petri.notes) == 5 and same(), "single edits show up")
press(3, 5); run(0.1)
check(len(petri.notes) == 4 and same(), "a removed note disappears")
g.event_grid(1, 7, 1); press(4, 7); press(15, 8); g.event_grid(1, 7, 0); run(0.1)
check(same() and petri.notes[(0 << 7) | 14] == (4, 112), "length and velocity changes arrive")

# a full clip, and a track change
L.execute('tracks[3].len = 128; for s = 0, 127 do tracks[3].notes[(s << 7) | (14 + s * 5 % 9)] = (1 + s % 4) | (90 << 8) end')
press(3, 8); run(2.5)
check(petri.track() == 3 and len(petri.notes) == 128 and same(), "track 3: all 128 notes arrive")
shot("1_clip")
g.undo(); run(0.5)      # the last edit was on track 1, so this goes there
check(same(), "undo jumps back to track 1")
press(3, 8); run(0.05); press(1, 8); run(0.3); press(3, 8); run(2)
check(same(), "switching tracks in the middle of a dump")
lose[0] = 1
g.link_dirty = True; run(4)
check(same(), "a lost message is noticed and sent again")

# knobs
def turn(i, clicks): E.count[i] += clicks * 2; run(0.3)
def push(i): E.btn[i] = 0; run(0.1); E.btn[i] = 1; run(0.2)
check(petri_knobs.ok and len(E.led) == 8, "knobs found, lights on")
check(E.led[4] == (51, 46, 0) and E.led[5] == (46, 46, 46), "the TRACK light has the track's color")
turn(0, 5); check(g.BPM == 125 and petri.knob_value(0) == "125", "tempo knob")
turn(0, -5); check(g.BPM == 120, "tempo knob back")
turn(4, -1); check(g.cur == 2, "track knob"); turn(4, 1)
turn(6, 2); check(g.view_step == 32 and petri.knob_value(6)[:2] == "3 ", "bar knob")
E.count[6] = -3; petri_knobs.start(); check(petri_knobs._last[6] == -3 and I2C.opened == 1, "counters below 0, and the I2C port is opened once"); E.count[6] = 7; petri_knobs.start()
turn(7, 3); check(g.view_deg == 17, "rows knob"); turn(7, -3)
turn(1, 1); check(g.SCALE == 3 and petri.knob_value(1) == "dorian", "scale knob"); turn(1, -1)
turn(2, 2); check(g.ROOT == 2 and petri.knob_value(2) == "D", "root knob"); turn(2, -2)
L.execute('push_undo(3); tracks[3].len = 80; changed()')
push(1); check(g.tracks[3].len == 128, "push: undo")
push(4); check(g.tracks[3].mute and petri.muted(3), "push: mute"); push(4)
push(0); now[0] += 0.1; push(0); check(g.BPM != 120, "push: tap tempo"); g.set_bpm(120)
turn(5, 1); check(g.gpage == "eu" and petri.S(103) == 3, "page knob: EUC")
check(E.led[5] == tuple(c // 5 for c in petri.ENGINE_RGB[1]), "and its light follows")
turn(6, 2); check(g.gtab.eu == 3, "tab knob"); turn(6, -2)
press(5, 3); turn(7, 2); check(g.eu(3).p[1] == 7, "up / down knob: the last setting")
push(6); check(g.glayer == 2, "push: the tab's other half"); push(6); push(7)
turn(5, 1); check(g.gpage == "tax", "page knob: Taxis"); turn(5, -2); check(g.gpage is None, "page knob: Biblion")
turn(3, 1); check(petri.knob_value(3) == "-", "pattern knob without patterns")
g.pat_store(2); g.pat_store(5); g.pat = 2
turn(3, 1); check(g.pat_sel == 5 and g.pat == 2 and petri.knob_value(3) == "5", "pattern knob chooses")
turn(3, 3); check(g.pat_sel == 5, "... only saved ones"); turn(3, -1); check(g.pat_sel == 2, "... both ways"); turn(3, 1)
push(3); check(g.pat == 5, "push: plays it")
g.start(False); turn(3, -1); push(3); check(petri.S(62) == 2, "... on the next bar while playing"); run(2.2); check(g.pat == 2, "there it is"); g.stop()
press(3, 8) if g.cur != 3 else None
run(1)
turn(6, -9); push(6); turn(6, 1); push(7); run(2)
check(g.get_note(3, 16, 14) is not None and same(), "push: copy bar, paste bar")
check(petri.S(119) & 8, "bar copied flag")
push(5); check(petri.S(103) == 1, "push: SET page"); shot("2_set"); push(5)
tap(820, 70); run(1); check(g.playing and petri.S(108) == 1, "tapping the play sign: play")
g.event_grid(1, 1, 1); turn(4, 1); check(g.cur == 3, "knobs wait while a note is held on the grid")
g.event_grid(1, 1, 0)

# playing: playhead, forwarding, CV
run(0.5)
check(petri.step == g.gstep % 128 and abs(petri.drawn_step - petri.step) <= 1, "playhead follows")
shot("3_playing")
check(jack and all(m[0] & 15 == 2 for m in jack) and all(m[1] for m in jack), "track 3 goes out the MIDI jack on channel 3, without leftovers")
tap(820, 70); check(not g.playing, "again: stop")
check(petri_cv.found == {0, 1, 2, 3}, "4 DACs found")
L.execute('for t = 1, 8 do tracks[t].notes = {} end; tracks[7].notes[14] = 4 | (100 << 8); tracks[6].notes[14] = 1 | (100 << 8); link_dirty = true')
g.start(False); run(0.03)
check(I2C.volts[(0, 0)] == 5.0, "track 7 opens the Alecto gate")
check(I2C.volts[(1, 0)] in (5.0, 0.0), "kit row 1 fires Wham A")
run(0.3)
check(I2C.volts[(0, 0)] == 5.0, "the clock's leftovers don't close the gate")
check(I2C.volts[(1, 0)] == 0.0, "the trigger is short")
run(0.3)
check(I2C.volts[(0, 0)] == 0.0, "the gate closes at the end of the note")
g.stop()

# heavy load: 8 tracks of chords while a long clip is sent
L.execute('for t = 1, 8 do tracks[t].len = 64; for s = 0, 63 do tracks[t].notes[(s << 7) | 14] = 1 | (100 << 8) end end')
worst[0] = 0
g.link_dirty = True; g.start(False); run(3); g.stop()
print("most MIDI messages queued at once: %d of 16 (8 tracks playing, clip being sent)" % worst[0])
run(1); check(same(), "clip arrives while 8 tracks play")

# overview, touch, unplugging
press(g.cur, 8); run(0.3); check(petri.S(103) == 2, "overview page"); shot("4_overview")
press(1, 8); run(0.5)
tap(2 * 128 + 100, 480); check(g.ROOT == 1, "touch: right half = up")
tap(2 * 128 + 10, 480); check(g.ROOT == 0, "touch: left half = down")
tap(4 * 128 + 64, 570); check(g.tracks[g.cur].mute, "touch: bottom = push"); tap(4 * 128 + 64, 570)
E.there = False; run(1); check(not petri_knobs.ok, "knobs unplugged")
E.there = True; run(6); check(petri_knobs.ok, "knobs found again")
hold = T.usb_midi_out
T.usb_midi_out = lambda m: False; run(8)
check(not g.link_on and not petri.linked, "link lost: both notice")
T.usb_midi_out = hold; run(3)
check(petri.linked and same(), "link comes back with the right clip")
draws[0] = 0; petri.dirty.add("all"); run(0.04); print("full redraw: %d drawing calls" % draws[0])
scr.deactivate_callback(scr); scr.activate_callback(scr); run(0.1)
check(img.getpixel((5, 5)) == (0, 0, 0), "no picture when coming back from another app")
# the screens load while Petri starts, because the Tulip leaves its folder then
import petri_pages
check("tulip/petri" not in sys.path, "the stand-in Tulip left Petri's folder")
check(all(petri_pages.mod(n) for n in (3, 4, 5)), "and the EUC, Taxis and Response screens are loaded")
if g.overview: press(1, 1)
for key, page in ((10, 3), (11, 4)):
    press(key, 8); run(1)
    check(petri.S(103) == page and img.getpixel((10, 433)) != (0, 0, 0), "page %d draws its boxes" % page)
    shot("page_%d" % page)
press(9, 8); run(1)
check(petri.S(103) == 0, "back on Biblion")

# the touch screen
def frame(i, push): return img.getpixel((i * 128 + 4, 432 + (130 if push else 60))) == rgb(255)
# the clip: tap it, and the grid goes there
L.execute("settings, overview, gpage = false, false, nil; tracks[cur].len = 64; zoom_i = 1; view_step, view_deg = 0, 14; link_dirty = true; draw()"); run(1)
def at(s, deg): return petri.RX + s * (896 // petri.clip_len()) + 3, petri.RY + (20 - (deg - petri.roll_rows())) * 14 + 7
def view(): return g.view_step, g.view_deg
check(view() == (0, 14), "starts at bar 1")
tap(*at(37, 16)); run(0.5)
check(view() == (32, 14), "a tap in bar 3: the grid goes there, the rows stay: %s %s" % view()); shot("roll_bar")
tap(*at(5, 25)); run(0.5); check(view() == (0, 22), "a tap higher up: that row lands in the middle: %s %s" % view()); shot("roll_up")
tap(*at(63, 16)); run(0.5); check(view() == (48, 13), "the last step, lower: %s %s" % view())
for _ in range(6): tap(*at(63, petri.roll_rows())); run(0.4)
check(view() == (48, 0), "all the way down stops at the bottom: %s %s" % view())
for _ in range(12): tap(*at(0, petri.roll_rows() + 20)); run(0.4)
top = view(); check(top[0] == 0 and top[1] > 40 and g.note_for(g.cur, top[1] + 6) is not None, "and at the top: %s %s" % top)
L.execute("zoom_i = 2; view_deg = 14; clamp_view(); draw()"); run(0.5)
tap(*at(40, 15)); run(0.5); check(view() == (32, 14), "zoomed out, the window is 32 steps: %s %s" % view())
L.execute("zoom_i = 1; tracks[cur].len = 16; view_step = 0; draw()"); run(0.5)
tap(*at(15, 15)); run(0.5); check(view() == (0, 14), "a short clip: nothing to do")
n = len(petri.pushed); tap(900 + 100, 200); run(0.2); check(view() == (0, 14), "next to the clip: nothing")
L.execute("tracks[cur].len = 64; link_dirty = true; draw()"); run(1)
old = petri.S(100); touch_at[:] = [128 + 100, 480]; T.tcb(0); run(0.1)
check(petri.S(100) == old + 1 and frame(1, 0), "a tap on SCALE + works, and shows a frame"); shot("tap")
for _ in range(20): T.tcb(0); run(0.02)            # still holding
check(petri.S(100) == old + 1, "holding on doesn't repeat it")
T.tcb(1); run(0.5); check(not frame(1, 0), "the frame goes away")
T.tcb(0); run(0.6)                                  # this time the "up" gets lost
T.tcb(0); T.tcb(1); run(0.3)
check(petri.S(100) == old + 3, "a lost 'up' doesn't block the next tap: %d" % (petri.S(100) - old))
for _ in range(3): tap(128 + 10, 480); run(0.1)
check(petri.S(100) == old, "SCALE - works too")
L.execute("pats, pat_sel, pat = {}, nil, nil; draw()"); run(0.3)
petri.st[60] = petri.st[61] = 0
tap(3 * 128 + 100, 480); check(petri.pop[0] == "PATTERN" and "none" in petri.pop[1], "PATTERN says there are none")
tap(6 * 128 + 60, 570); check(petri.pop[0] == "COPY BAR" and petri.S(119) & 8, "COPY BAR says so")
tap(5 * 128 + 60, 570); run(0.3); check(petri.S(103) == 1, "SET page"); tap(5 * 128 + 60, 570); run(0.3)
press(10, 8); run(1); b = petri_pages.gx.get(16); tap(100, 480); run(0.4)
check(petri_pages.gx.get(16) == b + 1 and not frame(0, 0), "a tap on an EUC box: the value changes and the frame goes"); shot("tap_euc")
for k in (0, 2, 1, 0, 1, 2, 0):
    tap(640 + 88 * k + 40, 24); run(0.5)
    check(petri.S(103) == (0, 3, 4)[k] and g.gpage == (None, "eu", "tax")[k], "page key %d on the Tulip" % k)
shot("pages_bib"); tap(680, 24); run(0.5); check(petri.S(103) == 1, "the open one again: SET"); shot("pages_set")
tap(640 + 88 + 40, 24); run(0.5); check(petri.S(103) == 3, "from SET to EUC"); shot("pages_euc")
def circle(): return len([1 for s in range(17) if img.getpixel((int(138 + 112 * math.sin(6.2831853 * s / 17)), int(270 - 112 * math.cos(6.2831853 * s / 17)) + 12)) != (0, 0, 0)])
check(circle() == 17, "back on EUC after Taxis: the circle is there (%d of 17)" % circle())
tap(700, 62); run(0.5); check(g.tracks[g.cur].eng == "eu", "MAKE ACTIVE is still there"); L.execute("set_engine(nil); draw()")
tap(680, 24); run(0.5); press(g.cur, 8); run(0.5); check(petri.S(103) == 2, "overview"); tap(640 + 176 + 40, 24); run(0.5)
check(petri.S(103) == 4, "from the overview to Taxis"); tap(680, 24); run(0.5)
# the grid is unplugged: what the screen says, and the restart button
def said(): return petri.WAITING[petri.usb][0]
T.usb_midi_out = lambda m: False; run(2.5)
check(not petri.linked and petri.usb is False and "can't see" in said(), "unplugged: noticed at the next hello"); run(1); shot("wait_usb")
open(HOME + "user/boot.py", "w").write("# boot.py\ntulip.volume(4)\nrun('petri')\n")
tap(500, 100); tap(250, 500); check(not resets, "taps elsewhere do nothing")
tap(250, 440); check(len(resets) == 1, "the button restarts the Tulip")
boot = open(HOME + "user/boot.py").read()
check(boot == "# boot.py\ntulip.volume(4)\nexecfile('petri/autostart.py')\n", "boot.py opens Petri, once: %r" % boot)
petri.at_power_up(); check(open(HOME + "user/boot.py").read() == boot, "and it isn't added twice")
petri.at_power_up(False); check("petri" not in open(HOME + "user/boot.py").read(), "and can be taken out again")
ran = []; T.run = lambda n: ran.append(n)
auto = compile(open(HOME + "user/petri/autostart.py").read(), "autostart", "exec")
import io, contextlib
for _ in range(5):
    with contextlib.redirect_stdout(io.StringIO()) as out: exec(auto, {})
check(ran == ["petri"] * 3 and "waits for you" in out.getvalue(), "it gives up after 3 bad starts: %s" % ran)
petri.started = T.ticks_ms(); run(11); check(not os.path.exists(HOME + "user/petri/tries"), "10 good seconds: the count starts over")
T.usb_midi_out = lambda m: True; run(3); check(petri.usb is True and not petri.linked and "doesn't answer" in said(), "connected, but no answer"); run(1); shot("wait_quiet")
tap(250, 440); check(len(resets) == 1, "no restart button then")
T.usb_midi_out = hold; run(3); check(petri.linked and same(), "plugged in again: linked, with the right clip")
# right after power-up the I2C port has to stay shut: the touch screen isn't ready
petri_cv.i2c = None; petri_knobs.ok = False; petri_cv.found.clear(); T.ticks_ms, real_ms = (lambda: 3000), T.ticks_ms
check(petri_cv.setup() == 0 and petri_cv.i2c is None and not petri_knobs.start(), "3 s after power-up: I2C isn't touched")
petri.look_for_i2c(); check(petri_cv.i2c is None, "not by looking for the knobs either")
T.ticks_ms = real_ms; petri.look_for_i2c(); check(petri_cv.i2c is not None and len(petri_cv.found) == 4 and petri_knobs.ok, "later it finds the DACs and the knobs")
scr.deactivate_callback(scr); scr.quit_callback(scr); run(0.5)
check(not M.MIDI_CALLBACKS and not M.MIDI_PORT_CALLBACKS and not deferred, "quit stops everything")
check(116 in M.GLOBAL_MIDI_CC_BINDINGS, "and gives the Tulip its own controls back")
print("%d checks, %d failed" % (checks, fails))
sys.exit(1 if fails else 0)
