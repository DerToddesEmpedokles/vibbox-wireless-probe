# 6. Station housing

One portable box that holds the **Raspberry Pi 5**, the **receiver ESP32** and the **Anker power bank**, with the **FEELWORLD LUT6E** monitor on top and a grip on each side. Turn it on and the screen shows the graphs and the fault class.

<p align="center">
  <img src="../station/images/station_assembled.png" width="46%" alt="Station with monitor and both grips">
  &nbsp;
  <img src="../station/images/station_exploded.png" width="30%" alt="Exploded view">
</p>

**Status:** designed and checked in CAD (station test bench: 40 checks, 0 fail, 2 warnings for sizes not measured by hand). Not printed yet.

| | |
|---|---|
| Box | 172 × 104 × 62 mm (+ 4 mm cold shoe) |
| With both grips | 310 mm wide |
| Weight (estimate) | ≈ 1.3 kg with monitor and bank |
| Tips over | only past ≈ 36° (forward or back) |
| Files | [`station/print/`](../station/print) (STL + STEP), [`station/drawings/station_drawings_3_sheets.pdf`](../station/drawings/station_drawings_3_sheets.pdf), CAD in [`station/cad/`](../station/cad) |

## Inside

![Cut through the middle](../station/images/station_section.png)

- **Bottom:** the power bank lies in a **drawer** (70 × 28 mm tunnel) and slides in from the right end, ports out. Its ports sit 4 mm inside the box, so they are protected but easy to plug into. Pull it out a few cm to press its button and see its LEDs.
- **Shelf:** a separate printed plate on top of the drawer. It carries the Pi 5 on 4 standoffs and the ESP32 in a cradle that holds it by its pin rows. Its right edge is a flange that closes the upper right end, so the tray has no long bridge to print.
- **Lid:** vents right over the Pi's fan, a **cold shoe** for the monitor's tilt arm (or a 1/4" screw straight into the monitor), and an exit for the HDMI cable.
- **Vents:** top, back and right; about 2000 mm² open, more than the fan's own intake. Unlike the probe, the station needs them: the Pi 5 runs warm.

![Inside, lid off](../station/images/station_inside.png)

## Grips

- **Left grip:** a bar from the table up beside the monitor, bolted to the thick left wall (4 × M3 × 16, nuts flush inside).
- **Right grip:** on a bracket above the drawer, so the bank still slides out underneath and its plugs stay free. The bracket stands 8 mm off the wall: the bank-to-Pi power cable goes up behind it into the notch.

![Right end](../station/images/station_right_end.png)

## Print

| Part | Size | Print |
|---|---|---|
| tray | 172 × 104 × 59 | floor down, 3 walls, 20 % |
| shelf | 164 × 98 × 29 | flat, 3 walls, 25 % |
| lid | 172 × 104 × 7 | flat, shoe up, 3 walls, 20 % |
| left grip | 61 × 40 × 110 | standing, 4 walls, 40 % |
| right grip | 77 × 100 × 106 | standing on its bracket, 4 walls, 40 % |

PETG is best (the Pi warms the box); PLA is fine indoors. All parts fit a 220 × 220 mm bed, no supports.

## Hardware

| Qty | Part | For |
|---|---|---|
| 8 | M3 × 16 countersunk + 8 M3 nuts | both grips |
| 4 | M3 × 10–12 (self-tapping into the plastic) | lid |
| 8 | M2 × 6–8 (self-tapping) | shelf (4), Pi 5 (4) |
| 1 | USB-A to USB-C cable, short and thick, 3 A | bank → Pi power |
| 1 | USB-A to USB-C cable, 10–15 cm | Pi → ESP32 |
| 1 | micro-HDMI to HDMI cable (check the one that came with the monitor) | Pi → monitor |

## Build order

![Sheet 3](../station/drawings/station-sheet-3.png)

1. Print the 5 parts.
2. **Nuts first:** press 4 M3 nuts into the pockets inside the left wall and 4 into the right corner blocks. Tape over them. Bolt both grips on.
3. ESP32: push its pins into the two cradle slots on the shelf.
4. Pi 5 on the standoffs, USB end toward the ESP32, 4 × M2.
5. Shelf into the tray, 4 × M2. Plug the Pi → ESP32 USB cable.
6. Power cable: Pi USB-C along the front, out through the notch at the right end, down the channel behind the right-grip bracket, into the bank's USB-A port.
7. HDMI cable: Pi micro-HDMI 0 (the one nearer the USB-C) up through the lid exit.
8. Lid on, 4 × M3. Slide the monitor's tilt arm into the cold shoe, plug in the HDMI cable.
9. Bank into the drawer, ports out. Plug in the power cable: the Pi starts.

## Power

- The Anker gives **5 V / 3 A** per USB-A port. Raspberry Pi says the Pi 5 works well on 3 A with low-power USB devices; it then limits its USB ports to 600 mA in total, which is plenty for the ESP32.
- Use a **short, thick** cable for the Pi; a thin one drops the voltage.
- The monitor runs on its **own NP-F battery** and will usually run out before the bank. Keep a spare.
- Charge the bank (micro-USB **INPUT**) with the station off.

## Measure before printing

The sizes below come from drawings, the spec or a photo, not from a ruler. Room is left everywhere, but check them:

- Pi 5 port positions and heights, Active Cooler height (from Raspberry Pi drawings).
- ESP32 board: about 52 × 29 mm, pin rows 25.4 mm apart (from your photo).
- Bank thickness (spec 25.5 mm; the drawer takes up to 27).
- The tilt arm's shoe foot (the lid's shoe is the standard size: slot 19 × 2.2 mm, throat 12.6 mm). If it doesn't fit, use the 1/4" hole instead.

## Next

The receiver code (ESP32 → Pi over USB) and the Pi program (graphs, the model, the full-screen page) come next.
