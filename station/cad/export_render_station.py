"""Export the station parts (STL + STEP) and make the renders."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                   # .../station
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), "cad"))  # reuse the probe's renderer
import cadquery as cq
from station import *
import export_render_v2 as E

OUT = {"print": os.path.join(ROOT, "print"), "img": os.path.join(ROOT, "images"), "check": os.path.join(HERE, "check")}
for d in OUT.values():
    os.makedirs(d, exist_ok=True)
E.D["img"] = OUT["img"]

COL = {"tray": (0.30, 0.33, 0.38), "shelf": (0.98, 0.85, 0.25), "lid": (0.36, 0.40, 0.46), "grip": (0.85, 0.45, 0.20),
       "pi": (0.20, 0.55, 0.30), "cooler": (0.75, 0.76, 0.78), "esp": (0.15, 0.15, 0.18), "bank": (0.10, 0.10, 0.12),
       "mon": (0.12, 0.12, 0.13), "screen": (0.25, 0.45, 0.75), "arm": (0.55, 0.55, 0.58)}

# print orientation: each part flat on the bed, z from 0
def on_bed(w, flip=False):
    if flip:
        w = w.rotate((0, 0, 0), (1, 0, 0), 180)
    bb = w.val().BoundingBox()
    return w.translate((-bb.xmin, -bb.ymin, -bb.zmin))

PARTS = {
    "station_tray": (tray, False),
    "station_shelf": (shelf, False),
    "station_lid": (lid, False),            # cold shoe up, prints fine (short lips)
    "station_grip_left": (grip, False),     # standing, bar up
    "station_grip_right": (grip_right, False),   # standing on the bracket, bar up
}


def export():
    for name, (f, flip) in PARTS.items():
        w = on_bed(f(), flip)
        cq.exporters.export(w, os.path.join(OUT["print"], name + ".stl"), tolerance=0.02, angularTolerance=0.15)
        cq.exporters.export(w, os.path.join(OUT["print"], name + ".step"))
    a = cq.Assembly(name="vibbox_station")
    for n, f, c in (("tray", tray, "tray"), ("shelf", shelf, "shelf"), ("lid", lid, "lid"), ("grip_left", grip, "grip"),
                    ("grip_right", grip_right, "grip"), ("pi5_block", pi5, "pi"), ("esp32_block", esp32, "esp"), ("bank_block", bank, "bank"),
                    ("monitor_block", monitor, "mon"), ("tilt_arm_block", tilt_arm, "arm")):
        a.add(f(), name=n, color=cq.Color(*COL[c]))
    a.save(os.path.join(OUT["check"], "station_assembly.step"))


def scene(lid_on=True, mon=True, cut=False):
    it = [(tray(), COL["tray"], 1), (shelf(), COL["shelf"], 1), (grip(), COL["grip"], 1), (grip_right(), COL["grip"], 1),
          (pi5(), COL["pi"], 1), (esp32(), COL["esp"], 1), (bank(), COL["bank"], 1)]
    if lid_on:
        it.append((lid(), COL["lid"], 1))
    if mon:
        it += [(tilt_arm(), COL["arm"], 1), (monitor(), COL["mon"], 1), (screen(), COL["screen"], 1)]
    if cut:
        keep = boxp(-100, 300, 52.0, 200, -10, 300)
        it = [(w.intersect(keep), c, o) for (w, c, o) in it]
    return it


def exploded():
    dz = {"bank": 0, "tray": 0, "shelf": 45, "pi": 70, "esp": 70, "lid": 120, "arm": 150, "mon": 150}
    it = [(tray(), COL["tray"], 1), (bank().translate((110, 0, 0)), COL["bank"], 1),
          (shelf().translate((0, 0, dz["shelf"])), COL["shelf"], 1),
          (pi5().translate((0, 0, dz["pi"])), COL["pi"], 1), (esp32().translate((0, 0, dz["esp"])), COL["esp"], 1),
          (lid().translate((0, 0, dz["lid"])), COL["lid"], 1), (grip().translate((-40, 0, 0)), COL["grip"], 1),
          (grip_right().translate((40, 0, 0)), COL["grip"], 1),
          (tilt_arm().translate((0, 0, dz["arm"])), COL["arm"], 1), (monitor().translate((0, 0, dz["mon"])), COL["mon"], 1),
          (screen().translate((0, 0, dz["mon"])), COL["screen"], 1)]
    return it


def renders():
    E.render(scene(), "station_assembled.png", azim=-35, elev=20, size=(1100, 1000))
    E.render(scene(lid_on=False, mon=False), "station_inside.png", azim=-30, elev=48, size=(1200, 900))
    E.render(scene(mon=False, cut=True), "station_section.png", azim=-90, elev=0, size=(1300, 700))
    E.render(scene(lid_on=False, mon=False), "station_top_inside.png", azim=-90, elev=90, size=(1200, 800))
    E.render(scene(mon=False), "station_right_end.png", azim=0, elev=12, size=(1000, 700))
    E.render(exploded(), "station_exploded.png", azim=-35, elev=16, size=(1100, 1500))


if __name__ == "__main__":
    export()
    renders()
    print("done")
