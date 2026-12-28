# 2. Making the parts

[← back to the README](../README.md)

## Printed parts (PLA)

| # | Part | Qty | File | Print |
|---|---|---|---|---|
| 1b | Base, PLA, with an M5 nut (bench only) | 1 | [`print/v2_base_PLA_45x36x8.stl`](../print/v2_base_PLA_45x36x8.stl) | bottom on the bed, **100 %** (or 6 walls + 60 %) |
| 1c | Base, PLA, with an M5 × 6 × 7 heat-set insert (bench only) | 1 | [`print/v2_base_PLA_insert_45x36x8.stl`](../print/v2_base_PLA_insert_45x36x8.stl) | bottom on the bed, **100 %** |
| 2 | Spacer Ø7 × 4 | 4 | [`print/v2_spacer_x4.stl`](../print/v2_spacer_x4.stl) | standing up, **100 %** (squeezed by the bolts) |
| 3 | Holder plate | 1 | [`print/v2_holder.stl`](../print/v2_holder.stl) | plate face down, 4 walls, 30–50 % |
| 4a | Cap, rocker upright (33.1 tall) | 1 | [`print/v2_cap_rocker_upright.stl`](../print/v2_cap_rocker_upright.stl) | roof on the bed, 3–5 walls, 15–25 % |
| 4b | Cap, rocker sideways (31.7 tall) | 1 | [`print/v2_cap_rocker_sideways.stl`](../print/v2_cap_rocker_sideways.stl) | same |

Both caps fit the same base, spacers and holder. Upright: the switch stands in the empty corner beside the XIAO. Sideways: it lies over the far end of the XIAO, so the sensor wires must lie flat there (2.5 mm of room). Cap sheet for the sideways one: [`drawings/probe_v2_cap_rocker_side_sheet.pdf`](../drawings/probe_v2_cap_rocker_side_sheet.pdf).

<p align="center"><img src="images/render_v2_assembled.png" width="38%" alt="Rocker upright"> <img src="images/render_v2_assembled_sideways.png" width="38%" alt="Rocker sideways"></p>

- 0.2 mm layers, no supports. The STLs already lie the right way.
- **Walls matter more than infill.** With a 0.4 mm nozzle, 4 walls is about 1.6 mm of solid plastic around every hole. Exact percentages don't matter.
- The holder's pocket ceiling is an 18.8 mm bridge and the cap's USB window a 13.4 mm bridge: both print without supports.
- **PLA goes soft at about 55 °C.** For hot motors, print the cap and holder in PETG.

## Aluminium base (for calibration and real machines)

![Sheet 2: aluminium base](images/sheet-2.png)

1. **Waterjet** [`aluminium_base/v2_base_aluminium_waterjet_outline_only.dxf`](../aluminium_base) from **8 mm aluminium** (6061 or similar). Units are mm, size 45 × 36. Both faces must be flat. The other DXF (with holes) is only for a shop that cuts small holes in 8 mm cleanly.
2. Print **sheet 7** of the drawing at 100 % and check its 50 mm line. Glue the template on top (notch on the notch) and centre-punch the 7 crosses.
3. Drill press, all **through** and square: C 4.2 mm, S1/S2 2.4 mm, L1–L4 3.4 mm.
4. Tap **C** with an **M5 × 0.8** tap all the way through. Any tap works, because the hole is open at both ends. Use cutting oil and back off every half turn.
5. Turn it over. Countersink **L1–L4 to Ø6.5** and **S1/S2 to Ø4.2** until the screw heads sit flush.
6. From the top, screw in an **M5 × 3 grub screw** (set screw, 2.5 mm hex key; M5 × 4 also works) until it is flush or a hair below, with one drop of blue threadlocker on a clean, oil-free thread. It is the stud stop and gives the sensor a flat floor. A normal M5 screw can't do this: its head would lift the sensor.
7. Deburr. The bottom stays flat: it sits on the machine.

| Hole | x | y | Drill | Then | For |
|---|---|---|---|---|---|
| C | 0 | 0 | 4.2 | tap M5 × 0.8 through | stud + grub screw |
| S1 / S2 | −1.80 / −1.80 | −11.00 / 11.50 | 2.4 | countersink Ø4.2 below | sensor, M2 × 12 |
| L1 / L2 | −16.50 / 16.50 | 12.00 | 3.4 | countersink Ø6.5 below | M3 × 16 |
| L3 / L4 | −16.50 / 16.50 | −12.00 | 3.4 | countersink Ø6.5 below | M3 × 16 |

Origin = stud axis. +y points to the USB-C side, which the small R1 notch in the edge marks.

> **Stud check:** there are 5.0 mm of M5 thread under the grub screw. Screw the stud into the shaker and measure how much of its M5 end sticks out: **4.5 mm or less**, or the probe cannot sit flat. Hand tight only (max 10 in-lb). The kit's 081A08 stud is 10-32, which sits loose in M5, so use a stud with an M5 end. No M5 tap? A machine shop does steps 3–6 in minutes.

![Sheet 7: 1:1 drilling template](images/sheet-7.png)

## PLA base (bench only)

![Sheet 3: PLA base](images/sheet-3.png)

Same holes as the aluminium base. Printed plastic can't hold a thread, so the centre has a hex pocket for an **M5 nut** (8 mm across flats, 4 mm thick). All bases are M5 (the user's choice), so one stud fits all three; the aluminium base is the one for real measurements. Do this **first**, before the sensor goes on:

1. Drop the nut into the hex pocket, flat on the floor. The hex stops it turning.
2. Kapton tape over the nut, so no glue gets into its thread.
3. Fill the pocket with 5-min epoxy, flush, and scrape it flat. The epoxy only locks the nut; the grip comes from its thread.
4. Later the stud comes up through the floor into the nut: turn the whole probe by hand, hand tight.

![PLA base: the nut waits for the stud](images/diagram_pla_base_nut_or_insert.svg)

The thin hard epoxy and the Kapton film don't damp the signal in our band (up to 1.6 kHz); soft or thick layers would. The weak part here is the PLA itself, which is why this base is for bench tests only.

**Brass insert instead of the nut:** [`print/v2_base_PLA_insert_45x36x8.stl`](../print/v2_base_PLA_insert_45x36x8.stl) has a straight Ø6.4 hole in the **bottom** face, 6.8 mm deep, with 1.2 mm of plastic left above it under the sensor. It is sized for the **M5 × 6 × 7** insert from the kit (M5 thread, 6 long, 7 outside). Base upside down on the table, insert on the hole, press it in with a hot soldering iron (no solder) until it is flush with the bottom. The stud then screws into the insert from below. Another insert: change `INS_*` in [`cad/probe_v2.py`](../cad/probe_v2.py) and run the scripts again. The aluminium base needs neither: its tapped thread holds the stud, and the magnet's M5 stud goes into the same hole.

## Holder plate and spacers

![Sheet 4: holder and spacers](images/sheet-4.png)

## Cap

![Sheet 5: cap](images/sheet-5.png)

<p align="center"><img src="images/render_v2_cap_top.png" width="45%" alt="Cap top: small X/Y/Z key and charge sign"></p>

The top is minimal, engraved 0.5 mm deep: a small **X / Y / Z** key and a **charge sign** over the USB-C port. No holes, so the cap stays closed (no vent is needed: the electronics only warm it by a few °C). The long sides are parallel to X, which is how you read the mounting angle. See [axes and mounting](04-axes-mounting-calibration.md).
