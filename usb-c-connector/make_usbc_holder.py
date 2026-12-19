# FreeCAD script: modified M122 clamp for the USB-C adapter
#
import os
import FreeCAD as App
import Part  # noqa: F401  (loads Part types)
from FreeCAD import Vector, Placement, Rotation

# default output folder: next to this script (falls back to the current
# directory when FreeCAD runs the script without setting __file__)
_here = os.path.dirname(os.path.abspath(globals()["__file__"])) if "__file__" in globals() else os.getcwd()
OUT = os.environ.get("M122_OUT", _here)
# M122_NUTPOS: "shelf" = hex nut pockets in the ear-side wall, screws from the
#              connector side; "pcb" (default) = counterbored screws from the ear side,
#              nuts loose on the connector side of the PCB
NUTPOS = os.environ.get("M122_NUTPOS", "pcb")

doc = App.newDocument("M122_USBC_Holder")

# ---------------------------------------------------------------- dimensions
dims = [
    # alias,       value, comment
    # M = caliper-measured, E = estimated from photos (scaled to the
    #     measured ear size), A = assumption, please verify
    ("RailW", 21.56, "M  rail/tongue width (X)"),
    ("RailD", 1.6, "M  rail protrusion in front of plate (Y)"),
    ("RailT", 1.1, "M  rail thickness (Z)"),
    ("CenterW", 14.4, "M  gap between side blocks = centre web width (X)"),
    ("CenterT", "=BlockT", "MOD centre web filled up to side block height (IBM: 2.9)"),
    ("BlockL", 11.35, "E  body length (Y): front face to the flat rear face; legs, ledges and centre web all end here"),
    ("EarOver", 0.7, "M  ear sticks out this far past the flat rear face (the only step on the rear)"),
    ("BlockT", "=14.5 mm - EarH", "   side block height (Z) = total height 14.5 (M) - ear height"),
    ("BaseWF", 21.54, "M  width of bottom face (centre web + legs) at the front face"),
    ("BaseWR", 19.42, "M  width of bottom face (centre web + legs) at the rear face"),
    ("WingWF", 27.70, "M  width across outer ledges at the front face"),
    ("WingWR", 26.10, "M  width across outer ledges at the rear face"),
    ("WingZ0", 2.1, "E  underside of outer ledge above plate back (Z)"),
    ("EarPitch",   24.4, "M  ear hole centre-to-centre distance"),
    ("EarW",       10.0, "M  ear width (X)"),
    ("EarT",        3.0, "M  ear thickness (Y)"),
    ("EarY", "=BlockL + EarOver - EarT", "   Y of ear front face (derived)"),
    ("EarH", 7.6, "E  ear height above its straight lower edge (DSC06959, face-on)"),
    ("EarR", 4.5, "E  corner radius of the ear top (DSC06959)"),
    ("HoleZ", 3.95, "E  hole centre above the ear's straight lower edge (DSC06959)"),
    ("HoleD",       3.4, "M  ear hole diameter"),
    # ---- USB-C breakout PCB (MOD 2) ----
    ("PcbW",       15.83, "M  PCB width (X)"),
    ("PcbL",       15.27, "M  PCB length (Z, along the connector axis)"),
    ("PcbT",        1.6,  "A  PCB thickness (total PCB+connector 4.81 M)"),
    ("ConnW",       9.15, "M  USB-C receptacle width"),
    ("ConnH",       3.21, "M  receptacle height = 4.81 - PcbT"),
    ("ConnOver",    1.2,  "M  receptacle front sticks out past the PCB edge"),
    ("ConnLen",     8.0,  "E  receptacle length incl. rear solder tabs"),
    ("ConnY", "=BlockL/2", "   connector centre Y = centre of the outer face (front face to rear face)"),
    ("PcbHolePitch",11.7, "M  PCB hole centre-to-centre distance"),
    ("PcbHoleZ",    8.0,  "E  PCB hole centres behind the PCB front edge"),
    ("Clr",         0.2,  "   clearance around PCB / connector"),
    ("ScrewD",      2.4,  "   M2 clearance hole"),
    ("NutAF",       4.0,  "   M2 nut across flats (DIN 934)"),
    ("NutT",        1.6,  "   M2 nut thickness"),
    ("NutClr",      0.15, "   clearance around nut"),
    ("HeadD",       3.5,  "M  M2 screw head diameter"),
    ("HeadT",       1.3,  "M  M2 screw head height (counterbore depth = HeadT + Clr)"),
    ("ShelfWall",   1.5,  "   wall around the screw holes in the support wall (Z direction)"),
    ("WallBack", "=EarY + EarT", "   Y of the support wall's rear face (= ear rear face)"),
    ("EarChamX", "=WingWR/2", "   |X| where the 45 deg chamfer under the outboard ear starts (outer ledge edge at the rear face)"),
]
ss = doc.addObject("Spreadsheet::Sheet", "Dims")
ss.set("A1", "Parameter"); ss.set("B1", "Value [mm]"); ss.set("C1", "Note")
# optional overrides, e.g. M122_SET="NutT=1.2;ShelfWall=2"
_ov = dict(kv.split("=", 1) for kv in os.environ.get("M122_SET", "").split(";") if kv.strip())
_ov = {k.strip(): v.strip() for k, v in _ov.items()}
_unknown = sorted(set(_ov) - {a for a, _, _ in dims})
if _unknown:
    raise ValueError("M122_SET: unknown parameter(s): " + ", ".join(_unknown))
dims = [(a, float(_ov[a]) if a in _ov else v, n) for a, v, n in dims]
for i, (alias, val, note) in enumerate(dims, start=2):
    ss.set(f"A{i}", alias)
    ss.set(f"B{i}", val if isinstance(val, str) else f"={val} mm")
    ss.set(f"C{i}", note)
    ss.setAlias(f"B{i}", alias)
doc.recompute()


def box(name, L, W, H, x, y, z):
    o = doc.addObject("Part::Box", name)
    for prop, expr in (("Length", L), ("Width", W), ("Height", H),
                       (".Placement.Base.x", x), (".Placement.Base.y", y),
                       (".Placement.Base.z", z)):
        o.setExpression(prop, expr)
    return o


def ycyl(name, R, H, x, y, z):
    """Cylinder with its axis along +Y."""
    o = doc.addObject("Part::Cylinder", name)
    o.Placement = Placement(Vector(0, 0, 0), Rotation(Vector(1, 0, 0), -90))
    for prop, expr in (("Radius", R), ("Height", H),
                       (".Placement.Base.x", x), (".Placement.Base.y", y),
                       (".Placement.Base.z", z)):
        o.setExpression(prop, expr)
    return o


def zcyl(name, R, H, x, y, z):
    o = doc.addObject("Part::Cylinder", name)
    for prop, expr in (("Radius", R), ("Height", H),
                       (".Placement.Base.x", x), (".Placement.Base.y", y),
                       (".Placement.Base.z", z)):
        o.setExpression(prop, expr)
    return o


def wedge(name, sgn, in_f, in_r, out_f, out_r, z0, z1):
    """Prism along Y from 0 to BlockL whose X extent changes linearly:
    |x| from in_f..out_f at the front face to in_r..out_r at the rear face.
    sgn = -1 builds the mirrored (left, negative X) version."""
    o = doc.addObject("Part::Wedge", name)
    if sgn > 0:
        xs = {"Xmin": in_f, "Xmax": out_f, "X2min": in_r, "X2max": out_r}
    else:
        xs = {"Xmin": f"-({out_f})", "Xmax": f"-({in_f})",
              "X2min": f"-({out_r})", "X2max": f"-({in_r})"}
    props = dict(xs, Ymin="0 mm", Ymax="Dims.BlockL",
                 Zmin=z0, Zmax=z1, Z2min=z0, Z2max=z1)
    for prop, expr in props.items():
        o.setExpression(prop, expr)
    return o


# ---------------------------------------------------------------- body
rail = box("Rail", "Dims.RailW", "Dims.RailD", "Dims.RailT",
           "-Dims.RailW/2", "-Dims.RailD", "0 mm")
web = box("CenterWeb", "Dims.CenterW", "Dims.BlockL", "Dims.CenterT",
          "-Dims.CenterW/2", "0 mm", "0 mm")
sides = []
ears = []
ear_zc = "Dims.BlockT + Dims.HoleZ"                 # Z of ear hole centre
arc_z = "Dims.BlockT + Dims.EarH - Dims.EarR"       # Z of ear corner-arc centres
for side, sgn in (("L", -1), ("R", 1)):
    # side block: full-height leg next to the centre web + outer ledge
    # that is open underneath
    # leg and outer ledge taper in X from the front face (Y=0) to the rear
    # face (Y=BlockL): straight slanted outer faces, no step (DSC06961)
    sides.append(wedge(f"Leg{side}", sgn, "Dims.CenterW/2", "Dims.CenterW/2",
                       "Dims.BaseWF/2", "Dims.BaseWR/2", "0 mm", "Dims.BlockT"))
    sides.append(wedge(f"Wing{side}", sgn, "Dims.BaseWF/2", "Dims.BaseWR/2",
                       "Dims.WingWF/2", "Dims.WingWR/2", "Dims.WingZ0", "Dims.BlockT"))
    # D-shaped ear standing on top of the side block
    x0 = ("-Dims.EarPitch/2 - Dims.EarW/2" if sgn < 0 else "Dims.EarPitch/2 - Dims.EarW/2")
    xc = ("-Dims.EarPitch/2" if sgn < 0 else "Dims.EarPitch/2")
    # ear outline: straight lower edge, straight sides, top corners rounded
    # with EarR (short flat on top when 2*EarR < EarW)
    rect = box(f"EarRect{side}", "Dims.EarW", "Dims.EarT", "Dims.EarH - Dims.EarR",
               x0, "Dims.EarY", "Dims.BlockT")
    top = box(f"EarTop{side}", "Dims.EarW - 2*Dims.EarR", "Dims.EarT", "Dims.EarR",
              x0 + " + Dims.EarR", "Dims.EarY", arc_z)
    c1 = ycyl(f"EarArcA{side}", "Dims.EarR", "Dims.EarT",
              x0 + " + Dims.EarR", "Dims.EarY", arc_z)
    c2 = ycyl(f"EarArcB{side}", "Dims.EarR", "Dims.EarT",
              x0 + " + Dims.EarW - Dims.EarR", "Dims.EarY", arc_z)
    ear_raw = doc.addObject("Part::MultiFuse", f"EarRaw{side}")
    ear_raw.Shapes = [rect, top, c1, c2]
    # the arc radius (EarR) is larger than the straight part of the ear,
    # so trim everything below the side block top: the ear's lower edge is
    # one straight line (DSC06959)
    clip = box(f"EarClip{side}", "Dims.EarW + 2 mm", "Dims.EarT + 2 mm", "Dims.EarH + 1 mm",
               x0 + " - 1 mm", "Dims.EarY - 1 mm", "Dims.BlockT")
    ear = doc.addObject("Part::Common", f"Ear{side}")
    ear.Base = ear_raw
    ear.Tool = clip
    ears.append((ear, xc))

# ---- MOD 2: PCB support wall on the ear side (on the PCB back side) ----
# the connector points towards -Y (rail side); the PCB back face looks at the ears
pcb_front = "(Dims.ConnY + Dims.ConnH/2)"               # PCB face carrying the connector (Y)
pcb_back = "(" + pcb_front + " + Dims.PcbT)"            # PCB back face (Y)
hole_z = "(Dims.ConnOver + Dims.PcbHoleZ)"              # Z of PCB holes
nut_r = "(Dims.NutAF/2/cos(30 deg) + Dims.NutClr)"     # nut pocket circumradius
head_r = "(Dims.HeadD/2 + Dims.Clr)"                    # counterbore radius
wall_half = "(Dims.PcbHolePitch/2 + " + nut_r + " + Dims.ShelfWall)"
# box() takes (L=X, W=Y, H=Z); the wall spans Y pcb_back..WallBack, Z BlockT..top
shelf = box("PcbWall", "2*" + wall_half, "Dims.WallBack - " + pcb_back,
            hole_z + " + " + nut_r + " + Dims.ShelfWall - Dims.BlockT",
            "-" + wall_half, pcb_back, "Dims.BlockT")

body = doc.addObject("Part::MultiFuse", "BodyFuse")
body.Shapes = [rail, web] + sides + [e for e, _ in ears] + [shelf]
body.Refine = True

# ---------------------------------------------------------------- cuts
# MOD: no cable U-cut (filled)
holes = [ycyl(f"EarHole{s}", "Dims.HoleD/2", "Dims.EarT + 2 mm",
              xc, "Dims.EarY - 1 mm", ear_zc)
         for s, (_, xc) in zip("LR", ears)]
# ---- MOD 2 cuts ----
# receptacle opening: stadium (rounded slot), through the body along Z
cw = "(Dims.ConnW/2 + Dims.Clr)"
cr = "(Dims.ConnH/2 + Dims.Clr)"
conn = [box("ConnSlot", "2*" + cw + " - 2*" + cr, "2*" + cr, "Dims.BlockT + 2 mm",
            "-(" + cw + " - " + cr + ")", "Dims.ConnY - " + cr, "-1 mm"),
        zcyl("ConnEndL", cr, "Dims.BlockT + 2 mm", "-(" + cw + " - " + cr + ")", "Dims.ConnY", "-1 mm"),
        zcyl("ConnEndR", cr, "Dims.BlockT + 2 mm", "(" + cw + " - " + cr + ")", "Dims.ConnY", "-1 mm")]
# PCB slot: from just behind the front stop through the body
pcb_slot = box("PcbSlot", "Dims.PcbW + 2*Dims.Clr", "Dims.PcbT + 2*Dims.Clr",
               "Dims.BlockT + 1 mm - Dims.ConnOver + Dims.Clr",
               "-(Dims.PcbW/2 + Dims.Clr)", pcb_front + " - Dims.Clr",
               "Dims.ConnOver - Dims.Clr")
# relief on the PCB back side for the receptacle's through-hole shell tabs
tab_relief = box("TabRelief", "Dims.ConnW + 2 mm", "0.8 mm",
                 "Dims.ConnLen - Dims.ConnOver + 0.5 mm",
                 "-(Dims.ConnW/2 + 1 mm)", pcb_back,
                 "Dims.ConnOver - Dims.Clr")
# M2 screw holes through the wall, with a counterbore for the head on the
# ear side (default) or a hex nut pocket there (NUTPOS=shelf)
nut_parts = []
for s_, sg in (("L", "-"), ("R", "")):
    hx = sg + "Dims.PcbHolePitch/2"
    nut_parts.append(ycyl(f"PcbScrew{s_}", "Dims.ScrewD/2",
                          "Dims.WallBack - " + pcb_back + " + 1.5 mm",
                          hx, pcb_back + " - 0.5 mm", hole_z))
    if NUTPOS == "shelf":
        nut = doc.addObject("Part::Prism", f"NutPocket{s_}")
        nut.Polygon = 6
        nut.setExpression("Circumradius", nut_r)
        nut.Placement = Placement(Vector(0, 0, 0), Rotation(Vector(1, 0, 0), -90))
        nut.setExpression("Height", "Dims.NutT + Dims.NutClr + 0.5 mm")
        nut.setExpression(".Placement.Base.y", "Dims.WallBack - Dims.NutT - Dims.NutClr")
    else:
        nut = ycyl(f"HeadBore{s_}", head_r, "Dims.HeadT + Dims.Clr + 0.5 mm",
                   hx, "Dims.WallBack - Dims.HeadT - Dims.Clr", hole_z)
    nut.setExpression(".Placement.Base.x", hx)
    nut.setExpression(".Placement.Base.z", hole_z)
    nut_parts.append(nut)

# ---- MOD 3: 45 deg chamfer under the outboard part of each ear ----
# triangle in the XZ plane below the line z = BlockT + (|x| - EarChamX),
# extruded through the ear thickness (Y)
# Part::Wedge cross-section in its local XY plane, extruded along local Z.
# Local (x', y', z') -> global (x, z, -y) via a +90 deg rotation about X.
big = "(Dims.EarW + 2 mm)"
cham_r = doc.addObject("Part::Wedge", "EarChamR")
cham_r.Placement = Placement(Vector(0, 0, 0), Rotation(Vector(1, 0, 0), 90))
for prop, expr in (("Xmin", "Dims.EarChamX"), ("Xmax", "Dims.EarChamX + " + big),
                   ("X2min", "Dims.EarChamX + " + big), ("X2max", "Dims.EarChamX + " + big),
                   ("Ymin", "Dims.BlockT"), ("Ymax", "Dims.BlockT + " + big),
                   ("Zmin", "-(Dims.WallBack + 1 mm)"), ("Zmax", "-(Dims.EarY - 1 mm)"),
                   ("Z2min", "-(Dims.WallBack + 1 mm)"), ("Z2max", "-(Dims.EarY - 1 mm)")):
    cham_r.setExpression(prop, expr)
cham_l = doc.addObject("Part::Mirroring", "EarChamL")
cham_l.Source = cham_r
cham_l.Normal = Vector(1, 0, 0)
ear_cham = [(cham_r, 1), (cham_l, -1)]

tool = doc.addObject("Part::MultiFuse", "CutTools")
tool.Shapes = holes + conn + [pcb_slot, tab_relief] + nut_parts + [w for w, _ in ear_cham]

part = doc.addObject("Part::Cut", "USBC_Holder")
part.Base = body
part.Tool = tool
part.Refine = True

doc.recompute()

shape = part.Shape
print("valid:", shape.isValid(), "solids:", len(shape.Solids))
bb = shape.BoundBox
print("bbox: X %.2f..%.2f  Y %.2f..%.2f  Z %.2f..%.2f" %
      (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax))
print("volume: %.1f mm^3" % shape.Volume)

# Visibility / view settings only exist when the GUI is running. Run this
# script through the GUI (freecad.sh make_usbc_holder.py) so the saved file
# contains GuiDocument.xml; a file saved by freecadcmd opens with no view.
if App.GuiUp:
    import FreeCADGui as Gui
    for o in doc.Objects:
        if o.ViewObject is not None:
            o.ViewObject.Visibility = (o is part)
    part.ViewObject.ShapeAppearance = [App.Material(DiffuseColor=(0.80, 0.78, 0.66))]
    view = Gui.getDocument(doc.Name).ActiveView if Gui.getDocument(doc.Name) else Gui.ActiveDocument.ActiveView
    view.viewIsometric()
    view.fitAll()

doc.saveAs(os.path.join(OUT, "m122_usbc_holder.FCStd"))
shape.exportStep(os.path.join(OUT, "m122_usbc_holder.step"))
import Mesh
Mesh.Mesh(shape.tessellate(0.02)).write(os.path.join(OUT, "m122_usbc_holder.stl"))
print("saved")

shots = os.environ.get("M122_SHOTS")   # optional folder for check renders
if App.GuiUp and shots:
    v = Gui.ActiveDocument.ActiveView
    for name, setview in (("front", v.viewFront), ("rear", v.viewRear),
                          ("top", v.viewTop), ("iso", v.viewIsometric)):
        setview()
        v.fitAll()
        v.saveImage(os.path.join(shots, f"model_{name}.png"), 1200, 800, "White")
    v.viewIsometric()
    v.fitAll()

if App.GuiUp and os.environ.get("M122_QUIT"):
    from PySide import QtCore
    # the file is already saved; close without the "save changes?" prompt
    App.closeDocument(doc.Name)
    QtCore.QTimer.singleShot(500, Gui.getMainWindow().close)
