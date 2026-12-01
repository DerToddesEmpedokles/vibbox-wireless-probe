"""Drawing sheets for the station housing (A4, PDF + PNG previews)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "cad"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.backends.backend_pdf import PdfPages
import drawing_helpers as D
from station import *

DATE = "2026-12-01"
NS = 3
IMG = os.path.join(ROOT, "images")
OUTPDF = os.path.join(ROOT, "drawings", "station_drawings_3_sheets.pdf")
os.makedirs(os.path.dirname(OUTPDF), exist_ok=True)
RED = "#c0392b"


def sheet(n, title, scale):
    fig = plt.figure(figsize=(297 / 25.4, 210 / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 297); ax.set_ylim(0, 210); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((8, 8), 281, 194, fill=False, lw=0.8))
    ax.plot([8, 289], [17, 17], lw=0.8, color="k")
    ax.text(11, 12.5, "VibBox station", fontsize=8, weight="bold", va="center")
    ax.text(60, 12.5, "|   " + title, fontsize=8, weight="bold", va="center")
    ax.text(286, 12.5, f"mm   |   {scale}   |   {DATE}   |   sheet {n} / {NS}", fontsize=6.5, va="center", ha="right")
    return fig, ax


def img(ax, name, x0, y0, w):
    a = plt.imread(os.path.join(IMG, name))
    h = w * a.shape[0] / a.shape[1]
    ax.imshow(a, extent=(x0, x0 + w, y0, y0 + h), zorder=1)
    return h


def section(shape, plane, at):
    """like drawing_helpers.section, but with a cutting plane big enough for the whole station"""
    import cadquery as cq
    sh = shape.val() if hasattr(shape, "val") else shape
    n = {"xz": cq.Vector(0, 1, 0), "yz": cq.Vector(1, 0, 0), "xy": cq.Vector(0, 0, 1)}[plane]
    f = cq.Face.makePlane(2000, 2000, basePnt=n * at, dir=n)
    out = []
    for fc in sh.intersect(f).Faces():
        out.append([D.wire_xy(fc.outerWire(), plane)] + [D.wire_xy(w, plane) for w in fc.innerWires()])
    return out


def view(ax, shape, plane, at, ox, oy, s, fc="#dddddd", **kw):
    D.draw_faces(ax, section(shape, plane, at), ox, oy, s, fc=fc, lw=0.5, **kw)


# ============================================================ 1 overview
def s1(pdf):
    fig, ax = sheet(1, "Overview, parts and hardware", "no scale")
    h = img(ax, "station_assembled.png", 14, 70, 82)
    img(ax, "station_exploded.png", 100, 26, 60)
    img(ax, "station_section.png", 14, 24, 82)
    ax.text(14, 22, "Cut through the middle, seen from the front: bank drawer, shelf, Pi 5, ESP32, lid.", fontsize=6)
    X = 166
    ax.text(X, 196, "Printed parts (PETG best, PLA ok indoors)", fontsize=7.5, weight="bold", va="top")
    rows = [["Part", "Size", "Print"],
            ["tray", "172 x 104 x 59", "floor down, 3 walls, 20 %"],
            ["shelf", "164 x 98 x 29", "flat, 3 walls, 25 %"],
            ["lid", "172 x 104 x 7", "flat, shoe up, 3 walls, 20 %"],
            ["left grip", "61 x 40 x 110", "standing, 4 walls, 40 %"],
            ["right grip", "77 x 100 x 106", "standing, 4 walls, 40 %"]]
    y = D.table(ax, X, 189, rows, [22, 30, 66], size=5.9)
    ax.text(X, y - 3, "Hardware", fontsize=7.5, weight="bold", va="top")
    rows = [["Qty", "Part", "For"],
            ["8", "M3 x 16 countersunk + 8 M3 nuts", "both grips"],
            ["4", "M3 x 10-12 (self-tapping in PLA/PETG)", "lid"],
            ["8", "M2 x 6-8 (self-tapping)", "shelf (4), Pi 5 (4)"],
            ["1", "USB-A to USB-C cable, short, 3 A", "bank -> Pi power"],
            ["1", "USB-A to USB-C cable, 10-15 cm", "Pi -> ESP32"],
            ["1", "micro-HDMI to HDMI cable", "Pi -> monitor (check the one in the box)"],
            ["4", "rubber feet (optional)", "bottom"]]
    y = D.table(ax, X, y - 9, rows, [10, 56, 52], size=5.7)
    ax.text(X, y - 3, "Bought parts", fontsize=7.5, weight="bold", va="top")
    D.txt(ax, X, y - 9,
          "Raspberry Pi 5 + Active Cooler, 32 GB card.  ESP32 38-pin devkit (USB-C).\n"
          "Anker PowerCore Select 20000 (A1363): 160 x 68 x 25.5, 5 V 3 A.\n"
          "FEELWORLD LUT6E 6\" monitor on its own NP-F battery, with its tilt arm.\n\n"
          "Overall: box 172 x 104 x 62 (+ 4 shoe), 310 wide with both grips,\n"
          "about 1.3 kg with monitor and bank. Tips over only past about 36 deg.", size=5.9)
    fig.savefig(os.path.join(ROOT, "drawings", "station-sheet-1.png"), dpi=110)
    pdf.savefig(fig); plt.close(fig)


# ============================================================ 2 tray + shelf
def s2(pdf):
    fig, ax = sheet(2, "Tray and shelf", "scale 1 : 2")
    s = 0.5
    T, S = tray(), shelf()
    ox, oy = 18, 128
    view(ax, T, "xy", 45.0, ox, oy, s)
    view(ax, S, "xy", 45.0, ox, oy, s, fc="#ffe36e", alpha=0.8)
    view(ax, S, "xy", 36.0, ox, oy, s, fc="#ffe36e", alpha=0.8)
    ax.text(ox, oy - 6, "Top, cut at 45 mm: tray (grey), shelf with standoffs and ESP32 cradle (yellow)", fontsize=6)
    for (x, y) in PI_HOLES:
        ax.plot(ox + s * x, oy + s * y, "+", color=RED, ms=5, mew=0.6)
    D.dim_h(ax, ox, ox + s * L_BOX, oy + s * W_BOX + 5, 0.5, f"{L_BOX:g}")
    D.dim_v(ax, ox + s * L_BOX + 5, oy, oy + s * W_BOX, f"{W_BOX:g}")
    ox2, oy2 = 18, 52
    view(ax, T, "xy", 15.0, ox2, oy2, s)
    ax.add_patch(Rectangle((ox2 + s * BANK_X0, oy2 + s * ((TUN_Y[0] + TUN_Y[1]) / 2 - BANK[1] / 2)), s * BANK[0], s * BANK[1],
                           fill=False, ls="--", lw=0.6, ec="#555"))
    ax.text(ox2, oy2 - 6, "Top, cut at 15 mm: the bank drawer (dashed), open at the right end", fontsize=6)
    D.dim_v(ax, ox2 + s * L_BOX + 5, oy2 + s * TUN_Y[0], oy2 + s * TUN_Y[1], "70")
    # right end
    ex, ey = 128, 52
    view(ax, T, "yz", L_BOX - 0.5, ex, ey, s)
    view(ax, S, "yz", L_BOX - 0.5, ex, ey, s, fc="#ffe36e", alpha=0.9)
    ax.text(ex, ey - 6, "Right end: drawer opening, cable notch, vents", fontsize=6)
    D.dim_v(ax, ex - 5, ey + s * FLOOR, ey + s * SHELF_Z, f"{SHELF_Z - FLOOR:g}", side=-1)
    X = 196
    ax.text(X, 196, "Positions (from the front-left corner)", fontsize=7.5, weight="bold", va="top")
    rows = [["What", "x", "y", "Note"],
            ["bank drawer", "8 - 172", "17 - 87", "28 tall, bank up to 27"],
            ["shelf top", "", "", f"z = {SHELF_TOP:g}"],
            ["Pi 5 board", f"{PI_X0:g} - {PI_X0 + PI_L:g}", f"{PI_Y0:g} - {PI_Y0 + PI_W:g}", "USB end right"],
            ["Pi standoffs (+)", "14.5 / 72.5", "31.5 / 80.5", "d6 x 5, M2 pilot 1.6"],
            ["ESP32 rails", f"{ESP_CX - ESP_ROW / 2:.1f} / {ESP_CX + ESP_ROW / 2:.1f}", "27 - 77", "slot 1.6, 9 tall"],
            ["cable notch", "right end", f"{NOTCH[0]:g} - {NOTCH[1]:g}", f"from z {NOTCH[2]:g} up"],
            ["SD / button slot", "left end", f"{SD_SLOT[0]:g} - {SD_SLOT[1]:g}", f"z {SD_SLOT[2]:g} - {SD_SLOT[3]:g}"],
            ["lid screws", "7 / 165.5", "6.5 / 97.5", "M3 pilot 2.6 x 12"]]
    y = D.table(ax, X, 189, rows, [24, 20, 18, 30], size=5.6)
    ax.text(X, y - 3, "How it fits", fontsize=7.5, weight="bold", va="top")
    D.txt(ax, X, y - 9,
          "The bank slides in from the right, ports out, until\n"
          "it touches the left wall; its ports sit 4 mm inside.\n"
          "The shelf drops onto the tunnel walls and is held by\n"
          "4 x M2 at x = 40 / 128. Its right edge is a flange that\n"
          "closes the upper right end (no long bridge to print).\n"
          "Nut pockets: left wall (left grip) and the two right\n"
          "corner blocks (right grip), flush on the inside.", size=5.8)
    fig.savefig(os.path.join(ROOT, "drawings", "station-sheet-2.png"), dpi=110)
    pdf.savefig(fig); plt.close(fig)


# ============================================================ 3 lid + grips + build
def s3(pdf):
    fig, ax = sheet(3, "Lid, grips, build order and wiring", "scale 1 : 2")
    s = 0.5
    Lp = lid()
    ox, oy = 18, 140
    view(ax, Lp, "xy", TOP + 1.5, ox, oy, s)
    view(ax, Lp, "xy", TOP + LID_T + 1.0, ox, oy, s, fc="#bbbbbb")
    ax.text(ox, oy - 6, "Lid from above: vents over the Pi fan, cold shoe, HDMI exit", fontsize=6)
    D.leader(ax, (ox + s * SHOE_C[0], oy + s * SHOE_C[1]), (ox + 100, oy + 22), "cold shoe + 1/4\" hole")
    D.leader(ax, (ox + s * 47, oy + s * 70), (ox + 100, oy + 50), "12 vent slots over the Pi fan")
    x0, x1, y0, y1 = HDMI_EXIT
    D.leader(ax, (ox + s * (x0 + x1) / 2, oy + s * (y0 + y1) / 2), (ox + 100, oy + 6), "HDMI cable exit 26 x 14")
    s2 = 0.4
    gx, gy = 14 + s2 * 61, 40
    for w, c in ((tray(), "#dddddd"), (shelf(), "#ffe36e"), (lid(), "#bbbbbb"), (grip(), "#f4a46a"), (grip_right(), "#f4a46a")):
        view(ax, w, "xz", W_BOX / 2, gx, gy, s2, fc=c)
    ax.add_patch(Rectangle((gx + s2 * BANK_X0, gy + s2 * FLOOR), s2 * BANK[0], s2 * BANK[2], fill=False, ls="--", lw=0.5, ec="#555"))
    ax.text(14, gy - 6, "Cut through the middle, seen from the front (scale 1 : 2.5): both grips, bank drawer (dashed)", fontsize=6)
    D.dim_h(ax, gx + s2 * (GRIP_CX - GRIP_D / 2), gx + s2 * (RG_CX + GRIP_D / 2), gy - 12, 0.5, "310")
    D.dim_v(ax, gx + s2 * (RG_CX + GRIP_D / 2) + 4, gy + s2 * RG_BAR_Z[0], gy + s2 * RG_BAR_Z[1], "106")
    X = 150
    ax.text(X, 196, "Build order", fontsize=7.5, weight="bold", va="top")
    D.txt(ax, X, 189,
          "1.  Print the 5 parts (sheet 1).\n"
          "2.  Nuts first: press 4 M3 nuts into the left wall pockets (inside) and 4 into the\n"
          "     right corner blocks. Tape over them. Bolt both grips on, 4 x M3 x 16 each.\n"
          "3.  ESP32: push its pins into the two cradle slots on the shelf.\n"
          "4.  Pi 5 on the standoffs, USB end toward the ESP32, 4 x M2.\n"
          "5.  Shelf into the tray, 4 x M2. Pi -> ESP32 USB cable.\n"
          "6.  Power cable: Pi USB-C along the front, out through the notch, down the\n"
          "     channel behind the right-grip bracket, into the bank's USB-A port.\n"
          "7.  HDMI cable: Pi micro-HDMI 0 (left one) up through the lid exit.\n"
          "8.  Lid on, 4 x M3. Monitor's tilt arm into the cold shoe, HDMI cable in.\n"
          "9.  Bank into the drawer, ports out. Plug in the power cable: the Pi starts.", size=5.9)
    ax.text(X, 116, "Wiring", fontsize=7.5, weight="bold", va="top")
    rows = [["From", "To", "Cable"],
            ["bank USB-A (either)", "Pi 5 USB-C", "short, thick, 3 A"],
            ["Pi 5 USB-A", "ESP32 USB-C", "10-15 cm"],
            ["Pi 5 micro-HDMI 0", "monitor HDMI in", "micro-HDMI to HDMI"],
            ["monitor", "own NP-F battery", "-"]]
    y = D.table(ax, X, 109, rows, [36, 32, 40], size=5.8)
    ax.add_patch(Rectangle((X, 40), 132, 34, fc="#fff4e5", ec="#d08000", lw=0.6))
    D.txt(ax, X + 2, 72.5,
          "Good to know\n"
          "-  On a 5 V 3 A bank the Pi limits its USB ports to 600 mA: fine for the ESP32.\n"
          "-  Charge the bank (micro-USB INPUT) with the station off.\n"
          "-  Pull the bank out a few cm to press its button and see its LEDs.\n"
          "-  Not measured by hand yet: Pi port heights, ESP32 size (from a photo),\n"
          "   the tilt arm's shoe. Room is left; check before printing the lid.", size=5.8)
    fig.savefig(os.path.join(ROOT, "drawings", "station-sheet-3.png"), dpi=110)
    pdf.savefig(fig); plt.close(fig)


if __name__ == "__main__":
    with PdfPages(OUTPDF) as pdf:
        s1(pdf); s2(pdf); s3(pdf)
    print(OUTPDF)
