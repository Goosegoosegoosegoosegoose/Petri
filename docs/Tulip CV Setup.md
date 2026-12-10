# Tulip CV Setup

CV out only, no soldering.

## Parts

- Makerfabs Mabee DAC GP8413 ×2–4 (2 outputs each, 15-bit, 0–10V, 3.5 mm jacks built in, cable included)
- Seeed Grove I2C Hub (6 Port)
- Grove universal 4-pin 20 cm cables (5-pack)
- Patch cables, multimeter
- Battery for the Tulip (flat LiPo or 18650 pack)

## Step-by-step build and test

Each step checks one thing, so a failure points straight at the cause.

### 0. Update the Tulip
```python
tulip.wifi('network', 'password')
tulip.upgrade()   # accept both upgrades; the CV support is recent
```

### 1. Inspect the DAC boards
Look for solder pads or small switches labeled A0/A1/A2 or ADDR. Photograph them. They decide how more than one board shares the bus (default address 0x59).

### 2. Connect one DAC (Tulip OFF)
- Switch the Tulip off and unplug USB before plugging I2C gear in.
- Grove cable: Tulip I2C (Grove/Mabee) jack → any hub port.
- Mabee cable: another hub port → DAC #1.

### 3. First signal
Power on, then:
```python
import mabeedac
mabeedac.send(5, channel=0)
```
No error = good. A device-not-found error = check the wiring (see Troubleshooting).

### 4. Measure it
- Multimeter on DC volts.
- Patch cable in the DAC's first jack; red probe on the free end's **tip**, black on its **sleeve**.
- Expect about **5.0V**. Then check:
```python
mabeedac.send(0, channel=0)    # ~0V
mabeedac.send(2.5, channel=0)  # ~2.5V
mabeedac.send(10, channel=0)   # ~10V
```
- Move to the second jack and repeat with `channel=1`.

### 5. Sweep test
```python
import time
for v in range(11):
    mabeedac.send(v, channel=0)
    print(v)
    time.sleep(1)
```
The meter should step 0 → 10V, one volt per second.

### 6. Add DAC #2 (Tulip OFF)
- Power off, plug DAC #2 into another hub port, power on.
- `mabeedac.send(5, channel=2)` and measure DAC #2's first jack.
- **Works:** add #3 and #4 the same way.
- **Nothing, or both boards move together:** they share an address. Set the address pads from step 1, or fall back to an I2C multiplexer (Seeed TCA9548A or M5Stack PaHub) with a small custom script.

### 7. LFO test
```python
amy.send(osc=100, wave=amy.SINE, freq=0.5, vel=1)
tulip.amy_set_external_channel(100, 1)
# 1 = first DAC ch 1, 2 = first DAC ch 2, 3 = second DAC ch 1, 4 = second DAC ch 2
```
The meter on DAC #1's first jack should drift slowly up and down.

### 8. Patch into the Alecto
- Check the Alecto manual for the voltage range its CV inputs accept.
- Start low: `mabeedac.send(1, channel=0)`, patch into one Alecto CV input (decay, pitch…).
- Raise slowly and listen, then swap in the step 7 LFO.

## Battery

The Tulip has a JST battery connector on the back for a flat LiPo or an 18650 pack, and charges it from the **top** USB port (charge/PWR).

1. **Power off:** switch off and unplug USB.
2. **Open the back case** to reach the JST connector.
3. **Check polarity first.** JST battery leads aren't wired the same by every maker. Find the **+**/**−** marks by the board connector and make sure the battery's **red** wire goes to **+**. If they don't match, don't force it or swap pins; ask first.
4. **Plug in** (it only fits one way and clicks).
5. **Mount it:**
   - Flat LiPo about 5 mm thin: fits inside; hold it in the battery area of the PCB with double-sided tape.
   - 18650 pack or bigger LiPo: won't fit inside; leave the back case off or mount it outside (velcro, a 3D-printed holder).
6. **Charge:** USB into the top port for a few hours the first time.

**Runtime (rough):** the Tulip draws about 575 mA at 5V (≈3 W) at medium brightness. A 1200 mAh LiPo ≈ 1 hour, a 3000 mAh 18650 ≈ 2.5–3 hours. Lower brightness to stretch it; the DACs add a little load.

## Troubleshooting

- **Device-not-found error:** reseat both cables, try another hub port, then plug the DAC straight into the Tulip.
- **Tulip reboot-loops once I2C gear is plugged in:** almost always power. Use USB power (a 1–2 A supply and a good cable), or charge the battery.
- **0V on the meter:** DC volts mode? Probing tip and sleeve? Right jack?
- **Tops out below 10V:** note the number; it may be a supply limit.
- **`mabeedac` import error:** run `tulip.upgrade()` again.

## Notes

- Outputs are 0–10V, unipolar.
- CV in skipped for now. If wanted later: M5Stack Unit ADC (0–12V, plug-in, `import m5adc`).
