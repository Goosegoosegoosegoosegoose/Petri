# petri_cv.py - runs on the Tulip CC
# Petri grid (USB MIDI) -> Tulip -> Mabee DACs (GP8413) -> Alecto + Gentle Wham
#
# Petri track 7 (channel 7), any note -> Alecto voice 1 TRIGGER  (gate)
# Petri track 8 (channel 8), any note -> Alecto voice 2 TRIGGER  (gate)
# Petri track 6 (channel 6), notes 36-41 -> Gentle Wham voices A-F (short trigger)
#
# Up to 4 DACs share one I2C address, so each sits on its own port of a
# Grove 8-channel I2C hub (TCA9548A multiplexer):
#   mux port 0: DAC 1 -> out 0 Alecto 1, out 1 Alecto 2
#   mux port 1: DAC 2 -> Wham A, Wham B
#   mux port 2: DAC 3 -> Wham C, Wham D
#   mux port 3: DAC 4 -> Wham E, Wham F
# No multiplexer yet? Set MUX = None: only DAC 1 (the Alecto) works.
#
# Track 1 still plays Tulip's own synth; that's Tulip's default.

import midi, tulip
from machine import I2C

MUX = 0x70          # Grove 8-channel I2C hub address; None if not using one
DAC = 0x59          # Mabee DAC default address
GATE_VOLTS = 5.0    # Dreadbox gate inputs expect 5 V pulses
TRIG_MS = 10        # length of a short trigger

# name: (mux port, DAC output)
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

i2c = I2C(0, freq=400000)
_port = None
_missing = set()

def _select(port):
    global _port
    if MUX is None or port == _port:
        return
    i2c.writeto(MUX, bytes([1 << port]))
    _port = port

def set_out(name, volts):
    port, ch = OUTS[name]
    if MUX is None and port != 0:
        return
    val = int(max(0.0, min(volts, 10.0)) / 10.0 * 65535)
    try:
        _select(port)
        i2c.writeto_mem(DAC, 0x02 if ch == 0 else 0x04,
                        bytes([val & 0xFF, (val >> 8) & 0xFF]))
    except OSError:
        if name not in _missing:
            _missing.add(name)
            print("petri_cv: no DAC answering for", name)

def _trig_off(name):
    set_out(name, 0.0)

def petri_cv(m):
    if len(m) < 3:
        return
    kind = m[0] & 0xF0
    if kind not in (0x80, 0x90):
        return
    ch = (m[0] & 0x0F) + 1
    route = ROUTES.get((ch, m[1])) or ROUTES.get((ch, None))
    if not route:
        return
    name, mode = route
    on = kind == 0x90 and m[2] > 0
    if on:
        set_out(name, GATE_VOLTS)
        if mode == "trig":
            tulip.defer(_trig_off, name, TRIG_MS)
    elif mode == "gate":
        set_out(name, 0.0)

def setup():
    ports = sorted(set(p for p, _ in OUTS.values()))
    for p in ports:
        if MUX is None and p != 0:
            continue
        try:
            _select(p)
            i2c.writeto_mem(DAC, 0x01, bytes([0x11]))   # 0-10 V range
        except OSError:
            pass
    for name in OUTS:
        set_out(name, 0.0)

setup()
midi.add_callback(petri_cv)
print("petri_cv: tracks 7-8 -> Alecto, track 6 -> Gentle Wham")
