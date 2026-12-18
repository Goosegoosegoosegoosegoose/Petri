"""taxis_picture.py: the Tulip's Taxis screen, run against the real grid code
(with tulip_test.py's stand-in Tulip). Run from the repo root:
    python3 tools/taxis_picture.py [folder for screenshots]
"""
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
exec(src.replace('DIR = "grid/compact/"', 'DIR = "grid/"'))
T.bg_circle = lambda x, y, r, c, f=0: d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(c) if f else None, outline=rgb(c))
import petri_pages, petri_taxis as tax
gx = petri_pages.gx
wide = []                              # text that doesn't fit the screen
def text(s, x, y, c, f, w=None, h=None):
    n = fonts[f].getlength(s)
    if (w and n > w + 2) or (not w and x + n > 1024): wide.append((s, int(n), w))
    bg_str(s, x, y, c, f, w, h)
T.bg_str = text

petri.run(Screen())
L.execute('math.randomseed(5); local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
run(5)
def tab(i, part=1):
    if g.gtab.tax != i: press(i, 7)
    while g.glayer != part: press(i, 7)
for s, n in ((0, 14), (4, 16), (6, 18), (12, 16), (18, 15)): g.set_note(1, s, n, 2, 100)
g.tracks[1].len = 32
press(9, 8); run(1)
check(petri.S(103) == 4, "the Taxis key opens the Taxis screen")
check([i for i in range(32) if tax.on(gx, 24, i)] == [0, 4, 6, 12, 18], "the roll's steps arrive")
press(5, 1); press(4, 4); press(6, 5); run(1)
check(tax.on(gx, 29, 4) and gx[10] == 4 and gx[17] == 4, "trig settings arrive")
shot("tax1_trigs")
tab(2); press(3, 1); press(6, 4); press(8, 5); press(9, 5); press(2, 6); tab(2, 2); run(1); shot("tax2_chord")
check(gx[24] & 7 == 1 and gx[28] & 7 == 4, "chord roots arrive")
g.start(False); run(1); check(tax.now == g.tracks[1].rt.i - 1 == 0, "the playing chord"); g.stop()
press(6, 8); tab(3)
for x in (1, 5, 9, 13): press(x, 6)
for x in range(1, 17, 2): press(x, 4)
press(5, 5); press(13, 5); tab(3, 3); press(4, 1); press(5, 4); tab(3, 2); press(11, 3); run(1)
g.start(False); run(0.4); shot("tax3_multi"); g.stop()
check(gx[24] == 0x11 and gx[48 + 3] == 11, "lane steps and lengths arrive")
press(3, 8); tab(4); press(5, 3); press(11, 7); run(1)
g.start(False); run(1.5); shot("tax4_stoch"); tab(4, 2); run(1); tab(4, 3); run(.5); g.stop()
press(4, 8); tab(5)
for x in (1, 4, 7, 11): press(x, 6)
press(2, 1); press(11, 7); press(4, 1); press(11, 7); press(6, 1); press(11, 7); press(2, 1); tab(5, 2); press(9, 3); run(1.2)
g.start(False); run(0.5); shot("tax5_matrix"); g.stop()
for l in range(8):
    for s in range(16):
        v = gx.get(88 + s, 0) if l == 1 else gx.get(24 + l * 8 + s // 2, 0) >> (3 * (s & 1)) & 7
        if v != g.mx_val(g.tracks[4].tax, l + 1, s + 1): check(False, "matrix lane %d step %d" % (l + 1, s + 1))
press(1, 8); tab(6); run(.5); shot("tax6_off"); press(4, 3); press(2, 5); run(0.5); shot("ox6_arp")
tab(7); press(2, 3); run(0.5); shot("tax7_lfo")
tab(8); press(1, 4); press(2, 4); press(5, 4)
for i, (a, b) in enumerate(((1, 4), (2, 2), (1, 8), (5, 1))): press(i + 1, 1); press(a, 5); press(b, 6)
press(1, 2); run(1); g.start(False); run(0.5); shot("tax8_song"); g.stop()
run(0.5)
check([gx[24 + i] for i in range(5)] == [1, 2, 1, 5, 0] and gx[60] == 0, "song slots arrive")
for t in range(8):                     # every value of every setting fits
    for i in range(8):
        if tax.TABS[t][2][i]:
            lo, hi = tax.bar(t, i)
            for v in range(lo, hi + 1):
                s = tax.value(t, i, v); f = 18 if len(s) < 7 else 1
                if fonts[f].getlength(s) > 126: wide.append((s, "value"))
    tab(t + 1); run(0.8); petri.dirty.add("all"); draws[0] = 0; run(0.1)
    print("tab %d: full redraw %d drawing calls" % (t + 1, draws[0]))
tab(5); run(1); g.start(False); draws[0] = 0; run(1); print("one second of MATRIX playing: %d drawing calls" % draws[0]); g.stop()
press(14, 7); run(1); check(petri.S(103) == 0 and petri.S(119) >> 4 & 3 == 0, "ROLL key on the grid"); shot("eng0")
press(9, 8); run(1); tap(700, 50); run(1); check(g.tracks[g.cur].eng == "tax", "MAKE ACTIVE on the Tulip"); shot("eng1")
press(9, 8); run(1); check(petri.S(119) >> 4 & 3 == 2, "the Tulip knows the engine on the piano roll"); shot("eng2")
tap(300, 80); run(1); check(g.tracks[g.cur].eng is None, "tap for piano roll")
press(15, 8); run(1); shot("eng3"); press(15, 8); press(9, 8); run(1)
check(not wide, "text that's too wide: %s" % wide[:6])
press(9, 8); run(1); check(petri.S(103) == 0 and same(), "back to the piano roll")
E.count[0] = 7
tap(60, 40); run(1); check(petri.S(103) == 3, "TRACK box: EUC"); tap(60, 40); run(1); check(petri.S(103) == 4, "then Taxis")
tap(64 + 128, 110); run(1); check(g.gtab.tax == 2, "tapping a tab on the Tulip")
v0 = g.PAGES.tax.get(9)
E.count[0] += 4; run(1); check(g.PAGES.tax.get(9) == v0 + 2, "knob 1 = the chord's root")
check(worst[0] <= 19, "no more queued MIDI than before (%d)" % worst[0])
print("%d checks, %d failed; most MIDI queued: %d" % (checks, fails, worst[0]))
