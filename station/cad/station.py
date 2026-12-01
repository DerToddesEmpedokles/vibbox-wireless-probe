"""VibBox station housing (CadQuery): Anker bank drawer + Raspberry Pi 5 + ESP32 receiver,
FEELWORLD LUT6E on a cold shoe on the lid, side grip on the left end.
Origin: front-left-bottom outer corner of the tray. +x = length (grip on the left, bank ports on the right),
+y = toward the back (you look at the front, y = 0), +z = up. All sizes in mm.
"""
import math
import cadquery as cq

# ---------------- outline ----------------
L_BOX, W_BOX = 172.0, 104.0
R_BOX = 6.0
WALL = 2.5                 # front, back, right walls
WALL_L = 8.0               # left end wall: holds the grip nuts
FLOOR = 2.5
TOP = 59.0                 # top of the walls = underside of the lid
LID_T = 3.0

# ---------------- Anker PowerCore Select 20000 (A1363): drawer under the shelf ----------------
BANK = (160.0, 68.0, 25.5)          # spec size
BANK_T_MAX = 27.0                   # room for a slightly fatter case
TUN_Y = (17.0, 87.0)                # tunnel 70 wide (bank 68)
PART_T = 3.0                        # tunnel side walls (partitions)
SHELF_Z = FLOOR + BANK_T_MAX + 1.0  # 30.5: underside of the shelf
SHELF_T = 2.5
SHELF_TOP = SHELF_Z + SHELF_T       # 33
BANK_X0 = WALL_L                    # bank pushed against the left wall -> ports 4 mm inside the right face

# ---------------- Raspberry Pi 5 + Active Cooler ----------------
PI_L, PI_W, PI_T = 85.0, 56.0, 1.6
PI_X0, PI_Y0 = 11.0, 28.0           # SD-card end at the left, USB/Ethernet end at the right, USB-C + HDMI at the front
STANDOFF_H, STANDOFF_D = 5.0, 6.0
PI_Z = SHELF_TOP + STANDOFF_H       # underside of the board
PI_HOLES = [(PI_X0 + hx, PI_Y0 + hy) for hx in (3.5, 61.5) for hy in (3.5, 52.5)]
PI_USB_H = 16.5                     # USB / Ethernet stack above the board (approx.)
COOLER = (6.0, 69.5, 6.0, 48.5)     # board coords x0, x1, y0, y1 of the Active Cooler (63.5 x 42.5)
COOLER_H = 14.0                     # cooler top above the board (approx.)
PI_FRONT_PORTS = {"USB-C power": 11.2, "micro-HDMI 0": 26.0, "micro-HDMI 1": 39.5}   # from the SD end
PLUG_USB_A = 35.0                   # USB-A plug + strain relief sticking out of the Pi's USB end

# ---------------- ESP32 devkit (38-pin ESP32-32D, USB-C), turned 90 deg, USB-C to the front ----------------
ESP_L, ESP_W, ESP_T = 52.0, 29.0, 1.6
ESP_CX, ESP_Y0 = 152.0, 26.0
ESP_ROW = 25.4                       # pin row spacing
RAIL_H, RAIL_W, SLOT_W, RAIL_LEN = 9.0, 5.4, 1.6, 50.0     # slot: pins pass, the 2.5 mm header strip rests on the lips
HEADER_H = 2.5                       # plastic header strip under the board
ESP_Z = SHELF_TOP + RAIL_H + HEADER_H

# ---------------- lid ----------------
VENTS_X = [20.0 + 5.0 * i for i in range(12)]     # 2.5 wide slots over the cooler
VENT_Y = (36.0, 75.0)
SHOE_C = (90.0, 52.0)                # cold shoe centre; slides in from the back (+y)
SHOE_W_IN, SHOE_THROAT, SHOE_SLOT_H, SHOE_LIP, SHOE_LEN = 19.0, 12.6, 2.2, 1.8, 20.0
QUARTER_CLR = 6.6                    # 1/4-20 clearance hole (direct screw into the monitor)
HDMI_EXIT = (24.0, 50.0, 6.0, 20.0)  # x0, x1, y0, y1: a full-size HDMI plug (about 21 x 11) passes
LID_SCREWS = [(7.0, 6.5), (L_BOX - 6.5, 6.5), (7.0, W_BOX - 6.5), (L_BOX - 6.5, W_BOX - 6.5)]
M3_PILOT, M3_CLR, M3_CSK = 2.6, 3.4, 6.5
M2_PILOT, M2_CLR = 1.6, 2.4
SHELF_SCREWS = [(x, y) for x in (40.0, 128.0) for y in (TUN_Y[0] - PART_T - 1.5, TUN_Y[1] + PART_T + 1.5)]   # bosses outside the tunnel

# ---------------- walls: openings ----------------
NOTCH = (19.0, 29.0, 40.0)           # cable notch in the shelf flange (right end): y0, y1, bottom z (open at the top)
SD_SLOT = (44.0, 64.0, 34.0, 42.0)   # left wall: microSD + Pi button: y0, y1, z0, z1
BACK_VENTS_X = [16.0 + 6.0 * i for i in range(14)]   # back wall slots
SIDE_VENTS_Y = [40.0 + 6.0 * i for i in range(7)]    # right flange slots
VENT_Z = (39.0, 55.0)

# ---------------- side grip (left end) ----------------
GRIP_CX = -45.0                      # bar centre: 29 mm finger gap to the wall
GRIP_D = 32.0
GRIP_Z = (0.0, 110.0)
ARMS_Z = [(6.0, 18.0), (46.0, 58.0)]
ARM_W = 24.0
FLANGE_T, FLANGE_W = 8.0, 40.0
FLANGES_Z = [(2.0, 22.0), (42.0, 62.0)]
GRIP_BOLTS = [(y, z) for y in (37.0, 67.0) for z in (12.0, 52.0)]
M3_NUT_AF, M3_NUT_T = 5.5, 2.4

# ---------------- right grip: on a bracket above the bank drawer ----------------
RG_CHANNEL = 8.0                     # gap between the right wall and the bracket: the bank's power cable runs up here
RG_Z = (34.0, 50.0)                  # bracket height (the drawer is below 29.5)
RG_T = 8.0                           # bracket thickness
RG_FEET_Y = [(2.0, 16.0), (88.0, 102.0)]   # feet on the tray's corner pieces (not on the shelf flange)
RG_BOLTS = [(y, z) for y in (9.0, 95.0) for z in (37.0, 44.0)]
RG_BLOCK = 6.5                       # solid block inside the right corners for the nut pockets
RG_BAR_Z = (34.0, 140.0)
RG_X0 = L_BOX + RG_CHANNEL + RG_T    # outer face of the bracket
RG_CX = RG_X0 + 29.0 + GRIP_D / 2    # 29 mm finger gap, like the left grip
M3_L = 16.0

# ---------------- monitor (FEELWORLD LUT6E 162 x 93.2 x 29) ----------------
MON = (162.0, 29.0, 93.2)
TILT_ARM_H = 30.0                    # guess for the included tilt arm


def W0(z=0.0):
    return cq.Workplane("XY").workplane(offset=z)


def boxp(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    b = boxp(x0, x1, y0, y1, z0, z1)
    return b.edges("|Z").fillet(r) if r > 0 else b


def hexprism(af, h, x, y, z, axis="z"):
    d = af / math.cos(math.radians(30))
    if axis == "z":
        return W0(z).center(x, y).polygon(6, d).extrude(h)
    # along x: workplane YZ at x
    return cq.Workplane("YZ").workplane(offset=x).center(y, z).polygon(6, d).extrude(h)


def cyl_x(x0, x1, y, z, r):
    return cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(r).extrude(x1 - x0)


# ======================================================================== tray
def tray():
    t = rbox(0, L_BOX, 0, W_BOX, 0, TOP, R_BOX)
    t = t.cut(rbox(WALL_L, L_BOX - WALL, WALL, W_BOX - WALL, FLOOR, TOP + 1, max(R_BOX - WALL, 1.0)))
    # tunnel side walls (partitions), floor to shelf
    for y0, y1 in ((TUN_Y[0] - PART_T, TUN_Y[0]), (TUN_Y[1], TUN_Y[1] + PART_T)):
        t = t.union(boxp(WALL_L, L_BOX - WALL, y0, y1, FLOOR, SHELF_Z))
    # bosses on the partitions for the shelf screws
    for x, y in SHELF_SCREWS:
        t = t.union(W0(FLOOR).center(x, y).circle(3.5).extrude(SHELF_Z - FLOOR))
        t = t.cut(W0(SHELF_Z - 8).center(x, y).circle(M2_PILOT / 2).extrude(8.1))
    # ledge on the left wall for the shelf
    for y0, y1 in ((WALL, TUN_Y[0]), (TUN_Y[1], W_BOX - WALL)):           # not over the drawer
        t = t.union(boxp(WALL_L, WALL_L + 2.0, y0, y1, SHELF_Z - 4.0, SHELF_Z))
    # right end: the bank drawer opening, open to the top (the shelf flange closes the upper part)
    t = t.cut(boxp(L_BOX - WALL - 0.5, L_BOX + 1, TUN_Y[0], TUN_Y[1], FLOOR, TOP + 1))
    # corner bosses for the lid screws (from the shelf up)
    for x, y in LID_SCREWS:
        t = t.union(W0(SHELF_TOP).center(x, y).circle(4.5).extrude(TOP - SHELF_TOP))
        t = t.cut(W0(TOP - 12).center(x, y).circle(M3_PILOT / 2).extrude(12.1))
    # right corners: solid blocks above the shelf for the right-grip bolts
    for y0, y1 in ((WALL, RG_FEET_Y[0][1] - 2.0), (RG_FEET_Y[1][0] + 2.0, W_BOX - WALL)):
        t = t.union(boxp(L_BOX - WALL - RG_BLOCK, L_BOX - WALL, y0, y1, SHELF_TOP, TOP))
    t = t.intersect(rbox(0, L_BOX, 0, W_BOX, 0, TOP, R_BOX))       # keep bosses inside the outline
    for y, z in RG_BOLTS:
        x_in = L_BOX - WALL - RG_BLOCK
        t = t.cut(cyl_x(x_in - 1, L_BOX + 1, y, z, M3_CLR / 2))
        t = t.cut(hexprism(M3_NUT_AF + 0.3, M3_NUT_T + 0.3, x_in - 0.01, y, z, axis="x"))
    # left wall: microSD / button slot
    y0, y1, z0, z1 = SD_SLOT
    t = t.cut(boxp(-1, WALL_L + 1, y0, y1, z0, z1))
    # grip bolts through the left wall, nuts flush in hex pockets on the inside
    for y, z in GRIP_BOLTS:
        t = t.cut(cyl_x(-1, WALL_L + 1, y, z, M3_CLR / 2))
        t = t.cut(hexprism(M3_NUT_AF + 0.3, M3_NUT_T + 0.3, WALL_L - M3_NUT_T - 0.3, y, z, axis="x"))
    # back wall vents (upper compartment)
    for x in BACK_VENTS_X:
        t = t.cut(boxp(x, x + 2.5, W_BOX - WALL - 1, W_BOX + 1, VENT_Z[0], VENT_Z[1]))
    return t


# ======================================================================== shelf
def shelf():
    gap = 0.3
    s = boxp(WALL_L + gap, L_BOX - WALL - gap, WALL + gap, W_BOX - WALL - gap, SHELF_Z, SHELF_TOP)
    s = s.union(boxp(L_BOX - WALL - 1.0, L_BOX, TUN_Y[0] + gap, TUN_Y[1] - gap, SHELF_Z, SHELF_TOP))
    # flange = the right wall above the drawer opening
    s = s.union(boxp(L_BOX - WALL, L_BOX, TUN_Y[0] + gap, TUN_Y[1] - gap, SHELF_Z, TOP))
    # clear the lid-screw bosses and the left ledge
    for x, y in LID_SCREWS:
        s = s.cut(W0(SHELF_Z - 1).center(x, y).circle(5.0).extrude(SHELF_T + 2))
        if x > L_BOX / 2:                                            # room for the right-grip corner blocks
            yb0, yb1 = (-1, RG_FEET_Y[0][1] - 1.5) if y < W_BOX / 2 else (RG_FEET_Y[1][0] + 1.5, W_BOX + 1)
            s = s.cut(boxp(L_BOX - WALL - RG_BLOCK - 0.4, L_BOX + 1, yb0, yb1, SHELF_Z - 1, SHELF_TOP + 1))
        xa, xb = (x, L_BOX + 1) if x > L_BOX / 2 else (-1, x)       # no slivers left in the corner
        ya, yb = (y, W_BOX + 1) if y > W_BOX / 2 else (-1, y)
        s = s.cut(boxp(xa, xb, y - 5, y + 5, SHELF_Z - 1, SHELF_TOP + 1)).cut(boxp(x - 5, x + 5, ya, yb, SHELF_Z - 1, SHELF_TOP + 1))
    # Pi standoffs (M2 self-tapping into the pilots)
    for x, y in PI_HOLES:
        s = s.union(W0(SHELF_TOP).center(x, y).circle(STANDOFF_D / 2).extrude(STANDOFF_H))
        s = s.cut(W0(SHELF_TOP + STANDOFF_H - 6.5).center(x, y).circle(M2_PILOT / 2).extrude(6.6))
    # ESP32 cradle: two rails with slots for the pin rows
    for dx in (-ESP_ROW / 2, ESP_ROW / 2):
        cx = ESP_CX + dx
        yc = ESP_Y0 + ESP_L / 2
        s = s.union(boxp(cx - RAIL_W / 2, cx + RAIL_W / 2, yc - RAIL_LEN / 2, yc + RAIL_LEN / 2, SHELF_TOP, SHELF_TOP + RAIL_H))
        s = s.cut(boxp(cx - SLOT_W / 2, cx + SLOT_W / 2, yc - RAIL_LEN / 2 + 1.5, yc + RAIL_LEN / 2 - 1.5,
                       SHELF_TOP + 1.0, SHELF_TOP + RAIL_H + 0.1))
    # screw holes to the partitions
    for x, y in SHELF_SCREWS:
        s = s.cut(W0(SHELF_Z - 1).center(x, y).circle(M2_CLR / 2).extrude(SHELF_T + 2))
    # cable notch and side vents in the flange
    y0, y1, zb = NOTCH
    s = s.cut(boxp(L_BOX - WALL - 1, L_BOX + 1, y0, y1, zb, TOP + 1).edges("|X").fillet(2.0))
    for y in SIDE_VENTS_Y:
        s = s.cut(boxp(L_BOX - WALL - 1, L_BOX + 1, y, y + 2.5, VENT_Z[0], VENT_Z[1]))
    return s


# ======================================================================== lid
def cold_shoe():
    cx, cy = SHOE_C
    z0 = TOP + LID_T
    h = SHOE_SLOT_H + SHOE_LIP
    outer = SHOE_W_IN + 2 * 3.0
    sh = boxp(cx - outer / 2, cx + outer / 2, cy - SHOE_LEN / 2, cy + SHOE_LEN / 2, z0, z0 + h)
    sh = sh.cut(boxp(cx - SHOE_W_IN / 2, cx + SHOE_W_IN / 2, cy - SHOE_LEN / 2 + 3.0, cy + SHOE_LEN / 2 + 1, z0, z0 + SHOE_SLOT_H))
    sh = sh.cut(boxp(cx - SHOE_THROAT / 2, cx + SHOE_THROAT / 2, cy - SHOE_LEN / 2 + 3.0, cy + SHOE_LEN / 2 + 1, z0, z0 + h + 1))
    return sh


def lid():
    z0 = TOP
    d = rbox(0, L_BOX, 0, W_BOX, z0, z0 + LID_T, R_BOX)
    for x in VENTS_X:
        d = d.cut(boxp(x, x + 2.5, VENT_Y[0], VENT_Y[1], z0 - 1, z0 + LID_T + 1))
    x0, x1, y0, y1 = HDMI_EXIT
    d = d.cut(boxp(x0, x1, y0, y1, z0 - 1, z0 + LID_T + 1).edges("|Z").fillet(2.0))
    for x, y in LID_SCREWS:
        d = d.cut(W0(z0 - 1).center(x, y).circle(M3_CLR / 2).extrude(LID_T + 2))
        d = d.cut(cq.Workplane().add(cq.Solid.makeCone(M3_CLR / 2, M3_CSK / 2, (M3_CSK - M3_CLR) / 2,
                                                       cq.Vector(x, y, z0 + LID_T - (M3_CSK - M3_CLR) / 2))))
    d = d.union(cold_shoe())
    d = d.cut(W0(z0 - 1).center(*SHOE_C).circle(QUARTER_CLR / 2).extrude(LID_T + 2))
    return d


# ======================================================================== side grip
def grip():
    g = W0(GRIP_Z[0]).center(GRIP_CX, W_BOX / 2).circle(GRIP_D / 2).extrude(GRIP_Z[1] - GRIP_Z[0])
    g = g.edges(">Z or <Z").fillet(4.0)
    yc = W_BOX / 2
    for (za, zb), (fa, fb) in zip(ARMS_Z, FLANGES_Z):
        g = g.union(boxp(GRIP_CX, -FLANGE_T + 0.5, yc - ARM_W / 2, yc + ARM_W / 2, za, zb))
        g = g.union(boxp(-FLANGE_T, 0, yc - FLANGE_W / 2, yc + FLANGE_W / 2, fa, fb).edges("|X").fillet(3.0))
    for y, z in GRIP_BOLTS:
        g = g.cut(cyl_x(-FLANGE_T - 1, 1, y, z, M3_CLR / 2))
        g = g.cut(cq.Workplane().add(cq.Solid.makeCone(M3_CSK / 2, M3_CLR / 2, (M3_CSK - M3_CLR) / 2,
                                                       cq.Vector(-FLANGE_T, y, z), cq.Vector(1, 0, 0))))
    return g


def grip_right():
    yc = W_BOX / 2
    z0, z1 = RG_Z
    x_b = L_BOX + RG_CHANNEL                      # bracket inner face
    g = boxp(x_b, RG_X0, RG_FEET_Y[0][0], RG_FEET_Y[1][1], z0, z1).edges("|X").fillet(3.0)
    for y0, y1 in RG_FEET_Y:
        g = g.union(boxp(L_BOX, x_b + 1, y0, y1, z0, z1))
    g = g.union(boxp(RG_X0 - 1, RG_CX, yc - ARM_W / 2, yc + ARM_W / 2, z0, z1))
    bar = W0(RG_BAR_Z[0]).center(RG_CX, yc).circle(GRIP_D / 2).extrude(RG_BAR_Z[1] - RG_BAR_Z[0])
    g = g.union(bar.faces(">Z").edges().fillet(4.0))
    # M3 x 16 countersunk: head sunk in a counterbore so the tip ends at the inner face of the corner block
    x_tip = L_BOX - WALL - RG_BLOCK
    x_head = x_tip + M3_L
    for y, z in RG_BOLTS:
        g = g.cut(cyl_x(L_BOX - 1, RG_X0 + 1, y, z, M3_CLR / 2))
        g = g.cut(cyl_x(x_head, RG_X0 + 1, y, z, M3_CSK / 2 + 0.3))
        g = g.cut(cq.Workplane().add(cq.Solid.makeCone(M3_CLR / 2, M3_CSK / 2, (M3_CSK - M3_CLR) / 2,
                                                       cq.Vector(x_head - (M3_CSK - M3_CLR) / 2, y, z), cq.Vector(1, 0, 0))))
    return g


# ======================================================================== bought parts (simple blocks)
def bank():
    x0, y0 = BANK_X0, (TUN_Y[0] + TUN_Y[1]) / 2 - BANK[1] / 2
    b = rbox(x0, x0 + BANK[0], y0, y0 + BANK[1], FLOOR, FLOOR + BANK[2], 6.0)
    return b.edges("|Y").fillet(5.0)


def bank_envelope():
    """the fattest bank we allow: 160.5 x 68.5 x 27"""
    x0, y0 = BANK_X0, (TUN_Y[0] + TUN_Y[1]) / 2 - 68.5 / 2
    return boxp(x0, x0 + 160.5, y0, y0 + 68.5, FLOOR, FLOOR + BANK_T_MAX)


def pi5():
    z = PI_Z
    p = boxp(PI_X0, PI_X0 + PI_L, PI_Y0, PI_Y0 + PI_W, z, z + PI_T)
    for x, y in PI_HOLES:
        p = p.cut(W0(z).center(x, y).circle(1.35).extrude(PI_T))
    zt = z + PI_T
    # USB / Ethernet stacks at the right end, sticking out 3 mm
    for y0, y1, h in ((PI_Y0 + 2, PI_Y0 + 18, 13.5), (PI_Y0 + 21, PI_Y0 + 35, PI_USB_H), (PI_Y0 + 39, PI_Y0 + 53, PI_USB_H)):
        p = p.union(boxp(PI_X0 + PI_L - 18, PI_X0 + PI_L + 3, y0, y1, zt, zt + h))
    x0, x1, y0, y1 = COOLER
    p = p.union(boxp(PI_X0 + x0, PI_X0 + x1, PI_Y0 + y0, PI_Y0 + y1, zt, zt + COOLER_H))
    # front ports (USB-C, 2 x micro-HDMI)
    for name, xp in PI_FRONT_PORTS.items():
        w = 9.0 if "USB" in name else 7.0
        p = p.union(boxp(PI_X0 + xp - w / 2, PI_X0 + xp + w / 2, PI_Y0 - 1.0, PI_Y0 + 6.5, zt, zt + 3.3))
    # microSD sticking out at the left end, under the board
    p = p.union(boxp(PI_X0 - 2.5, PI_X0 + 12, PI_Y0 + 22, PI_Y0 + 34, z - 1.4, z))
    return p


def esp32():
    x0, x1 = ESP_CX - ESP_W / 2, ESP_CX + ESP_W / 2
    y0 = ESP_Y0
    e = boxp(x0, x1, y0, y0 + ESP_L, ESP_Z, ESP_Z + ESP_T)
    e = e.union(boxp(ESP_CX - 9, ESP_CX + 9, y0 + 30, y0 + 50, ESP_Z + ESP_T, ESP_Z + ESP_T + 3.2))   # module
    e = e.union(boxp(ESP_CX - 4.5, ESP_CX + 4.5, y0 - 1.0, y0 + 7.0, ESP_Z + ESP_T, ESP_Z + ESP_T + 3.2))  # USB-C
    for dx in (-ESP_ROW / 2, ESP_ROW / 2):
        cx = ESP_CX + dx
        e = e.union(boxp(cx - 1.25, cx + 1.25, y0 + 2.5, y0 + 2.5 + 46.0, ESP_Z - HEADER_H, ESP_Z))     # header strip
        e = e.union(boxp(cx - 0.35, cx + 0.35, y0 + 3.0, y0 + 2.5 + 45.5, ESP_Z - HEADER_H - 6.0, ESP_Z - HEADER_H))  # pins
    return e


def monitor():
    cx, cy = SHOE_C
    z0 = TOP + LID_T + SHOE_SLOT_H + SHOE_LIP + TILT_ARM_H
    L, D, H = MON
    m = rbox(cx - L / 2, cx + L / 2, cy - D / 2, cy + D / 2, z0, z0 + H, 3.0)
    m = m.union(boxp(cx - 20, cx + 20, cy + D / 2, cy + D / 2 + 20, z0 + 15, z0 + 85))        # NP-F battery
    return m


def tilt_arm():
    cx, cy = SHOE_C
    z0 = TOP + LID_T
    a = boxp(cx - 9, cx + 9, cy - 9, cy + 9, z0 + 0.2, z0 + SHOE_SLOT_H - 0.2)                 # shoe foot
    a = a.union(boxp(cx - 6, cx + 6, cy - 6, cy + 6, z0 + SHOE_SLOT_H, z0 + SHOE_SLOT_H + SHOE_LIP + TILT_ARM_H))
    return a


def screen():
    cx, cy = SHOE_C
    z0 = TOP + LID_T + SHOE_SLOT_H + SHOE_LIP + TILT_ARM_H
    L, D, H = MON
    return boxp(cx - L / 2 + 6, cx + L / 2 - 6, cy - D / 2 - 0.3, cy - D / 2, z0 + 6, z0 + H - 6)
