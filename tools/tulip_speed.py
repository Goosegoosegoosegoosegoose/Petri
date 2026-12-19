"""tulip_speed.py: how long the Tulip's screens take to draw, and how long notes
wait while it draws. The Tulip's real speed isn't measured yet, so this guesses a
slow one: MS_CALL for every drawing call, MS_PIXEL for every pixel.
    python3 tools/tulip_speed.py
"""
MS_CALL, MS_PIXEL = 0.12, 0.0002
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
loop = """for e in [e for e in deferred if e[0] <= now[0]]:
            deferred.remove(e)
            e[1](e[2])"""
assert loop in src
exec(src.replace('DIR = "grid/compact/"', 'DIR = "grid/"').replace(loop, "step()"))
spent = [0.0]                          # milliseconds of drawing so far
def slow(name, area):
    f = getattr(T, name)
    def g(*a):
        spent[0] += MS_CALL + MS_PIXEL * area(*a)
        return f(*a)
    setattr(T, name, g)
slow("bg_rect", lambda x, y, w, h, c, f=0: w * h if f else 2 * (w + h))
slow("bg_str", lambda s, *a: len(s) * 60)
slow("bg_circle", lambda x, y, r, c, f=0: 3 * r * r if f else 7 * r)
slow("bg_roundrect", lambda x, y, w, h, *a: w * h)
T.ticks_ms = lambda: int(now[0] * 1000 + spent[0])
slices = []
def step():                            # one go of Python, then the time it took passes
    for e in [e for e in deferred if e[0] <= now[0]]:
        deferred.remove(e)
        a = spent[0]
        e[1](e[2])
        slices.append(spent[0] - a)
        now[0] += (spent[0] - a) / 1000
        spent[0] = a
go = run
import petri_draw as gfx
petri.run(Screen())
L.execute('local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
go(5)
def opened(name):
    go(1); petri.dirty.add("all"); a, t = len(slices), now[0]
    while len(slices) < a + 3 or gfx.jobs or petri.dirty: go(0.002)
    print("%-16s drawn in %3d ms, longest wait for a note %2d ms" % (name, (now[0] - t) * 1000, max(slices[a:])))
    check(max(slices[a:]) < 25, name + ": notes wait too long")
def playing(name):
    go(1); g.start(False); go(1); a = len(slices); go(4)
    print("%-16s playing: drawing %2d %% of the time, longest wait %2d ms" % (name, sum(slices[a:]) / 40, max(slices[a:])))
    check(sum(slices[a:]) / 40 < 60, name + ": can't keep up")
    g.stop()
for s in range(0, 16, 2): g.set_note(1, s, 14 + s % 5, 1, 100)
opened("Biblion"); playing("Biblion")
for key, names in ((14, "shape repeat groove pitch voice random cycles pattern"), (9, "trigs chord multi stoch matrix arp lfo song")):
    press(key, 8)
    k = "eu" if key == 14 else "tax"
    for i, n in enumerate(names.split()):
        if g.gtab[k] != i + 1: press(i + 1, 7)
        if key == 14 and i == 0: press(7, 4)
        if key == 9 and 0 < i < 5:
            press(16, 7)
            if i == 4: press(1, 6); press(5, 6)
        opened(n)
        if i < 5: playing(n)
    if key == 14: press(14, 7)
# Response: an answer sounding, then canon and counterpoint while you play
g.gen_open("rsp"); g.select_track(3); g.set_engine("rsp"); g.gen_open("rsp")
opened("response")
g.start(False); go(1)
def keys_played(n, gap):
    for i in range(n):
        x = 1 + (i * 3) % 7
        g.event_grid(x, 5, 1); go(gap * 0.7); g.event_grid(x, 5, 0); go(gap * 0.3)
for style, name in ((1, "answer"), (3, "canon"), (4, "counter")):
    g.tracks[3].rsp.p[1] = style; g.changed(); go(0.5)
    a, t = len(slices), now[0]
    keys_played(16, 0.15); go(1.5)
    ms = (now[0] - t) * 10
    print("%-16s you play: drawing %2d %% of the time, longest wait %2d ms" % (name, sum(slices[a:]) / ms, max(slices[a:])))
    check(sum(slices[a:]) / ms < 60 and max(slices[a:]) < 25, name + ": can't keep up")
g.stop()
print("%d checks, %d failed" % (checks, fails))
