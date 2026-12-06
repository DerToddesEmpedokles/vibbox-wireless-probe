# 1. Design: why it looks like this

[← back to the README](../README.md)

## The rule behind everything

A vibration probe should pass the machine's motion to the sensor chip **without adding its own**. So the path machine → stud → base → glue → chip must be short and stiff, and everything else (battery, electronics, cover) must not rattle or ring in the frequencies we measure (up to 1.6 kHz).

## Shape: low and wide beats tall and narrow

The first version was round (Ø42). The battery and the XIAO are rectangles, so in a circle they had to be stacked, which made it 42.5 mm tall. A **rounded rectangle 45 × 36** fits them **side by side** on one plate.

![Round v1 versus rounded rectangle v2](images/diagram_round_vs_rect.svg)

| | v1 round, stacked | **v2 rounded rectangle** |
|---|---|---|
| Height | 42.5 mm (35 with the header pins cut) | **33.1 mm** with the rocker switch (26.1 with a slide switch) |
| Heavy parts | high up | low, near the base |
| Rocking and swaying | more | less: stiffer, higher resonance |
| Steady on a magnet | ok | better (lower, wider) |
| Lining up with the shaft | needs an angle scale | the long sides are parallel to X |

## Aluminium base

The stud goes into an **8 mm aluminium base**, not into printed plastic. Plastic is soft and slowly squashes ("creep"), which lowers the mounting resonance and loosens the joint over time. The base is cut by waterjet and needs only a drill press and one 10-32 tap. The hole is tapped **all the way through**, so any tap works (no bottoming tap). A set screw on top is the stud stop and gives the sensor a flat floor.

A **PLA base** with the same holes exists for bench tests (wiring, radio, fit). It uses an M5 nut glued into a pocket, or an M5 × 6 × 7 heat-set insert (the user's choice; the aluminium base stays 10-32). Don't calibrate on it.

## One bolted block, a cap that carries nothing

![Inside and outside](images/diagram_mounting.svg)

- **Inside:** base + 4 spacers (Ø7 × 4) + holder plate are clamped by **4 × M3 × 16** from below into M3 nuts that sit flush in the top of the plate. That makes one stiff block.
- The **sensor** is glued (thin hard epoxy on Kapton) and held by **2 × M2 × 12** from below, nuts on top. Header removed, so it lies flat. The **chip** (not the board) sits right over the stud.
- The **cap** is only a cover. It is held by 3 × M2 × 6 from three different sides, so it fits only one way and the engraved X/Y always match the sensor. It never touches the sensor board.
- **Outside:** the probe holds onto the machine by the stud, or by a magnet base screwed into the same 10-32 hole.

## Stiffness and resonance

Every part has its own natural frequencies. If one sits inside the measuring band (up to 1.6 kHz) it rings and fakes vibration, often in exactly the band used for bearing faults (500–1100 Hz).

| Part | v1 | v2 |
|---|---|---|
| Top half on legs | 13.5 mm PLA legs: hand estimate ≈ 1–3 kHz (weak point) | 4 mm spacers, bolted through: much stiffer |
| Base disc bending | ≈ 20 kHz (aluminium) | ≈ 20 kHz |
| Probe on the stud | above 5–10 kHz (aluminium) | same |
| Probe on a magnet | lower: PCB quotes about 3–4 kHz for a typical stud-mounted accelerometer on a magnet | tap-test it |

These are **hand estimates**, not measurements. The [tap test](05-testing.md) gives the real numbers. Shorter legs help because a leg bending sideways gets stiffer with 1/length³ (13.5 → 4 mm is about 38 × stiffer), not because of the leg's mass.

## Heat: no vents

The electronics make about 0.3–0.5 W (radio always on, plus charging). A box this size gets only a few °C warmer from that (hand estimate). Vents would let dust and oil in, so there are none.

The real heat comes from outside: a hot motor and the sun. PLA goes soft at about 55 °C, PETG at about 75 °C, ASA at about 95 °C, so print the cap and holder in **PETG or ASA** for machines. LiPo cells should only be **charged between 0 and 45 °C**: take the probe off a hot machine before charging.

## Compared with condition-monitoring-vibrometer

![Size, same scale](images/diagram_size_vs_main_repo.svg)

| | condition-monitoring-vibrometer (v2 FDM) | VibBox v2 |
|---|---|---|
| Overall size (from its STEP files) | 62 × 58 × 30.4 mm | 45 × 36 × 33.1 mm |
| Weight | ≈ 91 g docked | ≈ 67 g |
| Stud to sensor | M5 nut in a printed PLA core | 10-32 thread in aluminium |
| Body | held on the core by magnets (quick dock) | bolted block |
| Battery and storage | 1000 mAh + microSD | 300 mAh, no SD (the receiver keeps every block) |
| Metal work | none, all printed | waterjet + drill + one tap |
| Electronics | XIAO, sensor, microSD, RGB LED, button, switch | XIAO, sensor, switch |

**Taken from it:** header removed, board glued and screwed (never on standoffs), chip centred on the stud (chip is 1.2 mm off the board centre), GY-291 hole positions, engraved X/Y/Z, one-way cap, nothing touching the board, USB window sized for a 12 × 6.5 mm plug, foam tape under the XIAO kept off the BAT pads, a virtual test bench, the tap-test target.

**Left out, and why:**
- **microSD:** the Pi already stores every block. A card module also does not fit in 45 × 36, the HW-125 is a 5 V module, and it would share the sensor's SPI bus. If a backup is needed, the XIAO's own 4 MB flash can hold about 100 blocks (≈ 24 KB each) and send them later.
- **1000 mAh battery:** doesn't fit side by side. 300 mAh is enough once the probe sleeps between measurements.
- **Magnet-held body:** if it lifts or rattles, the knocks go straight into the sensor.

## Mass

| Part | g |
|---|---|
| Aluminium base | 33.2 (PLA base: 14.7) |
| Cap | 9.8 |
| Holder + 4 spacers | 4.5 |
| LiPo 602030 | 6.5 |
| XIAO + GY-291 + switch | 3.8 |
| Screws and nuts | 7.0 |
| Wires, tape, epoxy | 1.5 |
| **Total** | **≈ 67 g** (PLA base: ≈ 49 g) |

The 699B02 shaker takes up to 250 g. On machines, the usual rule is that a sensor should weigh less than 1/10 of the part it sits on, which is easy on motors and bearing housings.
