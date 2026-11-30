"""VibBox probe v2 - rounded rectangle, battery and XIAO side by side (CadQuery).
Origin: stud axis on the bottom face of the base. +z up. +x = long side (sensor X), +y = USB-C side (sensor Y).
All sizes in mm.
"""
import math
import cadquery as cq

# ---------------- outline ----------------
L, W = 45.0, 36.0          # outer size
R_OUT = 3.5                # outer corner radius
WALL = 2.0                 # cap wall
LI, WI = L - 2 * WALL, W - 2 * WALL     # inner 41 x 32
R_IN = R_OUT - WALL        # 2

# ---------------- base ----------------
BASE_T = 8.0
BT = BASE_T
UNF_DRILL = 4.0            # 10-32 UNF tap drill, tapped through
SET_SCREW_L = 3.2          # 10-32 x 1/8" set screw on top = stud stop
NUT1032_AF, NUT1032_T = 9.53, 3.18
NUT1032_POCKET_AF = 9.8
PLA_NUT_FLOOR = 1.5
PLA_CLEAR_1032 = 5.2

# ---------------- sensor GY-291 (header removed) ----------------
GY_L, GY_W, GY_T = 20.4, 15.8, 1.6     # long side along x
GY_PARTS_H = 1.5
CHIP_DY = 1.2                          # chip is 1.2 mm from board centre toward the holes (+y)
BOARD_C = (0.0, -CHIP_DY)              # so the chip sits on the stud axis
GY_HOLE_DX, GY_HOLE_DY = 7.5, 5.5      # holes from board centre (holes on +y, pads on -y)
GY_HOLES = [(sx * GY_HOLE_DX, BOARD_C[1] + GY_HOLE_DY) for sx in (-1, 1)]
EPOXY = 0.1
M25_CLR, M25_CSK = 2.4, 4.2          # sensor screws: M2 countersunk (was M2.5)
M25_NUT_AF, M25_NUT_T = 4.0, 1.6      # M2 nut

# ---------------- spacers / holder plate ----------------
SP_PTS = [(sx * 16.5, sy * 12.0) for sx in (-1, 1) for sy in (-1, 1)]
SP_D, SP_H = 7.0, 4.0
M3_CLR, M3_CSK = 3.4, 6.5
M3_NUT_AF, M3_NUT_T = 5.5, 2.4
M3_RECESS_AF, M3_RECESS_D = M3_NUT_AF + 0.3, M3_NUT_T + 0.2   # nut drops in by hand, sits 0.2 below the top
PLATE_Z = BT + SP_H                    # 12
PLATE_T = 4.0
PLATE_TOP = PLATE_Z + PLATE_T          # 16
PLATE_L, PLATE_W, PLATE_R = LI - 1.0, WI - 1.0, 1.5     # 0.5 mm clearance to the cap
POCKET_D = 2.5                         # pocket under the plate over the sensor
POCKET = (-11.7, 11.7, -10.6, 8.2)     # x0, x1, y0, y1

# ---------------- battery + XIAO (side by side) ----------------
BAT = (-20.0, 0.0, -15.0, 15.0)        # 602030: 20 x 30 x 6, wire end at -y
BAT_T = 6.0
TAPE = 1.1                             # foam tape under the XIAO
XIAO = (1.5, 19.3, -6.2, 14.8)         # 17.8 x 21, USB-C at +y (mouth 0.2 mm inside the wall)
XIAO_T = 1.2
USB_W, USB_H, USB_L, USB_OVER = 8.9, 3.2, 7.4, 1.0
XIAO_Z = PLATE_TOP + TAPE
USB_ZC = XIAO_Z + XIAO_T + USB_H / 2
USB_XC = (XIAO[0] + XIAO[1]) / 2

# ---------------- cap ----------------
WIN_W, WIN_H, WIN_R = 13.4, 7.4, 1.0   # USB-C window (rounded rectangle): plug rubber up to 12 x 6.5
CAP_IN_TOP = round(max(USB_ZC + WIN_H / 2 + 0.45, PLATE_TOP + BAT_T + 1.0), 1)
CAP_TOP_T = 2.0
CAP_TOP = CAP_IN_TOP + CAP_TOP_T       # overall height
ENGR = 0.5

# ---------------- switch SS12D00G4 on the base at +x ----------------
SW_X_OUT = LI / 2 - 0.2                # body outer face
SW_BODY = (3.5, 8.6, 3.6)              # radial(x), tangential(y), height
SW_LEVER = 4.0
NOTCH_W, NOTCH_H = 7.0, 4.5

# ---------------- cap screws: 3 x M2 radial into the plate edge ----------------
M2_PILOT, M2_CLR = 1.6, 2.4
M2_DEPTH = 7.0
CAP_SCREWS = [("-x", 3.0), ("+x", -7.0), ("+y", -10.0)]   # (side, position along that side)

# ---------------- wire holes in the plate ----------------
WIRE_HOLE = (3.0, 10.0, -14.0, -9.0)       # sensor + battery wires (free corner, lower right)
BAT_WIN = (4.5, 16.0, -4.0, 6.0)           # under the XIAO: BAT pads + switch wires


def W0(z=0.0):
    return cq.Workplane("XY").workplane(offset=z)


def rrect(l, w, r, h, z=0.0):
    s = W0(z).rect(l, w).extrude(h)
    return s.edges("|Z").fillet(r) if r > 0 else s


def boxp(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cone(r_bot, r_top, h, x, y, z, up=True):
    d = cq.Vector(0, 0, 1) if up else cq.Vector(0, 0, -1)
    return cq.Workplane().add(cq.Solid.makeCone(r_bot, r_top, h, cq.Vector(x, y, z), d))


def hexprism(af, h, x, y, z, rot=0):
    d = af / math.cos(math.radians(30))
    return W0(z).center(x, y).transformed(rotate=(0, 0, rot)).polygon(6, d).extrude(h)


def csk_from_below(part, pts, d_clr, d_csk, depth):
    for (x, y) in pts:
        part = part.cut(W0().center(x, y).circle(d_clr / 2).extrude(depth))
        part = part.cut(cone(d_csk / 2, d_clr / 2, (d_csk - d_clr) / 2, x, y, 0))
    return part


def base_outline():
    b = rrect(L, W, R_OUT, BASE_T)
    return b.cut(W0().center(0, W / 2).circle(1.0).extrude(BASE_T))     # R1 notch = USB side, seen from below


def base_aluminium():
    b = base_outline()
    b = csk_from_below(b, SP_PTS, M3_CLR, M3_CSK, BASE_T)
    b = csk_from_below(b, GY_HOLES, M25_CLR, M25_CSK, BASE_T)
    return b.cut(W0().circle(UNF_DRILL / 2).extrude(BASE_T))


def set_screw():
    return W0(BT - SET_SCREW_L).circle(UNF_DRILL / 2).extrude(SET_SCREW_L)


def base_pla():
    b = base_outline()
    b = csk_from_below(b, SP_PTS, M3_CLR, M3_CSK, BASE_T)
    b = csk_from_below(b, GY_HOLES, M25_CLR, M25_CSK, BASE_T)
    b = b.cut(W0().circle(PLA_CLEAR_1032 / 2).extrude(BASE_T))
    return b.cut(hexprism(NUT1032_POCKET_AF, BASE_T, 0, 0, PLA_NUT_FLOOR, 30))


def nut_1032():
    return hexprism(NUT1032_AF, NUT1032_T, 0, 0, PLA_NUT_FLOOR, 30).cut(W0().circle(2.0).extrude(10))


def spacer(at=None):
    s = W0().circle(SP_D / 2).circle(M3_CLR / 2).extrude(SP_H)
    return s.translate((at[0], at[1], BT)) if at else s


def half_dim(side, lx, wy):
    return lx / 2 if side in ("+x", "-x") else wy / 2


def radial_cyl(side, pos, r, s0, s1, z, slot_h=None):
    """cylinder (or vertical slot) along the outward normal of a side, from s0 to s1 (distance from centre)"""
    rot, p = {"+x": (0, pos), "-x": (180, -pos), "+y": (90, -pos), "-y": (270, pos)}[side]
    wp = cq.Workplane("YZ").workplane(offset=s0).center(p, z)
    c = wp.slot2D(slot_h, 2 * r, 90).extrude(s1 - s0) if slot_h else wp.circle(r).extrude(s1 - s0)
    return c.rotate((0, 0, 0), (0, 0, 1), rot)


def radial_axis(side, pos):
    """start point on the plate edge, inward unit vector"""
    if side == "-x":
        return (-PLATE_L / 2, pos), (1, 0)
    if side == "+x":
        return (PLATE_L / 2, pos), (-1, 0)
    if side == "+y":
        return (pos, PLATE_W / 2), (0, -1)
    return (pos, -PLATE_W / 2), (0, 1)


def holder():
    h = rrect(PLATE_L, PLATE_W, PLATE_R, PLATE_T, PLATE_Z)
    # pocket over the sensor (underside)
    x0, x1, y0, y1 = POCKET
    h = h.cut(boxp(x0, x1, y0, y1, PLATE_Z - 0.01, PLATE_Z + POCKET_D))
    # through-bolt holes + flush M3 nut recesses on top
    for (x, y) in SP_PTS:
        h = h.cut(W0(PLATE_Z).center(x, y).circle(M3_CLR / 2).extrude(PLATE_T))
        h = h.cut(hexprism(M3_RECESS_AF, M3_RECESS_D + 0.01, x, y, PLATE_TOP - M3_RECESS_D, 0))
    # relief over the switch (underside), so a taller switch body still fits
    h = h.cut(boxp(16.5, PLATE_L / 2 + 0.1, -5.0, 5.0, PLATE_Z - 0.01, PLATE_Z + 2.0))
    # wire holes
    for (a, b, c, d) in (WIRE_HOLE, BAT_WIN):
        h = h.cut(boxp(a, b, c, d, PLATE_Z - 0.01, PLATE_TOP + 0.01))
    # radial M2 pilots (cap screws), mid-thickness
    zc = PLATE_Z + PLATE_T / 2
    for side, pos in CAP_SCREWS:
        hd = half_dim(side, PLATE_L, PLATE_W)
        h = h.cut(radial_cyl(side, pos, M2_PILOT / 2, hd - M2_DEPTH, hd + 0.1, zc))
    # thin rib between battery and XIAO, stop rib at the far end of the XIAO
    h = h.union(boxp(0.6, 1.4, -14.0, 14.0, PLATE_TOP, PLATE_TOP + 2.5))
    h = h.union(boxp(4.5, 16.5, XIAO[2] - 0.9, XIAO[2] - 0.1, PLATE_TOP, PLATE_TOP + TAPE + 1.0))
    return h


def cap():
    H = CAP_TOP - BT
    c = rrect(L, W, R_OUT, H, BT)
    c = c.cut(rrect(LI, WI, R_IN, CAP_IN_TOP - BT, BT - 0.01))
    # USB-C window (+y wall)
    win = boxp(USB_XC - WIN_W / 2, USB_XC + WIN_W / 2, WI / 2 - 1.0, W / 2 + 1.0,
               USB_ZC - WIN_H / 2, USB_ZC + WIN_H / 2).edges("|Y").fillet(WIN_R)
    c = c.cut(win)
    # switch notch, open at the bottom (+x wall)
    c = c.cut(boxp(LI / 2 - 1.0, L / 2 + 1.0, -NOTCH_W / 2, NOTCH_W / 2, BT - 0.1, BT + NOTCH_H))
    # radial M2 slots (2.4 wide, 3.4 tall so the cap can sit flat on the base)
    zc = PLATE_Z + PLATE_T / 2
    for side, pos in CAP_SCREWS:
        hi, ho = half_dim(side, LI, WI), half_dim(side, L, W)
        c = c.cut(radial_cyl(side, pos, M2_CLR / 2, hi - 0.5, ho + 0.5, zc, slot_h=M2_CLR + 1.0))
    c = c.cut(engraving())
    return c


TRIAD_O = (-12.0, -3.0)     # where the X / Y arrows start (top view)


def engr_text(txt, size, x, y):
    return W0(CAP_TOP - ENGR).center(x, y).text(txt, size, ENGR + 0.1, combine=False, kind="bold",
                                                   halign="center", valign="center")


def engraving_items():
    """Top engraving, 0.5 deep: list of (name, solid). Names are used by the layout check."""
    z = CAP_TOP - ENGR
    h = ENGR + 0.1
    it = []
    # axis triad: X along +x, Y along +y, Z = circle with dot (out of the top)
    ox, oy = TRIAD_O
    tri = boxp(ox + 2.4, ox + 8.0, oy - 0.5, oy + 0.5, z, CAP_TOP + 0.1)
    tri = tri.union(W0(z).polyline([(ox + 8.0, oy - 1.9), (ox + 11.0, oy), (ox + 8.0, oy + 1.9)]).close().extrude(h))
    tri = tri.union(boxp(ox - 0.5, ox + 0.5, oy + 2.4, oy + 8.0, z, CAP_TOP + 0.1))
    tri = tri.union(W0(z).polyline([(ox - 1.9, oy + 8.0), (ox, oy + 11.0), (ox + 1.9, oy + 8.0)]).close().extrude(h))
    tri = tri.union(W0(z).center(ox, oy).circle(2.0).circle(1.4).extrude(h))
    tri = tri.union(W0(z).center(ox, oy).circle(0.6).extrude(h))
    it.append(("triad", tri))
    it.append(("X", engr_text("X", 3.4, ox + 9.6, oy + 3.7)))
    it.append(("Y", engr_text("Y", 3.4, ox + 3.7, oy + 9.6)))
    it.append(("Z", engr_text("Z", 3.4, ox - 3.7, oy - 3.7)))
    # name
    it.append(("name", engr_text("VibBox", 3.6, -12.0, 13.6)))
    # charging: lightning sign + USB-C, right above the USB-C window (+y wall)
    bx, by = USB_XC - 6.6, 13.6
    bolt = [(bx + 0.5, by + 2.6), (bx - 1.5, by - 0.3), (bx - 0.1, by - 0.3), (bx - 0.5, by - 2.6),
            (bx + 1.5, by + 0.5), (bx + 0.1, by + 0.5)]
    it.append(("bolt", W0(z).polyline(bolt).close().extrude(h)))
    it.append(("USB-C", engr_text("USB-C", 3.4, USB_XC + 1.4, by)))
    # switch (+x wall): lever toward the USB side = ON
    sx = 17.6
    arr = boxp(sx - 0.35, sx + 0.35, -3.2, 2.2, z, CAP_TOP + 0.1)
    arr = arr.union(W0(z).polyline([(sx - 1.5, 2.2), (sx, 4.2), (sx + 1.5, 2.2)]).close().extrude(h))
    it.append(("switch arrow", arr))
    it.append(("ON", engr_text("ON", 3.2, sx, 6.6)))
    it.append(("OFF", engr_text("OFF", 3.2, sx, -6.2)))
    # the one rule people forget
    it.append(("note", engr_text("switch ON to charge", 3.0, -1.0, -13.6)))
    return it


def engraving():
    e = None
    for _, s in engraving_items():
        e = s if e is None else e.union(s)
    return e


# ---------------- bought parts (simple blocks) ----------------
def sensor():
    bx, by = BOARD_C
    z0 = BT + EPOXY
    s = boxp(bx - GY_L / 2, bx + GY_L / 2, by - GY_W / 2, by + GY_W / 2, z0, z0 + GY_T)
    for (x, y) in GY_HOLES:
        s = s.cut(W0(z0).center(x, y).circle(1.5).extrude(GY_T))
    s = s.union(boxp(-2.5, 2.5, -2.5, 2.5, z0 + GY_T, z0 + GY_T + 1.0))                       # ADXL345 chip
    s = s.union(boxp(bx - 8.0, bx - 2.6, by - 5.5, by + 2.0, z0 + GY_T, z0 + GY_T + GY_PARTS_H))  # LDO / caps
    return s


def chip_centre():
    return (0.0, 0.0, BT + EPOXY + GY_T + 0.5)


def m25_nuts():
    z = BT + EPOXY + GY_T
    return [hexprism(M25_NUT_AF, M25_NUT_T, x, y, z, 30).cut(W0(z).center(x, y).circle(1.0).extrude(3)) for (x, y) in GY_HOLES]


def lipo():
    x0, x1, y0, y1 = BAT
    return boxp(x0, x1, y0, y1, PLATE_TOP + 0.05, PLATE_TOP + BAT_T)


def xiao():
    x0, x1, y0, y1 = XIAO
    p = boxp(x0, x1, y0, y1, XIAO_Z, XIAO_Z + XIAO_T)
    p = p.union(boxp(USB_XC - USB_W / 2, USB_XC + USB_W / 2, y1 + USB_OVER - USB_L, y1 + USB_OVER,
                     XIAO_Z + XIAO_T, XIAO_Z + XIAO_T + USB_H))
    p = p.union(boxp(x0 + 1.0, x1 - 1.0, y0 + 1.0, y1 - USB_L, XIAO_Z + XIAO_T, XIAO_Z + XIAO_T + 1.6))
    return p


def tape():
    x0, x1, y0, y1 = XIAO
    t = boxp(x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5, PLATE_TOP, PLATE_TOP + TAPE - 0.05)
    a, b, c_, d = BAT_WIN
    return t.cut(boxp(a - 0.5, b + 0.5, c_ - 0.5, d + 0.5, PLATE_TOP - 1, PLATE_TOP + 2))


def switch():
    x1 = SW_X_OUT
    x0 = x1 - SW_BODY[0]
    bx = boxp(x0, x1, -SW_BODY[1] / 2, SW_BODY[1] / 2, BT + 0.05, BT + SW_BODY[2])
    lever = boxp(x1, x1 + SW_LEVER, -0.75, 0.75, BT + 1.0, BT + 2.6)
    pins = boxp(x0 - 2.5, x0, -3.0, 3.0, BT + 1.5, BT + 2.1)
    return bx.union(lever).union(pins)


def screw_csk(x, y, d, d_head, length, z_head=0.0):
    """countersunk screw, head flush on the bottom face, shank up"""
    hh = (d_head - d) / 2
    head = cone(d_head / 2 - 0.05, d / 2, hh, x, y, z_head)
    return W0(z_head).center(x, y).circle(d / 2 - 0.12).extrude(length).union(head)


def m3_screws():
    return [screw_csk(x, y, 3.0, M3_CSK, 16.0) for (x, y) in SP_PTS]


def m3_nuts():
    return [hexprism(M3_NUT_AF, M3_NUT_T, x, y, PLATE_TOP - M3_RECESS_D, 0).cut(W0(0).center(x, y).circle(1.5).extrude(30))
            for (x, y) in SP_PTS]


def m25_screws():
    return [screw_csk(x, y, 2.0, M25_CSK, 12.0) for (x, y) in GY_HOLES]


def m2_screws():
    out = []
    zc = PLATE_Z + PLATE_T / 2
    for side, pos in CAP_SCREWS:
        ho = half_dim(side, L, W)
        out.append(radial_cyl(side, pos, 0.75, ho - 6.0, ho, zc).union(radial_cyl(side, pos, 1.9, ho, ho + 1.3, zc)))
    return out


def usb_plug():
    """plug fully inserted: metal shell 8.4 x 2.6, 6.6 long into the receptacle; rubber 12 x 6.5 behind it"""
    y_front = XIAO[3] + USB_OVER          # receptacle mouth
    shell = boxp(USB_XC - 4.2, USB_XC + 4.2, y_front - 6.6, y_front, USB_ZC - 1.3, USB_ZC + 1.3)
    rub = boxp(USB_XC - 6.0, USB_XC + 6.0, y_front + 0.3, y_front + 18.0, USB_ZC - 3.25, USB_ZC + 3.25)
    return shell, rub
