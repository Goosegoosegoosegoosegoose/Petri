# petri_cv.py - runs on the Tulip CC
# Petri grid (USB MIDI) -> Tulip -> Mabee DACs (GP8413) -> Alecto + Gentle Wham
#
# Petri track 7 (channel 7), any note -> Alecto voice 1 TRIGGER  (gate)
# Petri track 8 (channel 8), any note -> Alecto voice 2 TRIGGER  (gate)
# Petri track 6 (channel 6), notes 36-41 -> Gentle Wham voices A-F (short trigger)
#
# All DACs share one I2C address, so each sits on its own port of the PaHub
# (an I2C multiplexer):
#   port 0: DAC 1 -> jack 1 Alecto 1, jack 2 Alecto 2
#   port 1: DAC 2 -> Wham A, Wham B
#   port 2: DAC 3 -> Wham C, Wham D
#   port 3: DAC 4 -> Wham E, Wham F
#   port 4: the 8 knobs (petri_knobs.py)
# No PaHub? Set MUX = None: only DAC 1 (the Alecto) works.
#
# The Petri app (petri.py) starts this by itself. To use CV without the app:
#   execfile("petri_cv.py")

import midi, tulip
from machine import I2C

MUX = 0x70          # PaHub address; None if not using one
DAC = 0x59          # Mabee DAC default address
GATE_VOLTS = 5.0    # Dreadbox gate inputs expect 5 V pulses
TRIG_MS = 10        # length of a short trigger

# name: (PaHub port, DAC output)
OUTS = {
    "alecto1": (0, 0), "alecto2": (0, 1),
    "whamA": (1, 0), "whamB": (1, 1),
    "whamC": (2, 0), "whamD": (2, 1),
    "whamE": (3, 0), "whamF": (3, 1),
}

# (MIDI channel, note or None for any note): (output, "gate" or "trig")
ROUTES = {
    (7, None): ("alecto1", "gate"),
    (8, None): ("alecto2", "gate"),
    (6, 36): ("whamA", "trig"), (6, 37): ("whamB", "trig"),
    (6, 38): ("whamC", "trig"), (6, 39): ("whamD", "trig"),
    (6, 40): ("whamE", "trig"), (6, 41): ("whamF", "trig"),
}

READY = 8000        # ms after power-up before the I2C port is used, see below
i2c = None
_port = None
found = set()       # PaHub ports where a DAC answered
_gate = {}          # gate output: the note holding it open

def open_port():
    """Opens the I2C port, once. The touch screen is on the same one, and it starts
    about 3 seconds after power-up. If Petri got there first, the Tulip would crash."""
    global i2c
    if i2c is None and tulip.ticks_ms() > READY:
        i2c = I2C(0, freq=400000)
    return i2c is not None

def select(port):
    """Switch the PaHub to a port (petri_knobs.py uses this too)."""
    global _port
    if MUX is None or port == _port:
        return
    _port = None
    i2c.writeto(MUX, bytes([1 << port]))
    _port = port

def set_out(name, volts):
    port, ch = OUTS[name]
    if port not in found:
        return
    val = int(max(0.0, min(volts, 10.0)) / 10.0 * 65535)
    try:
        select(port)
        i2c.writeto_mem(DAC, 0x02 if ch == 0 else 0x04,
                        bytes([val & 0xFF, (val >> 8) & 0xFF]))
    except OSError:
        found.discard(port)
        print("petri_cv: the DAC for", name, "stopped answering")

def _trig_off(name):
    set_out(name, 0.0)

def petri_cv(m):
    if len(m) < 3 or m[1] == 0:     # note 0 = leftovers of the grid's clock
        return
    kind = m[0] & 0xF0
    if kind not in (0x80, 0x90):
        return
    ch = (m[0] & 0x0F) + 1
    route = ROUTES.get((ch, m[1])) or ROUTES.get((ch, None))
    if not route:
        return
    name, mode = route
    if kind == 0x90 and m[2] > 0:
        _gate[name] = m[1]
        set_out(name, GATE_VOLTS)
        if mode == "trig":
            tulip.defer(_trig_off, name, TRIG_MS)
    elif mode == "gate" and _gate.get(name) == m[1]:
        _gate[name] = None
        set_out(name, 0.0)

def setup():
    """Looks for the DACs. Returns how many answered."""
    found.clear()
    if not open_port():
        return 0
    for p in sorted(set(p for p, _ in OUTS.values())):
        if MUX is None and p != 0:
            continue
        try:
            select(p)
            i2c.writeto_mem(DAC, 0x01, bytes([0x11]))   # 0-10 V range
            found.add(p)
        except OSError:
            pass
    for name in OUTS:
        set_out(name, 0.0)
    return len(found)

def from_grid(m, port):              # not from a keyboard on the MIDI IN jack
    if port == midi.USB:
        petri_cv(m)

def start():
    n = setup()
    try:
        midi.add_callback(from_grid, with_port=True)
    except TypeError:                # older Tulip software: everything
        midi.add_callback(petri_cv)
    return n

def stop():
    for f in (petri_cv, from_grid):
        try:
            midi.remove_callback(f)
        except (KeyError, ValueError):
            pass
    for name in OUTS:
        set_out(name, 0.0)

if __name__ == "__main__":
    print("petri_cv:", start(), "DACs. Tracks 7-8 -> Alecto, track 6 -> Gentle Wham")
