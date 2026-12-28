# 3. Assembly and wiring

[← back to the README](../README.md)

![Sheet 8: assembly](images/sheet-8.png)

## Hardware

| Item | Qty | Part | Holds | Nut? |
|---|---|---|---|---|
| 9 | 4 | M3 × 16 countersunk | base → spacer → holder | ✅ M3 nut in a flush recess on top (item 11) |
| 10 | 2 | M2 × 12 countersunk | sensor board → base | ✅ M2 nut on top of the board |
| 12 | 3 | M2 × 6 pan head | cap → holder edge, from the sides | ❌ cuts its own thread in the plastic |
| 13 | 1 | M5 × 3 grub screw (set screw) | stud stop (aluminium base) | ❌ goes into the tapped hole, flush |
| 14 | 1 | M5 hex nut, or M5 × 6 × 7 insert | stud thread (PLA bases only) | glued / pressed into the base |

Electronics: XIAO ESP32-C6, WCMCU-LIS3DH sensor board (LIS3DSH chip; a GY-291 ADXL345 also works), LiPo 602030 (300 mAh, with protection board), mini rocker switch KCD11 (2 tabs). Also: Kapton tape, hard 5-min epoxy, 1.1 mm double-sided foam tape, 28–30 AWG silicone wire. Full list: [BOM.csv](../BOM.csv).

## Wiring

| Sensor pin | XIAO ESP32-C6 |
|---|---|
| VCC | 3V3 |
| GND | GND |
| CS | D3 (GPIO21) |
| SCL | D8 (GPIO19, SCK) |
| SDA | D10 (GPIO18, MOSI) |
| SDO | D9 (GPIO20, MISO) |

- **Battery:** LiPo red → rocker tab 1. Rocker tab 2 → **BAT+** (pad under the XIAO). LiPo black → **BAT−**. Never to 5V or 3V3, and check the + / − marks on the pads.
- The **rocker switch** (KCD11, 2 tabs, either way round) is the battery on/off. It snaps into a hole in the +x wall of the cap, in the free corner next to the XIAO. The XIAO has no power switch and the LiPo has no plug (cut it off, one wire at a time), so without it the probe is always on. **The battery charges only with the switch ON.**
- Heat-shrink on both tabs: they carry battery +, and the sensor wires pass close by.
- Check before closing: USB unplugged, run [`vibbox_probe_xiao_c6`](../firmware/vibbox_probe_xiao_c6), press **I**: the XIAO LED blinks once a second. **O**: off.
- Sensor wires go up through the **wire hole** in the holder (lower right). The BAT+ and BAT− wires go down through the **window under the XIAO** (the BAT pads face down into it), under the plate, and up the wire hole.
- Why the cap is taller (33.1 instead of 26.1): the rocker is about 19 mm long and stands upright inside. The base, spacers, holder and bolts are unchanged. There is also a sideways cap (31.7 tall): the rocker lies flat over the far end of the XIAO, so lay the sensor wires flat under it. Both caps use the same holder. A small slide switch (SS12D00G4) still fits a low cap: run the scripts with `VIBBOX_SWITCH=slide` (or `rocker_side` for the sideways cap).
- Use thin silicone wire, about 6 cm, and put a dab of epoxy on every joint (vibration).

## Build order

<p align="center"><img src="images/render_v2_open.png" width="60%" alt="Inside, cap off"></p>

1. Make the base ([aluminium or PLA](02-make-the-parts.md)).
2. **Sensor (WCMCU board):** no heat on the pins. Leave the black pin strip on; cut the long pins about 1 mm above it with flush cutters, and snip the pins on the back flush with the board. Solder the 6 wires to the pin stubs (VCC, GND, SCL, SDA, SDO, CS). The holder has a deeper channel over the strip.
3. Kapton tape on the base top (poke the S1/S2 holes through). Thin hard epoxy (it also fills over the cut pins on the back). Board on top: pins toward +x, **VCC end toward −y** (next to the wire hole), holes over S1/S2, so **the chip sits over the centre hole**. 2 × M2 × 12 from below, nuts on top, snug. Let it cure for 24 h.
4. **Rocker:** solder a 6 cm wire on each tab, heat-shrink. Push the wires, then the switch, through the cap hole from outside until it clicks (**I** at the top).
5. Sensor wires up through the wire hole. Then the 4 spacers and the holder on top. **Nut first:** drop an M3 nut into each hex recess on top of the holder (a strip of tape over them stops them falling out). Then **4 × M3 × 16 from below** and turn the **bolt**: the nut can't turn in its hex, so it pulls itself down. The bolt ends flush with the top on purpose (the battery and the XIAO sit over the nuts), so a nut can't be started on it afterwards. Nut won't go in? Press it in with a warm soldering iron tip for 2 s.

   ![One corner: nut first, turn the bolt](images/diagram_m3_corner_nut_first.svg)

   Later option: M3 brass heat-set inserts pressed into the holder instead of the nuts, so there is nothing to hold. The plate is 4 mm thick, so the insert can be at most 4 mm long; send its size and the holder gets matching holes.
6. **Battery** on foam tape on the left half, wire end toward −y. Join red to rocker tab 1.
7. **XIAO:** sensor wires on top, BAT+ / BAT− below (down the window, up the wire hole). BAT+ to rocker tab 2, BAT− to battery black. Foam tape (kept off the BAT pads), push it against the stop, USB-C at the +y wall.
8. Flash [`firmware/vibbox_probe_xiao_c6`](../firmware/vibbox_probe_xiao_c6) and test with [`vibbox_station_web_test`](../firmware/vibbox_station_web_test) **before closing**.
9. Cap on (fold the wires in), 3 × M2 × 6 from the sides.
10. [Calibrate](04-axes-mounting-calibration.md#calibration).

![Sheet 6: wiring and build order](images/sheet-6.png)

## Firmware (Arduino IDE, esp32 boards 3.x)

| Sketch | Board | Status |
|---|---|---|
| `vibbox_probe_xiao_c6` | XIAO ESP32-C6 + ADXL345 (board "XIAO_ESP32C6", USB CDC On Boot: Enabled) | v0.6: ADXL345, LIS3DH or LIS3DSH (found by itself; LIS3DH 1344 readings/s, LIS3DSH 1600/s, both ±8 g). Runs on the XIAO (battery + switch tested); sends a simulated 40 Hz wave until a working sensor answers |
| `adxl345_live_test` | XIAO ESP32-C6 **or** ESP32 devkit + ADXL345: live X / Y / Z in g, no station needed | compiles for both, not run yet |
| `xiao_adxl345_wire_finder` | XIAO ESP32-C6 + ADXL345: finds swapped or missing wires when the chip ID is 0x00 / 0xFF | compiles, not run yet |
| `vibbox_station_web_test` | ESP32 devkit (receiver) | works: own Wi-Fi "VibTest", page at http://192.168.4.1 |
| `vibbox_probe_adxl345_test` | ESP32 devkit + ADXL345 | works (speaker test peaks at 200, 600, 1000 Hz) |
| `vibbox_probe_test` | ESP32 devkit + MPU-9250 | works |
| `adxl345_i2c_check` | ESP32 devkit | quick "is the sensor alive" test |

ESP-NOW protocol: channel 1, MAGIC 0xB5. The receiver broadcasts a beacon (the probe learns its address, no typing), then each block goes as an info packet plus 103 data packets, with up to 3 rounds of resends for missing packets. Details in [`firmware/README.txt`](../firmware/README.txt).
