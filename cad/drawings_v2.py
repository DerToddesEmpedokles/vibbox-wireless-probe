"""Drawing set for VibBox probe v2 (A4 landscape, print at 100 %)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages
import drawing_helpers as D             # txt, table, section, draw_faces, dim_h, dim_v, leader
from probe_v2 import *
import export_render_v2 as E

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../vibbox_v2_aluminium
OUT = os.path.join(ROOT, "drawings")
CHK = os.path.join(ROOT, "docs", "images")
DATE = "2026-12-06"
NS = 8
RED = "#c00000"
plt.rcParams["font.family"] = "DejaVu Sans"
txt, table, leader, dim_h, dim_v = D.txt, D.table, D.leader, D.dim_h, D.dim_v

HOLES = [("C", 0.0, 0.0, "4.0 through", "tap 10-32 UNF through", "stud + set screw"),
         ("S1", GY_HOLES[0][0], GY_HOLES[0][1], "2.4 through", "countersink below \u00d84.2", "sensor M2 x 12"),
         ("S2", GY_HOLES[1][0], GY_HOLES[1][1], "2.4 through", "countersink below \u00d84.2", "sensor M2 x 12")]
for nm, (x, y) in zip(("L1", "L2", "L3", "L4"), sorted(SP_PTS, key=lambda p: (-p[1], p[0]))):
    HOLES.append((nm, x, y, "3.4 through", "countersink below \u00d86.5", "M3 x 16 to spacer + holder"))


def sheet(n, title, scale):
    fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((8, 8), 281, 194, fill=False, lw=0.8))
    ax.plot([8, 289], [17, 17], lw=0.8, color="k")
    ax.text(11, 12.5, "VibBox wireless probe v2", fontsize=8, weight="bold", va="center")
    ax.text(72, 12.5, "|   " + title, fontsize=8, weight="bold", va="center")
    ax.text(286, 12.5, f"mm   |   {scale}, print at 100 % on A4   |   {DATE}   |   sheet {n} / {NS}", fontsize=6.5, va="center", ha="right")
    return fig, ax


def rr_patch(ax, cx, cy, l, w, r, s, **kw):
    ax.add_patch(FancyBboxPatch((cx - s * (l / 2 - r), cy - s * (w / 2 - r)), s * (l - 2 * r), s * (w - 2 * r),
                                boxstyle=f"round,pad={s * r}", **kw))


def cmark(ax, x, y, r):
    D.centre_mark(ax, x, y, r)


def base_top(ax, ox, oy, s, kind, labels=True):
    rr_patch(ax, ox, oy, L, W, R_OUT, s, fill=False, lw=0.8)
    ax.add_patch(Circle((ox, oy + s * W / 2), s * 1.0, fc="white", ec="k", lw=0.6, zorder=3))
    cmark(ax, ox, oy, s * 24)
    for nm, x, y, *_ in HOLES:
        X, Y = ox + s * x, oy + s * y
        if nm == "C":
            if kind == "al":
                ax.add_patch(Circle((X, Y), s * UNF_DRILL / 2, fill=False, lw=0.7))
                ax.add_patch(Circle((X, Y), s * 4.83 / 2, fill=False, lw=0.4, ls=(0, (2, 1))))
            else:
                hexd = NUT_PLA_POCKET_AF / math.cos(math.radians(30))
                ax.add_patch(Polygon([(X + s * hexd / 2 * math.cos(math.radians(30 + 60 * i)),
                                       Y + s * hexd / 2 * math.sin(math.radians(30 + 60 * i))) for i in range(6)], fill=False, lw=0.7))
                ax.add_patch(Circle((X, Y), s * PLA_CLEAR / 2, fill=False, lw=0.5, ls="--"))
        else:
            d, dc = (M3_CLR, M3_CSK) if nm.startswith("L") else (M25_CLR, M25_CSK)
            ax.add_patch(Circle((X, Y), s * d / 2, fill=False, lw=0.7))
            ax.add_patch(Circle((X, Y), s * dc / 2, fill=False, lw=0.5, ls="--"))
            cmark(ax, X, Y, s * (dc / 2 + 0.8))
        if labels:
            ax.text(X + s * 1.6, Y + s * 1.4, nm, fontsize=6.5, weight="bold")


def save_sheet(pdf, fig):
    pdf.savefig(fig); plt.close(fig)


# ============================================================ 1 overview
def s1(pdf):
    fig, ax = sheet(1, "Overview: two cuts, parts, screws, size", "scale 2 : 1")
    s = 2.0
    ox, oy = 95, 118
    asm = [(base_aluminium(), "#d9dbe0", "////"), (set_screw(), "#555", None), (holder(), "#ffe36e", "\\\\\\\\"),
           (cap(), "#eeeeee", "...."), (sensor(), "#5aa0c8", None), (lipo(), "#e8a08a", None), (xiao(), "#3c9a5f", None),
           (switch(), "#222", None)] + [(w, "#888", None) for w in m25_nuts() + m25_screws()]
    for w, col, h in asm:
        D.draw_faces(ax, D.section(w, "xz", 0.0), ox, oy, s, fc=col, hatch=h, lw=0.5)
    ax.text(14, 196, "Cut A-A (y = 0), seen from the front. Battery left, XIAO right, switch at +x.", fontsize=6.8, va="top")
    dim_h(ax, ox - s * L / 2, ox + s * L / 2, oy - 6, -1, f"{L:g}", ext_from=(oy, oy))
    dim_v(ax, ox + s * L / 2 + 10, oy, oy + s * CAP_TOP, f"{CAP_TOP:g}", ext_from=(ox + s * L / 2 + 2, ox + s * L / 2))
    for z, lab in ((BT, f"{BT:g} base top"), (PLATE_Z, f"{PLATE_Z:g} plate"), (PLATE_TOP, f"{PLATE_TOP:g} battery, XIAO")):
        ax.plot([ox + s * L / 2 + 1, ox + s * L / 2 + 22], [oy + s * z] * 2, lw=0.3, color="k", ls=":")
        ax.text(ox + s * L / 2 + 23, oy + s * z, lab, fontsize=5.8, va="center")
    lx = 14
    leader(ax, (ox - s * 15, oy + s * 4), (lx, oy + s * 2), "aluminium base 8")
    leader(ax, (ox - s * 6, oy + s * (BT + 0.9)), (lx, oy + s * 9.5), f"{SENSOR_SHORT}, epoxy + 2 x M2")
    leader(ax, (ox - s * 15, oy + s * (PLATE_Z + 1.5)), (lx, oy + s * 14.5), "holder plate 4")
    leader(ax, (ox - s * 10, oy + s * (PLATE_TOP + 3)), (lx, oy + s * 20), "LiPo 602030")
    leader(ax, (ox - s * 20.8, oy + s * 22), (lx, oy + s * 25.5), "cap (PETG), carries the switch" if ROCKER else "cap (PETG), carries nothing")
    leader(ax, (ox + s * 10, oy + s * (XIAO_Z + 0.6)), (ox + s * 10, oy + s * CAP_TOP + 8), "XIAO C6 on foam tape", )
    leader(ax, (ox, oy + s * 6.5), (lx, oy - 2), "10-32 thread + set screw")
    # cut B-B through the USB port
    oy2 = 34
    for w, col, h in [(base_aluminium(), "#d9dbe0", "////"), (holder(), "#ffe36e", "\\\\\\\\"), (cap(), "#eeeeee", "...."),
                      (sensor(), "#5aa0c8", None), (xiao(), "#3c9a5f", None)]:
        D.draw_faces(ax, D.section(w, "yz", USB_XC), ox, oy2, s, fc=col, hatch=h, lw=0.5)
    ax.text(ox, oy2 - 7, f"Cut B-B (x = {USB_XC:.1f}, through the USB-C port), seen from the right. USB-C at +y.", fontsize=6.3, ha="center")
    leader(ax, (ox + s * (W / 2 - 0.5), oy2 + s * USB_ZC), (ox + s * W / 2 + 16, oy2 + s * USB_ZC + 6),
           f"window {WIN_W} x {WIN_H}, centre {USB_ZC:.1f} above the bottom")
    X = 185
    ax.text(X, 196, "Parts", fontsize=8, weight="bold", va="top")
    rows = [["#", "Part", "Make it from", "Qty"],
            ["1a", "Base, aluminium 45 x 36 x 8", "8 mm plate, waterjet", "1"],
            ["1b", "Base, PLA 45 x 36 x 8", "print, bench only", "1"],
            ["2", "Spacer \u00d87 x 4", "PLA print, 100 %", "4"],
            ["3", "Holder plate", "PLA (PETG if hot)", "1"],
            ["4", "Cap", "PETG or ASA print", "1"]]
    y = table(ax, X, 190, rows, [6, 42, 40, 8], size=5.8)
    ax.text(X, y - 2, "Hardware", fontsize=8, weight="bold", va="top")
    rows = [["Qty", "What", "Where"],
            ["4", "M3 x 16 countersunk + 4 M3 nuts", "base > spacer > holder"],
            ["2", "M2 x 12 countersunk + 2 nuts", f"base > {SENSOR_SHORT}"],
            ["3", "M2 x 6 pan head", "cap > holder (side)"],
            ["1", "10-32 set screw 1/8\"", "alu base, centre"],
            ["1", "M5 nut (or M5 x 6 x 7 insert)", "PLA base, centre"],
            ["1", "mini rocker KCD11 (2 tabs)", "cap, +x wall"] if ROCKER else
            ["1", "slide switch SS12D00G4", "on the base, +x"],
            ["-", "Kapton, epoxy, foam tape 1.1, wire", ""]]
    y = table(ax, X, y - 8, rows, [8, 50, 38], size=5.8)
    ax.text(X, y - 2, "Size, weight, frequency", fontsize=8, weight="bold", va="top")
    rows = [["", "aluminium base", "PLA base"],
            ["Size", f"{L:g} x {W:g} x {CAP_TOP:g}", f"{L:g} x {W:g} x {CAP_TOP:g}"],
            ["Weight (estimate)", "about 71 g", "about 53 g"],
            ["Shaker 699B02", "max 250 g: fine", "fine"]]
    y = table(ax, X, y - 8, rows, [26, 36, 34], size=5.8)
    txt(ax, X, y - 2,
        "Legs are 4 mm spacers, clamped by through-bolts, so the top\n"
        "half is far stiffer than v1 (13.5 mm legs). Hand estimate:\n"
        "lowest mode several kHz. Confirm with the tap test (no peak\n"
        "below 1600 Hz) and the shaker check (1.00 g RMS, peak/RMS 1.41).", size=5.8)
    save_sheet(pdf, fig)


# ============================================================ 2 aluminium base
def s2(pdf):
    fig, ax = sheet(2, "Base, aluminium 45 x 36 x 8 (calibration and real machines)", "scale 2 : 1")
    s, ox, oy = 2.0, 70, 125
    base_top(ax, ox, oy, s, "al")
    dim_h(ax, ox - s * L / 2, ox + s * L / 2, oy + s * W / 2 + 8, 1, f"{L:g}", ext_from=(oy, oy))
    dim_v(ax, ox - s * L / 2 - 8, oy - s * W / 2, oy + s * W / 2, f"{W:g}", side=-1, ext_from=(ox, ox))
    ax.text(ox + 2, oy + s * W / 2 + 2.5, "C0 notch = USB side", fontsize=5.8)
    ax.text(ox, oy - s * W / 2 - 6, f"Seen from above. Corners R{R_OUT:g}. Countersinks (dashed) are on the BOTTOM.", fontsize=6.3, ha="center")
    sx, sy = 70, 34
    D.draw_faces(ax, D.section(base_aluminium(), "xz", GY_HOLES[0][1]), sx, sy + 22, s, fc="#e3e5ea", hatch="////")
    ax.text(sx, sy + 16, f"Cut through S1, S2 (y = {GY_HOLES[0][1]:.1f})", fontsize=6.0, ha="center")
    D.draw_faces(ax, D.section(base_aluminium(), "xz", 0.0), sx, sy - 6, s, fc="#e3e5ea", hatch="////")
    D.draw_faces(ax, D.section(set_screw(), "xz", 0.0), sx, sy - 6, s, fc="#555")
    ax.text(sx, sy - 12, "Cut through C (y = 0): 10-32 through, set screw flush on top", fontsize=6.0, ha="center")
    X = 150
    ax.text(X, 196, "Holes, from the centre (C0 notch at the top: x right, y up)", fontsize=7.5, weight="bold", va="top")
    rows = [["Hole", "x", "y", "Drill", "Then", "For"]] + [[h[0], f"{h[1]:.2f}", f"{h[2]:.2f}", h[3], h[4], h[5]] for h in HOLES]
    y = table(ax, X, 190, rows, [10, 11, 11, 17, 36, 50], size=5.9)
    ax.text(X, y - 4, "How to make it (no bottoming tap needed)", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, y - 10,
        "1.  Waterjet the outline from 8 mm aluminium (DXF). Both faces flat.\n"
        "2.  Glue the sheet-7 template on top. Centre-punch C, S1, S2, L1-L4. File the R1 notch C0.\n"
        "3.  Drill press: C 4.0 mm, S1 S2 2.4 mm, L1-L4 3.4 mm, all right through, square.\n"
        "4.  Tap C 10-32 UNF ALL the way through (any tap: the hole is open both ends).\n"
        "5.  Turn over. Countersink L1-L4 to \u00d86.5 and S1 S2 to \u00d84.2 until the heads sit flush.\n"
        "6.  From the top: 10-32 x 1/8\" set screw, flush, drop of threadlocker (stud stop).\n"
        "7.  Deburr. The bottom must stay flat.", size=6)
    yb = y - 58
    ax.add_patch(FancyBboxPatch((X, yb - 20), 132, 19, boxstyle="round,pad=0.5", fc="#fff4e5", ec="#d08000", lw=0.6))
    txt(ax, X + 2, yb - 1.5,
        f"Stud 081A08 (699B02 shaker): its 10-32 end must stick out 4.5 mm or less\n"
        f"({BASE_T - SET_SCREW_L:.1f} mm of thread under the set screw). Hand tight, max 10 in-lb.\n"
        "Magnet: a magnet base with a 10-32 stud screws into C the same way.\n"
        "No 10-32 tap? A machine shop does steps 3-6 in minutes.", size=6)
    save_sheet(pdf, fig)


# ============================================================ 3 PLA base
def s3(pdf):
    fig, ax = sheet(3, "Base, PLA 45 x 36 x 8 (bench and fit tests only)", "scale 2 : 1")
    s, ox, oy = 2.0, 70, 125
    base_top(ax, ox, oy, s, "pla")
    dim_h(ax, ox - s * L / 2, ox + s * L / 2, oy + s * W / 2 + 8, 1, f"{L:g}", ext_from=(oy, oy))
    ax.text(ox, oy - s * W / 2 - 6, "Same holes as the aluminium base. Centre: M5 nut pocket from the top.", fontsize=6.3, ha="center")
    sx, sy = 70, 40
    D.draw_faces(ax, D.section(base_pla(), "xz", 0.0), sx, sy, s, fc="#cfe0ff", hatch="\\\\\\\\")
    D.draw_faces(ax, D.section(nut_pla(), "xz", 0.0), sx, sy, s, fc="#888")
    ax.text(sx, sy - 7, "Cut through C: nut on a 1.5 mm floor, pocket above it filled with epoxy", fontsize=6.2, ha="center")
    X = 150
    ax.text(X, 196, "Print", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, 190, "Bottom face on the bed. 100 % infill (or 6 walls + 60 %). 0.2 mm layers. No supports.\n"
                    "Holes print at size: S1 S2 2.4, L1-L4 3.4, countersinks below.", size=6)
    ax.text(X, 176, "Nut", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, 170,
        "Do this FIRST, before the sensor goes on. M5 nut (your choice: a 10-32 stud sits loose in M5).\n"
        "1.  Drop the nut into the hex pocket, flat on the floor (the hex stops it turning).\n"
        "2.  Kapton tape over the nut (keeps glue out of the thread).\n"
        "3.  Fill the pocket with 5-min epoxy, flush. Scrape flat (locks the nut).\n"
        "4.  The stud comes up through the floor into the nut: turn the probe, hand tight.", size=6)
    ax.add_patch(FancyBboxPatch((X, 120), 132, 18, boxstyle="round,pad=0.5", fc="#fff4e5", ec="#d08000", lw=0.6))
    txt(ax, X + 2, 136.5,
        "Plastic is soft and slowly squashes: no calibration on this base.\n"
        "Use it for wiring, radio and fit checks. Spacers, holder, cap, screws\n"
        "are the same for both bases.", size=6)
    save_sheet(pdf, fig)


# ============================================================ 4 holder + spacers
def s4(pdf):
    fig, ax = sheet(4, "Holder plate and spacers (printed)", "scale 2 : 1")
    s, ox, oy = 2.0, 78, 128
    h = holder()
    for z in (PLATE_Z + 0.5, PLATE_Z + 3.0, PLATE_TOP + 0.6):
        D.draw_faces(ax, D.section(h, "xy", z), ox, oy, s, fc="none", lw=0.6)
    D.draw_faces(ax, D.section(h, "xy", PLATE_Z + 3.6), ox, oy, s, fc="#ffe36e", lw=0.6, alpha=0.5, z=1)   # above the channel: only real openings show
    x0, x1, y0, y1 = BAT
    ax.add_patch(Rectangle((ox + s * x0, oy + s * y0), s * (x1 - x0), s * (y1 - y0), fill=False, ls="--", lw=0.5, ec="#b0502a"))
    ax.text(ox + s * (x0 + x1) / 2, oy + s * 9, "battery here", fontsize=6, ha="center", color="#b0502a")
    x0, x1, y0, y1 = XIAO
    ax.add_patch(Rectangle((ox + s * x0, oy + s * y0), s * (x1 - x0), s * (y1 - y0), fill=False, ls="--", lw=0.5, ec="#2a7a50"))
    ax.text(ox + s * (x0 + x1) / 2, oy + s * 10.5, "XIAO here", fontsize=6, ha="center", color="#2a7a50")
    lx = 14
    leader(ax, (ox + s * 6.5, oy + s * -11.5), (lx + 114, oy - s * 18), "wire hole (all wires)")
    leader(ax, (ox + s * 10, oy + s * 1), (lx + 114, oy + s * 2), "window under the XIAO")
    leader(ax, (ox + s * 16.5, oy + s * 12), (lx + 114, oy + s * 16), f"M3 nut recess (x4), {M3_RECESS_AF:.1f} AF, {M3_RECESS_D:.1f} deep")
    leader(ax, (ox + s * 0.5, oy + s * 13), (lx + 114, oy + s * 21), "0.8 mm rib")
    leader(ax, (ox + s * (STOP_RIB_X[0] + STOP_RIB_X[1]) / 2, oy + s * (XIAO[2] - 0.5)), (lx + 114, oy - s * 6), "XIAO stop")
    for side, pos in CAP_SCREWS:
        (sx_, sy_), (ux, uy) = radial_axis(side, pos)
        ax.plot([ox + s * sx_, ox + s * (sx_ + ux * M2_DEPTH)], [oy + s * sy_, oy + s * (sy_ + uy * M2_DEPTH)], color=RED, lw=1.0)
    ax.text(ox - s * 20, oy + s * 19.5, "red: M2 pilot \u00d81.6 x 7 (3 places)", fontsize=5.8, color=RED)
    ax.text(ox, oy - s * 16 - 8, "Seen from above. Dashed pocket over the sensor is on the underside.", fontsize=6.3, ha="center")
    sx, sy = 78, 42
    D.draw_faces(ax, D.section(h, "xz", 0.0), sx, sy - s * PLATE_Z, s, fc="#ffe36e", hatch="\\\\\\\\")
    ax.text(sx, sy - 7, f"Cut A-A (y = 0). Plate {PLATE_T:g} thick, pocket {POCKET_D:g} deep underneath.", fontsize=6.2, ha="center")
    # spacer
    px, py = 175, 150
    ax.add_patch(Rectangle((px, py), s * SP_D, s * SP_H, fill=False, lw=0.8))
    ax.add_patch(Rectangle((px + s * (SP_D - M3_CLR) / 2, py), s * M3_CLR, s * SP_H, fill=False, lw=0.4, ls="--"))
    dim_h(ax, px, px + s * SP_D, py - 4, -0.5, f"\u00d8{SP_D:g}")
    dim_v(ax, px + s * SP_D + 4, py, py + s * SP_H, f"{SP_H:g}")
    ax.text(px + s * SP_D + 12, py + s * SP_H, "Spacer, 4 pieces\nhole \u00d83.4 (clearance)\nprint standing, 100 %", fontsize=6, va="top")
    X = 175
    ax.text(X, 128, "Print the holder", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, 122,
        "Plate face down, as the STL lies. 0.2 mm layers, 4 walls, 40 %.\n"
        f"The pocket ceiling bridges {min(POCKET[1] - POCKET[0], POCKET[3] - POCKET[2]):.1f} mm across: fine without supports.\n"
        + (f"Over the sensor's pin strip the pocket is {HEADER_CH_D:g} deep ({PLATE_T - HEADER_CH_D:.1f} mm of plate left).\n" if HEADER_CH else "") +
        "PETG instead of PLA for motors above about 50 \u00b0C.", size=6)
    ax.text(X, 100, "How it is held", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, 94,
        "Each corner: M3 x 16 from below, through base, spacer\n"
        "and plate, into an M3 nut in the recess on top.\n"
        "NUT FIRST: drop it into the hex recess (it can't turn there),\n"
        "then turn the BOLT from below. The bolt ends flush with the\n"
        "top, so a nut can't be started on it afterwards.\n"
        "Base, spacers and plate are clamped into one stiff block.\n"
        "The battery and the XIAO sit over the nuts, so nothing may stick up.", size=6)
    save_sheet(pdf, fig)


# ============================================================ 5 cap
def s5(pdf):
    fig, ax = sheet(5, "Cap, sideways rocker (PETG or ASA, roof down)" if SIDE else "Cap (PETG or ASA, printed roof down)", "scale 2 : 1")
    s = 2.0
    c = cap()
    H = CAP_TOP - BT
    # top view with engraving
    tx, ty = 75, 150
    D.draw_faces(ax, D.section(c, "xy", CAP_TOP - 0.25), tx, ty, s, fc="#eeeeee", lw=0.5)
    ax.text(tx, ty - s * W / 2 - 6, "Top: small X / Y / Z key and a charge sign, engraved 0.5 deep", fontsize=6.3, ha="center")
    # view from +y (USB side): x horizontal (seen from +y, +x is to the left)
    vx, vy = 75, min(62, 98 - s * H)        # lower for the taller caps, so the top-view label stays clear
    ax.add_patch(Rectangle((vx - s * L / 2, vy), s * L, s * H, fill=False, lw=0.8))
    wx = vx - s * USB_XC
    ax.add_patch(FancyBboxPatch((wx - s * (WIN_W / 2 - WIN_R), vy + s * (USB_ZC - BT - WIN_H / 2 + WIN_R)),
                                s * (WIN_W - 2 * WIN_R), s * (WIN_H - 2 * WIN_R), boxstyle=f"round,pad={s * WIN_R}", fill=False, lw=0.7))
    for side, pos in CAP_SCREWS:
        if side == "+y":
            ax.add_patch(Rectangle((vx - s * pos - s * M2_CLR / 2, vy + s * (PLATE_Z + PLATE_T / 2 - BT - (M2_CLR + 1) / 2)),
                                   s * M2_CLR, s * (M2_CLR + 1), fill=False, lw=0.5))
    dim_h(ax, wx - s * WIN_W / 2, wx + s * WIN_W / 2, vy + s * H + 4, 0.5, f"window {WIN_W} x {WIN_H}, R{WIN_R:g}")
    dim_v(ax, vx + s * L / 2 + 5, vy, vy + s * (USB_ZC - BT), f"{USB_ZC - BT:.1f}", ext_from=(vx + s * L / 2, wx))
    dim_v(ax, vx + s * L / 2 + 16, vy, vy + s * H, f"{H:g}", ext_from=(vx + s * L / 2, vx + s * L / 2))
    ax.text(vx, vy - 6, f"Seen from the USB side (+y). Window centre {USB_XC:.1f} from the middle, toward +x (left here).", fontsize=6.0, ha="center")
    # view from +x (switch notch or rocker hole); seen from +x, +y is to the right
    nx, ny = 212, 30
    ax.add_patch(Rectangle((nx - s * W / 2, ny), s * W, s * H, fill=False, lw=0.8))
    if ROCKER:
        hx0, hz0 = nx + s * (RK_YC - RK_HOLE_Y / 2), ny + s * (RK_ZC - BT - RK_HOLE_Z / 2)
        ax.add_patch(Rectangle((hx0, hz0), s * RK_HOLE_Y, s * RK_HOLE_Z, fc="white", ec="k", lw=0.7))
        ax.add_patch(Rectangle((nx + s * (RK_YC - RK_FRAME_Y / 2), ny + s * (RK_ZF0 - BT)), s * RK_FRAME_Y, s * RK_FRAME_Z,
                               fill=False, ec="#888", lw=0.5, ls="--"))
    else:
        ax.add_patch(Rectangle((nx - s * NOTCH_W / 2, ny), s * NOTCH_W, s * NOTCH_H, fc="white", ec="k", lw=0.7))
    for side, pos in CAP_SCREWS:
        if side == "+x":
            ax.add_patch(Rectangle((nx + s * pos - s * M2_CLR / 2, ny + s * (PLATE_Z + PLATE_T / 2 - BT - (M2_CLR + 1) / 2)),
                                   s * M2_CLR, s * (M2_CLR + 1), fill=False, lw=0.5))
    if ROCKER:
        dim_h(ax, hx0, hx0 + s * RK_HOLE_Y, ny + s * H + 3, 0.5, f"hole {RK_HOLE_Y:g} x {RK_HOLE_Z:g}")
        dim_v(ax, nx - s * W / 2 - 6, ny, hz0, f"{RK_ZC - BT - RK_HOLE_Z / 2:.1f}", ext_from=(nx - s * W / 2, hx0))
        ax.text(nx, ny - 5, f"Seen from +x: rocker hole ({'long side flat' if SIDE else 'long side up'}), centre {abs(RK_YC):.1f} toward -y (left). Dashed: frame.", fontsize=6, ha="center")
    else:
        dim_h(ax, nx - s * NOTCH_W / 2, nx + s * NOTCH_W / 2, ny + s * NOTCH_H + 2.5, 0.5, f"notch {NOTCH_W:g} x {NOTCH_H:g}")
        ax.text(nx, ny - 5, "Seen from +x: switch notch, open at the bottom", fontsize=6, ha="center")
    X = 175
    ax.text(X, 196, "Cap features", fontsize=7.5, weight="bold", va="top")
    rows = [["Feature", "Where", "Size"],
            ["USB-C window", f"+y wall, x = {USB_XC:.1f}", f"{WIN_W} x {WIN_H}, R{WIN_R:g}, centre {USB_ZC - BT:.1f} up"],
            ["rocker hole", f"+x wall, y = {RK_YC:g}", f"{RK_HOLE_Y:g} x {RK_HOLE_Z:g}, KCD11 snaps in"] if ROCKER else
            ["switch notch", "+x wall, middle", f"{NOTCH_W:g} wide, {NOTCH_H:g} tall, open"],
            ["M2 slot", "-x wall, y = 3", "2.4 x 3.4 (slot = cap sits flat)"],
            ["M2 slot", "+x wall, y = -7", "2.4 x 3.4"],
            ["M2 slot", "+y wall, x = -10", "2.4 x 3.4"],
            ["engraving", "top", "X Y Z key + charge sign, 0.5 deep"]]
    y = table(ax, X, 190, rows, [22, 34, 56], size=5.9)
    ax.text(X, y - 4, "Print", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, y - 10,
        "Roof on the bed (the STL already lies that way). PETG or ASA:\n"
        "PLA goes soft at about 55 \u00b0C on hot motors. 0.2 mm layers,\n"
        "5 walls, 25 % infill, no supports (window bridge 13.4 mm).\n\n"
        "The 3 M2 slots are on 3 different sides, so the cap only fits\n"
        "one way, and the engraved X / Y always match the sensor.", size=6)
    ax.text(X, y - 46, "Top engraving", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, y - 52,
        "Minimal: the X / Y / Z key = the sensor axes, and a lightning sign\n"
        "over the USB-C port. No holes: the cap stays closed (no vent needed).\n"
        + ("Switch: rocker pressed on 'I' = ON. Charge with the switch ON.\n" if ROCKER else
         "Switch: lever toward the USB side = ON. Charge with the switch ON.\n") +
        "Angle on a stud: the long sides are parallel to X. Read the angle\n"
        "between the shaft and a long side (protractor or phone angle app)\n"
        "and type it on the page. On a magnet, turn X along the shaft (0\u00b0).", size=6)
    save_sheet(pdf, fig)


# ============================================================ 6 wiring + build order
def s6(pdf):
    fig, ax = sheet(6, "Wiring and build order", "no scale")
    X = 14
    ax.text(X, 196, "Wiring (sensor: " + ("pin strip kept, pins cut short" if SENSOR_KIND == "wcmcu" else "GY-291 header removed")
            + ")", fontsize=8, weight="bold", va="top")
    rows = [["Sensor pin", "XIAO ESP32-C6", "route"], ["VCC", "3V3", "up through the wire hole"], ["GND", "GND", "same"],
            ["CS", "D3 (GPIO21)", "same"], ["SCL", "D8 (GPIO19, SCK)", "same"], ["SDA", "D10 (GPIO18, MOSI)", "same"],
            ["SDO", "D9 (GPIO20, MISO)", "same"]]
    y = table(ax, X, 188, rows, [26, 36, 44], size=6.2)
    txt(ax, X, y - 2,
        ("Battery red -> rocker tab 1.  Rocker tab 2 -> XIAO BAT+.  Battery black -> BAT-.\n"
         "Rocker KCD11: 2 tabs, either way round. Heat-shrink on both tabs (battery +).\n"
         "  Check with the battery only: 'I' = the XIAO LED blinks, 'O' = off.\n"
         "BAT+ / BAT- wires: down the window under the XIAO, up the wire hole.\n"
         if ROCKER else
         "Battery red -> switch (on the base) -> XIAO BAT+.  Battery black -> BAT-.\n"
         "Switch: middle pin + the outer pin on the USB side, so lever toward USB = ON.\n"
         "  Check with the battery only: ON = the XIAO runs. If not, use the other outer pin.\n"
         "Switch wires come up through the window under the XIAO (BAT pads face down into it).\n") +
        "Never to 5V or 3V3. Check the + and - marks on the pads.\n"
        "28-30 AWG silicone wire, about 6 cm. A dab of epoxy on every joint.\n"
        "Keep the foam tape off the BAT pads.", size=6.2)
    X2 = 150
    ax.text(X2, 196, "Build order", fontsize=8, weight="bold", va="top")
    txt(ax, X2, 188,
        "1.  Make the base (sheet 2 aluminium or sheet 3 PLA).\n"
        + ("2.  Sensor: cut the long pins 1 mm above the black strip (cutters, no heat).\n"
           "     Snip the pins on the back flush. Solder 6 wires to the pin stubs (VCC..CS).\n"
           "3.  Kapton tape on the base top (poke the S1, S2 holes through). Thin hard epoxy.\n"
           "     Board on top: pins toward +x, VCC toward -y, holes over S1 S2: chip over C.\n"
           if SENSOR_KIND == "wcmcu" else
           "2.  GY-291: remove the header, file the pads flat. Solder 6 wires flat on the pads.\n"
           "3.  Kapton tape on the base top (poke the S1, S2 holes through). Thin hard epoxy.\n"
           "     Board on top: pads toward -y, holes over S1 S2, so the chip sits over C.\n") +
        "     2 x M2 x 12 countersunk from below, nuts on top, snug. Cure 24 h.\n"
        + ("4.  Rocker: a 6 cm wire on each tab, heat-shrink. Push the wires, then the switch,\n"
         "     through the cap hole from outside until it clicks ('I' at the top).\n"
         "5.  Sensor wires up through the wire hole.\n"
         "     4 spacers, holder on top, an M3 nut in each recess FIRST, then\n"
         "     4 x M3 x 16 from below. Turn the bolt, the nut stays still.\n"
         "6.  Battery on foam tape, left half, wire end toward -y. Red to rocker tab 1.\n"
         "7.  XIAO: sensor wires on top, BAT+ / BAT- below (down the window, up the wire\n"
         "     hole). BAT+ to rocker tab 2, BAT- to battery black. Foam tape, against the stop.\n"
         "8.  Flash vibbox_probe_xiao_c6. Test with the station web test BEFORE closing.\n"
         "9.  Cap on (fold the wires in), 3 x M2 x 6 from the sides.\n"
         if ROCKER else
         "4.  Switch: solder 2 wires, shorten the pins. Epoxy it on the base at +x,\n"
         "     lever pointing out (sheet 7 outline).\n"
         "5.  Sensor wires up through the wire hole, switch wires up through the XIAO window.\n"
         "     4 spacers, holder on top, an M3 nut in each recess FIRST, then\n"
         "     4 x M3 x 16 from below. Turn the bolt, the nut stays still.\n"
         "6.  Battery on foam tape, left half, wire end toward -y. Red to the switch wire.\n"
         "7.  XIAO: solder the sensor wires and BAT+ / BAT-. Foam tape, push it against the\n"
         "     stop, USB-C at the +y wall.\n"
         "8.  Flash vibbox_probe_xiao_c6. Test with the station web test BEFORE closing.\n"
         "9.  Cap on (notch over the lever), 3 x M2 x 6 from the sides.\n") +
        "10. Calibrate: Z on the shaker, X and Y by the gravity flip (up / down).\n"
        "11. On a machine: note the angle between the shaft and the long side (= X).", size=6.2)
    ax.add_patch(FancyBboxPatch((X2, 40), 132, 40, boxstyle="round,pad=0.5", fc="#fff4e5", ec="#d08000", lw=0.6))
    txt(ax, X2 + 2, 78.5,
        "Measure before printing (values from datasheets or the repo):\n"
        + ("-  WCMCU board (from photos): holes 22.5 apart, pins 8.0 from the hole\n"
           "   line, chip 1.8 / 0.25 from the hole middle. Check yours.\n"
           if SENSOR_KIND == "wcmcu" else
           "-  GY-291 holes: \u00b17.5 / +5.5 mm from the board centre, chip 1.2 mm\n"
           "   toward the holes (measured in the repo). Check yours.\n") +
        "-  LiPo 602030: wires leave near one corner of the short end.\n"
        "-  USB-C plug rubber at most 12 x 6.5 mm.\n"
        + ("-  KCD11 rocker: hole 13.5 x 8.5, about 19 long (from photos): measure yours.\n"
         if ROCKER else "-  SS12D00G4 switch body about 8.6 x 3.6 x 3.5, lever 4 mm.\n") +
        "-  XIAO BAT pads sit over the window (x 4.5-16, y -4..6).", size=6)
    save_sheet(pdf, fig)


# ============================================================ 7 template 1:1
def s7(pdf):
    fig, ax = sheet(7, "1 : 1 template for the aluminium base (cut out, glue on top, punch)", "scale 1 : 1")
    s, ox, oy = 1.0, 75, 115
    base_top(ax, ox, oy, s, "al", labels=True)
    for nm, x, y, *_ in HOLES:
        ax.plot(ox + x, oy + y, "k+", ms=9, mew=0.6)
    bx, by = BOARD_C
    ax.add_patch(Rectangle((ox + bx - GY_L / 2, oy + by - GY_W / 2), GY_L, GY_W, fill=False, lw=0.5, ec="#2a6f9a", ls="--"))
    if SWITCH_KIND == "slide":
        ax.add_patch(Rectangle((ox + SW_X_OUT - SW_BODY[0], oy - SW_BODY[1] / 2), SW_BODY[0], SW_BODY[1], fill=False, lw=0.5, ls="--"))
    ax.text(ox, oy - W / 2 - 6, ("Blue dashed: sensor board (pins at the right edge)." if SENSOR_KIND == "wcmcu" else "Blue dashed: GY-291 (pads at the bottom edge).") +
            ("" if ROCKER else " Black dashed: switch."), fontsize=6.3, ha="center")
    ax.plot([30, 80], [40, 40], lw=1, color="k")
    for xx in (30, 80):
        ax.plot([xx, xx], [38.5, 41.5], lw=1, color="k")
    ax.text(30, 36, "50 mm: measure this line first. If it is not 50 mm,\nprint again at 100 % ('actual size').", fontsize=6.5, va="top")
    X = 160
    ax.text(X, 190, "How to use", fontsize=8, weight="bold", va="top")
    txt(ax, X, 184,
        "1.  Print at 100 % ('actual size', no 'fit to page'). Check the 50 mm line.\n"
        "2.  Cut the outline out, glue it on the top face (glue stick), notch on the notch.\n"
        "3.  Centre-punch the 7 crosses: C, S1, S2, L1-L4.\n"
        "4.  Drill (sheet 2). Peel the paper off.\n"
        "5.  A second copy helps to place the sensor" + ("." if ROCKER else " and the switch."), size=6.5)
    rows = [["Hole", "x", "y", "Drill"]] + [[h[0], f"{h[1]:.2f}", f"{h[2]:.2f}", h[3]] for h in HOLES]
    table(ax, X, 140, rows, [14, 16, 16, 30], size=6.3)
    save_sheet(pdf, fig)


# ============================================================ 8 assembly
def s8(pdf):
    import cadquery as cq
    fig, ax = sheet(8, "Assembly: exploded view, item numbers, parts list", "no scale")
    DZ = {"m3": -26, "m25": -14, "base": 0, "stop": 6, "sensor": 12, "switch": 12, "nut25": 16, "spacer": 26,
          "holder": 40, "nut3": 56, "lipo": 56, "xiao": 66, "cap": 92, "m2out": 14}
    it = []
    for i, w in enumerate(m3_screws()):
        x, y = SP_PTS[i]
        it.append((9 if i == 0 else None, w.translate((0, 0, DZ["m3"])), E.COL["screw"], (x, y, DZ["m3"] + 8)))
    for i, w in enumerate(m25_screws()):
        x, y = GY_HOLES[i]
        it.append((10 if i == 1 else None, w.translate((0, 0, DZ["m25"])), E.COL["screw"], (x, y, DZ["m25"] + 5)))
    it.append((1, base_aluminium(), E.COL["alu"], (-L / 2, -8, 4)))
    it.append((13, set_screw().translate((0, 0, DZ["stop"])), E.COL["dark"], (0, 0, BT + DZ["stop"] - 1.5)))
    it.append((5, sensor().translate((0, 0, DZ["sensor"])), E.COL["sensor"], (-6, -6, BT + DZ["sensor"] + 1)))
    for i, w in enumerate(m25_nuts()):
        it.append((None, w.translate((0, 0, DZ["nut25"])), E.COL["screw"], (0, 0, 0)))
    if ROCKER:
        it.append((8, switch().translate((0, 0, DZ["cap"])), E.COL["switch"], (RK_X_FACE + 3, RK_YC, RK_ZC + 4 + DZ["cap"])))
    else:
        it.append((8, switch().translate((0, 0, DZ["switch"])), E.COL["switch"], (SW_X_OUT + 2, 0, BT + DZ["switch"] + 1.8)))
    for i, p in enumerate(SP_PTS):
        it.append((2 if i == 2 else None, spacer(p).translate((0, 0, DZ["spacer"])), E.COL["spacer"], (p[0] + 3.5, p[1], BT + DZ["spacer"] + 2)))
    it.append((3, holder().translate((0, 0, DZ["holder"])), E.COL["holder"], (PLATE_L / 2, -2, PLATE_Z + 2 + DZ["holder"])))
    for i, w in enumerate(m3_nuts()):
        p = SP_PTS[i]
        it.append((11 if i == 3 else None, w.translate((0, 0, DZ["nut3"])), E.COL["screw"], (p[0], p[1], PLATE_TOP + DZ["nut3"] - 1)))
    it.append((6, lipo().translate((0, 0, DZ["lipo"])), E.COL["lipo"], (-L / 2 + 2.5, -5, PLATE_TOP + 3 + DZ["lipo"])))
    it.append((7, xiao().translate((0, 0, DZ["xiao"])), E.COL["xiao"], (12, -4, XIAO_Z + 1.2 + DZ["xiao"])))
    it.append((4, cap().translate((0, 0, DZ["cap"])), E.COL["cap"], (-L / 2, -6, 18 + DZ["cap"])))
    for i, w in enumerate(m2_screws()):
        side, pos = CAP_SCREWS[i]
        (sx_, sy_), (ux, uy) = radial_axis(side, pos)
        off = (-ux * DZ["m2out"], -uy * DZ["m2out"], DZ["cap"])
        anc = (sx_ - ux * (DZ["m2out"] + 3), sy_ - uy * (DZ["m2out"] + 3), PLATE_Z + 2 + DZ["cap"])
        it.append((12 if side == "+x" else None, w.translate(off), E.COL["screw"], anc))
    lines = [((p[0], p[1], DZ["m3"] - 2), (p[0], p[1], PLATE_TOP + DZ["nut3"] + 3)) for p in SP_PTS]
    lines += [((p[0], p[1], DZ["m25"] - 2), (p[0], p[1], BT + DZ["nut25"] + 4)) for p in GY_HOLES]
    numbered = [(n, p) for (n, _, _, p) in it if n is not None]
    arr, px = E.render([(w, c, 1) for (_, w, c, _) in it], None, azim=-35, elev=18, size=(1100, 1900),
                       anchors=[p for _, p in numbered], lines=lines)
    nz = np.where(arr[:, :, :3].min(axis=2) < 250)
    r0, r1, c0, c1 = nz[0].min() - 10, nz[0].max() + 10, nz[1].min() - 10, nz[1].max() + 10
    crop = arr[r0:r1, c0:c1, :3]
    bw, bh = 110, 168
    ih, iw = crop.shape[:2]
    sc = min(bw / iw, bh / ih)
    ew, eh = iw * sc, ih * sc
    ex0, ey0 = 45 + (bw - ew) / 2, 26 + (bh - eh) / 2
    ax.imshow(crop, extent=(ex0, ex0 + ew, ey0, ey0 + eh), zorder=1, interpolation="none")
    anchors = [(n, (ex0 + (x - c0) * sc, ey0 + eh - (y - r0) * sc)) for (n, _), (x, y) in zip(numbered, px)]
    mid = ex0 + ew / 2
    for col, xb in ((sorted([a for a in anchors if a[1][0] < mid], key=lambda a: -a[1][1]), ex0 - 8),
                    (sorted([a for a in anchors if a[1][0] >= mid], key=lambda a: -a[1][1]), ex0 + ew + 8)):
        last = 1e9
        for n, (xa, ya) in col:
            yb = min(ya, last - 8.5); last = yb
            ax.plot([xb, xa], [yb, ya], lw=0.45, color="k", zorder=5)
            ax.plot(xa, ya, "o", ms=1.8, color="k", zorder=6)
            ax.add_patch(Circle((xb, yb), 3.4, fc="white", ec="k", lw=0.7, zorder=6))
            ax.text(xb, yb, str(n), fontsize=7.5, ha="center", va="center", weight="bold", zorder=7)
    ax.text(ex0 + ew / 2, 21, "Exploded view, aluminium base (PLA base: same, item 13 is a nut)", fontsize=6.3, ha="center")
    X = 175
    ax.text(X, 196, "Parts list", fontsize=8, weight="bold", va="top")
    rows = [["Item", "Part", "Qty", "Type", "Sheet"],
            ["1", "Base 45 x 36 x 8 (aluminium or PLA)", "1", "alu / PLA", "2, 3"],
            ["2", "Spacer \u00d87 x 4", "4", "PLA 100 %", "4"],
            ["3", "Holder plate", "1", "PLA / PETG", "4"],
            ["4", "Cap", "1", "PETG / ASA", "5"],
            ["5", "WCMCU-LIS3DH board (LIS3DSH)" if SENSOR_KIND == "wcmcu" else "GY-291 ADXL345, header removed", "1", "bought", "6"],
            ["6", "LiPo 602030, 300 mAh", "1", "bought", "6"],
            ["7", "XIAO ESP32-C6", "1", "bought", "6"],
            ["8", "Mini rocker KCD11, 2 tabs", "1", "bought", "5, 6"] if ROCKER else
            ["8", "Slide switch SS12D00G4", "1", "bought", "6, 7"],
            ["9", "M3 x 16 countersunk", "4", "ISO 10642", "4"],
            ["10", "M2 x 12 countersunk + nut", "2", "steel", "2"],
            ["11", "M3 nut", "4", "DIN 934", "4"],
            ["12", "M2 x 6 pan head", "3", "steel", "5"],
            ["13", "10-32 set screw 1/8\" (PLA: M5 nut or insert)", "1", "steel", "2, 3"]]
    y = table(ax, X, 190, rows, [9, 52, 7, 22, 12], size=5.8, dy=4.1)
    img2, _ = E.render(E.parts("alu", 1.0), None, azim=-35, elev=24, size=(800, 700))
    nz = np.where(img2[:, :, :3].min(axis=2) < 250)
    img2 = img2[nz[0].min() - 6:nz[0].max() + 6, nz[1].min() - 6:nz[1].max() + 6, :3]
    h2, w2 = img2.shape[:2]; s2 = 50 / max(h2, w2)
    ax.imshow(img2, extent=(X, X + w2 * s2, 28, 28 + h2 * s2), zorder=1, interpolation="none")
    ax.text(X + w2 * s2 / 2, 23, "Assembled", fontsize=6.3, ha="center")
    sec = plt.imread(os.path.join(CHK, "render_v2_section_alu.png"))[:, :, :3]
    h3, w3 = sec.shape[:2]; s3 = 52 / max(h3, w3)
    ax.imshow(sec, extent=(X + 58, X + 58 + w3 * s3, 32, 32 + h3 * s3), zorder=1, interpolation="none")
    ax.text(X + 58 + w3 * s3 / 2, 23, "Cut through the middle", fontsize=6.3, ha="center")
    ax.text(X, y - 3, "Order (details on sheet 6)", fontsize=7.5, weight="bold", va="top")
    txt(ax, X, y - 9, ("13 into 1  ->  5 on 1 with 10  ->  8 into 4  ->  2 + 3 with 9 and 11\n"
                       "->  6 and 7 on 3  ->  test  ->  4 over it, 12 from the sides." if ROCKER else
                       "13 into 1  ->  5 on 1 with 10  ->  8 glued on 1  ->  2 + 3 with 9 and 11\n"
                       "->  6 and 7 on 3  ->  test  ->  4 over it, 12 from the sides."), size=6.1)
    fig.savefig(os.path.join(CHK, "assembly_sheet_v2.png"), dpi=170)
    save_sheet(pdf, fig)


if __name__ == "__main__":
    if SWITCH_KIND != "rocker":           # another cap: just its sheet, as an extra PDF
        fn = os.path.join(OUT, f"probe_v2_cap_{SWITCH_KIND}_sheet.pdf")
        with PdfPages(fn) as pdf:
            s5(pdf)
        print(fn)
        raise SystemExit
    fn = os.path.join(OUT, "probe_v2_drawings_8_sheets.pdf")
    with PdfPages(fn) as pdf:
        for f in (s1, s2, s3, s4, s5, s6, s7, s8):
            f(pdf); print("done", f.__name__)
    print(fn)
