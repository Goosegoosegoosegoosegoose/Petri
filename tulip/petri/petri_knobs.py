# petri_knobs.py - the M5Stack 8-Encoder unit (0x41) on PaHub port 4
# read() returns what changed since the last call: ([turns x 8], [pushed knobs])

import petri_cv
import m5_8encoder as enc

PORT = 4            # PaHub port the knobs are on
STEPS = 2           # counts per click of the knob. If one click moves two
                    # values, set this to 4; if it takes two clicks, set it to 1
FLIP = False        # True if turning right goes down

ok = False
_last = [0] * 8     # counter values already used
_idle = [1] * 8     # what each button reads when it isn't pushed
_down = [False] * 8
_colors = None

def start(colors=None):
    """Looks for the knobs. colors: 8 (r, g, b) for the knob lights."""
    global ok, _last, _idle, _down, _colors
    if colors is not None:
        _colors = colors
    ok = False
    try:
        petri_cv.select(PORT)
        _last = enc.read_all_counters()
        _idle = enc.read_all_buttons()
        _down = [False] * 8
        ok = True
        if _colors:
            for i in range(8):
                light(i, _colors[i])
    except OSError:
        ok = False
    return ok

def light(i, rgb):
    petri_cv.select(PORT)
    enc.set_led(i, bytes([c // 5 for c in rgb]))   # full brightness is too much

def read():
    global ok
    turns, pushes = [0] * 8, []
    if not ok:
        return turns, pushes
    try:
        petri_cv.select(PORT)
        for i in range(8):
            d = enc.read_counter(i) - _last[i]
            n = abs(d) // STEPS
            if n:
                n = n if d > 0 else -n
                _last[i] += n * STEPS
                turns[i] = -n if FLIP else n
            down = enc.read_button(i) != _idle[i]
            if down and not _down[i]:
                pushes.append(i)
            _down[i] = down
    except OSError:
        ok = False
        print("petri_knobs: the knobs stopped answering")
    return turns, pushes
