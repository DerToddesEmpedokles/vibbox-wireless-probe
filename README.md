# VibBox wireless vibration probe (v2)

A small battery probe that you screw (or stick with a magnet) onto a machine. It records vibration on 3 axes at 3200 samples per second, sends each block by radio (ESP-NOW) to a receiver, and a Raspberry Pi names the fault: normal, unbalance, misalignment, looseness or bearing.

This repo holds the **probe hardware** (CAD, drawings, printer files, the waterjet file for the aluminium base), the **station housing** for the Pi, receiver, power bank and monitor, and the probe and receiver test firmware.

<p align="center">
  <img src="docs/images/render_v2_assembled.png" width="44%" alt="Assembled probe">
  &nbsp;&nbsp;
  <img src="docs/images/render_v2_exploded.png" width="24%" alt="Exploded view">
</p>

**Status:** designed and checked in CAD (virtual test bench: 34 checks, 0 fail). Not printed or tested yet.

## Key numbers

| | |
|---|---|
| Size | **45 × 36 × 33.1 mm** (26.1 with the small slide switch) |
| Weight (estimate) | ≈ 67 g with the aluminium base · ≈ 49 g with the PLA bench base |
| Sensor | WCMCU-LIS3DH board with a LIS3DSH chip (now): 3 axes, 1600 samples/s, ±8 g, 16-bit, chip right over the stud. The GY-291 ADXL345 (3200 samples/s) is still an option: `VIBBOX_SENSOR=gy291` |
| Controller and radio | Seeed XIAO ESP32-C6, ESP-NOW (channel 1) |
| Battery | LiPo 602030, 300 mAh, charged over USB-C, on/off mini rocker switch (KCD11) in the cap |
| Mounting | M5 stud in all bases (aluminium: M5 tapped through + grub screw) or a magnet base with an M5 stud. The PCB 081A08 stud is 10-32 and sits loose in M5 |
| Screws | only M2 and M3 (plus one M5 grub screw, nut or insert for the stud) |

## What to send where

| You want to… | Use |
|---|---|
| **3D print** the parts | [`print/`](print): `v2_holder.stl`, a cap (`v2_cap_rocker_upright.stl` or `v2_cap_rocker_sideways.stl`), `v2_spacer_x4.stl` (print 4), and a bench base (`v2_base_PLA_45x36x8.stl` with an M5 nut, or `v2_base_PLA_insert_45x36x8.stl` with an M5 × 6 × 7 heat-set insert) |
| **Waterjet** the aluminium base | [`aluminium_base/v2_base_aluminium_waterjet_outline_only.dxf`](aluminium_base) (mm, from 8 mm plate). Then drill using sheet 2 and the 1:1 template on sheet 7 |
| **Print the drawings** | [`drawings/probe_v2_drawings_8_sheets.pdf`](drawings/probe_v2_drawings_8_sheets.pdf) (A4, print at 100 %) |
| Open it in **SolidWorks** | the `.step` files next to each STL/DXF, or the full assemblies in [`cad/check/`](cad/check) |
| **Flash** the probe | [`firmware/vibbox_probe_xiao_c6`](firmware/vibbox_probe_xiao_c6) (Arduino, board "XIAO_ESP32C6") |

Everything in one download: **Code → Download ZIP** at the top of this page.

## The design in one picture

![Cut through the middle](docs/images/render_v2_section_alu.png)

From the bottom: an **aluminium base** (the stud goes into it), the **ADXL345** glued and screwed on it right over the stud, **4 short spacers**, the **holder plate** with the **battery** (left) and the **XIAO** (right) side by side, and a **cap** that carries nothing. Base, spacers and plate are clamped by 4 M3 bolts into one stiff block.

## Contents

1. [Design: why it looks like this](docs/01-design.md): shape, aluminium base, stiffness and resonance, what was taken from other designs
2. [Making the parts](docs/02-make-the-parts.md): print settings, the aluminium base step by step, the PLA bench base
3. [Assembly and wiring](docs/03-assembly-and-wiring.md): hardware list, wiring, build order
4. [Axes, mounting and calibration](docs/04-axes-mounting-calibration.md): X/Y/Z, stud or magnet, the mounting angle, calibration
5. [Testing](docs/05-testing.md): virtual test bench, tap test, shaker check, what to measure before printing
6. [Station housing](docs/06-station.md): the box for the Pi 5, receiver ESP32, power bank and FEELWORLD monitor, with two grips
7. [Bill of materials](BOM.csv)

## System

```
probe              --ESP-NOW ch 1-->  receiver ESP32  --USB-->  Raspberry Pi 5  --HDMI-->  FEELWORLD LUT6E
XIAO C6 + ADXL345 + LiPo              (ESP32 devkit)            (14 clues + model)       graphs + fault class
                                      '------------- station box, Anker power bank ------------'
```

<p align="center"><img src="station/images/station_assembled.png" width="40%" alt="Station"></p>

The probe records 4096 readings × 3 axes per block and sends them as 103 packets; the receiver asks again for any missing ones. Bench test: 218 blocks in a row, 0 lost.

## Repository layout

```
README.md          this page
BOM.csv            bill of materials
docs/              explanations (01-05) and images/ (renders, drawing previews, diagrams)
print/             printer files: STL (already lying the right way) + STEP
aluminium_base/    waterjet DXF (outline only / outline + holes) + STEP
drawings/          8-sheet PDF: overview, bases, holder, cap, wiring, 1:1 template, assembly
cad/               CadQuery source (every size is one number in probe_v2.py), test bench, check/ (report, assembly STEP)
firmware/          Arduino sketches: probe, receiver test page, sensor tests
station/           station housing: print/ (STL + STEP), drawings/ (3 sheets), images/, cad/ (CadQuery + test bench)
```

## Roadmap

- [x] Round probe v1 (Ø42 × 42.5 mm), replaced by v2
- [x] v2: rounded rectangle, aluminium base, CAD, drawings, test bench
- [ ] Measure the real parts (see [Testing](docs/05-testing.md)), update the numbers, print and build
- [ ] Bench test of `vibbox_probe_xiao_c6` with the receiver test page, then a range test
- [ ] Calibration on the 699B02 shaker, tap test
- [x] Station housing: Pi 5, receiver, power bank drawer, monitor on a cold shoe, two grips (CAD, drawings, test bench)
- [ ] Receiver → Pi over USB, Pi program with the model and the page
- [ ] Battery saving: sleep between measurements, "measure now" button
- [ ] Optional: wire clamp, LED window, brass heat-set inserts instead of the M3 nuts

## Credits

MECH 430, Machine Condition Monitoring. Several build rules (header removed, board glued and screwed, chip on the stud axis, engraved axes, one-way cap, virtual test bench) come from the course project [condition-monitoring-vibrometer](https://github.com/DerToddesEmpedokles/condition-monitoring-vibrometer).
