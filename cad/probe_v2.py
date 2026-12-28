"""VibBox probe v2 - rounded rectangle, battery and XIAO side by side (CadQuery).
Origin: stud axis on the bottom face of the base. +z up. +x = long side (sensor X), +y = USB-C side (sensor Y).
All sizes in mm.
"""
import math
import os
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
# Aluminium base: M5 x 0.8 tapped through (the user's choice, 2026-12-28; was 10-32 UNF, drill 4.0, 1/8" set screw)
ALU_STUD = "M5"
ALU_DRILL = 4.2            # M5 x 0.8 tap drill, tapped through
UNF_DRILL = ALU_DRILL      # old name
SET_SCREW_L = 3.0          # M5 x 3 grub screw (set screw) on top = stud stop, flush
# PLA bases (bench only): M5 stud thread too (the user's choice, 2026-12-06).
# Note: the PCB 081A08 shaker stud is 10-32; in an M5 thread it screws in but sits loose.
PLA_STUD = "M5"
NUT_PLA_AF, NUT_PLA_T = 8.0, 4.0        # M5 hex nut (DIN 934)
NUT_PLA_POCKET_AF = 8.3
PLA_NUT_FLOOR = 1.5
PLA_CLEAR = 5.5                          # M5 clearance through the floor
# PLA base, option 2: an M5 x 6 x 7 brass heat-set insert (from the user's insert kit: M5, 6 long, 7 outside),
# pressed in from the bottom with a soldering iron. Straight printed hole, a bit smaller than the insert.
INS_L = 6.0
INS_OD_MOUTH, INS_OD_DEEP = 7.0, 7.0     # insert outside (straight knurl)
INS_HOLE_MOUTH = 6.4                     # printed hole at the bottom face
INS_HOLE_DEEP = 6.4
INS_HOLE_DEPTH = 6.8                     # 0.8 deeper than the insert, for the melted plastic

# ---------------- sensor board ----------------
# "wcmcu": purple WCMCU-LIS3DH board (the chip on the user's board answers as a LIS3DSH, ID 0x3F).
#          11 pins in a row, 2 holes on the other long edge. Long side along y, pins toward +x,
#          VCC end toward -y (next to the wire hole). Sizes from the user's photos, scaled by the
#          2.54 mm pin pitch (+-0.5 mm): holes 22.5 apart, pad row 8.0 from the hole line,
#          chip 1.8 toward the pads and 0.25 toward VCC from the middle of the holes, board about 28 x 12.
#          Header: black strip stays on the chip side, long pins cut about 1 mm above it, back pins snipped flush.
# "gy291": GY-291 ADXL345, header removed (the first design).
SENSOR_KIND = os.environ.get("VIBBOX_SENSOR", "wcmcu")
assert SENSOR_KIND in ("wcmcu", "gy291"), SENSOR_KIND
SENSOR_NAME = "WCMCU-LIS3DH board (LIS3DSH chip)" if SENSOR_KIND == "wcmcu" else "GY-291 (ADXL345)"
SENSOR_SHORT = "WCMCU sensor" if SENSOR_KIND == "wcmcu" else "GY-291"
M25_CLR, M25_CSK = 2.4, 4.2          # sensor screws: M2 countersunk (was M2.5)
M25_NUT_AF, M25_NUT_T = 4.0, 1.6      # M2 nut
if SENSOR_KIND == "wcmcu":
    SB_L, SB_W, SB_T = 28.0, 12.0, 1.6     # board: long side, short side, thickness
    WC_HOLE_SPAN = 22.5                    # hole to hole (long side)
    WC_PAD_FROM_HOLES = 8.0                # pad row from the hole line
    WC_HOLE_EDGE = 2.5                     # hole line from its long edge
    WC_CHIP = (1.8, 0.25)                  # chip from the middle of the holes: toward the pads, toward VCC
    # map (v toward pads, u toward VCC) from the hole middle to the base: chip on the stud axis
    def _wc(v, u):
        return (v - WC_CHIP[0], -(u - WC_CHIP[1]))
    BOARD_C = (_wc(SB_W / 2 - WC_HOLE_EDGE, 0.0)[0], _wc(0.0, 0.0)[1])   # board centre on the base
    GY_L, GY_W, GY_T = SB_W, SB_L, SB_T    # size along x, along y (names kept for the other scripts)
    GY_HOLES = [_wc(0.0, u) for u in (WC_HOLE_SPAN / 2, -WC_HOLE_SPAN / 2)]   # VCC end first (-y)
    WC_PINS = [_wc(WC_PAD_FROM_HOLES, 12.7 - 2.54 * i) for i in range(11)]  # VCC, GND, SCL, SDA, SDO, CS, INT1, INT2, ADC1-3
    WC_HEADER_H = 2.5 + 1.0                # black strip + pin stubs left on the chip side
    GY_PARTS_H = WC_HEADER_H
    EPOXY = 0.3                            # Kapton + epoxy, fills over the flush-cut pins on the back
else:
    GY_L, GY_W, GY_T = 20.4, 15.8, 1.6     # long side along x
    GY_PARTS_H = 1.5
    CHIP_DY = 1.2                          # chip is 1.2 mm from board centre toward the holes (+y)
    BOARD_C = (0.0, -CHIP_DY)              # so the chip sits on the stud axis
    GY_HOLE_DX, GY_HOLE_DY = 7.5, 5.5      # holes from board centre (holes on +y, pads on -y)
    GY_HOLES = [(sx * GY_HOLE_DX, BOARD_C[1] + GY_HOLE_DY) for sx in (-1, 1)]
    EPOXY = 0.1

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
if SENSOR_KIND == "wcmcu":
    _bx0, _bx1 = BOARD_C[0] - GY_L / 2, BOARD_C[0] + GY_L / 2
    _by0, _by1 = BOARD_C[1] - GY_W / 2, BOARD_C[1] + GY_W / 2
    POCKET = (_bx0 - 0.6, _bx1 + 0.6, _by0 - 0.6, _by1 + 0.6)     # x0, x1, y0, y1
    HEADER_CH_D = 3.2                                             # deeper channel over the pin strip
    HEADER_CH = (WC_PINS[0][0] - 1.6, WC_PINS[0][0] + 1.6, WC_PINS[0][1] - 1.75, WC_PINS[-1][1] + 1.75)
else:
    POCKET = (-11.7, 11.7, -10.6, 8.2)     # x0, x1, y0, y1
    HEADER_CH_D, HEADER_CH = 0.0, None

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

# ---------------- on/off switch: which one ----------------
# "rocker":      KCD11 mini rocker, long side upright, snapped into the +x cap wall in the free corner
#                (lower right, next to the XIAO). Cap 33.1 tall; base, spacers, holder and bolts unchanged.
# "rocker_side": the same rocker turned 90 deg (long side flat), higher up, over the end of the XIAO.
#                Cap about 31.7 tall; the sensor wires pass under it (2.5 mm above the XIAO board).
# "slide":       SS12D00G4 on the base at +x, lever out of a notch (the first design, cap 26.1 tall).
# Pick one with the environment variable VIBBOX_SWITCH (default "rocker"). One holder fits both rocker caps.
SWITCH_KIND = os.environ.get("VIBBOX_SWITCH", "rocker")
assert SWITCH_KIND in ("rocker", "rocker_side", "slide"), SWITCH_KIND
ROCKER = SWITCH_KIND != "slide"
SIDE = SWITCH_KIND == "rocker_side"
# KCD11 sizes: shop data 15 x 10 x 18 incl. tabs, hole 13.5 x 8.5; the user's switch measured from
# photos against a caliper scale (+-1 mm): frame 15 x 10.4, 19 long, about 4.2 outside the wall.
RK_LONG, RK_SHORT = 13.5, 8.5          # body through the hole
RK_HOLE_LONG, RK_HOLE_SHORT = 13.6, 8.6  # snap-in hole in the wall (shop 13.5 x 8.5, +0.1)
RK_FRAME_LONG, RK_FRAME_SHORT, RK_FRAME_T = 15.0, 10.4, 1.6
RK_PROUD = 4.2                         # rocker + frame outside the wall face
RK_BODY_D = 9.3                        # wall face to the end of the body
RK_DEPTH = 14.9                        # wall face to the tab ends
RK_TAB_W, RK_TAB_T = 3.0, 0.6
RK_TABS_FROM_END = (2.3, 7.2)          # tab positions from one end of the frame (long side)
RK_X_FACE = L / 2                      # the frame sits on the outer face of the +x wall
XIAO_BOARD_TOP = PLATE_TOP + TAPE + XIAO_T
RK_WIRE_ROOM = 2.5                     # sideways: room for the sensor wires between the XIAO board and the rocker
if SIDE:
    RK_BODY_Y, RK_BODY_Z = RK_LONG, RK_SHORT
    RK_HOLE_Y, RK_HOLE_Z = RK_HOLE_LONG, RK_HOLE_SHORT
    RK_FRAME_Y, RK_FRAME_Z = RK_FRAME_LONG, RK_FRAME_SHORT
    RK_YC = -7.0                       # frame y -14.5..0.5: all of it on the flat wall face
    RK_ZC = XIAO_BOARD_TOP + RK_WIRE_ROOM + RK_BODY_Z / 2
else:
    RK_BODY_Y, RK_BODY_Z = RK_SHORT, RK_LONG
    RK_HOLE_Y, RK_HOLE_Z = RK_HOLE_SHORT, RK_HOLE_LONG
    RK_FRAME_Y, RK_FRAME_Z = RK_FRAME_SHORT, RK_FRAME_LONG
    RK_YC = -11.2                      # between the -y wall (0.55 mm) and the XIAO (0.75 mm)
    RK_ZC = 16.5 + RK_FRAME_Z / 2      # frame bottom 16.5: 0.6 above the +x cap screw head (z 12.1..15.9)
RK_ZF0 = RK_ZC - RK_FRAME_Z / 2        # frame bottom
if ROCKER:
    CAP_IN_TOP = max(CAP_IN_TOP, round(RK_ZC + RK_BODY_Z / 2 + 0.35, 1))
    CAP_TOP = CAP_IN_TOP + CAP_TOP_T

# ---------------- cap screws: 3 x M2 radial into the plate edge ----------------
M2_PILOT, M2_CLR = 1.6, 2.4
M2_DEPTH = 7.0
CAP_SCREWS = [("-x", 3.0), ("+x", -7.0), ("+y", -10.0)]   # (side, position along that side)

# ---------------- wire holes in the plate ----------------
WIRE_HOLE = (2.0, 10.0, -14.0, -9.0)       # sensor + battery wires (free corner, lower right)
STOP_RIB_X = (2.0, 6.0) if ROCKER else (4.5, 16.5)   # XIAO stop; shorter so the upright rocker tabs pass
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
    if abs(r_bot - r_top) < 1e-6:        # straight: a cylinder
        return cq.Workplane().add(cq.Solid.makeCylinder(r_bot, h, cq.Vector(x, y, z), d))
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
    return b.cut(W0().circle(ALU_DRILL / 2).extrude(BASE_T))


def set_screw():
    """M5 x 3 grub screw, flush with the top of the aluminium base"""
    return W0(BT - SET_SCREW_L).circle(ALU_DRILL / 2).extrude(SET_SCREW_L)


def base_pla():
    b = base_outline()
    b = csk_from_below(b, SP_PTS, M3_CLR, M3_CSK, BASE_T)
    b = csk_from_below(b, GY_HOLES, M25_CLR, M25_CSK, BASE_T)
    b = b.cut(W0().circle(PLA_CLEAR / 2).extrude(BASE_T))
    return b.cut(hexprism(NUT_PLA_POCKET_AF, BASE_T, 0, 0, PLA_NUT_FLOOR, 30))


def base_pla_insert():
    b = base_outline()
    b = csk_from_below(b, SP_PTS, M3_CLR, M3_CSK, BASE_T)
    b = csk_from_below(b, GY_HOLES, M25_CLR, M25_CSK, BASE_T)
    b = b.cut(cone(INS_HOLE_MOUTH / 2, INS_HOLE_DEEP / 2, INS_L, 0, 0, 0))
    return b.cut(W0(INS_L - 0.01).circle(INS_HOLE_DEEP / 2).extrude(INS_HOLE_DEPTH - INS_L + 0.01))


def insert_pla():
    """M5 heat-set insert after pressing in: flush with the bottom face"""
    return cone(INS_OD_MOUTH / 2, INS_OD_DEEP / 2, INS_L, 0, 0, 0).cut(W0().circle(2.5).extrude(INS_L))


def nut_pla():
    """M5 nut in the PLA base pocket"""
    return hexprism(NUT_PLA_AF, NUT_PLA_T, 0, 0, PLA_NUT_FLOOR, 30).cut(W0().circle(2.5).extrude(10))


nut_1032, insert_1032 = nut_pla, insert_pla       # old names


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
    if HEADER_CH:                        # deeper channel over the sensor's pin strip
        cx0, cx1, cy0, cy1 = HEADER_CH
        h = h.cut(boxp(cx0, cx1, cy0, cy1, PLATE_Z - 0.01, PLATE_Z + HEADER_CH_D))
    # through-bolt holes + flush M3 nut recesses on top
    for (x, y) in SP_PTS:
        h = h.cut(W0(PLATE_Z).center(x, y).circle(M3_CLR / 2).extrude(PLATE_T))
        h = h.cut(hexprism(M3_RECESS_AF, M3_RECESS_D + 0.01, x, y, PLATE_TOP - M3_RECESS_D, 0))
    # relief over the slide switch (underside), so a taller switch body still fits
    if SWITCH_KIND == "slide":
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
    h = h.union(boxp(STOP_RIB_X[0], STOP_RIB_X[1], XIAO[2] - 0.9, XIAO[2] - 0.1, PLATE_TOP, PLATE_TOP + TAPE + 1.0))
    return h


def cap():
    H = CAP_TOP - BT
    c = rrect(L, W, R_OUT, H, BT)
    c = c.cut(rrect(LI, WI, R_IN, CAP_IN_TOP - BT, BT - 0.01))
    # USB-C window (+y wall)
    win = boxp(USB_XC - WIN_W / 2, USB_XC + WIN_W / 2, WI / 2 - 1.0, W / 2 + 1.0,
               USB_ZC - WIN_H / 2, USB_ZC + WIN_H / 2).edges("|Y").fillet(WIN_R)
    c = c.cut(win)
    if ROCKER:
        # snap-in hole for the KCD11 rocker (+x wall)
        c = c.cut(boxp(LI / 2 - 1.0, L / 2 + 1.0, RK_YC - RK_HOLE_Y / 2, RK_YC + RK_HOLE_Y / 2,
                       RK_ZC - RK_HOLE_Z / 2, RK_ZC + RK_HOLE_Z / 2))
    else:
        # switch notch, open at the bottom (+x wall)
        c = c.cut(boxp(LI / 2 - 1.0, L / 2 + 1.0, -NOTCH_W / 2, NOTCH_W / 2, BT - 0.1, BT + NOTCH_H))
    # radial M2 slots (2.4 wide, 3.4 tall so the cap can sit flat on the base)
    zc = PLATE_Z + PLATE_T / 2
    for side, pos in CAP_SCREWS:
        hi, ho = half_dim(side, LI, WI), half_dim(side, L, W)
        c = c.cut(radial_cyl(side, pos, M2_CLR / 2, hi - 0.5, ho + 0.5, zc, slot_h=M2_CLR + 1.0))
    c = c.cut(engraving())
    return c


TRIAD_O = (-15.5, -10.5)    # small axis key in the lower left corner (top view)
TRIAD_K = 0.8               # size of the key (1.0 = the old 11 mm arrows)


def engr_text(txt, size, x, y):
    return W0(CAP_TOP - ENGR).center(x, y).text(txt, size, ENGR + 0.1, combine=False, kind="bold",
                                                   halign="center", valign="center")


def engraving_items():
    """Minimal top engraving, 0.5 deep: the X / Y / Z key and a charge sign over the USB-C port.
    Returns (name, solid) pairs; the names are used by the layout check."""
    z = CAP_TOP - ENGR
    h = ENGR + 0.1
    k = TRIAD_K
    ox, oy = TRIAD_O
    w = 0.5 * max(k, 0.8)                     # half width of the arrow shafts (>= 0.8 mm groove)
    tri = boxp(ox + 2.4 * k, ox + 8.0 * k, oy - w, oy + w, z, CAP_TOP + 0.1)
    tri = tri.union(W0(z).polyline([(ox + 8.0 * k, oy - 1.9 * k), (ox + 11.0 * k, oy), (ox + 8.0 * k, oy + 1.9 * k)]).close().extrude(h))
    tri = tri.union(boxp(ox - w, ox + w, oy + 2.4 * k, oy + 8.0 * k, z, CAP_TOP + 0.1))
    tri = tri.union(W0(z).polyline([(ox - 1.9 * k, oy + 8.0 * k), (ox, oy + 11.0 * k), (ox + 1.9 * k, oy + 8.0 * k)]).close().extrude(h))
    tri = tri.union(W0(z).center(ox, oy).circle(2.0 * k).circle(2.0 * k - 0.7).extrude(h))
    tri = tri.union(W0(z).center(ox, oy).circle(0.7).extrude(h))
    it = [("triad", tri),
          ("X", engr_text("X", 3.0, ox + 9.4 * k, oy + 3.4)),
          ("Y", engr_text("Y", 3.0, ox + 3.4, oy + 9.4 * k)),
          ("Z", engr_text("Z", 3.0, ox - 3.3, oy - 3.3))]
    # charge sign right above the USB-C window (+y wall)
    bx, by, kb = USB_XC, 14.4, 0.8
    bolt = [(0.5, 2.6), (-1.5, -0.3), (-0.1, -0.3), (-0.5, -2.6), (1.5, 0.5), (0.1, 0.5)]
    it.append(("bolt", W0(z).polyline([(bx + kb * x, by + kb * y) for x, y in bolt]).close().extrude(h)))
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
    if SENSOR_KIND == "wcmcu":
        zt = z0 + GY_T
        s = s.union(boxp(-1.5, 1.5, -1.5, 1.5, zt, zt + 1.0))                     # LIS3DSH chip, 3 x 3 x 1
        px = WC_PINS[0][0]
        s = s.union(boxp(px - 1.27, px + 1.27, WC_PINS[0][1] - 1.27, WC_PINS[-1][1] + 1.27, zt, zt + 2.5))   # black strip
        for (x, y) in WC_PINS:                                                    # pin stubs, cut 1 mm above
            s = s.union(boxp(x - 0.32, x + 0.32, y - 0.32, y + 0.32, zt + 2.5, zt + WC_HEADER_H))
        return s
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


def rocker():
    """KCD11 in the cap wall: frame + rocker outside, body and 2 tabs inside (simple blocks)"""
    xf, yc, zc = RK_X_FACE, RK_YC, RK_ZC
    frame = boxp(xf, xf + RK_FRAME_T, yc - RK_FRAME_Y / 2, yc + RK_FRAME_Y / 2, zc - RK_FRAME_Z / 2, zc + RK_FRAME_Z / 2)
    ry, rz = (6.0, 3.6) if SIDE else (3.6, 6.0)
    rock = boxp(xf + RK_FRAME_T, xf + RK_PROUD, yc - ry, yc + ry, zc - rz, zc + rz)
    body = boxp(xf - RK_BODY_D, xf, yc - RK_BODY_Y / 2, yc + RK_BODY_Y / 2, zc - RK_BODY_Z / 2, zc + RK_BODY_Z / 2)
    s = frame.union(rock).union(body)
    x0, x1 = xf - RK_DEPTH, xf - RK_BODY_D + 0.1
    for d in RK_TABS_FROM_END:
        if SIDE:      # tabs along y, near the -y end (toward the wire hole)
            y = yc - RK_FRAME_Y / 2 + d
            tab = boxp(x0, x1, y - RK_TAB_T / 2, y + RK_TAB_T / 2, zc - RK_TAB_W / 2, zc + RK_TAB_W / 2)
        else:         # tabs along z, near the bottom (toward the plate)
            z = RK_ZF0 + d
            tab = boxp(x0, x1, yc - RK_TAB_W / 2, yc + RK_TAB_W / 2, z - RK_TAB_T / 2, z + RK_TAB_T / 2)
        s = s.union(tab)
    return s


def switch():
    if ROCKER:
        return rocker()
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
