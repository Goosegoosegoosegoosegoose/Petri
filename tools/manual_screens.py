"""manual_screens.py: the manual's pictures of the Tulip and the grid, with numbers on them.
From the browser version (run web/build.py first):   python3 tools/manual_screens.py OUTDIR
"""
import http.server, threading, functools, io, os, sys
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
s = http.server.ThreadingHTTPServer(("127.0.0.1", 8129), functools.partial(H, directory="web")); threading.Thread(target=s.serve_forever, daemon=True).start()
F = lambda n: ImageFont.truetype(os.path.expanduser("~/.fonts/Herolith-Regular.ttf"), n)
sys.path.insert(0, "tools"); import greek     # recolored in the Greek style at save
Y = (255, 225, 0)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--autoplay-policy=no-user-gesture-required"])
    pg = b.new_page(viewport={"width": 1100, "height": 1500}, device_scale_factor=1.25)
    pg.goto("http://127.0.0.1:8129/index.html"); pg.evaluate('localStorage.setItem("petri-theme","night")'); pg.reload(); pg.wait_for_timeout(5000)
    def pad(x, y, n=1):
        for _ in range(n): pg.click(f'.pad[data-x="{x}"][data-y="{y}"]'); pg.wait_for_timeout(120)
    def im(sel): pg.mouse.move(5, 5); return Image.open(io.BytesIO(pg.locator(sel).screenshot())).convert("RGB")
    ev = lambda lua: pg.evaluate('s=>{const {lua,lauxlib,to_luastring}=fengari;if(lauxlib.luaL_dostring(fengari.L,to_luastring(s)))throw Error(fengari.to_jsstring(lua.lua_tostring(fengari.L,-1)))}', lua)
    def num(d, x, y, n, r=23):
        d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0)); d.ellipse((x - r, y - r, x + r, y + r), fill=Y); d.text((x, y), str(n), font=F(29), fill=(0, 0, 0), anchor="mm")
    def shot(name, rows, pads=(), tul=(), wait=1300, crop=None):
        """rows: (first, last, text, number), pads: (x, y, number), tul: (x, y, number) on the Tulip's 1024 x 600."""
        pg.wait_for_timeout(wait)
        a, t = im("#grid"), im("#screen")
        G = 250; W = G + a.width + 20; tw = W - 40; th = int(t.height * tw / t.width); top = th + 40
        c = Image.new("RGB", (W, top + a.height + 20), (24, 23, 22)); d = ImageDraw.Draw(c)
        c.paste(t.resize((tw, th), Image.LANCZOS), (20, 20)); c.paste(a, (G, top)); h = a.height / 8; w = a.width / 16
        for r0, r1, txt, n in rows:
            y0 = top + (r0 - 1) * h + 6; y1 = top + r1 * h - 8
            d.rectangle((G - 14, y0, G - 9, y1), fill=(235, 232, 225))
            lines = txt.split("\n"); y = (y0 + y1) / 2 - len(lines) * 13
            for l in lines: d.text((G - 24, y + 13), l, fill=(245, 243, 238), font=F(21), anchor="rm"); y += 26
            if n: num(d, 34, (y0 + y1) / 2, n)
        for x, y, n in pads: num(d, G + (x - .16) * w, top + (y - .84) * h, n, 19)
        for x, y, n in tul:
            if y == 480: num(d, 20 + (x + 72) * tw / 1024, 20 + 436 * th / 600, n, 18)     # a box: its top right corner
            else: num(d, 20 + x * tw / 1024, 20 + y * th / 600, n)
        c.save(os.path.join(OUT, name + ".png")); greek.greekify(os.path.join(OUT, name + ".png")); print(name, c.size)
    R7, R8 = (7, 7, "Tabs, tools,\nengine", None), (8, 8, "Tracks, pages,\narrows", None)
    start = lambda: (pg.click("#empty"), pg.wait_for_timeout(300), ev("set_bpm(112,true); SCALE, ROOT = 2, 0; draw()"))

    # Biblion
    ev("set_bpm(112,true); for _,n in ipairs{{0,14,4},{4,16,2},{6,18,2},{8,17,4},{12,16,2},{14,15,2}} do set_note(1,n[1],n[2],n[3],100) end draw()")
    shot("s01_biblion", [(1, 7, "Notes.\nHigh ones\non top, time\nfrom left\nto right", None), (8, 8, "Tracks, pages,\narrows", None)],
         [(1, 8, 1), (5, 5, 2), (12, 4, 3), (13, 8, 4), (15, 8, 5), (16, 8, 6)], [(780, 250, 7)])
    pad(9, 8); shot("s02_set", [(1, 1, "Scale", 1), (2, 3, "Root note", 2), (4, 4, "Zoom,\nlength", 3), (5, 5, "Octave,\ntempo", 4), (6, 6, "Copy, undo,\nbar, clear", 5), (7, 7, "Mutes,\nengine", 6), R8]); pad(9, 8)
    # editing a note, held with a finger
    def panels(name, shots_):
        pics = []
        for txt, r0, r1, do, marks in shots_:
            do(); pg.wait_for_timeout(500); a = im("#grid"); h = a.height / 8; w = a.width / 16
            c = a.crop((0, int((r0 - 1) * h), a.width, int(r1 * h))); d = ImageDraw.Draw(c)
            for x, y, n in marks: num(d, (x - .16) * w, (y - r0 + .2) * h, n, 19)
            pics.append((txt, c))
        W = pics[0][1].width + 40; H = sum(c.height + 78 for _, c in pics) + 10; o = Image.new("RGB", (W, H), (24, 23, 22)); d = ImageDraw.Draw(o); y = 10
        for txt, c in pics: d.text((22, y + 28), txt, fill=(245, 243, 238), font=F(30), anchor="lm"); o.paste(c, (20, y + 58)); y += c.height + 78
        o.save(os.path.join(OUT, name + ".png")); greek.greekify(os.path.join(OUT, name + ".png")); print(name, o.size)
    g = lambda *k: lambda: [ev("event_grid(%d,%d,%d)" % q) for q in k]
    start()
    panels("s03_edit", [("1  Tap a key: a note", 4, 7, g((3, 6, 1), (3, 6, 0)), [(3, 6, 1)]),
        ("2  Hold it, tap further right: longer", 4, 7, g((3, 6, 1), (7, 6, 1), (7, 6, 0)), [(3, 6, 1), (7, 6, 2)]),
        ("3  Hold it, tap the up arrow: louder", 1, 8, g((15, 8, 1), (15, 8, 1)), [(3, 6, 1), (15, 8, 2)]),
        ("4  Let go, then tap the note: it's gone", 4, 7, g((3, 6, 0), (3, 6, 1), (3, 6, 0)), [(3, 6, 1)])])
    # the keys every engine page shares
    start(); pad(10, 8); pad(5, 4)
    shot("s05_tools", [(1, 2, "What plays", None), (3, 6, "Settings of\nthe open tab", None), R7, R8],
         [(1, 7, 1), (9, 7, 2), (10, 7, 3), (11, 7, 4), (12, 7, 5), (13, 7, 6), (15, 7, 7), (15, 8, 8)])
    # Euclid: one step by hand, one step with its own settings
    ev("eu(1).p[2] = 4"); pad(3, 7)
    panels("s18_step", [("1  Tap an empty step: forced on (blinks)", 1, 2, lambda: pad(7, 1), [(7, 1, 1)]),
        ("2  Tap a step that plays: forced off", 1, 2, lambda: pad(5, 1), [(5, 1, 1)]),
        ("3  Hold step 13, set VELOCITY: only that step", 1, 3, g((13, 1, 1), (16, 3, 1), (16, 3, 0)), [(13, 1, 1), (16, 3, 2)]),
        ("4  Let go: it's pale, so it has its own setting", 1, 3, g((13, 1, 0)), [(13, 1, 1)])])
    start(); pad(10, 8); pad(5, 4); pad(2, 5)
    shot("s10_shape", [(1, 2, "Steps", None), (3, 3, "Steps", 1), (4, 4, "Pulses", 2), (5, 5, "Rotate", 3), (6, 6, "Division", 4), R7, R8], tul=[(40, 480, 1), (168, 480, 2), (296, 480, 3), (424, 480, 4), (552, 480, 5), (680, 480, 6)])
    ev("eu(1).p[2], eu(1).p[3] = 2, 0"); pad(2, 7); pad(4, 3); pad(5, 4); pad(3, 6)
    shot("s11_repeat", [(1, 2, "Steps", None), (3, 3, "Repeats", 1), (4, 4, "Time", 2), (5, 5, "Pace", 3), (6, 6, "Offset", 4), R7, R8], tul=[(40, 480, 1), (168, 480, 2), (296, 480, 3), (424, 480, 4)])
    ev("eu(1).p[2], eu(1).p[9], eu(1).p[12], eu(1).p[10] = 16, 0, 0, 6"); pad(3, 7); pad(13, 4); pad(1, 5); pad(8, 6)
    shot("s12_groove", [(1, 2, "Steps", None), (3, 3, "Velocity", 1), (4, 4, "Accent", 2), (5, 5, "Groove", 3), (6, 6, "Sustain", 4), R7, R8], tul=[(40, 480, 1), (168, 480, 2), (296, 480, 3), (424, 480, 4), (552, 480, 5), (680, 480, 6), (808, 480, 7)])
    ev("eu(1).p[2], eu(1).p[18] = 8, 0"); pad(4, 7); pad(3, 5); pad(5, 5)
    shot("s13_pitch", [(1, 2, "Steps", None), (3, 6, "The notes\nit may use.\nOne row =\none octave", 1), R7, R8], tul=[(330, 330, 1), (40, 480, 2), (168, 480, 3), (296, 480, 4), (424, 480, 5)])
    pad(5, 7); pad(11, 3); pad(10, 4); pad(15, 5); pad(1, 6)
    shot("s14_voice", [(1, 2, "Steps", None), (3, 3, "Voicing", 1), (4, 4, "Style", 2), (5, 5, "Range", 3), (6, 6, "Phrase", 4), R7, R8], tul=[(40, 480, 1), (168, 480, 2), (296, 480, 3), (424, 480, 4), (552, 480, 5)])
    ev("eu(1).p[33], eu(1).p[34], eu(1).p[35] = 0, 4, 0"); pad(6, 7); pad(3, 3); pad(13, 4)
    shot("s15_random", [(1, 2, "Steps", None), (3, 3, "Rate", 1), (4, 4, "Velocity", 2), (5, 5, "Sustain", 3), (6, 6, "Repeats", 4), R7, R8], tul=[(40, 480, 1), (168, 480, 2), (296, 480, 3), (424, 480, 4), (552, 480, 5), (680, 480, 6), (808, 480, 7), (936, 480, 8)])
    ev("eu(1).p[2], eu(1).p[41], eu(1).p[42] = 4, 0, 0"); pad(7, 7); pad(4, 4); pad(4, 3); pad(1, 7); pad(11, 4); pad(7, 7)
    shot("s16_cycles", [(1, 2, "Steps of\nthis cycle", None), (3, 3, "Pick a cycle", 2), (4, 4, "How many", 1), R7, R8])
    pad(4, 3); pad(8, 7); pad(1, 4); pad(2, 4); pad(1, 5, 3); pad(2, 5); pad(1, 3)
    shot("s17_pattern", [(1, 2, "Steps", None), (3, 3, "Load", 2), (4, 4, "Save", 1), (5, 5, "Add to\nthe chain", 3), (6, 6, "The chain", 4), R7, R8], [(16, 6, 5)])
    # Taxis
    start(); ev("pats, pat, chain = {}, nil, {}"); pad(7, 8)
    for x in (1, 5, 9, 13): pad(x, 7)
    pad(11, 8)
    ev("gtab.tax, glayer = 1, 1; draw()"); pad(13, 1); pad(3, 4); pad(4, 5)
    shot("s20_trigs", [(1, 2, "Biblion's\nsteps", 1), (3, 3, "Chance", 2), (4, 4, "Repeats", 3), (5, 5, "When", 4), (6, 6, "Velocity", 5), R7, R8], tul=[(552, 480, 6)])
    start(); pad(11, 8); pad(2, 7); pad(3, 1); pad(2, 4); pad(9, 5)
    shot("s21_chord", [(1, 1, "The chords", 1), (3, 3, "Root", 2), (4, 4, "Type", 3), (5, 5, "Inversion", 4), (6, 6, "Length", 5), R7, R8], tul=[(552, 480, 6), (680, 480, 7), (808, 480, 8), (936, 480, 9)])
    start(); pad(6, 8); pad(11, 8); pad(3, 7)
    for x in (1, 5, 9, 13): pad(x, 6)
    for x in (5, 13): pad(x, 5)
    for x in range(1, 17, 2): pad(x, 4)
    shot("s22_multi", [(1, 1, "Lane 6  F", None), (2, 2, "Lane 5  E", None), (3, 3, "Lane 4  D", None), (4, 4, "Lane 3  C", 3), (5, 5, "Lane 2  B", 2), (6, 6, "Lane 1  A", 1), R7, R8], tul=[(40, 480, 4), (168, 480, 5), (296, 480, 6), (424, 480, 7), (552, 480, 8), (808, 480, 9)])
    start(); pad(3, 8); pad(11, 8); pad(4, 7); pad(5, 3); pad(11, 7)
    shot("s23_stoch", [(1, 1, "The loop", 2), (3, 6, "How often\neach note\ncomes up", 1), R7, R8], [(11, 7, 3)], tul=[(40, 480, 4), (168, 480, 5), (296, 480, 6), (424, 480, 7), (552, 480, 8), (680, 480, 9)])
    start(); pad(4, 8); pad(11, 8); pad(5, 7)
    for x in (1, 4, 7, 11, 13): pad(x, 6)
    pad(2, 1); ev("math.randomseed(6)"); pad(11, 7)
    shot("s24_matrix", [(1, 1, "Pick a lane", 1), (2, 6, "Its 16\nvalues", 2), R7, R8], [(11, 7, 3)], tul=[(168, 480, 4), (296, 480, 5), (424, 480, 6), (552, 480, 7)])
    start(); ev("for _, d in ipairs{14,16,18} do set_note(1,0,d,16,100) end draw()"); pad(11, 8); ev("gtab.tax, glayer = 6, 1; draw()"); pad(2, 3); pad(2, 5)
    shot("s25_arp", [(1, 2, "Biblion's\nsteps", None), (3, 3, "Pattern", 1), (4, 4, "Speed", 2), (5, 5, "Octaves", 3), (6, 6, "Gate", 4), R7, R8])
    ev("gtab.tax, glayer = 7, 1; draw()"); pad(2, 3)
    shot("s26_lfo", [(1, 2, "Biblion's\nsteps", None), (3, 3, "Shape", 1), (4, 4, "Speed", 2), (5, 5, "Depth", 3), (6, 6, "CC number", 4), R7, R8], tul=[(552, 480, 5)])
    ev("gtab.tax, glayer = 8, 1; pats, pat, song = {}, nil, {}; draw()")
    for x in (1, 2, 3): pad(x, 4)
    for i, (a_, n) in enumerate(((1, 4), (2, 2), (1, 8), (3, 4))): pad(i + 1, 1); pad(a_, 5); pad(n, 6)
    pad(1, 2)
    shot("s27_song", [(1, 1, "Slots", 2), (2, 2, "Song on / off", 5), (3, 3, "Load", None), (4, 4, "Save", 1), (5, 5, "Slot's\npattern", 3), (6, 6, "Slot's bars", 4), R7, R8])
    # Response
    start(); pg.click("#duet"); pg.wait_for_timeout(2500)
    def hold(x, y, ms):
        bb = pg.locator(f'.pad[data-x="{x}"][data-y="{y}"]').bounding_box(); pg.mouse.move(bb["x"] + 20, bb["y"] + 20); pg.mouse.down(); pg.wait_for_timeout(ms); pg.mouse.up(); pg.wait_for_timeout(60)
    for x, y in ((1, 5), (3, 5), (5, 5), (4, 5), (3, 5)): hold(x, y, 260)
    pg.wait_for_function("()=>getComputedStyle(document.querySelector('.pad[data-x=\"2\"][data-y=\"1\"]')).backgroundColor.match(/\\d+/g)[0]>120", timeout=9000)
    shot("s30_response", [(1, 1, "Whose turn", 1), (2, 6, "Keyboard:\nplay here", 2), R7, R8], [(4, 7, 3), (5, 7, 4), (6, 7, 5)], tul=[(40, 480, 6), (168, 480, 7), (296, 480, 8), (424, 480, 9)])
    b.close()
