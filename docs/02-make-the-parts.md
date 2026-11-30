# 2. Making the parts

[← back to the README](../README.md)

## Printed parts (PLA)

| # | Part | Qty | File | Print |
|---|---|---|---|---|
| 1b | Base, PLA (bench only) | 1 | [`print/v2_base_PLA_45x36x8.stl`](../print/v2_base_PLA_45x36x8.stl) | bottom on the bed, **100 %** (or 6 walls + 60 %) |
| 2 | Spacer Ø7 × 4 | 4 | [`print/v2_spacer_x4.stl`](../print/v2_spacer_x4.stl) | standing up, **100 %** (squeezed by the bolts) |
| 3 | Holder plate | 1 | [`print/v2_holder.stl`](../print/v2_holder.stl) | plate face down, 4 walls, 30–50 % |
| 4 | Cap | 1 | [`print/v2_cap.stl`](../print/v2_cap.stl) | roof on the bed, 3–5 walls, 15–25 % |

- 0.2 mm layers, no supports. The STLs already lie the right way.
- **Walls matter more than infill.** With a 0.4 mm nozzle, 4 walls is about 1.6 mm of solid plastic around every hole. Exact percentages don't matter.
- The holder's pocket ceiling is an 18.8 mm bridge and the cap's USB window a 13.4 mm bridge: both print without supports.
- **PLA goes soft at about 55 °C.** For hot motors, print the cap and holder in PETG.

## Aluminium base (for calibration and real machines)

![Sheet 2: aluminium base](images/sheet-2.png)

1. **Waterjet** [`aluminium_base/v2_base_aluminium_waterjet_outline_only.dxf`](../aluminium_base) from **8 mm aluminium** (6061 or similar). Units are mm, size 45 × 36. Both faces must be flat. The other DXF (with holes) is only for a shop that cuts small holes in 8 mm cleanly.
2. Print **sheet 7** of the drawing at 100 % and check its 50 mm line. Glue the template on top (notch on the notch) and centre-punch the 7 crosses.
3. Drill press, all **through** and square: C 4.0 mm, S1/S2 2.4 mm, L1–L4 3.4 mm.
4. Tap **C** with a **10-32 UNF** tap all the way through. Any tap works, because the hole is open at both ends. Use cutting oil and back off every half turn.
5. Turn it over. Countersink **L1–L4 to Ø6.5** and **S1/S2 to Ø4.2** until the screw heads sit flush.
6. From the top, screw in a **10-32 × 1/8" set screw** until it is flush (a drop of threadlocker). It is the stud stop.
7. Deburr. The bottom stays flat: it sits on the machine.

| Hole | x | y | Drill | Then | For |
|---|---|---|---|---|---|
| C | 0 | 0 | 4.0 | tap 10-32 UNF through | stud + set screw |
| S1 / S2 | −7.50 / 7.50 | 4.30 | 2.4 | countersink Ø4.2 below | sensor, M2 × 12 |
| L1 / L2 | −16.50 / 16.50 | 12.00 | 3.4 | countersink Ø6.5 below | M3 × 16 |
| L3 / L4 | −16.50 / 16.50 | −12.00 | 3.4 | countersink Ø6.5 below | M3 × 16 |

Origin = stud axis. +y points to the USB-C side, which the small R1 notch in the edge marks.

> **Stud check (699B02 + 081A08):** there are 4.8 mm of thread under the set screw. Screw the stud into the shaker and measure how much of its 10-32 end sticks out: **4.5 mm or less**, or the probe cannot sit flat. Hand tight only (max 10 in-lb). No 10-32 tap? A machine shop does steps 3–6 in minutes.

![Sheet 7: 1:1 drilling template](images/sheet-7.png)

## PLA base (bench only)

![Sheet 3: PLA base](images/sheet-3.png)

Same holes as the aluminium base. The centre has a hex pocket for a **10-32 nut**: drop the nut in, put Kapton tape over it, fill the pocket with 5-min epoxy, and scrape it flat. The stud reaches only about 2.3 mm into the nut, so screw it in gently.

## Holder plate and spacers

![Sheet 4: holder and spacers](images/sheet-4.png)

## Cap

![Sheet 5: cap](images/sheet-5.png)

<p align="center"><img src="images/render_v2_cap_top.png" width="45%" alt="Cap top: X/Y/Z, charge sign, switch ON/OFF"></p>

The top is engraved 0.5 mm deep with the **X / Y / Z** axes, the name, a **charge sign + USB-C** over the charging port, an **ON / OFF** arrow at the switch (lever toward the USB side = ON) and the one rule people forget: **switch ON to charge**. The long sides are parallel to X, which is how you read the mounting angle. See [axes and mounting](04-axes-mounting-calibration.md).
