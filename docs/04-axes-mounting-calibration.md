# 4. Axes, mounting and calibration

[← back to the README](../README.md)

## The three axes

- **Z** points out of the base, along the stud. It is the same whatever angle the probe ends up at.
- **X** runs along the 45 mm side, **Y** toward the USB-C side. Both are engraved on the cap.

The probe has 3 directions of its own and the machine has 3 that matter. The software only needs to know which matches which:

![Matching probe axes to machine directions](images/diagram_axes_match.svg)

**Once per probe, before first use:** check which way the sensor's X really points (this confirms the board's silkscreen). Lay the probe on its side with the cap arrow pointing straight up. A still sensor reads **+1 g on whichever axis points up**, so the axis that reads +1 g is X. If it reads −1 g, flip X's sign in the code.

## Mounting: stud or magnet

![Stud or magnet](images/diagram_mounting.svg)

- **Stud:** the stiffest mount. The probe stops at a random angle when tightened.
- **Magnet:** buy a magnet base with a **10-32 stud** and screw it into the same centre hole (its stud must stick out 4.5 mm or less). Use a flat magnet on flat surfaces and a two-pole curved magnet on round motor housings. A magnet lowers the mounting resonance, so tap-test it. Bonus: you can turn the probe until the arrow points along the shaft.

## Why the angle matters on a machine (and not on the shaker)

Different faults shake the machine in different directions: misalignment mostly **along the shaft (axial)**, unbalance mostly **across it (radial)**. The model compares the two, so it must know which reading is axial.

![Why the angle matters](images/diagram_angle_matters.svg)

**So, when mounting:**
1. Point the cap's X arrow along the shaft (easy on a magnet). Then X = axial, Y = horizontal, Z = vertical, with nothing to work out.
2. If it can't point that way (a stud stopped at a random angle), measure the angle between the shaft and a **long side** of the box (the long sides are parallel to X) with a protractor or a phone angle app, and type it on the page. The software turns X and Y back:
   axial = X·cos θ + Y·sin θ, radial = −X·sin θ + Y·cos θ.
   Reading θ to within ±5° moves less than 1 % of the level onto the wrong axis.
3. If it's mounted on the **side** of the motor, Z is horizontal. Pick "side" on the page and the software uses gravity to find which way is up.

**On the shaker, the angle doesn't matter:** the shaker moves only along the stud, so only Z moves.

![Random angle on the shaker](images/diagram_shaker_angle.svg)

## Calibration

The sensor gives raw numbers ("counts"). Every axis needs a **gain k** and an **offset**:

**g = (raw − offset) × k**

![Calibration](images/diagram_calibration.svg)

| Axis | How | Result |
|---|---|---|
| Z | On the 699B02 shaker (159.2 Hz, 1.00 g RMS) | k = 1.000 g ÷ the RMS the sensor shows (the offset drops out of the RMS) |
| X | Gravity: probe on its side with X up, note the reading; flip it so X points down, note it again | k = 2 g ÷ (up − down), offset = (up + down) ÷ 2 |
| Y | Same as X | same |
| Z offset | Probe flat, then upside down | offset = (up + down) ÷ 2 |

Example (X): up = 262 counts, down = −250 counts → k = 2 ÷ 512 = 0.0039 g per count, offset = +6 counts.

One reading alone is not enough for X and Y, because it mixes k and the offset. Up and down cancel the offset. The offset does not matter for vibration, but it does matter when the software uses gravity to find which way is up (side mounting). The ADXL345 responds the same from 0 Hz upward, so a gravity calibration is valid for vibration too.

On the shaker, also check: the peak sits at **159.2 Hz** (this checks the sample rate), **peak ÷ RMS ≈ 1.41** (a clean sine, nothing rattling), and X and Y read almost 0. More than 1–2 % of Z means the sensor is glued at a tilt.
