"""parts_test.py: PARTS in p_conf.lua: the setup for the grid (Response off), and
every other mix of parts. From the repo root: python3 tools/parts_test.py [folder]
"""
import re, itertools
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
exec(src)
conf = open(DIR + "p_conf.lua").read()
def boot(parts=None):
    files["p_conf.lua"] = conf if parts is None else re.sub(
        r"(euclid|taxis|response|mixer)(\s*=\s*)(true|false)", lambda m: m[1] + m[2] + str(m[1] in parts).lower(), conf)
    L.execute('''ALL_PARTS = nil; PAGES, ENG, mix_note, gen_tick, resp_midi, resp_state, next_bar, gen_roll = nil
      MSG = {}; print = function(s) MSG[#MSG + 1] = tostring(s) end
      local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()''')
def msgs(): return [m for m in g.MSG.values() if "couldn't" in m or "no p_" in m]
scr = Screen(); petri.run(scr)

# as it comes: EUC and the mixer (Taxis too is more than the grid's memory holds)
boot(); run(5)
check(g.PAGES.eu and not g.PAGES.tax and not g.PAGES.rsp and g.mix_note, "as it comes: EUC, mixer, no Taxis, no Response")
# starts that don't last leave more out each time
def tried(n):
    files["petri_try.txt"] = str(n); boot(("euclid", "taxis", "mixer"))
    return bool(g.PAGES and g.PAGES.eu), bool(g.PAGES and g.PAGES.tax)
check(tried(0) == (True, True) and tried(1) == (True, False) and tried(2) == (False, False), "failed starts leave parts out")
check(files["petri_try.txt"] == "3", "and are counted"); run(5); check(files["petri_try.txt"] == "0", "a start that lasts clears the count")
boot(("euclid", "taxis", "mixer")); run(5)
check(not msgs(), "no complaints: %s" % msgs())
check(petri.linked, "linked")
press(9, 8); run(1); shot("parts_set"); press(13, 7); run(0.5)
check(g.tracks[1].eng is None and not petri.S(119) & 64, "key 13 on the SET page does nothing")
press(9, 8); run(0.5)
seen = []
for _ in range(4):
    g.event_midi(0xBF, 51, 9); run(0.4); seen.append(petri.S(103))
check(seen == [3, 4, 0, 3], "the page knob: EUC, Taxis, Biblion, EUC: %s" % seen)
press(11, 8); run(0.5); press(3, 7); press(1, 6); press(5, 6); run(0.5); shot("parts_taxis")
check(g.tracks[1].eng == "tax", "Taxis plays the track")
g.start(False); run(2); g.stop(); run(2)
g.tracks[2].eng = "eu"; g.ENG.eu.get(2); g.changed(); g.gen_save and g.gen_save()

# a song made with parts that are off now plays as Biblion
L.execute("""gen_unpack(3, '{eng="rsp",rsp={p={[1]=3}}}')""")
check(g.tracks[3].eng is None, "a track from an engine that's off is Biblion")

# every mix of parts starts, plays and talks to the Tulip
names = ("euclid", "taxis", "response", "mixer")
for k in range(5):
    for parts in itertools.combinations(names, k):
        boot(parts); run(3)
        has = ((g.PAGES and g.PAGES.eu), (g.PAGES and g.PAGES.tax), (g.PAGES and g.PAGES.rsp), g.mix_note)
        check(all(bool(h) == (n in parts) for h, n in zip(has, names)) and not msgs(), "%s: %s %s" % (parts, [bool(h) for h in has], msgs()))
        for x in range(1, 17): press(x, 8)
        if g.overview: press(1, 1)
        if g.playing: g.stop()
        g.start(False); run(1); g.stop(); run(0.3)
print("%d checks, %d failed" % (checks, fails))
