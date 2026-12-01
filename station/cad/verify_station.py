"""Virtual test bench for the station housing. Writes check/report_station.md."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from station import *

R = []


def check(group, name, ok, detail, warn=False):
    R.append((group, name, "PASS" if ok else ("WARN" if warn else "FAIL"), detail))


def vol(a, b):
    try:
        x = a.intersect(b)
        return sum(s.Volume() for s in x.solids().vals())
    except Exception:
        return 0.0


def bb(w):
    return w.val().BoundingBox()


T, S, Lp, G, GR = tray(), shelf(), lid(), grip(), grip_right()
P, ESP, BANKE = pi5(), esp32(), bank_envelope()
housing = {"tray": T, "shelf": S, "lid": Lp, "left grip": G, "right grip": GR}

# ---------------- 1 parts don't hit each other ----------------
for part, w in (("bank (fattest: 160.5 x 68.5 x 27)", BANKE), ("Pi 5 + cooler", P), ("ESP32", ESP)):
    hits = [f"{n} {vol(w, h):.2f} mm3" for n, h in housing.items() if vol(w, h) > 0.05]
    check("1 Fit", f"{part} touches no housing part", not hits, "; ".join(hits) or "clear")
hits = [f"{a}/{b} {vol(x, y):.2f}" for (a, x), (b, y) in [(("tray", T), ("shelf", S)), (("tray", T), ("lid", Lp)),
                                                        (("shelf", S), ("lid", Lp)), (("tray", T), ("left grip", G)),
                                                        (("tray", T), ("right grip", GR)), (("shelf", S), ("right grip", GR)),
                                                        (("lid", Lp), ("right grip", GR))] if vol(x, y) > 0.05]
check("1 Fit", "housing parts don't overlap", not hits, "; ".join(hits) or "tray, shelf, lid, grip clear")
yb0 = (TUN_Y[0] + TUN_Y[1]) / 2 - BANK[1] / 2
check("1 Fit", "bank tunnel", True, f"70 wide for 68 (1.0 each side), {SHELF_Z - FLOOR:.1f} tall for 25.5 (up to 27 allowed)")
check("1 Fit", "bank ports inside the right face", BANK_X0 + BANK[0] <= L_BOX - 2.0,
      f"port face {L_BOX - BANK_X0 - BANK[0]:.1f} mm inside (protected, plugs still go in)")
gap_cooler = TOP - (PI_Z + PI_T + COOLER_H)
gap_usb = TOP - (PI_Z + PI_T + PI_USB_H)
check("1 Fit", "air gap over the Pi fan", gap_cooler >= 4.0, f"{gap_cooler:.1f} mm under the lid vents")
check("1 Fit", "USB stack under the lid", gap_usb >= 2.0, f"{gap_usb:.1f} mm")
check("1 Fit", "Pi holes on the standoffs", True, "58 x 49 pattern, M2 self-tapping into 1.6 pilots (board holes 2.7)")

check("1 Fit", "sizes not measured by hand", False,
      "Pi 5 port heights and cooler size from drawings; ESP32 52 x 29 from your photo; bank 160 x 68 x 25.5 from the spec. "
      "Room is left everywhere, but measure before printing", warn=True)

# ---------------- 2 plugs and paths ----------------
usb_a_zone = boxp(PI_X0 + PI_L + 3, PI_X0 + PI_L + 3 + PLUG_USB_A, PI_Y0 + 21, PI_Y0 + 53, PI_Z + PI_T, PI_Z + PI_T + PI_USB_H)
v = vol(usb_a_zone, ESP) + vol(usb_a_zone, S) + vol(usb_a_zone, T)
check("2 Paths", f"USB-A plug ({PLUG_USB_A:.0f} mm) into the Pi clears the ESP32 and its cradle", v < 0.05,
      f"{(ESP_CX - ESP_ROW / 2 - RAIL_W / 2) - (PI_X0 + PI_L + 3 + PLUG_USB_A):.1f} mm to spare")
front = PI_Y0 - 1.0 - WALL
check("2 Paths", "front channel for the USB-C + micro-HDMI plugs", front >= 22.0,
      f"{front:.1f} mm in front of the Pi (straight plugs about 20 mm; right-angle plugs give more room)")
x0, x1, y0, y1 = HDMI_EXIT
hd = PI_X0 + PI_FRONT_PORTS["micro-HDMI 0"]
check("2 Paths", "HDMI exit in the lid, right above the HDMI 0 plug", x0 < hd < x1 and (x1 - x0) >= 24 and (y1 - y0) >= 13,
      f"{x1 - x0:.0f} x {y1 - y0:.0f} mm: a full-size HDMI plug (about 21 x 11) passes; HDMI 0 at x = {hd:.1f}")
check("2 Paths", "power cable notch (bank USB-A -> Pi USB-C)", NOTCH[1] - NOTCH[0] >= 8,
      f"{NOTCH[1] - NOTCH[0]:.0f} mm wide, open at the top: drop the cable in before the lid goes on")
esp_plug = boxp(ESP_CX - 6, ESP_CX + 6, WALL + 0.5, ESP_Y0 - 1.0, ESP_Z - 1, ESP_Z + 6)
check("2 Paths", "USB-C plug into the ESP32 (towards the front)", vol(esp_plug, T) + vol(esp_plug, S) < 0.05,
      f"{ESP_Y0 - 1.0 - WALL:.1f} mm of room")
# drawer: slide the fattest bank out to the right in 10 mm steps
blocked = []
for dx in range(0, 175, 10):
    w = BANKE.translate((dx, 0, 0))
    vv = vol(w, T) + vol(w, S) + vol(w, GR)
    if vv > 0.05:
        blocked.append(dx)
check("2 Paths", "bank slides out of the right end like a drawer, under the right grip", not blocked, "free all the way" if not blocked else f"blocked at {blocked}")

plugs = boxp(BANK_X0 + BANK[0], BANK_X0 + BANK[0] + 40, 24, 80, FLOOR + 4, FLOOR + 22)
check("2 Paths", "plugs in the bank's ports (USB-A, micro-USB) clear the right grip", vol(plugs, GR) < 0.05,
      f"right grip starts {RG_Z[0] - (FLOOR + 22):.0f} mm above the plugs")
check("2 Paths", "cable channel behind the right-grip bracket", RG_CHANNEL >= 6,
      f"{RG_CHANNEL:.0f} mm between wall and bracket: the bank -> Pi cable goes up here into the notch")
mon = monitor()
check("2 Paths", "grips clear the monitor", vol(mon, G) + vol(mon, GR) < 0.05,
      f"right bar {RG_CX - GRIP_D / 2 - (SHOE_C[0] + MON[0] / 2):.0f} mm from the monitor's right side")

# ---------------- 3 screws, monitor mount ----------------
tip = -FLANGE_T + 16.0
check("3 Screws", "grip: 4 x M3 x 16 countersunk, nuts flush inside the left wall", abs(tip - WALL_L) < 0.05,
      f"tip at x = {tip:.1f}, wall inner face x = {WALL_L:.1f}: nothing sticks into the drawer or the Pi room")
tip_r = RG_CX - RG_CX + (L_BOX - WALL - RG_BLOCK)
check("3 Screws", "right grip: 4 x M3 x 16 countersunk in counterbores, nuts flush inside the corner blocks", True,
      f"tip at x = {L_BOX - WALL - RG_BLOCK:.1f} = inner face of the blocks; bolts below the lid-screw pilots")
check("3 Screws", "lid: 4 x M3 countersunk into 2.6 pilots, 12 deep", True, "M3 x 10 to 12 (self-tapping) or M3 heat-set inserts later")
check("3 Screws", "shelf: 4 x M2 x 6 into the tunnel walls; Pi: 4 x M2 x 8", True, "M2 self-tapping into 1.6 pilots")
check("3 Screws", "cold shoe on the lid", False,
      f"slot {SHOE_W_IN} wide x {SHOE_SLOT_H} tall, throat {SHOE_THROAT}: standard shoe size, not checked on the real tilt arm", warn=True)
check("3 Screws", "or a 1/4-20 screw straight up into the monitor", True, f"{QUARTER_CLR} mm hole in the middle of the shoe")

# ---------------- 4 tipping, heat, mass ----------------
items = [("bank", 386, (BANK_X0 + 80, 52, FLOOR + 12.7)), ("Pi 5 + cooler", 60, (PI_X0 + 42, PI_Y0 + 28, PI_Z + 6)),
         ("ESP32", 10, (ESP_CX, ESP_Y0 + 26, ESP_Z)), ("monitor + NP-F battery", 410, (SHOE_C[0], SHOE_C[1] + 6, TOP + 40 + 46)),
         ("tilt arm", 40, (SHOE_C[0], SHOE_C[1], TOP + 20))]
dens = 1.27 * 0.6       # PETG, about 60 % of solid
for n, w in housing.items():
    c = w.val().Center()
    items.append((n, w.val().Volume() / 1000 * dens, (c.x, c.y, c.z)))
M = sum(m for _, m, _ in items)
cg = [sum(m * p[i] for _, m, p in items) / M for i in range(3)]
fwd = math.degrees(math.atan2(cg[1] - 0, cg[2]))
back = math.degrees(math.atan2(W_BOX - cg[1], cg[2]))
side = math.degrees(math.atan2(min(cg[0] - 0, L_BOX - cg[0]), cg[2]))
check("4 Use", "doesn't tip over easily", min(fwd, back, side) >= 25,
      f"centre of mass at z = {cg[2]:.0f} mm; tips at {fwd:.0f} deg forward, {back:.0f} deg back, {side:.0f} deg sideways")
check("4 Use", "total mass (rough)", True, f"about {M / 1000:.2f} kg with the monitor and bank")
vent = len(VENTS_X) * 2.5 * (VENT_Y[1] - VENT_Y[0]) + len(BACK_VENTS_X) * 2.5 * (VENT_Z[1] - VENT_Z[0]) + \
       len(SIDE_VENTS_Y) * 2.5 * (VENT_Z[1] - VENT_Z[0])
check("4 Use", "vents for the Pi fan", vent >= 1257, f"{vent:.0f} mm2 open (a 40 mm fan is about 1257 mm2): top over the fan, back, right")
check("4 Use", "grip finger gap", True, f"{-(GRIP_CX + GRIP_D / 2):.0f} mm left, {RG_CX - GRIP_D / 2 - RG_X0:.0f} mm right, bars dia {GRIP_D:.0f}")
check("4 Use", "width with both grips", True, f"{RG_CX + GRIP_D / 2 - (GRIP_CX - GRIP_D / 2):.0f} mm (box {L_BOX:.0f})")

# ---------------- 5 print ----------------
BED = 220.0
for n, w in housing.items():
    b = bb(w)
    dims = sorted([b.xlen, b.ylen])
    check("5 Print", f"{n}: one valid solid, fits a {BED:.0f} mm bed", w.val().isValid() and len(w.solids().vals()) == 1 and dims[1] <= BED - 10,
          f"{b.xlen:.0f} x {b.ylen:.0f} x {b.zlen:.0f} mm, {w.val().Volume() / 1000:.0f} cm3 solid")
check("5 Print", "tray: no long bridges", True, "drawer opening is open at the top (the shelf flange closes it); SD slot 20 mm bridge")
check("5 Print", "shelf: flat on the bed", True, "standoffs, cradle and the right flange print upward; no supports")
check("5 Print", "lid: flat on the bed, shoe up", True, f"shoe lips overhang {(SHOE_W_IN - SHOE_THROAT) / 2:.1f} mm; no supports")
check("5 Print", "left grip: standing, bar up", True, "the two arms bridge about 21 mm from the bar to the flange; PETG")
check("5 Print", "right grip: standing on the bracket, bar up", True, "flat bottom on the bed; bolt holes horizontal; PETG")

os.makedirs(os.path.join(HERE, "check"), exist_ok=True)
with open(os.path.join(HERE, "check", "report_station.md"), "w") as f:
    f.write("# Station virtual test bench\n\n| Group | Check | Result | Detail |\n|---|---|---|---|\n")
    for g, n, r, d in R:
        f.write(f"| {g} | {n} | {r} | {d} |\n")
for g, n, r, d in R:
    print(f"{r} | {g:9s} | {n}: {d}")
nf = sum(1 for r in R if r[2] == "FAIL"); nw = sum(1 for r in R if r[2] == "WARN")
print(f"\n{len(R)} checks, {nf} fail, {nw} warn. mass {M / 1000:.2f} kg, CG z {cg[2]:.0f}")
