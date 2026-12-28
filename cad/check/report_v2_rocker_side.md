# Test bench report: VibBox probe v2 (switch: rocker_side, cap 31.7 tall)

**Result: PASS**: 53 checks, 0 fail, 6 warning.


## 1 Interference

| Check | Result | Detail |
|---|---|---|
| alu base: 28 items, 378 pairs | PASS | no overlap |
| pla base: 28 items, 378 pairs | PASS | no overlap |
| ins base: 28 items, 378 pairs | PASS | no overlap |

## 2 Paths

| Check | Result | Detail |
|---|---|---|
| cap lowers onto the base from 30 mm (rocker snapped in) | PASS | never touches anything |
| USB-C plug (rubber 12 x 6.5) fully in | PASS | plug clears cap, holder and battery |
| plug reaches the receptacle | PASS | receptacle mouth 2.2 mm inside the outer wall face; rubber enters the 13.4 x 7.4 window |
| rocker sticks out of the +x wall | PASS | rocker 4.2 mm proud of the wall |
| rocker frame sits on the flat wall | PASS | 15.0 of 15.0 mm on the flat face; the corner end stands off 0.0 mm |
| rocker clips: wall thickness | WARN | wall 2.0 mm at the hole (KCD11 clips usually take about 1-2 mm panels; not tested) |

## 4 Fit

| Check | Result | Detail |
|---|---|---|
| sideways rocker: sensor wires pass under it | WARN | 2.5 mm between the XIAO board and the rocker: lay the wires flat there |

## 2 Paths

| Check | Result | Detail |
|---|---|---|
| rocker sizes | WARN | from photos against a caliper scale, +-1 mm: measure before the final print |

## 3 Screws

| Check | Result | Detail |
|---|---|---|
| M3 x 16 (4x): full nut engagement, nothing sticks up | PASS | tip z=16.0, nut z=13.4..15.8, plate top z=16.0 (nut sits 0.2 below the top) |
| M3: still >= 75 % engaged if the head stays 0.5 proud | PASS | 87 % of the nut height |

## 5 Print

| Check | Result | Detail |
|---|---|---|
| M3 nut drops into its recess by hand | PASS | recess 5.8 AF for a 5.5 AF nut; floor under the nut 1.4 mm |

## 3 Screws

| Check | Result | Detail |
|---|---|---|
| M2 x 12 (2x): through the nut | PASS | tip z=12.0, nut top z=11.5; tip under the pocket ceiling z=14.5 |
| M2 x 6 (3x): thread in the plate | PASS | wall 2.0 + gap 0.5, so 3.5 mm in a 7 mm pilot |
| bottom stays flat | PASS | all heads countersunk from below, flush |

## 4 Fit

| Check | Result | Detail |
|---|---|---|
| chip on the stud axis | PASS | chip centre at (0.0, 0.0) |
| room for sensor wires under the plate | PASS | 4.6 mm above the board top inside the pocket, 2.1 mm outside it |
| board never touches holder or cap | PASS | tallest part (nut) z=13.4, pocket ceiling z=14.5 |
| aluminium base: stud thread room | PASS | 5.0 mm of M5 under the grub screw; the stud's M5 end must stick out <= 4.5 mm |
| insert base: stud thread room | PASS | M5 insert 6.0 mm long (stud needs <= 4.5); hole 6.4, 6.8 deep, 1.2 mm of plastic above it under the sensor |
| PLA nut base: stud thread room | PASS | M5 nut 4 mm thick at z 1.5-5.5, epoxy above it |
| all bases are M5 | WARN | the user's choice: the 081A08 shaker stud is 10-32, which sits loose in M5; the shaker needs a stud with an M5 end |
| insert base: insert size | WARN | sized for the kit's M5 x 6 x 7 insert (hole 6.4 straight): test-fit, kits vary |
| sensor pin strip under the holder | PASS | strip + pin stubs end at z 13.4; with 1 mm for the wires 0.8 mm under the 3.2 mm channel ceiling (plate left above it: 0.8 mm) |
| WCMCU sensor sizes | WARN | from photos (+-0.5 mm): holes 22.5 apart; measure them before the final print |
| holder clear of the cap wall | PASS | gap 0.50 mm (x), 0.50 mm (y) |
| battery, XIAO (incl. USB port), spacers >= 0.2 mm from the wall | PASS | all clear |
| spare: battery width (wall to rib) | PASS | 1.1 mm |
| spare: battery length | PASS | 2.0 mm |
| spare: battery thickness (to cap roof) | PASS | 7.7 mm |
| spare: XIAO width (rib to wall) | PASS | 1.3 mm |
| spare: XIAO height (to cap roof) | PASS | 8.2 mm |
| spare: rocker body to the cap roof | PASS | 0.4 mm |
| spare: rocker body above the XIAO parts | PASS | 0.9 mm |
| spare: rocker to the -y wall | PASS | 2.2 mm |
| spare: rocker tabs above the plate | PASS | 7.6 mm |
| spare: rocker frame above the +x cap screw head | PASS | 4.0 mm |
| spare: rocker tab ends to the XIAO stop rib (x) | PASS | 1.6 mm |
| spare: sensor board, each side in the pocket | PASS | 0.6 mm |
| spare: USB plug rubber, each side in the window | PASS | 0.7 mm |

## 5 Print

| Check | Result | Detail |
|---|---|---|
| holder: pocket bridge | PASS | plate face down, pocket ceiling bridges 13.2 mm across (max 20) |
| cap: USB window bridge | PASS | roof down, window bridges 13.4 mm |
| thin rib between battery and XIAO | PASS | 0.8 mm wide (min 0.8 for a 0.4 nozzle) |
| base_PLA: one valid solid | PASS | 1 solid, 12.00 cm3 |
| base_PLA_insert: one valid solid | PASS | 1 solid, 12.21 cm3 |
| holder: one valid solid | PASS | 1 solid, 3.18 cm3 |
| cap: one valid solid | PASS | 1 solid, 9.24 cm3 |
| spacer: one valid solid | PASS | 1 solid, 0.12 cm3 |

## 6 Mass

| Check | Result | Detail |
|---|---|---|
| aluminium base, all parts | PASS | 70 g (shaker 699B02 max 250 g) |
| PLA base, all parts | PASS | 53 g |
| overall size | PASS | 45 x 36 x 31.7 mm |

## Mass breakdown (g)

- base alu: 33.3
- base PLA: 14.9
- holder: 3.9
- 4 spacers: 0.6
- cap: 11.7
- LiPo 602030: 6.5
- XIAO C6: 2.0
- sensor board: 1.2
- switch: 2.0
- 4 x M3x16 + nuts: 5.0
- 2 x M2x12 + nuts: 1.2
- 3 x M2x6: 0.8
- wires, tape, epoxy: 1.5
