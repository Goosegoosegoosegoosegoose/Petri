# petri_knobs.py - the M5Stack 8-Encoder unit (0x41) on PaHub port 4
# read() returns what changed since the last call: ([turns x 8], [pushed knobs])

# The Tulip has a module for these knobs (m5_8encoder), but importing it opens
# the I2C port a second time, right while the touch screen may be using it.

import petri_cv

KNOBS = 0x41        # the unit's address
PORT = 4            # PaHub port the knobs are on
STEPS = 2           # counts per click of the knob. If one click moves two
                    # values, set this to 4; if it takes two clicks, set it to 1
FLIP = False        # True if turning right goes down

ok = False
_last = [0] * 8     # counter values already used
_idle = [1] * 8     # what each button reads when it isn't pushed
_down = [False] * 8

def _read(reg, n):
    petri_cv.i2c.writeto(KNOBS, bytes([reg]))
    return petri_cv.i2c.readfrom(KNOBS, n)

def _counter(i):                       # 4 bytes, can go below 0
    v = int.from_bytes(_read(4 * i, 4), "little")
    return v - (1 << 32) if v >> 31 else v

def _button(i):
    return _read(0x50 + i, 1)[0]

def start():
    """Looks for the knobs."""
    global ok, _last, _idle, _down
    ok = False
    if petri_cv.i2c is None:
        return False
    try:
        petri_cv.select(PORT)
        _last = [_counter(i) for i in range(8)]
        _idle = [_button(i) for i in range(8)]
        _down = [False] * 8
        ok = True
    except OSError:
        ok = False
    return ok

def light(i, rgb):
    global ok
    try:
        petri_cv.select(PORT)
        petri_cv.i2c.writeto_mem(KNOBS, 0x70 + 3 * i, bytes([c // 5 for c in rgb]))   # full brightness is too much
    except OSError:
        ok = False

def read():
    global ok
    turns, pushes = [0] * 8, []
    if not ok:
        return turns, pushes
    try:
        petri_cv.select(PORT)
        for i in range(8):
            d = _counter(i) - _last[i]
            n = abs(d) // STEPS
            if n:
                n = n if d > 0 else -n
                _last[i] += n * STEPS
                turns[i] = -n if FLIP else n
            down = _button(i) != _idle[i]
            if down and not _down[i]:
                pushes.append(i)
            _down[i] = down
    except OSError:
        ok = False
        print("petri_knobs: the knobs stopped answering")
    return turns, pushes
