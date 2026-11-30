# 3. Assembly and wiring

[← back to the README](../README.md)

![Sheet 8: assembly](images/sheet-8.png)

## Hardware

| Item | Qty | Part | Holds | Nut? |
|---|---|---|---|---|
| 9 | 4 | M3 × 16 countersunk | base → spacer → holder | ✅ M3 nut in a flush recess on top (item 11) |
| 10 | 2 | M2 × 12 countersunk | sensor board → base | ✅ M2 nut on top of the board |
| 12 | 3 | M2 × 6 pan head | cap → holder edge, from the sides | ❌ cuts its own thread in the plastic |
| 13 | 1 | 10-32 UNF set screw 1/8" | stud stop (aluminium base) | ❌ goes into the tapped hole |
| – | 1 | 10-32 UNF hex nut 3/8" | stud thread (PLA base only) | glued into the base |

Electronics: XIAO ESP32-C6, GY-291 ADXL345, LiPo 602030 (300 mAh, with protection board), slide switch SS12D00G4. Also: Kapton tape, hard 5-min epoxy, 1.1 mm double-sided foam tape, 28–30 AWG silicone wire. Full list: [BOM.csv](../BOM.csv).

## Wiring

| GY-291 pad | XIAO ESP32-C6 |
|---|---|
| VCC | 3V3 |
| GND | GND |
| CS | D3 (GPIO21) |
| SCL | D8 (GPIO19, SCK) |
| SDA | D10 (GPIO18, MOSI) |
| SDO | D9 (GPIO20, MISO) |

- **Battery:** LiPo red → slide switch → **BAT+** (pad under the XIAO). LiPo black → **BAT−**. Never to 5V or 3V3, and check the + / − marks on the pads.
- The **slide switch** is the battery on/off. The XIAO has no power switch and the LiPo has no plug, so without it the probe is always on. **The battery charges only with the switch ON.**
- Sensor wires go up through the **wire hole** in the holder (lower right). Switch wires go up through the **window under the XIAO**, where the BAT pads face down.
- Use thin silicone wire, about 6 cm, and put a dab of epoxy on every joint (vibration).

## Build order

<p align="center"><img src="images/render_v2_open.png" width="60%" alt="Inside, cap off"></p>

1. Make the base ([aluminium or PLA](02-make-the-parts.md)).
2. **GY-291:** remove the header pins (desolder, or cut them flush and file). Solder the 6 wires flat on the pads.
3. Kapton tape on the base top (poke the S1/S2 holes through). Thin hard epoxy. Board on top: pads toward −y, holes over S1/S2, so **the chip sits over the centre hole**. 2 × M2 × 12 from below, nuts on top, snug. Let it cure for 24 h.
4. **Switch:** solder 2 wires, shorten the pins, and epoxy it on the base at +x, lever pointing out (outline on sheet 7).
5. Sensor wires up through the wire hole, switch wires up through the XIAO window. Then the 4 spacers, then the holder on top, then **4 × M3 × 16 from below** into the nuts in the recesses (hold each nut with a finger).
6. **Battery** on foam tape on the left half, wire end toward −y. Join red to the switch wire.
7. **XIAO:** solder the sensor wires and BAT+ / BAT−. Foam tape (kept off the BAT pads), push it against the stop, USB-C at the +y wall.
8. Flash [`firmware/vibbox_probe_xiao_c6`](../firmware/vibbox_probe_xiao_c6) and test with [`vibbox_station_web_test`](../firmware/vibbox_station_web_test) **before closing**.
9. Cap on (notch over the switch lever), 3 × M2 × 6 from the sides.
10. [Calibrate](04-axes-mounting-calibration.md#calibration).

![Sheet 6: wiring and build order](images/sheet-6.png)

## Firmware (Arduino IDE, esp32 boards 3.x)

| Sketch | Board | Status |
|---|---|---|
| `vibbox_probe_xiao_c6` | XIAO ESP32-C6 + ADXL345 (board "XIAO_ESP32C6", USB CDC On Boot: Enabled) | written, not run on the XIAO yet |
| `vibbox_station_web_test` | ESP32 devkit (receiver) | works: own Wi-Fi "VibTest", page at http://192.168.4.1 |
| `vibbox_probe_adxl345_test` | ESP32 devkit + ADXL345 | works (speaker test peaks at 200, 600, 1000 Hz) |
| `vibbox_probe_test` | ESP32 devkit + MPU-9250 | works |
| `adxl345_i2c_check` | ESP32 devkit | quick "is the sensor alive" test |

ESP-NOW protocol: channel 1, MAGIC 0xB5. The receiver broadcasts a beacon (the probe learns its address, no typing), then each block goes as an info packet plus 103 data packets, with up to 3 rounds of resends for missing packets. Details in [`firmware/README.txt`](../firmware/README.txt).
