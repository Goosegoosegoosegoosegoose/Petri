"""touch_audit.py: taps everything that looks like a button on every page of the
Tulip's screen, and checks that each one does its job. Real grid code, real Tulip
code, stand-in Tulip. Run from the repo root:
    python3 tools/touch_audit.py [folder for screenshots]
"""
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
exec(src.replace('DIR = "grid/compact/"', 'DIR = "grid/"'))
T.bg_circle = lambda x, y, r, c, f=0: d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(c) if f else None, outline=rgb(c))
import petri_pages as P
petri.run(Screen()); run(4)
L.execute('dofile = nil; local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
run(4); check(petri.linked, "linked")

tally, broken = {}, []                 # page: [worked, all]
where = [""]
def result(name, ok, note=""):
    t = tally.setdefault(where[0], [0, 0]); t[1] += 1; t[0] += bool(ok)
    if not ok: broken.append("%s: %s%s" % (where[0], name, note and "  (%s)" % (note,)))
def lua(s): return L.eval(s)
def do(s): L.execute(s + " draw()"); run(0.5)
def want(name, xy, get, expect):
    """Tap there; afterwards get() has to be expect (or expect(before))."""
    was = get(); tap(*xy); run(0.35); now_ = get()
    e = expect(was) if callable(expect) else expect
    result(name, now_ == e, "was %s, is %s" % (was, now_))
box = lambda i, part: (i * 128 + (24 if part < 0 else 104 if part > 0 else 64), 570 if part == 0 else 490)
count = lambda: len(list(g.tracks[2].notes.items()))
EMPTY = "stop(); for t = 1, 8 do tracks[t].eng = nil; tracks[t].mute = false end; settings, overview, held = false, false, nil; gen_open(nil); "
def biblion(): do(EMPTY + "link_dirty = true;"); run(0.6)

# ------------------------------------------------------------ the top, on every page
def header(page, key):
    for i, (n, p) in enumerate((("BIBLION", None), ("EUCLID", "eu"), ("TAXIS", "tax"))):
        do("gen_open(%s); settings = %s; overview = %s;" % (key[0], key[1], key[2]))
        if key[0] == '"rsp"' and i == 2:       # Response shows there while it's open
            want("RESPONSE", (640 + i * 88 + 40, 24), lambda: bool(g.settings), True); continue
        lit = key[1] == key[2] == "false" and (key[0] == "nil" and i == 0 or key[0] == '"eu"' and i == 1 or key[0] == '"tax"' and i == 2)
        want(n, (640 + i * 88 + 40, 24), lambda: (g.gpage, bool(g.settings), bool(g.overview)), (p, bool(lit), False))
    do("gen_open(%s); settings = %s; overview = %s;" % key)
    want("TRACK box", (100, 46), lambda: petri.S(103), lambda was: 0 if was == 2 else 2)
    do("gen_open(%s); settings = %s; overview = %s;" % key)
    want("play", (822 if petri.S(103) < 3 else 876, 70), lambda: bool(g.playing), True)
    want("stop", (822 if petri.S(103) < 3 else 876, 70), lambda: bool(g.playing), False)

# ------------------------------------------------------------ Biblion, SET, TRACKS: the 8 boxes
do("for i = 1, 3 do pats[i] = nil end; for s = 0, 60, 4 do set_note(1, s, 14, 2, 100) end; tracks[1].len = 64; gen_open(nil);")
do("pat_store(1); pat_store(3);")
def boxes(name, setup):
    where[0] = name
    st = {0: lambda: g.BPM, 1: lambda: g.SCALE, 2: lambda: g.ROOT, 3: lambda: g.pat_sel, 4: lambda: g.cur,
          5: lambda: petri.S(103), 6: lambda: g.view_step, 7: lambda: g.view_deg}
    start = EMPTY + "set_bpm(120); SCALE, ROOT, zoom_i = 2, 5, 1; pat, pat_sel = 1, 1; select_track(2); tracks[2].len = 64; view_step, view_deg = 16, 14; "
    up = {0: 121, 1: 3, 2: 6, 3: 3, 4: 3, 5: None, 6: 32, 7: 15}
    down = {0: 119, 1: 1, 2: 4, 3: 1, 4: 1, 5: None, 6: 0, 7: 13}
    for i in range(8):
        n = petri.KNOBS[i][0]
        for part, to in ((1, up[i]), (-1, down[i])):
            do(start + setup)
            if i == 3 and part < 0: do("pat_sel = 3;")
            if i == 5:
                if name != "Biblion":  # any step leaves SET and TRACKS
                    want(n + " " + "- +"[part + 1], box(i, part), st[i], 3 if part > 0 else 0)
                else:
                    if part > 0: want(n + " +", box(i, part), st[i], 3)
                    else: want(n + " - says it's the first page", box(i, part), lambda: petri.pop is not None and petri.pop[0] == "PAGE", True)
            else: want(n + " " + "- +"[part + 1], box(i, part), st[i], to)
    do(start + setup); petri.tulip.ticks_ms()
    b = g.BPM
    for _ in range(4): tap(*box(0, 0)); run(0.2)           # 0.4 s apart = 150 bpm
    run(0.3); result("tap tempo", 140 <= g.BPM <= 160, g.BPM)
    do(start + setup + "undo_st = {}; redo_st = {}; tracks[2].notes = {}; set_note(2, 0, 14, 1, 100); snapshot = nil;")
    do("push_undo(2); set_note(2, 20, 16, 1, 100);")

    want("undo", box(1, 0), count, 1); want("redo", box(2, 0), count, 2)
    do(start + setup + "pat, pat_sel = 1, 3;"); want("play it", box(3, 0), lambda: g.pat, 3)
    do(start + setup); want("mute", box(4, 0), lambda: bool(g.tracks[2].mute), True); want("unmute", box(4, 0), lambda: bool(g.tracks[2].mute), False)
    do(start + setup); want("SET page", box(5, 0), lambda: bool(g.settings), lambda was: not was)
    do(start + setup + "bar_buf = nil; view_step = 0;"); want("copy bar", box(6, 0), lambda: g.bar_buf is not None, True)
    do("view_step = 32;"); want("paste bar", box(7, 0), lambda: g.get_note(2, 32, 14) is not None, True)
boxes("Biblion", ""); boxes("SET", "settings = true;"); boxes("TRACKS", "overview = true;")

where[0] = "Biblion"
header("Biblion", ("nil", "false", "false"))
do(EMPTY + "select_track(1); set_engine('eu'); gen_open(nil);")
want("'Euclid plays. Tap for Biblion'", (370, 80), lambda: g.tracks[1].eng, None)
do("select_track(1); tracks[1].len = 64; view_step, view_deg = 0, 14; link_dirty = true;"); run(1)
for s in (2, 20, 40, 63):
    want("tap the notes, bar %d" % (s // 16 + 1), (petri.RX + s * 14 + 5, petri.RY + 150), lambda: g.view_step, s // 16 * 16)
want("tap the notes, higher", (petri.RX + 5, petri.RY + 20), lambda: g.view_deg > 14, True)
want("tap the notes, lower", (petri.RX + 5, petri.RY + 280), lambda: g.view_deg < 20, True)

# ------------------------------------------------------------ SET: every key on the map
where[0] = "SET"
header("SET", ("nil", "true", "false"))
def k(x, y): return 4 + (x - 1) * 64 + 30, petri.RY + (y - 1) * 42 + 19
S0 = EMPTY + "select_track(2); tracks[2].len, tracks[2].eng = 64, nil; set_bpm(120); SCALE, ROOT, zoom_i = 2, 5, 1; view_step, view_deg = 0, 14; settings = true; "
for i in range(6):
    do(S0 + ("SCALE = 1;" if i == 1 else "")); want("scale " + petri.SHORT[i], k(i + 1, 1), lambda: g.SCALE, i + 1)
for x, y, n in ((1, 2, 1), (2, 2, 3), (4, 2, 6), (5, 2, 8), (6, 2, 10), (1, 3, 0), (2, 3, 2), (3, 3, 4), (4, 3, 5), (5, 3, 7), (6, 3, 9), (7, 3, 11)):
    do(S0 + ("ROOT = 0;" if n == 5 else "")); want("root " + petri.NOTE_NAMES[n], k(x, y), lambda: g.ROOT, n)
for i in range(3): do(S0 + ("zoom_i = 2;" if i == 0 else "")); want("zoom x%d" % petri.ZOOMS[i], k(i + 1, 4), lambda: g.zoom_i, i + 1)
for i in range(8): do(S0 + ("tracks[2].len = 16;" if i == 3 else "")); want("length %d" % (i * 16 + 16), k(i + 6, 4), lambda: g.tracks[2].len, i * 16 + 16)
do(S0); want("oct -", k(1, 5), lambda: g.view_deg, 7); do(S0); want("oct +", k(2, 5), lambda: g.view_deg, 21)
for x, v in ((5, -5), (6, -1), (7, 1), (8, 5)): do(S0); want("tempo %+d" % v, k(x, 5), lambda: g.BPM, 120 + v)
do(S0)
for _ in range(4): tap(*k(10, 5)); run(0.2)
run(0.3); result("TAP", 140 <= g.BPM <= 160, g.BPM)
do(S0 + "clip_buf = nil; tracks[2].notes = {}; set_note(2, 0, 14, 1, 100);")
want("copy clip", k(1, 6), lambda: g.clip_buf is not None, True)
do("select_track(3); tracks[3].notes = {};"); want("paste clip", k(2, 6), lambda: g.get_note(3, 0, 14) is not None, True)
do(S0); want("double", k(3, 6), lambda: g.tracks[2].len, 128)
want("undo", k(6, 6), lambda: g.tracks[2].len, 64); want("redo", k(7, 6), lambda: g.tracks[2].len, 128)
do(S0 + "bar_buf = nil;"); want("copy bar", k(10, 6), lambda: g.bar_buf is not None, True)
do("view_step = 16;"); want("paste bar", k(11, 6), lambda: g.get_note(2, 16, 14) is not None, True)
do(S0); want("clear, once: nothing yet", k(16, 6), count, lambda was: was); want("clear, twice", k(16, 6), count, 0)
for t in range(1, 9): do(S0); want("mute %d" % t, k(t, 7), lambda: bool(g.tracks[t].mute), True); want("unmute %d" % t, k(t, 7), lambda: bool(g.tracks[t].mute), False)
for x, e in ((13, "rsp"), (15, "eu"), (16, "tax"), (14, None)):
    do(S0 + ("set_engine('eu'); settings = true;" if x == 14 else "")); want("engine " + str(e), k(x, 7), lambda: g.tracks[2].eng, e)

# ------------------------------------------------------------ TRACKS: a row per track
where[0] = "TRACKS"
header("TRACKS", ("nil", "false", "true"))
for i in range(8):
    for x in (40, 200):
        do(EMPTY + "for t = 1, 8 do tracks[t].eng = nil end; select_track(%d); overview = true;" % (1 if i < 7 else 2))
        want("track %d, %s" % (8 - i, "number" if x == 40 else "name"), (x, petri.RY + i * 38 + 16), lambda: (g.cur, bool(g.overview)), (8 - i, False))

# ------------------------------------------------------------ the engine pages: tabs and boxes
def engine_page(name, p, mod):
    where[0] = name
    header(name, ('"%s"' % p, "false", "false"))
    do(EMPTY + "select_track(1); set_engine(nil); tracks[1].len = 64; gen_open('%s');" % p)
    want("MAKE ACTIVE", (740, 62), lambda: g.tracks[1].eng, p)
    for t in range(8):
        where[0] = "%s, %s" % (name, mod.TABS[t][0] or "tab %d" % (t + 1))
        if not mod.TABS[t][0]: continue
        isn = lua("PAGES.%s.tabs[%d] ~= nil" % (p, t + 1))
        if isn:
            for y, n in ((112, "tab at the top"), (570, "tab at the bottom")):
                do("gtab.%s = %d; glayer = 1; gen_state_reset();" % (p, t % 8 + 2 if t < 7 and lua("PAGES.%s.tabs[%d] ~= nil" % (p, t % 8 + 2)) else 1))
                want(n, (t * 128 + 64, y), lambda: g.gtab[p], t + 1)
            parts = lua("#PAGES.%s.tabs[%d]" % (p, t + 1))
            if parts > 1: want("tab again: its other half", (t * 128 + 64, 570), lambda: g.glayer, 2)
        do("gtab.%s = %d; glayer = 1; slot = 1; gen_state_reset();" % (p, t + 1) if isn else "gtab.%s = 1;" % p)
        for i in range(8):
            if not mod.TABS[t][2][i]:
                was = (repr(sorted(P.gx.items())), g.gpage); tap(i * 128 + 90, 490); run(0.3)
                if isn: result("empty place %d stays quiet" % (i + 1), was == (repr(sorted(P.gx.items())), g.gpage) and img.getpixel((i * 128 + 4, 492)) != rgb(255))
                continue
            get = lambda: lua("PAGES.%s.get(%d)" % (p, t * 8 + i + 1)) if t * 8 + i + 1 not in ((27, 28) if p == "eu" else ()) else (g.SCALE if i == 2 else g.ROOT)
            lo, hi = mod.bar(t, i)
            run(0.1); v0 = get()
            if v0 == hi: tap(i * 128 + 24, 490); run(0.3); v0 = get()
            tap(i * 128 + 104, 490); run(0.3); v1 = get()
            tap(i * 128 + 24, 490); run(0.3); v2 = get()
            result(mod.TABS[t][2][i] + " +", v1 == v0 + 1, "%s to %s" % (v0, v1)); result(mod.TABS[t][2][i] + " -", v2 == v1 - 1, "%s to %s" % (v1, v2))
import petri_euclid, petri_taxis, petri_response
do("tracks[1].eu, tracks[1].tax, tracks[1].rsp = nil, nil, nil; SCALE, ROOT = 2, 5; song[1] = {1, 4};")
engine_page("EUC", "eu", petri_euclid)

# ------------------------------------------------------------ EUC: steps, notes, cycles, patterns
E0 = EMPTY + "select_track(1); SCALE, ROOT = 2, 0; tracks[1].eu = nil; gtab.eu, glayer = 1, 1; gen_open('eu'); gen_state_reset(); "
def ov(s): return lua("eu(1).ov[%d]" % s)
for n, rows in ((16, 1), (64, 4)):
    where[0] = "EUC, steps"
    do(E0 + "gen_set(1, %d);" % n); run(1)
    h = 108 // max(2, rows)
    for s in sorted({0, 1, 4, 15, n - 17 if n > 16 else 7, n - 1, n // 2}):
        want("step %d of %d" % (s + 1, n), (290 + s % 16 * 45 + 20, 140 + s // 16 * h + h // 2), lambda: ov(s) is not None, True)
        want("step %d again" % (s + 1), (290 + s % 16 * 45 + 20, 140 + s // 16 * h + h // 2), lambda: ov(s) is not None, False)
do(E0); run(1)
for s in range(0, 16, 3):
    a = 6.2831853 * s / 16 - 1.5707963
    want("step %d in the circle" % (s + 1), (int(138 + 112 * math.cos(a)), int(270 + 112 * math.sin(a))), lambda: ov(s) is not None, True)
where[0] = "EUC, PITCH"
for part in (1, 2):
    do(E0 + "gtab.eu, glayer = 4, %d;" % part); run(1)
    for r in range(4):
        for i in (0, 2, 6):
            key = lambda: lua("eu(1).pool[%d << 4 | %d] ~= nil" % (P.gx[14] + 3 - r, i))
            want("note %d, row %d, half %d" % (i + 1, r + 1, part), (290 + i * 45 + 20, 262 + r * 35 + 17), key, lambda was: not was)
where[0] = "EUC, CYCLES"
do(E0 + "gtab.eu = 7; gen_set(49, 4);"); run(1)
for c in (1, 3, 4): want("cycle %d" % c, (290 + (c - 1) * 45 + 20, 282), lambda: P.gx.get(11), c)
want("cycle 4 again: all", (290 + 3 * 45 + 20, 282), lambda: P.gx.get(11), 0)
where[0] = "EUC, PATTERN"
do(E0 + "gtab.eu = 8; pats = {}; pat_store(2); pat_store(5); pat = 2;"); run(1)
want("load pattern 5", (290 + 4 * 45 + 20, 282), lambda: g.pat, 5); want("save into an empty one", (290 + 8 * 45 + 20, 282), lambda: lua("pats[9] ~= nil"), True)

# ------------------------------------------------------------ Taxis
do("pats = {}; pat_store(1); pat_store(2); song = {}; song[1] = {1, 4}; tracks[1].tax = nil;")
engine_page("Taxis", "tax", petri_taxis)
X0 = EMPTY + "select_track(1); SCALE, ROOT = 2, 0; tracks[1].tax = nil; tracks[1].len = 64; glayer = 1; gen_open('tax'); gen_state_reset(); "
where[0] = "Taxis, TRIGS"
for part in (1, 2):
    do(X0 + "gtab.tax, glayer = 1, %d;" % part); run(0.8)
    for s in (3, 15, 16, 31): want("step %d, half %d" % (s + 1, part), (s % 16 * 64 + 30, 140 + s // 16 * 76 + 36), lambda: P.gx.get(10), s)
where[0] = "Taxis, CHORD"
for part in (1, 2):
    do(X0 + "gtab.tax, glayer = 2, %d;" % part); run(0.8)
    for c in (2, 8, 9, 16, 1): want("chord %d, half %d" % (c, part), ((c - 1) % 8 * 128 + 60, 140 + (c - 1) // 8 * 116 + 50), lambda: P.gx.get(10), c)
where[0] = "Taxis, MULTI"
for part in (1, 2, 3):
    do(X0 + "gtab.tax, glayer = 3, %d;" % part); run(0.8)
    for l, s in ((1, 0), (1, 15), (3, 7), (6, 4), (7, 2), (8, 9)):
        y = 140 + (8 - l) * 30 + 14
        want("lane %d step %d, part %d" % (l, s + 1, part), (128 + s * 56 + 26, y), lambda: lua("(tracks[1].tax or {lb = {}}).lb[%d] or 0" % l) >> s & 1, 1)
        want("and off again", (128 + s * 56 + 26, y), lambda: lua("(tracks[1].tax or {lb = {}}).lb[%d] or 0" % l) >> s & 1, 0)
        result("the same part stays open", g.glayer == part, g.glayer)
    for l in (2, 8): want("lane name %d, part %d" % (l, part), (60, 140 + (8 - l) * 30 + 14), lambda: P.gx.get(10), l)
where[0] = "Taxis, STOCH"
for part in (1, 2, 3):
    do(X0 + "gtab.tax, glayer = 4, %d; tax(1).w = {};" % part); run(0.8)
    for i, j in ((0, 3), (2, 0), (6, 2)):
        w = lambda: lua("tracks[1].tax.w[%d]" % (i + 1))
        want("note %d, %d of 4, part %d" % (i + 1, j + 1, part), (8 + i * 54 + 25, 140 + 150 - j * 46 + 20), w, j + 1)
        want("the same again: never", (8 + i * 54 + 25, 140 + 150 - j * 46 + 20), w, 0)
where[0] = "Taxis, MATRIX"
for part in (1, 2):
    do(X0 + "gtab.tax, glayer = 5, %d; tax(1).mv = {};" % part); run(0.8)
    for l in (3, 8, 1): want("lane %s, half %d" % (petri_taxis.LANES[l - 1], part), (60, 140 + (l - 1) * 30 + 14), lambda: P.gx.get(10), l)
    for l, s in ((1, 3), (2, 0), (2, 7), (4, 5), (5, 15), (8, 2)):
        lo, hi = petri_taxis.LOW[l - 1], petri_taxis.HIGH[l - 1]
        v = lambda: lua("mx_val(tracks[1].tax, %d, %d)" % (l, s + 1))
        seen = [v()]
        for _ in range(hi - lo + 1): tap(128 + s * 56 + 26, 140 + (l - 1) * 30 + 14); run(0.35); seen.append(v())
        result("%s step %d goes up one at a time and around" % (petri_taxis.LANES[l - 1], s + 1),
               all(b == (a + 1 if a < hi else lo) for a, b in zip(seen, seen[1:])), seen)
where[0] = "Taxis, SONG"
do(X0 + "gtab.tax = 8; pats = {}; pat_store(1); pat_store(2); pat = 1; song = {}; song_on = false;"); run(0.8)
for s in (2, 16, 1): want("slot %d" % s, ((s - 1) * 64 + 30, 170), lambda: P.gx.get(10), s)
want("load pattern 2", (64 + 30, 310), lambda: g.pat, 2); want("save into an empty one", (9 * 64 + 30, 310), lambda: lua("pats[10] ~= nil"), True)
want("song on", (200, 250), lambda: P.gx.get(59), 1); want("song off", (200, 250), lambda: P.gx.get(59), 0)

# ------------------------------------------------------------ Response
do(EMPTY + "select_track(1); tracks[1].rsp = nil;")
engine_page("Response", "rsp", petri_response)
where[0] = "Response"
for i, n in ((3, "NOW"), (4, "AGAIN"), (5, "HUSH")):
    do("gtab.rsp, glayer = 1, 1;"); heard = []; tool = petri_response.take; petri_response.take = lambda a, b: (heard.append((a, b)), tool(a, b))
    tap(i * 128 + 64, 570); run(0.3); petri_response.take = tool
    result(n, (25, i - 2) in heard, heard)

# ------------------------------------------------------------ the places in between do nothing
where[0] = "nothing there"
for name, setup, spots in (("Biblion", EMPTY, ((1010, 250), (600, 60), (500, 420))), ("TRACKS", EMPTY + "overview = true;", ((700, 300), (900, 200))),
                           ("SET", EMPTY + "settings = true;", (k(3, 2), k(12, 3), k(4, 4), k(14, 5), k(13, 6))),
                           ("EUC", E0, ((138, 270), (600, 400))), ("Taxis", X0 + "gtab.tax = 6;", ((500, 250), (500, 390)))):
    for xy in spots:
        do(setup); run(0.3)
        look = lambda: (g.BPM, g.SCALE, g.ROOT, g.cur, g.view_step, g.view_deg, g.settings, g.overview, g.gpage, g.zoom_i, g.playing, repr(sorted(P.gx.items())))
        want("%s at %d, %d" % (name, *xy), xy, look, lambda was: was)

# ------------------------------------------------------------ a grid that still has the older p_link.lua
where[0] = "older grid files"
shot("audit_end"); real = midi_in
def midi_in(m, port): real((0xBF, 50, 1) if tuple(m) == (0xBF, 50, 3) else m, port)
do(EMPTY + "settings = true; SCALE = 2;"); run(3); petri.pop = None
want("a key on the SET map says what's missing", k(3, 1), lambda: petri.pop is not None and "p_link" in petri.pop[1], True); result("and changes nothing", g.SCALE == 2)
do(EMPTY); want("the TRACK box still changes the page", (100, 46), lambda: petri.S(103), 3)
do(EMPTY); want("the boxes still work", box(0, 1), lambda: g.BPM, lambda was: was + 1)

for page, (ok, n) in tally.items(): print("%-18s %3d of %3d" % (page, ok, n))
for b in broken: print("FAIL:", b)
ok = sum([t[0] for t in tally.values()]); n = sum([t[1] for t in tally.values()])
print("%d checks, %d failed" % (n, n - ok))
