"""euclid_picture.py: the Tulip's EUC screen, run against the real grid code
(with tulip_test.py's stand-in Tulip). Run from the repo root:
    python3 tools/euclid_picture.py [folder for screenshots]
"""
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
exec(src.replace('DIR = "grid/compact/"', 'DIR = "grid/"'))
def bg_circle(x, y, r, c, f=0):
    draws[0] += 1
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(c) if f else None, outline=rgb(c))
T.bg_circle = bg_circle
import petri_pages, petri_euclid as eu

scr = Screen()
petri.run(scr)
L.execute('local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
run(5)
def down(x, y): g.event_grid(x, y, 1)
def up(x, y): g.event_grid(x, y, 0)
def tab(i):
    if g.gtab.eu != i: press(i, 7)
def plays(): return [s for s in range(64) if eu.bit(petri_pages.gx, 24, s)]

tap(768, 24); run(1)
check(petri.S(103) == 3 and g.gpage == "eu", "tapping EUCLID opens the EUC page")
check(plays() == [0, 4, 8, 12], "the pulses arrive")
press(7, 4); run(0.5); check(len(plays()) == 7, "a fader on the grid shows up")
press(2, 1); press(1, 1); down(6, 1); press(3, 7); press(15, 3); up(6, 1); tab(1); run(1)
gx = petri_pages.gx
check(eu.bit(gx, 34, 1) and eu.bit(gx, 34, 0) and eu.bit(gx, 44, 5), "forced and locked steps")
press(1, 7) if g.glayer == 2 else None
press(7, 4); run(0.5); shot("eu1_shape")
for _ in range(4): tap(100, 480)
run(0.3); check(g.eu(1).p[1] == 20, "box 1 = steps")
for _ in range(4): tap(10, 480)
tap(128 + 64, 570); run(0.3); check(g.gtab.eu == 2, "box 2 pushed = tab 2")
press(4, 3); press(12, 5); run(0.5); shot("eu2_repeat")
tab(3); down(5, 1); press(1, 4); run(0.5); shot("eu3_groove_held"); up(5, 1)
tab(4); press(3, 5); press(5, 5); press(1, 6); run(0.5); shot("eu4_pool")
press(4, 7); press(10, 3); run(0.5); shot("eu4b_pitch")
tab(5); press(10, 4); press(5, 7); press(3, 3); run(0.5); shot("eu5_voice")
tab(6); press(12, 4); run(0.5); shot("eu6_random")
tab(7); press(4, 4); press(2, 3); tab(1); press(11, 4); tab(7); run(0.5)
g.start(False); run(0.7); shot("eu7_cycles")
check(petri_pages.gx[12] == 1 and petri_pages.gx[11] == 2, "editing cycle 2 while 1 plays")
press(2, 3); run(0.3)
check(0 <= eu.now < 16 and abs(eu.now - g.tracks[1].rt.idx) <= 1, "the playhead follows")
draws[0] = 0; run(1); print("one second of playing: %d drawing calls" % draws[0])
g.stop(); run(0.5); check(eu.now == -1, "and goes away on stop")
tab(8); press(1, 4); press(3, 4); press(5, 4); press(3, 3)
for i in (1, 3, 1, 5): press(i, 5)
g.start(False); run(0.2); press(5, 3); g.chain = L.eval("{1,3,1,5}"); run(0.3); shot("eu8_pattern"); g.stop()
tab(1); press(16, 3); press(16, 3); press(15, 3); press(15, 3); press(15, 3); press(15, 3); press(15, 4); press(15, 4); run(1); shot("eu1_63steps")
press(6, 8)
if g.gpage != "eu": press(10, 8)
tab(4); press(3, 5); run(1); shot("eu4_kit")
press(1, 8); g.SCALE = 6; g.changed(); tab(4); run(1); shot("eu4_chromatic")
petri.dirty.add("all"); draws[0] = 0; run(0.04); print("full redraw: %d drawing calls" % draws[0])
tap(60, 40); run(1); check(petri.S(103) == 2, "the TRACK box: all tracks"); tap(60, 40); run(1)
if g.gpage: g.gen_open(None); run(1)
check(petri.S(103) == 0 and same(), "back to Biblion with the right clip")
shot("roll")
# text that doesn't fit its box
for t in range(8):
    for i in range(8):
        name = eu.TABS[t][2][i]
        if name:
            lo, hi = eu.bar(t, i)
            for v in range(lo, hi + 1):
                s = eu.value(t, i, v)
                w = fonts[18 if len(s) < 7 else 1].getlength(s)
                check(w <= 122, "%s %s is too wide" % (name, s))
print("%d checks, %d failed" % (checks, fails))
