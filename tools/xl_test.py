"""xl_test.py: a Launch Control XL 3 on the Tulip's MIDI IN jack, run against
the real grid code (with tulip_test.py's stand-in Tulip). From the repo root:
    python3 tools/xl_test.py [folder for screenshots]
"""
src = open("tools/tulip_test.py").read().split("# ------------------------------------------------------------ tests")[0]
exec(src)
import petri_xl as xl
def boot(): L.execute('local f = assert(load(fs_read_file("petri.lua"), "=petri.lua")); f()')
scr = Screen()
petri.run(scr)
check(M.GLOBAL_MIDI_CC_BINDINGS == {}, "Play (CC 116) can't reach the Tulip's arpeggiator")
boot(); run(5)
def cc(n, v, ch=16, wait=0.15): midi_in((0xB0 | ch - 1, n, v), M.TRS); run(wait)
def button(n): cc(n, 127, wait=0.1); cc(n, 0)
def level(t, job): return (g.mix[t] if g.mix[t] is not None else 17) >> (0, 5, 8, 10)[job] & (31, 7, 3, 7)[job]
main = petri.draw_roll
check(petri.linked and not xl.heard, "linked, nothing from the XL 3 yet")

# faders and knobs: every control, its track and its job
for job in range(4):
    for t in range(8):
        cc(5 + job * 8 + t, 64, wait=0.06)
        check(level(t + 1, job) == (9, 2, 2, 4)[job], "job %d, track %d" % (job, t + 1))
        check(petri.pop[0] == "TRACK %d  %s" % (t + 1, xl.NAMES[job]), "... and the screen says so")
check(petri.status().endswith("XL 3: on"), "the screen says it's there")
for v in range(128): cc(5, v, wait=0.002)
run(0.2); check(level(1, 0) == 17, "fader up: all notes")
n = len(to_grid); hits = []
send = T.usb_midi_out
T.usb_midi_out = lambda m: (hits.append(m) if m[0] == 0xBE else None, send(m))[1]
for v in range(127, -1, -1): cc(5, v, wait=0.002)
run(0.2); check(level(1, 0) == 0 and len(hits) == 17, "a whole fader sweep is only 17 messages: %d" % len(hits))
for j in (1, 2, 3):
    for v in (0, 127): cc(5 + j * 8, v)
    check(level(1, j) == xl.HIGH[j], "knob all the way up")
run(0.2); shot("xl1_fader"); cc(5, 3); shot("xl1_down")
check(xl.value(0, 0) == "silent" and xl.silent(1), "silent")
shot("xl2_popup"); run(2); check(petri.pop_end == 0, "the popup goes away"); shot("xl3_fader_down")
for job in range(4):
    for t in range(8): cc(5 + job * 8 + t, 0 if job else 127, wait=0.01)
run(0.2); check(not list(g.mix.keys()), "everything back: the mixer is empty")
cc(5, 64, ch=1); check(level(1, 0) == 9, "any channel works"); cc(5, 127)

# buttons
for t in range(8):
    button(37 + t); check(g.cur == t + 1, "top button %d chooses the track" % (t + 1))
for t in range(8):
    button(45 + t); check(g.tracks[t + 1].mute, "low button %d mutes" % (t + 1))
    button(45 + t); check(not g.tracks[t + 1].mute, "... and back")
button(102); check(g.cur == 8, "no track 9"); button(103); check(g.cur == 7, "Track left"); button(102); check(g.cur == 8, "Track right")
button(116); check(g.playing, "Play"); button(116); check(not g.playing, "Play again: stop")
button(107); check(g.view_step == 0, "Page: no more bars"); g.tracks[8].len = 64; button(107); check(g.view_step == 16, "Page down: the next bar"); button(106)
check(g.view_step == 0, "Page up")
for c in (118, 63, 65, 66, 104, 1, 64, 120, 0): button(c)
check(g.cur == 8 and not list(g.mix.keys()) and not g.playing, "other controls do nothing")
xl.TOGGLE = True; cc(45, 127); check(g.tracks[1].mute, "Toggle buttons: on"); cc(45, 0); check(not g.tracks[1].mute, "off"); xl.TOGGLE = False

# bottom knobs in a Custom Mode (relative): the boxes on the screen
press(1, 8); press(14, 8); run(0.5); check(g.gpage == "eu", "the EUC page")
v = g.eu(1).p[2]
for _ in range(4): cc(54, 65)
check(g.eu(1).p[2] == v + 1, "4 steps = 1 pulse")
cc(54, 60); check(g.eu(1).p[2] == v, "and back")
cc(60, 68); check(True, "a box without a setting")
button(107); check(g.gtab.eu == 2, "Page down: the next tab"); button(107); check(g.gtab.eu == 3, "and the next")
v = g.eu(1).p[17]
cc(53, 60); check(g.eu(1).p[17] == v - 1, "velocity, slowly")
now[0] += 1; cc(53, 60, wait=0.04); cc(53, 60, wait=0.04); cc(53, 60, wait=0.04)
check(v - 14 <= g.eu(1).p[17] <= v - 8, "velocity, fast: %d -> %d" % (v, g.eu(1).p[17]))
run(0.3); shot("xl4_euc")
now[0] += 1; button(106); button(106); check(g.gtab.eu == 1, "Page up")
press(14, 8); run(0.3); check(g.gpage is None, "Biblion")
now[0] += 1; b = g.BPM; cc(53, 68); check(g.BPM == b + 1, "on Biblion the same knob is box 1, tempo")

# the jack and the grid don't get mixed up (both use channel 16)
s = dict(petri.st); button(103); button(107); cc(50, 127); cc(50, 0); cc(112, 5); cc(117, 5)
run(0.3); check(petri.linked and petri.S(107) == s[107] and petri.S(104) == s[104], "the XL 3's numbers aren't taken for the grid's")

# the grid is restarted: the faders' places come back
cc(7, 30); cc(16, 127); want = (level(3, 0), level(4, 1))
check(want == (4, 4), "two levels set")
metros.clear(); boot(); check(not list(g.mix.keys()), "a fresh grid"); run(3)
check((level(3, 0), level(4, 1)) == want, "the levels are sent again")
cc(7, 127); cc(16, 0)

# playing: what's heard, and the header while a fader moves
L.execute('for t = 1, 8 do tracks[t].notes = {}; tracks[t].eng = nil; for s = 0, 15 do tracks[t].notes[(s << 7) | 14] = 1 | (100 << 8) end end')
press(1, 8) if g.cur != 1 else None
jack.clear(); g.start(False); run(1.9); full = sum(m[0] & 0xF0 == 0x90 for m in jack); g.stop()
for t in range(8): cc(5 + t, 30)
jack.clear(); g.start(False); run(1.9); thin = sum(m[0] & 0xF0 == 0x90 for m in jack); g.stop()
check(full >= 60 and 14 <= thin <= 18, "the synths get a quarter of the notes: %d -> %d" % (full, thin))
worst[0] = 0
for t in range(8): cc(5 + t, 127); cc(13 + t, 127); cc(21 + t, 127)
g.start(False); run(4); g.stop(); print("every track at x6 and full swing: at most %d MIDI messages at once" % worst[0])
for t in range(8): cc(13 + t, 0); cc(21 + t, 0)
run(2)

# older Tulip software, which can't tell the jack from USB
scr.deactivate_callback(scr); scr.quit_callback(scr); run(0.5)
check(M.GLOBAL_MIDI_CC_BINDINGS == {79: 1, 116: 1}, "quit gives the Tulip its own controls back")
M.add_callback = lambda f: M.MIDI_CALLBACKS.add(f)
petri.run(scr); run(3); check(petri.linked and petri.xl is None, "older Tulip software: the grid still works")
scr.deactivate_callback(scr); scr.quit_callback(scr); run(0.5)
check(not M.MIDI_CALLBACKS and not M.MIDI_PORT_CALLBACKS, "and quits")
print("%d checks, %d failed" % (checks, fails))
sys.exit(1 if fails else 0)
