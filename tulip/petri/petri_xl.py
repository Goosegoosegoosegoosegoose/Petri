# petri_xl.py - a Novation Launch Control XL 3 on the Tulip's MIDI IN jack.
# One column per track. petri.py starts it. How to connect it and what every
# control does: docs/Launch Control XL 3.md
#
# It works with the XL 3's own mode 16, so there's nothing to program. These
# are the control change (CC) numbers it sends, on any MIDI channel:
#    5-12  faders        NOTES: thins out the track, all the way down = silent
#   13-20  top knobs     REPEAT: every note plays 2, 3, 4 or 6 times
#   21-28  middle knobs  SWING: every second 16th plays late
#   29-36  bottom knobs  SHORTEN: shorter notes
#          (all knobs: all the way left = off)
#   37-44  top buttons   choose the track
#   45-52  low buttons   mute it
#   102, 103 Track right / left, 106, 107 Page up / down, 116 Play
# In a Custom Mode of your own, the bottom knobs can send 53-60 instead, with
# their behaviour set to Relative. Then they turn the 8 boxes at the bottom of
# the Tulip's screen: the settings of the open EUC or Taxis tab.

import midi

TOGGLE = False      # True if a mute needs two presses: the XL 3's buttons are
                    # then set to Toggle instead of Momentary
TURN = 4            # bottom knobs, Relative: steps for one change. Lower = faster

NAMES = ("NOTES", "REPEAT", "SWING", "SHORTEN")
HIGH = (17, 4, 3, 7)
WORDS = (None, ("off", "x2", "x3", "x4", "x6"), ("off", "light", "medium", "hard"), None)

heard = False       # it has sent something
levels = {}         # job * 8 + track - 1: the level, as the grid counts it
again = []          # levels to send once more (the grid was restarted)
_rest = [0] * 8
_bindings = None

def start():
    """Tulip's own arpeggiator listens to CC 113-116, and Play is 116."""
    global _bindings
    if _bindings is None:
        _bindings = getattr(midi, "GLOBAL_MIDI_CC_BINDINGS", {})
        midi.GLOBAL_MIDI_CC_BINDINGS = {}

def stop():
    global _bindings
    if _bindings is not None:
        midi.GLOBAL_MIDI_CC_BINDINGS = _bindings
        _bindings = None

def value(job, n):
    if WORDS[job]:
        return WORDS[job][n]
    if job == 3:
        return "%d %%" % (n * 100 // 8) if n else "off"
    return "silent" if n == 0 else "all" if n == 17 else "%d %%" % (n * 100 // 17)

def silent(t):
    return levels.get(t - 1) == 0

def take(p, m):
    """A message from the jack. Runs in the MIDI callback, so it's quick."""
    global heard
    if len(m) < 3 or m[0] & 0xF0 != 0xB0:
        return
    cc, v = m[1], m[2]
    if 5 <= cc < 37:
        job, t = divmod(cc - 5, 8)
        if job:
            n = v * (HIGH[job] + 1) >> 7
        else:                          # a little room at both ends
            n = min(17, (v * 18 + 64) >> 7)
        k = job * 8 + t
        if levels.get(k) != n:
            if not job and not (n and levels.get(k, 1)):
                p.dirty.add("head")    # "FADER DOWN" comes or goes
            levels[k] = n
            p.to_mixer(k, n)
            p.show("TRACK %d  %s" % (t + 1, NAMES[job]), value(job, n), n / HIGH[job], p.TRACK_RGB[t])
    elif 53 <= cc < 61:
        i = cc - 53
        _rest[i] += v - 64
        n = int(_rest[i] / TURN)
        if n:
            _rest[i] -= n * TURN
            p.turn_box(i, n)
    elif not v and not TOGGLE:         # a button was let go
        return
    elif 37 <= cc < 45:
        p.to_mixer(40 + cc - 37, 1)
    elif 45 <= cc < 53:
        p.to_mixer(32 + cc - 45, 2)
    elif cc in (102, 103):
        p.turn(53, 1 if cc == 102 else -1)
    elif cc in (106, 107):
        p.turn(54, 1 if cc == 107 else -1)
    elif cc == 116:
        p.to_grid(51, 1)
    else:
        return
    if not heard:
        heard = True
        p.dirty.add("main")

def resend():
    again[:] = list(levels.items())
