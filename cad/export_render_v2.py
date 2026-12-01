"""Export STEP/STL/DXF and render pictures for probe v2."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import vtk
from vtk.util.numpy_support import vtk_to_numpy
import cadquery as cq
from probe_v2 import *

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # .../vibbox_v2_aluminium
D = {"1_print": os.path.join(ROOT, "print"), "2_aluminium_base": os.path.join(ROOT, "aluminium_base"),
     "3_drawings": os.path.join(ROOT, "drawings"), "check": os.path.join(ROOT, "cad", "check"),
     "img": os.path.join(ROOT, "docs", "images")}
for d in D.values():
    os.makedirs(d, exist_ok=True)

COL = {"alu": (0.78, 0.79, 0.82), "pla_base": (0.35, 0.55, 0.95), "holder": (0.98, 0.85, 0.25),
       "spacer": (0.98, 0.55, 0.1), "cap": (0.93, 0.93, 0.91), "sensor": (0.1, 0.45, 0.6),
       "chip": (0.1, 0.1, 0.1), "lipo": (0.85, 0.55, 0.45), "xiao": (0.1, 0.5, 0.35), "switch": (0.12, 0.12, 0.12),
       "screw": (0.35, 0.35, 0.38), "dark": (0.15, 0.15, 0.15)}


def export_parts():
    cap_name = {"rocker": "v2_cap_rocker_upright", "rocker_side": "v2_cap_rocker_sideways", "slide": "v2_cap_slide"}[SWITCH_KIND]
    if SWITCH_KIND != "rocker":           # the other caps: only the cap changes
        parts = {cap_name: cap()}
    else:
        parts = {"v2_base_aluminium_45x36x8": base_aluminium(), "v2_base_PLA_45x36x8": base_pla(),
                 "v2_base_PLA_insert_45x36x8": base_pla_insert(),
                 "v2_spacer_x4": spacer(), "v2_holder": holder(), cap_name: cap()}
    for name, w in parts.items():
        d = D["2_aluminium_base"] if "aluminium" in name else D["1_print"]
        cq.exporters.export(w, os.path.join(d, name + ".step"))
        if "aluminium" in name:
            continue
        pw = w.rotate((0, 0, 0), (1, 0, 0), 180) if "cap" in name else w
        b = pw.val().BoundingBox()
        cq.exporters.export(pw.translate((0, 0, -b.zmin)), os.path.join(d, name + ".stl"), tolerance=0.02, angularTolerance=0.1)
    if SWITCH_KIND != "rocker":
        a = cq.Assembly(name=f"probe_v2_{SWITCH_KIND}")
        for nm, w, c in (("base_alu", base_aluminium(), "alu"), ("holder", holder(), "holder"), ("cap", cap(), "cap"),
                         ("XIAO_C6", xiao(), "xiao"), ("LiPo_602030", lipo(), "lipo"), ("switch", switch(), "switch")):
            a.add(w, name=nm, color=cq.Color(*COL[c]))
        a.save(os.path.join(D["check"], f"assembly_v2_{SWITCH_KIND}.step"))
        return
    # waterjet DXF
    pl = cq.Face.makePlane(300, 300, basePnt=cq.Vector(0, 0, 4), dir=cq.Vector(0, 0, 1))
    full = base_aluminium().val().intersect(pl).translate((0, 0, -4))
    outl = base_outline().val().intersect(pl).translate((0, 0, -4))
    cq.exporters.export(cq.Workplane("XY").add(outl), os.path.join(D["2_aluminium_base"], "v2_base_aluminium_waterjet_outline_only.dxf"), exportType="DXF")
    cq.exporters.export(cq.Workplane("XY").add(full), os.path.join(D["2_aluminium_base"], "v2_base_aluminium_waterjet_outline_and_holes.dxf"), exportType="DXF")
    # assemblies
    for kind in ("aluminium", "plastic"):
        a = cq.Assembly(name=f"probe_v2_{kind}")
        if kind == "aluminium":
            a.add(base_aluminium(), name="base_alu", color=cq.Color(*COL["alu"]))
            a.add(set_screw(), name="set_screw_10-32", color=cq.Color(*COL["dark"]))
        else:
            a.add(base_pla(), name="base_pla", color=cq.Color(*COL["pla_base"]))
            a.add(nut_1032(), name="nut_10-32", color=cq.Color(*COL["screw"]))
        for i, p in enumerate(SP_PTS):
            a.add(spacer(p), name=f"spacer_{i}", color=cq.Color(*COL["spacer"]))
        for nm, w, c in (("holder", holder(), "holder"), ("cap", cap(), "cap"), ("GY-291", sensor(), "sensor"),
                         ("LiPo_602030", lipo(), "lipo"), ("XIAO_C6", xiao(), "xiao"), ("switch", switch(), "switch")):
            a.add(w, name=nm, color=cq.Color(*COL[c]))
        for i, w in enumerate(m3_screws() + m3_nuts() + m25_screws() + m25_nuts() + m2_screws()):
            a.add(w, name=f"hardware_{i}", color=cq.Color(*COL["screw"]))
        a.save(os.path.join(D["check"], f"assembly_v2_{kind}_base.step"))


def to_pd(w, tol=0.04):
    s = w.val() if hasattr(w, "val") else w
    verts, tris = s.tessellate(tol, 0.2)
    pts = vtk.vtkPoints()
    for v in verts:
        pts.InsertNextPoint(v.x, v.y, v.z)
    cells = vtk.vtkCellArray()
    for t in tris:
        cells.InsertNextCell(3)
        for i in t:
            cells.InsertCellPoint(i)
    pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(35); n.Update()
    return n.GetOutput()


def render(items, fname, azim=-35, elev=22, size=(1100, 900), parallel=True, anchors=(), lines=()):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for w, col, op in items:
        pd = to_pd(w)
        m = vtk.vtkPolyDataMapper(); m.SetInputData(pd)
        a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*col); a.GetProperty().SetOpacity(op)
        a.GetProperty().SetAmbient(0.25); a.GetProperty().SetDiffuse(0.8); a.GetProperty().SetSpecular(0.15)
        ren.AddActor(a)
        e = vtk.vtkFeatureEdges(); e.SetInputData(pd); e.BoundaryEdgesOn(); e.FeatureEdgesOn(); e.SetFeatureAngle(40)
        e.ManifoldEdgesOff(); e.NonManifoldEdgesOff()
        em = vtk.vtkPolyDataMapper(); em.SetInputConnection(e.GetOutputPort()); em.ScalarVisibilityOff()
        ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(0.12, 0.12, 0.12)
        ea.GetProperty().SetOpacity(min(1, op + 0.25)); ea.GetProperty().SetLineWidth(1.0)
        ren.AddActor(ea)
    for p0, p1 in lines:
        ls = vtk.vtkLineSource(); ls.SetPoint1(*p0); ls.SetPoint2(*p1)
        lm = vtk.vtkPolyDataMapper(); lm.SetInputConnection(ls.GetOutputPort())
        la = vtk.vtkActor(); la.SetMapper(lm); la.GetProperty().SetColor(0.4, 0.4, 0.4)
        ren.AddActor(la)
    rw = vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.AddRenderer(ren); rw.SetSize(*size); rw.SetMultiSamples(8)
    cam = ren.GetActiveCamera(); cam.SetParallelProjection(1 if parallel else 0)
    cam.SetFocalPoint(0, 0, 13); cam.SetPosition(0, -300, 13); cam.SetViewUp(0, 0, 1)
    cam.Azimuth(azim + 90); cam.Elevation(elev); cam.OrthogonalizeViewUp()
    ren.ResetCamera(); cam.Zoom(1.0)
    rw.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(rw); w2i.Update()
    img = w2i.GetOutput()
    wpx, hpx, _ = img.GetDimensions()
    arr = vtk_to_numpy(img.GetPointData().GetScalars()).reshape(hpx, wpx, -1)[::-1].copy()
    arr[:4] = 255; arr[-4:] = 255; arr[:, :4] = 255; arr[:, -4:] = 255
    px = []
    for p in anchors:
        c = vtk.vtkCoordinate(); c.SetCoordinateSystemToWorld(); c.SetValue(*p)
        x, y = c.GetComputedDoubleDisplayValue(ren)
        px.append((x, hpx - y))
    if fname:
        import matplotlib.pyplot as plt
        nz = np.where(arr[:, :, :3].min(axis=2) < 250)
        r0, r1, c0, c1 = nz[0].min() - 12, nz[0].max() + 12, nz[1].min() - 12, nz[1].max() + 12
        plt.imsave(os.path.join(D["img"], fname), arr[max(r0, 0):r1, max(c0, 0):c1, :3])
    return arr, px


def parts(kind="alu", cap_op=None):
    p = [(base_aluminium() if kind == "alu" else base_pla(), COL["alu"] if kind == "alu" else COL["pla_base"], 1),
         (set_screw() if kind == "alu" else nut_1032(), COL["dark"], 1)]
    p += [(spacer(q), COL["spacer"], 1) for q in SP_PTS]
    p += [(holder(), COL["holder"], 1), (sensor(), COL["sensor"], 1), (lipo(), COL["lipo"], 1),
          (xiao(), COL["xiao"], 1)]
    if SWITCH_KIND != "rocker" or cap_op is not None:      # the rocker sits in the cap
        p.append((switch(), COL["switch"], 1))
    p += [(w, COL["screw"], 1) for w in m3_screws() + m3_nuts() + m25_screws() + m25_nuts() + m2_screws()]
    if cap_op is not None:
        p.append((cap(), COL["cap"], cap_op))
    return p


def exploded_items():
    """same explode distances as the assembly sheet, no item numbers"""
    dz = {"m3": -26, "m25": -14, "stop": 6, "sensor": 12, "nut25": 16, "spacer": 26, "holder": 40, "nut3": 56,
          "lipo": 56, "xiao": 66, "cap": 92, "m2out": 14}
    it = [(w.translate((0, 0, dz["m3"])), COL["screw"], 1) for w in m3_screws()]
    it += [(w.translate((0, 0, dz["m25"])), COL["screw"], 1) for w in m25_screws()]
    it += [(base_aluminium(), COL["alu"], 1), (set_screw().translate((0, 0, dz["stop"])), COL["dark"], 1),
           (sensor().translate((0, 0, dz["sensor"])), COL["sensor"], 1),
           (switch().translate((0, 0, dz["cap"] if ROCKER else dz["sensor"])), COL["switch"], 1)]
    it += [(w.translate((0, 0, dz["nut25"])), COL["screw"], 1) for w in m25_nuts()]
    it += [(spacer(p).translate((0, 0, dz["spacer"])), COL["spacer"], 1) for p in SP_PTS]
    it += [(holder().translate((0, 0, dz["holder"])), COL["holder"], 1)]
    it += [(w.translate((0, 0, dz["nut3"])), COL["screw"], 1) for w in m3_nuts()]
    it += [(lipo().translate((0, 0, dz["lipo"])), COL["lipo"], 1), (xiao().translate((0, 0, dz["xiao"])), COL["xiao"], 1),
           (cap().translate((0, 0, dz["cap"])), COL["cap"], 1)]
    for i, w in enumerate(m2_screws()):
        side, pos = CAP_SCREWS[i]
        (_, _), (ux, uy) = radial_axis(side, pos)
        it.append((w.translate((-ux * dz["m2out"], -uy * dz["m2out"], dz["cap"])), COL["screw"], 1))
    return it


def cut_half(w, keep_y_pos=True, at=0.0):
    big = cq.Workplane("XY").box(200, 100, 200, centered=(True, False, True)).translate((0, at, 0))
    if keep_y_pos:
        big = big.mirror("XZ", basePointVector=(0, at, 0))
    try:
        return w.cut(big)
    except Exception:
        return w


if __name__ == "__main__":
    export_parts(); print("exported")
    if SWITCH_KIND != "rocker":           # other caps: two pictures with a suffix, keep the main ones
        sfx = {"rocker_side": "sideways", "slide": "slide"}[SWITCH_KIND]
        render(parts("alu", 1.0), f"render_v2_assembled_{sfx}.png", azim=-35, elev=24)
        render(parts("alu", 0.15), f"render_v2_inside_{sfx}.png", azim=-140, elev=26)
        render(parts("alu", 0.15), f"render_v2_inside_{sfx}_front.png", azim=-35, elev=30)
        print("rendered"); raise SystemExit
    render(parts("alu", 1.0), "render_v2_assembled.png", azim=-35, elev=24)
    render(parts("alu", 0.15), "render_v2_inside.png", azim=-140, elev=26)
    render(parts("alu", None), "render_v2_open.png", azim=-35, elev=40)
    render([(cut_half(w), c, o) for (w, c, o) in parts("alu", 1.0)], "render_v2_section_alu.png", azim=-90, elev=0, size=(1200, 800))
    render([(cut_half(w), c, o) for (w, c, o) in parts("pla", 1.0)], "render_v2_section_pla.png", azim=-90, elev=0, size=(1200, 800))
    render([(cap(), COL["cap"], 1)], "render_v2_cap_top.png", azim=-90, elev=90, size=(1000, 800))
    render(exploded_items(), "render_v2_exploded.png", azim=-35, elev=18, size=(1000, 1700))
    print("rendered")
