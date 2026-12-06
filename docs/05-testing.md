# 5. Testing

[← back to the README](../README.md)

## Virtual test bench (done)

`cad/verify_v2.py` checks the CAD before anything is printed. Result: **44 checks, 0 fail, 2 warnings** (rocker sizes from photos; rocker clips on a 2 mm wall not tested). Full report: [`cad/check/report_v2.md`](../cad/check/report_v2.md).

| Group | What is checked |
|---|---|
| Interference | every pair of parts and screws, with both bases: nothing overlaps |
| Paths | the cap lowers onto the base without touching anything, the USB-C plug (rubber 12 × 6.5) goes fully in, the rocker sticks out of the +x wall and its frame sits on the flat face |
| Screws | M3 × 16 fully in its nut (tip flush, the battery sits on top), M2 × 12 through its nut, M2 × 6 thread length, bottom flat |
| Fit | chip on the stud axis, room for the sensor wires, board touches nothing, 4.8 mm of stud thread, gaps to the cap wall |
| Print | bridges ≤ 20 mm, each part one valid solid |
| Spare room | battery 1.1 mm (width), 2.0 (length), 2.1 (thickness); XIAO 1.3 / 2.6; rocker 0.4 to the roof, 0.7 to the XIAO, 0.6 to the wall, tabs 2.5 above the plate; sensor 1.5 per side; USB plug 0.7 per side |
| Mass | ≈ 71 g aluminium, ≈ 53 g PLA (shaker limit 250 g) |

![Cut through the middle, PLA base](images/render_v2_section_pla.png)

## Measure before printing

The model uses datasheet or typical values for these. Every one has spare room built in (table above), so you can print without measuring. If a part doesn't fit, measure it with calipers, change the number in [`cad/probe_v2.py`](../cad/probe_v2.py), and run the scripts again:

| What | Value in the model |
|---|---|
| WCMCU sensor board | from photos (±0.5): holes 22.5 apart, pin row 8.0 from the hole line, chip 1.8 toward the pins and 0.25 toward VCC from the hole middle |
| LiPo 602030 | 20 × 30 × 6, wires leave near one corner of the short end |
| USB-C plug rubber | at most 12 × 6.5 mm |
| Rocker KCD11 | hole 13.5 × 8.5 (shop); frame 15 × 10.4, about 19 long, 4.2 outside the wall (from photos, ±1 mm) |
| XIAO BAT pads | over the window under the XIAO (x 4.5 to 16, y −4 to 6) |

```bash
pip install cadquery ezdxf shapely matplotlib vtk
python3 cad/verify_v2.py          # test bench  -> cad/check/report_v2.md
python3 cad/export_render_v2.py   # STEP, STL, DXF, renders
python3 cad/drawings_v2.py        # drawings/probe_v2_drawings_8_sheets.pdf
```

## Real tests (to do)

| Test | How | Pass |
|---|---|---|
| Radio, bench | `vibbox_probe_xiao_c6` + `vibbox_station_web_test`, cap on | every block MATCH, 0 lost |
| Range | same, through walls | note the distance where packets start to drop |
| Tap test | screw the probe onto something heavy; tap next to it with a screwdriver handle, then tap the cap; repeat with the cap off and on a magnet | no sharp peak below 1600 Hz that appears only when you tap the probe |
| Shaker 699B02 | 159.2 Hz, 1.00 g RMS, Z up | Z = 1.00 g RMS ± 3 %, peak at 159.2 Hz, peak ÷ RMS ≈ 1.41, X and Y near 0 |
| Gravity flip | X and Y up / down | write down k and the offset for each axis |

| Result | Value |
|---|---|
| Tap test: lowest peak (stud) | |
| Tap test: lowest peak (magnet) | |
| Shaker: Z RMS / k | |
| X: up / down / k / offset | |
| Y: up / down / k / offset | |
| Range through walls | |
