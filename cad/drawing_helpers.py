"""Small drawing helpers (matplotlib + CadQuery sections) used by drawings_v2.py."""
import numpy as np
import cadquery as cq
from matplotlib.path import Path
from matplotlib.patches import PathPatch


def txt(ax, x, y, s, size=6.5, **kw):
    ax.text(x, y, s, fontsize=size, va="top", linespacing=1.45, **kw)


def table(ax, x, y, rows, widths, size=6.2, head=True, dy=4.0):
    for i, r in enumerate(rows):
        xx = x
        for j, c in enumerate(r):
            ax.text(xx, y - i * dy, str(c), fontsize=size, va="top",
                    weight="bold" if (head and i == 0) else "normal")
            xx += widths[j]
        if head and i == 0:
            ax.plot([x, x + sum(widths) - 2], [y - 3.3, y - 3.3], lw=0.5, color="k")
    return y - len(rows) * dy


def wire_xy(w, plane, n=None):
    L = w.Length()
    n = n or max(16, int(L * 3))
    pts = w.positions(list(np.linspace(0, 1, n)))
    if plane == "xz":
        return [(p.x, p.z) for p in pts]
    if plane == "yz":
        return [(p.y, p.z) for p in pts]
    return [(p.x, p.y) for p in pts]


def section(shape, plane, at=0.0):
    s = shape.val() if hasattr(shape, "val") else shape
    if plane == "xz":
        f = cq.Face.makePlane(300, 300, basePnt=cq.Vector(0, at, 0), dir=cq.Vector(0, 1, 0))
    elif plane == "yz":
        f = cq.Face.makePlane(300, 300, basePnt=cq.Vector(at, 0, 0), dir=cq.Vector(1, 0, 0))
    else:
        f = cq.Face.makePlane(300, 300, basePnt=cq.Vector(0, 0, at), dir=cq.Vector(0, 0, 1))
    r = s.intersect(f)
    out = []
    for fc in r.Faces():
        out.append([wire_xy(fc.outerWire(), plane)] + [wire_xy(iw, plane) for iw in fc.innerWires()])
    return out


def draw_faces(ax, faces, ox, oy, s, fc="none", hatch=None, lw=0.7, ec="k", alpha=1.0, z=2):
    for loops in faces:
        verts, codes = [], []
        for lp in loops:
            pts = [(ox + s * x, oy + s * y) for (x, y) in lp]
            verts += pts + [pts[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 1) + [Path.CLOSEPOLY]
        p = PathPatch(Path(verts, codes), facecolor=fc, edgecolor=ec, lw=lw, hatch=hatch, alpha=alpha, zorder=z)
        ax.add_patch(p)


def dim_h(ax, x1, x2, y, ytxt_off, label, ext_from=None, size=6):
    ax.annotate("", (x1, y), (x2, y), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    ax.text((x1 + x2) / 2, y + ytxt_off, label, fontsize=size, ha="center", va="bottom" if ytxt_off >= 0 else "top")
    if ext_from is not None:
        for xx, yy in ((x1, ext_from[0]), (x2, ext_from[1])):
            ax.plot([xx, xx], [yy, y + (1 if y > yy else -1)], lw=0.3, color="k")


def dim_v(ax, x, y1, y2, label, side=1, ext_from=None, size=6):
    ax.annotate("", (x, y1), (x, y2), arrowprops=dict(arrowstyle="<->", lw=0.5, shrinkA=0, shrinkB=0))
    ax.text(x + side * 1.2, (y1 + y2) / 2, label, fontsize=size, ha="left" if side > 0 else "right", va="center",
            rotation=0)
    if ext_from is not None:
        for yy, xx in ((y1, ext_from[0]), (y2, ext_from[1])):
            ax.plot([xx, x + (1 if x > xx else -1)], [yy, yy], lw=0.3, color="k")


def leader(ax, xy, xytext, label, size=6, color="k"):
    ax.annotate(label, xy, xytext, fontsize=size, color=color, va="center",
                arrowprops=dict(arrowstyle="-", lw=0.4, color=color, shrinkA=0, shrinkB=0))


def centre_mark(ax, x, y, r=2.5):
    ax.plot([x - r, x + r], [y, y], lw=0.3, color="k", ls=(0, (6, 2, 1, 2)))
    ax.plot([x, x], [y - r, y + r], lw=0.3, color="k", ls=(0, (6, 2, 1, 2)))
