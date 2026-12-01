# Station virtual test bench

| Group | Check | Result | Detail |
|---|---|---|---|
| 1 Fit | bank (fattest: 160.5 x 68.5 x 27) touches no housing part | PASS | clear |
| 1 Fit | Pi 5 + cooler touches no housing part | PASS | clear |
| 1 Fit | ESP32 touches no housing part | PASS | clear |
| 1 Fit | housing parts don't overlap | PASS | tray, shelf, lid, grip clear |
| 1 Fit | bank tunnel | PASS | 70 wide for 68 (1.0 each side), 28.0 tall for 25.5 (up to 27 allowed) |
| 1 Fit | bank ports inside the right face | PASS | port face 4.0 mm inside (protected, plugs still go in) |
| 1 Fit | air gap over the Pi fan | PASS | 5.4 mm under the lid vents |
| 1 Fit | USB stack under the lid | PASS | 2.9 mm |
| 1 Fit | Pi holes on the standoffs | PASS | 58 x 49 pattern, M2 self-tapping into 1.6 pilots (board holes 2.7) |
| 1 Fit | sizes not measured by hand | WARN | Pi 5 port heights and cooler size from drawings; ESP32 52 x 29 from your photo; bank 160 x 68 x 25.5 from the spec. Room is left everywhere, but measure before printing |
| 2 Paths | USB-A plug (35 mm) into the Pi clears the ESP32 and its cradle | PASS | 2.6 mm to spare |
| 2 Paths | front channel for the USB-C + micro-HDMI plugs | PASS | 24.5 mm in front of the Pi (straight plugs about 20 mm; right-angle plugs give more room) |
| 2 Paths | HDMI exit in the lid, right above the HDMI 0 plug | PASS | 26 x 14 mm: a full-size HDMI plug (about 21 x 11) passes; HDMI 0 at x = 37.0 |
| 2 Paths | power cable notch (bank USB-A -> Pi USB-C) | PASS | 10 mm wide, open at the top: drop the cable in before the lid goes on |
| 2 Paths | USB-C plug into the ESP32 (towards the front) | PASS | 22.5 mm of room |
| 2 Paths | bank slides out of the right end like a drawer, under the right grip | PASS | free all the way |
| 2 Paths | plugs in the bank's ports (USB-A, micro-USB) clear the right grip | PASS | right grip starts 10 mm above the plugs |
| 2 Paths | cable channel behind the right-grip bracket | PASS | 8 mm between wall and bracket: the bank -> Pi cable goes up here into the notch |
| 2 Paths | grips clear the monitor | PASS | right bar 46 mm from the monitor's right side |
| 3 Screws | grip: 4 x M3 x 16 countersunk, nuts flush inside the left wall | PASS | tip at x = 8.0, wall inner face x = 8.0: nothing sticks into the drawer or the Pi room |
| 3 Screws | right grip: 4 x M3 x 16 countersunk in counterbores, nuts flush inside the corner blocks | PASS | tip at x = 163.0 = inner face of the blocks; bolts below the lid-screw pilots |
| 3 Screws | lid: 4 x M3 countersunk into 2.6 pilots, 12 deep | PASS | M3 x 10 to 12 (self-tapping) or M3 heat-set inserts later |
| 3 Screws | shelf: 4 x M2 x 6 into the tunnel walls; Pi: 4 x M2 x 8 | PASS | M2 self-tapping into 1.6 pilots |
| 3 Screws | cold shoe on the lid | WARN | slot 19.0 wide x 2.2 tall, throat 12.6: standard shoe size, not checked on the real tilt arm |
| 3 Screws | or a 1/4-20 screw straight up into the monitor | PASS | 6.6 mm hole in the middle of the shoe |
| 4 Use | doesn't tip over easily | PASS | centre of mass at z = 69 mm; tips at 38 deg forward, 36 deg back, 51 deg sideways |
| 4 Use | total mass (rough) | PASS | about 1.28 kg with the monitor and bank |
| 4 Use | vents for the Pi fan | PASS | 2010 mm2 open (a 40 mm fan is about 1257 mm2): top over the fan, back, right |
| 4 Use | grip finger gap | PASS | 29 mm left, 29 mm right, bars dia 32 |
| 4 Use | width with both grips | PASS | 310 mm (box 172) |
| 5 Print | tray: one valid solid, fits a 220 mm bed | PASS | 172 x 104 x 59 mm, 173 cm3 solid |
| 5 Print | shelf: one valid solid, fits a 220 mm bed | PASS | 164 x 98 x 29 mm, 47 cm3 solid |
| 5 Print | lid: one valid solid, fits a 220 mm bed | PASS | 172 x 104 x 7 mm, 50 cm3 solid |
| 5 Print | left grip: one valid solid, fits a 220 mm bed | PASS | 61 x 40 x 110 mm, 113 cm3 solid |
| 5 Print | right grip: one valid solid, fits a 220 mm bed | PASS | 77 x 100 x 106 mm, 111 cm3 solid |
| 5 Print | tray: no long bridges | PASS | drawer opening is open at the top (the shelf flange closes it); SD slot 20 mm bridge |
| 5 Print | shelf: flat on the bed | PASS | standoffs, cradle and the right flange print upward; no supports |
| 5 Print | lid: flat on the bed, shoe up | PASS | shoe lips overhang 3.2 mm; no supports |
| 5 Print | left grip: standing, bar up | PASS | the two arms bridge about 21 mm from the bar to the flange; PETG |
| 5 Print | right grip: standing on the bracket, bar up | PASS | flat bottom on the bed; bolt holes horizontal; PETG |
