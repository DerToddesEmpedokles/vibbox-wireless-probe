# Test bench report: VibBox probe v2

**Result: PASS**: 36 checks, 0 fail, 0 warning.


## 1 Interference

| Check | Result | Detail |
|---|---|---|
| alu base: 28 items, 378 pairs | PASS | no overlap |
| pla base: 28 items, 378 pairs | PASS | no overlap |

## 2 Paths

| Check | Result | Detail |
|---|---|---|
| cap lowers onto the base from 30 mm | PASS | never touches anything |
| USB-C plug (rubber 12 x 6.5) fully in | PASS | plug clears cap, holder and battery |
| plug reaches the receptacle | PASS | receptacle mouth 2.2 mm inside the outer wall face; rubber enters the 13.4 x 7.4 window |
| switch lever sticks out of the notch | PASS | lever tip 1.8 mm proud of the wall |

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
| M2 x 12 (2x): through the nut | PASS | tip z=12.0, nut top z=11.3; tip under the pocket ceiling z=14.5 |
| M2 x 6 (3x): thread in the plate | PASS | wall 2.0 + gap 0.5, so 3.5 mm in a 7 mm pilot |
| bottom stays flat | PASS | all heads countersunk from below, flush |

## 4 Fit

| Check | Result | Detail |
|---|---|---|
| chip on the stud axis | PASS | chip centre at (0.0, 0.0) |
| room for sensor wires under the plate | PASS | 4.8 mm above the board top inside the pocket, 2.3 mm outside it |
| board never touches holder or cap | PASS | tallest part (nut) z=11.3, pocket ceiling z=14.5 |
| stud thread room (081A08) | PASS | 4.8 mm of 10-32 under the set screw; the stud's 10-32 end must stick out <= 4.5 mm |
| holder clear of the cap wall | PASS | gap 0.50 mm (x), 0.50 mm (y) |
| battery, XIAO (incl. USB port), spacers >= 0.2 mm from the wall | PASS | all clear |
| spare: battery width (wall to rib) | PASS | 1.1 mm |
| spare: battery length | PASS | 2.0 mm |
| spare: battery thickness (to cap roof) | PASS | 2.1 mm |
| spare: XIAO width (rib to wall) | PASS | 1.3 mm |
| spare: XIAO height (to cap roof) | PASS | 2.6 mm |
| spare: switch height (to plate relief) | PASS | 2.4 mm |
| spare: sensor board, each side in the pocket | PASS | 1.5 mm |
| spare: USB plug rubber, each side in the window | PASS | 0.7 mm |

## 5 Print

| Check | Result | Detail |
|---|---|---|
| holder: pocket bridge | PASS | plate face down, pocket ceiling bridges 18.8 mm (max 20) |
| cap: USB window bridge | PASS | roof down, window bridges 13.4 mm |
| thin rib between battery and XIAO | PASS | 0.8 mm wide (min 0.8 for a 0.4 nozzle) |
| base_PLA: one valid solid | PASS | 1 solid, 11.85 cm3 |
| holder: one valid solid | PASS | 1 solid, 3.07 cm3 |
| cap: one valid solid | PASS | 1 solid, 7.74 cm3 |
| spacer: one valid solid | PASS | 1 solid, 0.12 cm3 |

## 6 Mass

| Check | Result | Detail |
|---|---|---|
| aluminium base, all parts | PASS | 67 g (shaker 699B02 max 250 g) |
| PLA base, all parts | PASS | 49 g |
| overall size | PASS | 45 x 36 x 26.1 mm |

## Mass breakdown (g)

- base alu: 33.3
- base PLA: 14.7
- holder: 3.8
- 4 spacers: 0.6
- cap: 9.8
- LiPo 602030: 6.5
- XIAO C6: 2.0
- GY-291: 1.5
- switch: 0.3
- 4 x M3x16 + nuts: 5.0
- 2 x M2x12 + nuts: 1.2
- 3 x M2x6: 0.8
- wires, tape, epoxy: 1.5
