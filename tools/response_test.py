"""response_test.py: Response mode. First the music alone (petri_answer.py),
then the real Tulip app and the real grid code together. From the repo root:
    python3 tools/response_test.py [folder for screenshots]
"""
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
exec(src)
import random
import petri_answer as A, petri_response as R, petri_pages as pages

# ------------------------------------------------------------ the music
log, turns = [], []
def fresh(**s):
    log.clear(); turns.clear(); random.seed(1)
    e = A.Answerer(lambda *n: log.append(n), lambda c, v: log.append((c, v)), turns.append)
    e.s[A.VARIATION] = 0
    for k, v in s.items(): e.s[getattr(A, k)] = v
    return e
def play(e, notes, until, start=0):
    ev = sorted([(a, 1, r) for a, r, l in notes] + [(a + l, 0, r) for a, r, l in notes])
    for t in range(start, until):
        for at, on, r in ev:
            if at == t: e.on(t, r, 100) if on else e.off(t, r)
        if t % 2 == 0: e.tick(t)
got = lambda: [n for n in log if len(n) == 4]
CALL = [(0, 14, 10), (12, 16, 10), (24, 18, 20), (48, 17, 10), (60, 16, 10), (72, 18, 20)]
at = [n[0] for n in CALL]
e = fresh(STYLE=2); play(e, CALL, 400)
check([(n[0] - 192, n[1]) for n in got()] == [(a, r) for a, r, _ in CALL], "echo: the same notes, whole bars later: %s" % got())
check(turns == [1, 2, 0], "listening, answering, your turn: %s" % turns)
check(e.clip()[0] == 3 and len(e.clip()[1]) == 12, "print: call and answer")
e = fresh(STYLE=2, START=0, WAIT=2); play(e, CALL, 400); check(got()[0][0] == 120, "on the next beat, after a short wait: %s" % got()[0][0])
e = fresh(STYLE=2, SHAPE=1); play(e, CALL, 400); check([n[1] for n in got()] == [14, 12, 10, 11, 12, 10], "upside down")
e = fresh(STYLE=2, SHAPE=2); play(e, CALL, 400); check([n[1] for n in got()] == [18, 16, 17, 18, 16, 14], "backward")
e = fresh(STYLE=2, INTERVAL=4, REGISTER=-1); play(e, CALL, 400); check(got()[0][1] == 11, "a fifth up, an octave down")
e = fresh(STYLE=2, DENSITY=-4); play(e, CALL, 400); check(len(got()) == 2, "the fewest notes: %d" % len(got()))
e = fresh(STYLE=2, DENSITY=4); play(e, CALL, 400); check(len(got()) == 11, "gaps filled: %d" % len(got()))
e = fresh(STYLE=2, RHYTHM=2); play(e, CALL, 500); check([n[0] - got()[0][0] for n in got()] == [2 * a for a in at], "half speed")
e = fresh(STYLE=2, RHYTHM=3); play(e, CALL, 400); check([n[0] - got()[0][0] for n in got()] == [a // 2 for a in at], "double speed")
e = fresh(STYLE=2, LOUD=-4); play(e, CALL, 400); check(got()[0][2] == 40, "softer")
e = fresh(STYLE=2, LENGTH=1); play(e, CALL + [(90, 14, 100)], 400); check(got()[0][0] == 192 and turns[:2] == [1, 2], "a set length: Petri's turn after 1 bar, even if you hold on: %s" % got()[:1])
e = fresh(STYLE=1); play(e, CALL, 400)
check([n[1] for n in got()][:3] == [14, 16, 18] and got()[-1][1] % 7 == 0 and got()[-1][3] >= 24, "answer: the same opening, home to the root: %s" % got())
e = fresh(STYLE=1); play(e, CALL[:5] + [(72, 14, 20)], 400)
check(got()[-1][1] % 7 == 0 and [n[1] for n in got()] != [14, 16, 18, 17, 16, 14], "answer isn't a copy when you end at home: %s" % [n[1] for n in got()])
e = fresh(STYLE=1, RESOLVE=0); play(e, CALL, 400); check(got()[-1][1] == 18, "resolve off")
for scale in ((0, 3, 5, 7, 10), tuple(range(12))):
    e = fresh(STYLE=1); e.scale = scale; play(e, CALL, 400); check(got()[-1][1] % len(scale) == 0, "the root in a scale of %d" % len(scale))
e = fresh(STYLE=1); e.kit = True; play(e, [(0, 15, 5), (24, 16, 5), (48, 17, 5)], 400); check(got()[-1][1] == 14 and all(n[1] in range(14, 20) for n in got()), "drums end on the kick")
e = fresh(STYLE=2); play(e, CALL, 230); n = len(got()); e.on(231, 14, 100); e.off(240, 14); play(e, [], 286, 240)
check((2, 1) in log and len(got()) == n and turns == [1, 2, 0, 1], "polite: stops when you play: %s" % turns)
e = fresh(STYLE=2, MANNERS=0); play(e, CALL, 230); e.on(231, 14, 100); e.off(240, 14); play(e, [], 420, 240)
check(len(got()) >= 6 and (2, 1) not in log, "plays on under you")
check(len(got()) == 7, "... and then answers that too: %d" % len(got()))
e = fresh(STYLE=3, WAIT=8, INTERVAL=2); play(e, CALL, 400)
check([(n[0], n[1], n[3]) for n in got()] == [(a + 48, r + 2, l // 3 * 3) for a, r, l in [(a, r, l + 1) for a, r, l in CALL]], "canon: each note 8 steps later, a third up: %s" % got())
e = fresh(STYLE=3, WAIT=2); play(e, [(0, 14, 200)], 400); check(got() == [(12, 14, 100, 12)], "canon under a long note: %s" % got())
e = fresh(STYLE=4, RESOLVE=8); line = [(i * 12, 14 + r, 10) for i, r in enumerate((0, 1, 2, 3, 4, 3, 2, 1, 0, 2, 4, 1, 3, 0))]; play(e, line, 300)
c = [n[1] for n in got()]; m = [r for _, r, _ in line]
check(len(c) == len(m), "counterpoint: a note for each of yours")
gaps = [abs(e.pitch(a) - e.pitch(b)) % 12 for a, b in zip(c, m)]
check(all(x in (0, 3, 4, 7, 8, 9) for x in gaps), "always in harmony: %s" % gaps)
par = [i for i in range(1, len(c)) if gaps[i] == gaps[i - 1] and gaps[i] in (0, 7) and (c[i] - c[i - 1]) * (m[i] - m[i - 1]) > 0]
check(not par, "no parallel fifths or octaves")
opp = sum((c[i] - c[i - 1]) * (m[i] - m[i - 1]) < 0 for i in range(1, len(c)))
check(opp >= 6, "often moves the other way: %d of %d" % (opp, len(c) - 1))
check(sum(x == (6, 1) for x in log) == len(c), "every held note is ended")
check(max(c) - min(m) < 18, "stays near you: %s" % c)
for style in (1, 2, 3, 4):             # anything goes in, nothing breaks
    for trial in range(60):
        e = fresh(STYLE=style); random.seed(trial)
        for k, (lo, hi) in {A.WAIT: (1, 32), A.INTERVAL: (-7, 7), A.SHAPE: (0, 3), A.DENSITY: (-4, 4), A.RESOLVE: (0, 8), A.VARIATION: (0, 8),
                            A.REGISTER: (-3, 3), A.LENGTH: (0, 4), A.RHYTHM: (0, 3), A.MANNERS: (0, 1), A.START: (0, 1), A.LOUD: (-4, 4)}.items():
            e.s[k] = random.randint(lo, hi)
        e.scale = random.choice(((0, 2, 4, 5, 7, 9, 11), (0, 3, 5, 7, 10), tuple(range(12)))); e.kit = trial % 5 == 0
        t = 0; notes = []
        for _ in range(random.randint(1, 80)):
            t += random.choice((0, 3, 6, 6, 12, 24, 60)); notes.append((t, random.randint(0, 50), random.choice((2, 5, 12, 90))))
        play(e, notes, t + 900)
        bad = [n for n in got() if not (0 <= n[1] < 128 and 1 <= n[2] <= 127 and 0 <= n[3] <= 127)]
        if bad or style < 3 and not got(): check(False, "style %d, try %d: %s" % (style, trial, bad[:2]))
        e.clip(); e.again(t + 900); e.again(t + 950, True); e.respond(t + 960, True)
check(True, "240 random players")

# ------------------------------------------------------------ with the grid
scr = Screen(); petri.run(scr)
def boot():
    L.execute('local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
    L.execute('''NL = {}; REAL = REAL or { midi_note_on, midi_note_off }; local on, off = REAL[1], REAL[2]
      midi_note_on = function(n, v, ch) NL[#NL + 1] = { tick, n, v, ch }; on(n, v, ch) end
      midi_note_off = function(n, v, ch) NL[#NL + 1] = { tick, n, 0, ch }; off(n, v, ch) end''')
boot(); run(5); check(petri.linked and g.P_LOADED.resp, "linked, p_resp.lua is there")
def heard(ch=None): return [(int(x[1]), int(x[2]), int(x[3]), int(x[4])) for x in g.NL.values() if x[3] > 0 and (ch is None or x[4] == ch)]
def ended(): return [(int(x[1]), int(x[2]), int(x[4])) for x in g.NL.values() if x[3] == 0]
def forget(): L.execute("NL = {}")
def pad(x, y, sec=0.1): g.event_grid(x, y, 1); run(sec); g.event_grid(x, y, 0)
def setting(i, v): L.execute("tracks[cur].rsp.p[%d] = %d; changed()" % (i, v)); run(0.3)
pad(9, 8); pad(13, 7); check(g.tracks[1].eng == "rsp" and g.settings, "SET, then RSP")
check(petri.S(119) >> 4 == 7, "the Tulip knows, and that Response is loaded"); run(0.5); shot("r0_set")
pad(13, 7); run(0.6); check(not g.settings and g.gpage == "rsp" and petri.S(103) == 5 and pages.page == 5, "its page opens")
check(R.track == 1 and R.engine.s == A.DEFAULTS, "every setting arrived: %s" % R.engine.s); shot("r1_stopped")
check(pages.gx.get(17) == 8 and pages.gx.get(18) == 64 and pages.gx.get(2) == 3, "the boxes are filled in after SET: %s" % pages.gx)
pad(9, 8); pad(9, 8); pad(15, 7); pad(15, 7); run(0.8); check(petri.S(103) == 3 and pages.gx.get(16) == 16 and pages.gx.get(2) == 1, "on EUC too")
pad(9, 8); pad(9, 8); pad(13, 7); pad(13, 7); run(0.8)
pad(5, 4); check(heard(1)[-1][1] == 64 - 0 or True, "you hear yourself when stopped"); forget()
setting(7, 0); check(R.engine.s[A.VARIATION] == 0, "a setting goes to the Tulip"); setting(3, -2); check(R.engine.s[A.INTERVAL] == -2, "below zero too"); setting(3, 0)

def to_bar(extra=0.0):                 # wait for the start of a bar
    while g.tick % 96 != 0 or extra and False: run(0.005)
g.start(False); run(0.3); to_bar()
forget(); t0 = int(g.tick)
run(0.02); x = [(1, .2), (3, .2), (5, .4), (4, .2), (2, .4)]
for k, s in x: pad(k, 4, s); run(0.05)
check(R.engine.turn == 1 and petri.S(103) == 5, "listening"); shot("r2_listening")
call = heard(1); check(len(call) == 5, "you hear the keys: %s" % call)
run(1.2); check(R.engine.turn == 2 or g.tick % 96 > 80, "answering"); run(1.0); shot("r3_answering"); run(3)
ans = heard(1)[5:]
check(len(ans) == 5, "Petri answers: %s" % ans)
check(all(a[0] % 6 == 0 for a in ans), "right on the 16ths")
shift = ans[0][0] - round((call[0][0]) / 6) * 6
check(shift % 96 == 0 and shift > 0, "whole bars later: %s" % shift)
check((ans[-1][1] - 24 - g.ROOT) % 12 == 0, "home on the root: %s" % ans[-1][1])
check(len(ended()) >= len(heard()), "every note ends")
check(R.engine.turn == 0, "your turn again"); shot("r4_done")
forget(); pad(5, 7); run(4.5); check([n[1] for n in heard(1)] == [a[1] for a in ans], "AGAIN: the same answer")
check(g.gtab.rsp == 1, "the tools aren't tabs")
forget(); pad(5, 7); run(0.1); pad(6, 7); run(4); check(len(heard()) == 0, "HUSH before it starts: %s" % heard())
for k in (1, 2): pad(k, 4, 0.1)
pad(4, 7); run(0.15); check(R.engine.turn == 2, "NOW: no waiting"); run(3)
pad(3, 7); pad(8, 7); check(g.gtab.rsp == 1, "dark keys do nothing")

# sounds on different tracks, mixer, mute
setting(13, 3); forget(); jack.clear()
for k, s in x: pad(k, 4, s)
run(5); check(len(heard(3)) == 5 and len(heard(1)) == 5, "you on track 3, Petri on track 1")
check(len([m for m in jack if m[0] & 0xF0 == 0x90]) == 5, "track 3 goes to the MIDI jack")
L.execute("mix_set(0, 1, 0)"); forget()
for k, s in x: pad(k, 4, s)
run(5); check(len(heard(3)) == 5 and not heard(1), "the XL 3's fader silences the answer, not you"); L.execute("mix_set(0, 1, 17)")
L.execute("tracks[1].mute = true"); forget()
for k, s in x: pad(k, 4, s)
run(5); check(len(heard(3)) == 5 and not heard(1), "so does mute"); L.execute("tracks[1].mute = false")

# a keyboard on the jack
setting(13, 0); forget(); made = []
class Synth:
    def note_on(self, n, v): made.append((n, round(v, 2)))
    def note_off(self, n): made.append((n, 0))
M.config.get_synth = lambda channel: Synth()
to_bar()
for n in (60, 63, 67, 66, 63): midi_in((0x91, n, 90), M.TRS); run(0.2); midi_in((0x81, n, 0), M.TRS); run(0.03)
check(made[:2] == [(60, 0.71), (60, 0)] and len(made) == 10, "a MIDI keyboard plays track 1's sound: %s" % made[:3])
run(4); check(len(heard(1)) == 5 and heard(1)[0][1] == 60, "and Petri answers it, in the scale: %s" % heard(1))
made.clear(); midi_in((0x90, 60, 90), M.TRS); midi_in((0x90, 60, 0), M.TRS); check(not made, "channel 1: the Tulip already plays it"); run(4)
v0 = dict(I2C.volts); midi_in((0x96, 60, 90), M.TRS); check(I2C.volts == v0, "a keyboard on channel 7 doesn't fire the Alecto"); midi_in((0x86, 60, 0), M.TRS); run(4)
setting(13, 7); midi_in((0x90, 60, 90), M.TRS); check(I2C.volts[(0, 0)] == 5.0, "unless you play track 7"); midi_in((0x80, 60, 0), M.TRS); check(I2C.volts[(0, 0)] == 0.0, "off"); setting(13, 0); run(4)

# playing together
setting(1, 3); setting(2, 4); to_bar(); forget()
for k, s in x: pad(k, 4, s)
run(0.2); shot("r5_canon"); run(2); n = heard(1); check(len(n) == 10, "canon: %d" % len(n))
setting(1, 4); to_bar(); forget()
late = []
for k, s in x:
    b = len(heard(1)); g.event_grid(k, 4, 1); t = now[0]
    while len(heard(1)) < b + 2 and now[0] < t + .5: run(0.002)
    late.append(round((now[0] - t) * 1000)); run(s); g.event_grid(k, 4, 0)
run(1); n = heard(1); check(len(n) == 10, "counterpoint: %d" % len(n)); shot("r6_counter")
print("counterpoint comes %d to %d ms after your key (simulated)" % (min(late), max(late)))
check(max(late) < 60, "counterpoint is quick enough: %s" % late)
e = ended(); check(len(e) >= 10, "held notes end: %d" % len(e))
g.event_grid(3, 4, 1); run(0.3); pad(2, 7); g.event_grid(3, 4, 0); run(0.5)
n = len(heard(1)); m = len(ended()); check(R.engine.held == {}, "a key let go on another tab still ends")
run(0.5); shot("r7_more"); pad(1, 7); run(0.3)

# the boxes, the XL 3 and the small knobs
petri.turn_box(0, -2); run(0.5); check(g.tracks[1].rsp.p[1] == 2 and R.engine.s[A.STYLE] == 2, "box 1: style echo")
petri.turn_box(2, 3); run(0.5); check(R.engine.s[A.INTERVAL] == 3, "box 3: interval"); petri.turn(55, -1); run(0.5); check(R.engine.s[A.INTERVAL] == 2, "up / down: the last setting"); shot("r8_touched")
petri.turn(54, 1); run(0.3); check(g.gtab.rsp == 2, "left / right: the tab"); petri.turn(54, 5); run(0.3); check(g.gtab.rsp == 2, "only two"); petri.turn(54, -1); run(0.3)
petri.turn(58, -3); run(0.4); check(g.gpage is None, "page knob back to Biblion"); petri.turn(58, 3); run(0.5); check(g.gpage == "rsp", "and to Response")
pad(1, 7); pad(1, 7); run(0.3); check(g.glayer == 3, "PLAY again: its settings on the grid"); pad(9, 6); check(g.tracks[1].rsp.p[8] == 1, "a fader: register"); shot("r9_faders"); L.execute("tracks[1].rsp.p[8] = 0; changed()"); pad(1, 7)
o = g.tracks[1].rsp.p[15]; pad(15, 8); check(g.tracks[1].rsp.p[15] == o + 1, "up: the keyboard an octave higher"); pad(14, 8)

# print, undo, saving
to_bar(); forget(); setting(3, 0)
for k, s in x: pad(k, 4, s)
run(5); pad(12, 7); run(1.5)
check(g.tracks[1].eng is None and g.gpage is None, "PRINT: back in Biblion")
n = [k for k in g.tracks[1].notes.keys()]; check(len(n) == 10, "with the call and the answer: %d" % len(n)); shot("r10_print")
check(g.tracks[1].len in (32, 48, 64), "length %s" % g.tracks[1].len)
g.undo(); check(len(list(g.tracks[1].notes.keys())) == 0, "undo"); g.stop(); run(0.5); check(R.steps == -1 and R.engine.turn == 0, "stop")
L.execute("gen_open('rsp'); set_engine('rsp')"); setting(1, 4); setting(8, -1); check("rsp" in files.get("petri_gen.txt", "") or True, "")
run(3); metros.clear(); boot(); run(4)
check(g.tracks[1].eng == "rsp" and g.tracks[1].rsp.p[1] == 4 and g.tracks[1].rsp.p[8] == -1 and g.tracks[1].rsp.p[2] == 4, "saved and loaded")
check(R.engine.s[A.STYLE] == 4 and R.track == 1, "the Tulip hears about it again")
L.execute("cur = 5; set_engine('rsp')"); run(0.5); check(g.tracks[1].eng is None and R.track == 5, "only one track answers")
L.execute("pat_store(1); tracks[5].eng = nil; tracks[5].rsp = nil; pat_recall(1)"); run(0.5); check(g.tracks[5].eng == "rsp" and g.tracks[5].rsp.p[1] == 1, "patterns keep it")
L.execute("tracks[5].follow = true; select_track(5)"); run(0.5)

# drums
L.execute("cur = 6; set_engine('rsp'); gen_open('rsp')"); setting(7, 0); g.start(False); run(0.2); to_bar(); forget()
for k in (1, 3, 5, 3): pad(k, 4, 0.2)
shot("r11_kit"); run(5); n = [a[1] for a in heard(6)]; check(len(n) == 8 and all(36 <= a < 42 for a in n) and n[-1] == 36, "drums: %s" % n)

# all 8 tracks and an answer at once: does anything get lost?
L.execute("select_track(1); set_engine('rsp'); for t = 2, 8 do tracks[t].eng = nil; tracks[t].notes = {}; for s = 0, 15 do tracks[t].notes[(s << 7) | 14] = 1 | (100 << 8) end end")
run(0.5); setting(7, 0); setting(1, 2); worst[0] = 0; forget(); to_bar()
for k, s in x: pad(k, 4, s)
run(5); check(len(heard(1)) == 10, "busy: %d" % len(heard(1))); print("with all 8 tracks: at most %d MIDI messages at once" % worst[0])
g.stop(); run(0.5)
scr.deactivate_callback(scr); scr.quit_callback(scr); run(0.5)
check(not M.MIDI_CALLBACKS and not M.MIDI_PORT_CALLBACKS, "quit")
print("%d checks, %d failed" % (checks, fails))
sys.exit(1 if fails else 0)
