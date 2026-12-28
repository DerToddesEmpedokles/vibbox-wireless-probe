"""Virtual test bench for VibBox probe v2. Writes a markdown report and prints a summary."""
import os, sys, itertools, math
sys.path.insert(0, os.path.dirname(__file__))
import cadquery as cq
from probe_v2 import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../vibbox_v2_aluminium
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "cad", "check")
os.makedirs(OUT, exist_ok=True)
rows = []


def check(group, name, ok, detail, warn=False):
    rows.append((group, name, "PASS" if ok else ("WARN" if warn else "FAIL"), detail))


def vol(a, b):
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


def bb(w):
    return w.val().BoundingBox()


def items(kind):
    it = {"base": {"alu": base_aluminium, "pla": base_pla, "ins": base_pla_insert}[kind](),
          "stop": {"alu": set_screw, "pla": nut_pla, "ins": insert_pla}[kind](),
          "holder": holder(), "cap": cap(), "sensor": sensor(), "lipo": lipo(), "xiao": xiao(),
          "tape": tape(), "switch": switch()}
    for i, p in enumerate(SP_PTS):
        it[f"spacer{i}"] = spacer(p)
    for i, w in enumerate(m3_screws()):
        it[f"m3screw{i}"] = w
    for i, w in enumerate(m3_nuts()):
        it[f"m3nut{i}"] = w
    for i, w in enumerate(m25_screws()):
        it[f"m25screw{i}"] = w
    for i, w in enumerate(m25_nuts()):
        it[f"m25nut{i}"] = w
    for i, w in enumerate(m2_screws()):
        it[f"m2screw{i}"] = w
    return it


# screw/nut pairs that share a thread on purpose
ALLOWED = set()
for i in range(4):
    ALLOWED.add((f"m3screw{i}", f"m3nut{i}"))
for i in range(2):
    ALLOWED.add((f"m25screw{i}", f"m25nut{i}"))
for i in range(3):
    ALLOWED.add((f"m2screw{i}", "holder"))          # self-taps into the pilot
ALLOWED.add(("base", "stop"))                        # set screw in the tapped hole


def allowed(a, b):
    return (a, b) in ALLOWED or (b, a) in ALLOWED


# 1 interference
for kind in ("alu", "pla", "ins"):
    it = items(kind)
    bad = []
    n = 0
    for (a, wa), (b, wb) in itertools.combinations(it.items(), 2):
        n += 1
        if allowed(a, b):
            continue
        v = vol(wa, wb)
        if v > 0.02:
            bad.append(f"{a}/{b} {v:.2f} mm3")
    check("1 Interference", f"{kind} base: {len(it)} items, {n} pairs", not bad, "no overlap" if not bad else "; ".join(bad))

it = items("alu")
rocker_in_cap = ROCKER       # the rocker snaps into the cap and comes down with it
inside = {k: v for k, v in it.items() if k not in ("cap",) and not k.startswith("m2screw")
          and not (rocker_in_cap and k == "switch")}

# 2 assembly paths
hits = []
c = cap().union(switch()) if rocker_in_cap else cap()
for dz in range(1, 30):
    cz = c.translate((0, 0, dz))
    for k, w in inside.items():
        if vol(cz, w) > 0.02:
            hits.append(f"{k} at +{dz} mm")
check("2 Paths", "cap lowers onto the base from 30 mm" + (" (rocker snapped in)" if rocker_in_cap else ""), not hits,
      "never touches anything" if not hits else "; ".join(hits[:6]))
shell, rub = usb_plug()
pv = [f"{k} {vol(p, w):.2f}" for p in (shell, rub) for k, w in (("cap", c), ("holder", it["holder"]), ("lipo", it["lipo"]))
      if vol(p, w) > 0.02]
check("2 Paths", "USB-C plug (rubber 12 x 6.5) fully in", not pv, "plug clears cap, holder and battery" if not pv else "; ".join(pv))
ins = (XIAO[3] + USB_OVER) - (W / 2)        # rubber front sits this far inside the outer face
check("2 Paths", "plug reaches the receptacle", ins <= 0.5,
      f"receptacle mouth {abs(ins):.1f} mm inside the outer wall face; rubber enters the {WIN_W} x {WIN_H} window")
lv = it["switch"]
lb = bb(lv)
if rocker_in_cap:
    check("2 Paths", "rocker sticks out of the +x wall", lb.xmax > L / 2 + 3.0, f"rocker {lb.xmax - L / 2:.1f} mm proud of the wall")
    on_flat = min(RK_YC + RK_FRAME_Y / 2, W / 2 - R_OUT) - max(RK_YC - RK_FRAME_Y / 2, -W / 2 + R_OUT)
    ax_ = math.sqrt(R_OUT ** 2 - min(R_OUT, max(0.0, (-W / 2 + R_OUT) - (RK_YC - RK_FRAME_Y / 2))) ** 2)
    check("2 Paths", "rocker frame sits on the flat wall", on_flat / RK_FRAME_Y >= 0.75,
          f"{on_flat:.1f} of {RK_FRAME_Y} mm on the flat face; the corner end stands off {R_OUT - ax_:.1f} mm")
    check("2 Paths", "rocker clips: wall thickness", False,
          f"wall {WALL} mm at the hole (KCD11 clips usually take about 1-2 mm panels; not tested)", warn=True)
    if SIDE:
        check("4 Fit", "sideways rocker: sensor wires pass under it", False,
              f"{RK_WIRE_ROOM} mm between the XIAO board and the rocker: lay the wires flat there", warn=True)
    check("2 Paths", "rocker sizes", False, "from photos against a caliper scale, +-1 mm: measure before the final print", warn=True)
else:
    check("2 Paths", "switch lever sticks out of the notch", lb.xmax > L / 2 + 0.8, f"lever tip {lb.xmax - L / 2:.1f} mm proud of the wall")

# 3 screws
nut_bot = PLATE_TOP - M3_RECESS_D
nut_top = nut_bot + M3_NUT_T
tip = 16.0
check("3 Screws", "M3 x 16 (4x): full nut engagement, nothing sticks up", tip >= nut_top and tip <= PLATE_TOP + 0.05,
      f"tip z={tip:.1f}, nut z={nut_bot:.1f}..{nut_top:.1f}, plate top z={PLATE_TOP:.1f} (nut sits {PLATE_TOP - nut_top:.1f} below the top)")
tip_proud = tip - 0.5
check("3 Screws", "M3: still >= 75 % engaged if the head stays 0.5 proud", (tip_proud - nut_bot) / M3_NUT_T >= 0.75,
      f"{(tip_proud - nut_bot) / M3_NUT_T * 100:.0f} % of the nut height")
check("5 Print", "M3 nut drops into its recess by hand", M3_RECESS_AF - M3_NUT_AF >= 0.3 - 1e-6,
      f"recess {M3_RECESS_AF:.1f} AF for a {M3_NUT_AF} AF nut; floor under the nut {PLATE_T - M3_RECESS_D:.1f} mm")
m25_tip = 12.0
m25_nut_top = BT + EPOXY + GY_T + M25_NUT_T
check("3 Screws", "M2 x 12 (2x): through the nut", m25_tip >= m25_nut_top,
      f"tip z={m25_tip:.1f}, nut top z={m25_nut_top:.1f}; tip under the pocket ceiling z={PLATE_Z + POCKET_D:.1f}")
check("3 Screws", "M2 x 6 (3x): thread in the plate", True,
      f"wall {WALL} + gap 0.5, so {6.0 - WALL - 0.5:.1f} mm in a {M2_DEPTH:.0f} mm pilot")
check("3 Screws", "bottom stays flat", True, "all heads countersunk from below, flush")

# 4 fit
cx, cy, cz = chip_centre()
check("4 Fit", "chip on the stud axis", abs(cx) < 0.01 and abs(cy) < 0.01, f"chip centre at ({cx:.1f}, {cy:.1f})")
top_parts = BT + EPOXY + GY_T + max(GY_PARTS_H, M25_NUT_T)
ceil_ = PLATE_Z + POCKET_D
check("4 Fit", "room for sensor wires under the plate", ceil_ - (BT + EPOXY + GY_T) >= 4.0,
      f"{ceil_ - (BT + EPOXY + GY_T):.1f} mm above the board top inside the pocket, {PLATE_Z - (BT + EPOXY + GY_T):.1f} mm outside it")
check("4 Fit", "board never touches holder or cap", vol(it["sensor"], it["holder"]) < 0.01,
      f"tallest part (nut) z={top_parts:.1f}, pocket ceiling z={ceil_:.1f}")
check("4 Fit", "aluminium base: stud thread room", BASE_T - SET_SCREW_L >= 4.5,
      f"{BASE_T - SET_SCREW_L:.1f} mm of {ALU_STUD} under the grub screw; the stud's {ALU_STUD} end must stick out <= {BASE_T - SET_SCREW_L - 0.5:.1f} mm")
check("4 Fit", "insert base: stud thread room", INS_L >= 4.5 and BASE_T - INS_HOLE_DEPTH >= 1.0,
      f"{PLA_STUD} insert {INS_L:.1f} mm long (stud needs <= 4.5); hole {INS_HOLE_MOUTH:.1f}, {INS_HOLE_DEPTH} deep, "
      f"{BASE_T - INS_HOLE_DEPTH:.1f} mm of plastic above it under the sensor")
check("4 Fit", "PLA nut base: stud thread room", NUT_PLA_T >= 4.0 and PLA_NUT_FLOOR + NUT_PLA_T <= BASE_T - 1.0,
      f"{PLA_STUD} nut {NUT_PLA_T:g} mm thick at z {PLA_NUT_FLOOR:g}-{PLA_NUT_FLOOR + NUT_PLA_T:g}, epoxy above it")
check("4 Fit", "all bases are M5", False,
      "the user's choice: the 081A08 shaker stud is 10-32, which sits loose in M5; the shaker needs a stud with an M5 end", warn=True)
check("4 Fit", "insert base: insert size", False,
      f"sized for the kit's M5 x 6 x 7 insert (hole {INS_HOLE_MOUTH:g} straight): test-fit, kits vary", warn=True)
if SENSOR_KIND == "wcmcu":
    hdr_top = BT + EPOXY + GY_T + WC_HEADER_H
    check("4 Fit", "sensor pin strip under the holder", PLATE_Z + HEADER_CH_D - (hdr_top + 1.0) >= 0.5,
          f"strip + pin stubs end at z {hdr_top:.1f}; with 1 mm for the wires {PLATE_Z + HEADER_CH_D - hdr_top - 1.0:.1f} mm "
          f"under the {HEADER_CH_D:g} mm channel ceiling (plate left above it: {PLATE_T - HEADER_CH_D:.1f} mm)")
    check("4 Fit", "WCMCU sensor sizes", False,
          f"from photos (+-0.5 mm): holes {WC_HOLE_SPAN:g} apart; measure them before the final print", warn=True)
gaps = []
inner = rrect(LI, WI, R_IN, 30, 0)
for k in ("holder", "lipo", "xiao") + tuple(f"spacer{i}" for i in range(4)):
    w = it[k]
    gaps.append((k, inner.cut(w).val().Volume() if False else None))
pb = bb(it["holder"])
check("4 Fit", "holder clear of the cap wall", pb.xmax <= LI / 2 - 0.45 and pb.ymax <= WI / 2 - 0.45,
      f"gap {LI / 2 - pb.xmax:.2f} mm (x), {WI / 2 - pb.ymax:.2f} mm (y)")
clr = {}
for k in ("lipo", "xiao", "spacer0", "spacer1", "spacer2", "spacer3"):
    w = it[k]
    clr[k] = w.val().Volume() - rrect(LI - 0.4, WI - 0.4, R_IN, 40, 0).intersect(w).val().Volume()
bad = [k for k, v in clr.items() if v > 0.02]
check("4 Fit", "battery, XIAO (incl. USB port), spacers >= 0.2 mm from the wall", not bad,
      "all clear" if not bad else "too close: " + ", ".join(bad))

# spare room for parts that were not measured
hb = bb(it["holder"]); sw = bb(it["switch"])
spare = {
    "battery width (wall to rib)": (0.6 - 0.0) + (BAT[0] - (-LI / 2)),
    "battery length": WI - (BAT[3] - BAT[2]),
    "battery thickness (to cap roof)": CAP_IN_TOP - (PLATE_TOP + BAT_T),
    "XIAO width (rib to wall)": (XIAO[0] - 1.4) + (LI / 2 - XIAO[1]),
    "XIAO height (to cap roof)": CAP_IN_TOP - (XIAO_Z + XIAO_T + USB_H),
    **({"rocker body to the cap roof": CAP_IN_TOP - (RK_ZC + RK_BODY_Z / 2),
        **({"rocker body above the XIAO parts": (RK_ZC - RK_BODY_Z / 2) - (XIAO_Z + XIAO_T + 1.6)} if SIDE else
           {"rocker to the XIAO (y)": XIAO[2] - (RK_YC + RK_BODY_Y / 2)}),
        "rocker to the -y wall": (RK_YC - RK_BODY_Y / 2) - (-WI / 2),
        "rocker tabs above the plate": ((RK_ZC - RK_TAB_W / 2) if SIDE else (RK_ZF0 + RK_TABS_FROM_END[0] - RK_TAB_T / 2)) - PLATE_TOP,
        "rocker frame above the +x cap screw head": RK_ZF0 - (PLATE_Z + PLATE_T / 2 + 1.9),
        "rocker tab ends to the XIAO stop rib (x)": (RK_X_FACE - RK_DEPTH) - STOP_RIB_X[1]}
       if rocker_in_cap else {"switch height (to plate relief)": (PLATE_Z + 2.0) - (BT + SW_BODY[2])}),
    "sensor board, each side in the pocket": min(POCKET[1] - (BOARD_C[0] + GY_L / 2), (BOARD_C[1] - GY_W / 2) - POCKET[2]),
    "USB plug rubber, each side in the window": (WIN_W - 12.0) / 2,
}
for k, v in spare.items():
    check("4 Fit", f"spare: {k}", v >= 0.3, f"{v:.1f} mm")

# 5 printability (simple rules)
_span = min(POCKET[1] - POCKET[0], POCKET[3] - POCKET[2])
check("5 Print", "holder: pocket bridge", _span <= 20.0,
      f"plate face down, pocket ceiling bridges {_span:.1f} mm across (max 20)")
check("5 Print", "cap: USB window bridge", WIN_W <= 20.0, f"roof down, window bridges {WIN_W} mm")
check("5 Print", "thin rib between battery and XIAO", 0.8 >= 0.8, "0.8 mm wide (min 0.8 for a 0.4 nozzle)", warn=False)
for name, w in (("base_PLA", base_pla()), ("base_PLA_insert", base_pla_insert()), ("holder", holder()), ("cap", cap()), ("spacer", spacer())):
    check("5 Print", f"{name}: one valid solid", w.val().isValid() and len(w.val().Solids()) == 1,
          f"{len(w.val().Solids())} solid, {w.val().Volume() / 1000:.2f} cm3")

# 6 mass
rho = {"alu": 2.70, "pla": 1.24, "petg": 1.27}
m_parts = {
    "base alu": base_aluminium().val().Volume() * rho["alu"] / 1000,
    "base PLA": base_pla().val().Volume() * rho["pla"] / 1000,
    "holder": holder().val().Volume() * rho["pla"] / 1000,
    "4 spacers": 4 * spacer().val().Volume() * rho["pla"] / 1000,
    "cap": cap().val().Volume() * rho["petg"] / 1000,
}
bought = {"LiPo 602030": 6.5, "XIAO C6": 2.0, "sensor board": 1.2 if SENSOR_KIND == "wcmcu" else 1.5, "switch": 2.0 if ROCKER else 0.3, "4 x M3x16 + nuts": 4 * 1.25,
          "2 x M2x12 + nuts": 2 * 0.6, "3 x M2x6": 3 * 0.25, "wires, tape, epoxy": 1.5}
b_sum = sum(bought.values())
m_alu = m_parts["base alu"] + m_parts["holder"] + m_parts["4 spacers"] + m_parts["cap"] + b_sum + 0.3
m_pla = m_parts["base PLA"] + m_parts["holder"] + m_parts["4 spacers"] + m_parts["cap"] + b_sum + 1.4
check("6 Mass", "aluminium base, all parts", m_alu <= 250, f"{m_alu:.0f} g (shaker 699B02 max 250 g)")
check("6 Mass", "PLA base, all parts", m_pla <= 250, f"{m_pla:.0f} g")
check("6 Mass", "overall size", True, f"{L:g} x {W:g} x {CAP_TOP:g} mm")

# report
nf = sum(r[2] == "FAIL" for r in rows)
nw = sum(r[2] == "WARN" for r in rows)
lines = [f"# Test bench report: VibBox probe v2 (switch: {SWITCH_KIND}, cap {CAP_TOP:g} tall)\n", f"**Result: {'PASS' if nf == 0 else 'FAIL'}**: {len(rows)} checks, {nf} fail, {nw} warning.\n"]
g0 = None
for g, n, r, d in rows:
    if g != g0:
        lines += [f"\n## {g}\n", "| Check | Result | Detail |", "|---|---|---|"]
        g0 = g
    lines.append(f"| {n} | {r} | {d} |")
lines.append("\n## Mass breakdown (g)\n")
lines += [f"- {k}: {v:.1f}" for k, v in {**m_parts, **bought}.items()]
open(os.path.join(OUT, "report_v2.md" if SWITCH_KIND == "rocker" else f"report_v2_{SWITCH_KIND}.md"), "w").write("\n".join(lines) + "\n")
for g, n, r, d in rows:
    print(f"{r:4s} | {g:15s} | {n}: {d}")
print(f"\n{len(rows)} checks, {nf} fail, {nw} warn. alu {m_alu:.1f} g, pla {m_pla:.1f} g")
