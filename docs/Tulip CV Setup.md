# Tulip CV Setup

CV out only, no soldering.

## Parts (ordered Nov 28, 2026)

- Makerfabs Mabee DAC GP8413 (2 outputs each, 15-bit, 0–10V, 3.5 mm jacks built in, includes a cable)
- Seeed Grove I2C Hub (6 Port)
- Grove universal 4-pin 20 cm cables (5-pack)
- Already have: patch cables, multimeter

## Wiring

Tulip I2C jack → hub → one cable to each DAC. Keep cables short.

## First test

```python
import mabeedac
mabeedac.send(5, channel=0)   # meter on the first jack should read ~5V
mabeedac.send(0, channel=0)
mabeedac.send(10, channel=0)
```

Then add the next board and check whether boards need different I2C addresses (default 0x59). Tulip's docs say up to 8 boards / 16 outs.

## AMY oscillator as CV (LFO)

```python
amy.send(osc=100, wave=amy.SAW_DOWN, freq=2.5, vel=1)
tulip.amy_set_external_channel(100, 1)
# 1 = first DAC ch 1, 2 = first DAC ch 2, 3 = second DAC ch 1, 4 = second DAC ch 2
```

## Notes

- Outputs are 0–10V (unipolar). Check what the Alecto's CV inputs expect before patching.
- Backup if DACs clash on one address: an I2C multiplexer (Seeed TCA9548A or M5Stack PaHub) plus a small custom script.
- CV in skipped for now. If wanted later: M5Stack Unit ADC (0–12V, plug-in, `import m5adc`).
