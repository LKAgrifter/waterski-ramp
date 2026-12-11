"""As-built ramp brackets, modelled from the team's SolidWorks parts (12-4-26 - Brackets - As Built).

Units: millimetres in the model (build123d), every size below written in inches (x IN).
Run `cad run export_step.py` to rebuild the STEP files, `cad run <name>_drawing.py` for the drawings.

Mounting bracket ("height adjuster mounting bracket", 2 per ramp, ASTM A36), a weldment of:
  - plate 10 x 16-1/2 x 1/4 with 12 bolt holes, a slot (plug weld) and the sleeve hole
  - 5 x 2 x 1/4 wall rectangular tube, 16-1/2 long, under the plate
  - hinge holder sleeve, 2 OD x 1-1/4 ID x 2-3/4 long, through plate and tube
Origin: plate's bottom face, centered across the width, at the plate end away from the sleeve.
X = across, Y = along, Z = up (plate on top, tube hanging below).

Upper mounting bracket (deck bracket, 4 per ramp, ASTM A36): 1/2 in pin plate and 1/2 in bolt flange at 90 deg
with two 3/8 in gussets. Bolt flange holes changed for 3/8 in bolts (7/16 clearance), 1-1/2 square pattern,
nearest holes 1 in from the flange's free edge, centered across the width.
Origin: outside corner where the pin plate's top meets the bolt flange's back. X = across (0 .. 4),
Y = along the pin plate (negative), Z = up (bolt flange hangs down to Z = -4).
"""
from build123d import (Align, Box, Cylinder, Location, Locations, Plane, Polyline, Pos, Rot, SlotCenterToCenter,
                       BuildSketch, extrude, fillet, make_face, Axis, Part, Compound, Rectangle)

IN = 25.4

# ---------------------------------------------------------------- mounting bracket
PLATE_W, PLATE_L, PLATE_T = 10.0, 16.5, 0.25
CORNER_R = 0.5
BOLT_HOLE_D = 0.70
BOLT_X = 3.75                                   # each column, either side of center
BOLT_Y = [1.5 + 2.2 * i for i in range(6)]      # 2.2 pitch
SLOT_W, SLOT_Y0, SLOT_Y1 = 2.0, 3.75, 10.75     # plate slot: centers of its round ends
SLEEVE_Y = 14.62
SLEEVE_OD, SLEEVE_ID, SLEEVE_L = 2.0, 1.25, 2.75
SLEEVE_Z0 = -2.25                               # sleeve runs Z -2.25 .. +0.50
TUBE_W, TUBE_H, TUBE_T = 5.0, 2.0, 0.25
TUBE_SLOT_W = 1.5                               # slot in the tube's bottom wall, same end centers as the plate slot


def mounting_plate():
    p = Box(PLATE_W * IN, PLATE_L * IN, PLATE_T * IN, align=(Align.CENTER, Align.MIN, Align.MIN))
    p = fillet(p.edges().filter_by(Axis.Z), CORNER_R * IN)
    holes = [Pos(sx * BOLT_X * IN, y * IN, 0) * Cylinder(BOLT_HOLE_D / 2 * IN, PLATE_T * IN, align=(Align.CENTER, Align.CENTER, Align.MIN))
             for sx in (-1, 1) for y in BOLT_Y]
    slot = Pos(0, (SLOT_Y0 + SLOT_Y1) / 2 * IN, 0) * extrude(
        SlotCenterToCenter((SLOT_Y1 - SLOT_Y0) * IN, SLOT_W * IN, rotation=90), PLATE_T * IN)
    sleeve_hole = Pos(0, SLEEVE_Y * IN, 0) * Cylinder(SLEEVE_OD / 2 * IN, PLATE_T * IN, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for h in holes + [slot, sleeve_hole]:
        p = p - h
    p.label = "Plate"
    return p


def mounting_tube():
    outer = Box(TUBE_W * IN, PLATE_L * IN, TUBE_H * IN, align=(Align.CENTER, Align.MIN, Align.MAX))
    inner = Box((TUBE_W - 2 * TUBE_T) * IN, PLATE_L * IN, (TUBE_H - 2 * TUBE_T) * IN,
                align=(Align.CENTER, Align.MIN, Align.CENTER))
    t = outer - Pos(0, 0, -TUBE_H / 2 * IN) * inner
    slot = Pos(0, (SLOT_Y0 + SLOT_Y1) / 2 * IN, -TUBE_H * IN) * extrude(
        SlotCenterToCenter((SLOT_Y1 - SLOT_Y0) * IN, TUBE_SLOT_W * IN, rotation=90), TUBE_T * IN)
    sleeve_hole = Pos(0, SLEEVE_Y * IN, -TUBE_H * IN) * Cylinder(SLEEVE_OD / 2 * IN, TUBE_H * IN, align=(Align.CENTER, Align.CENTER, Align.MIN))
    t = t - slot - sleeve_hole
    t.label = "Tube"
    return t


def hinge_holder():
    s = Cylinder(SLEEVE_OD / 2 * IN, SLEEVE_L * IN, align=(Align.CENTER, Align.CENTER, Align.MIN)) - \
        Cylinder(SLEEVE_ID / 2 * IN, SLEEVE_L * IN, align=(Align.CENTER, Align.CENTER, Align.MIN))
    s.label = "Hinge holder"
    return s


def mounting_bracket():
    sleeve = Pos(0, SLEEVE_Y * IN, SLEEVE_Z0 * IN) * hinge_holder()
    c = Compound(children=[mounting_plate(), mounting_tube(), sleeve])
    c.label = "Mounting bracket"
    return c


# ---------------------------------------------------------------- upper mounting bracket
UB_W = 4.0                 # across (X)
PIN_PLATE_L, PIN_T = 4.5, 0.5        # pin plate: Y -4.0 .. +0.5, Z 0 .. 0.5
FLANGE_H, FLANGE_T = 4.5, 0.5        # bolt flange: Y 0 .. 0.5, Z -4.0 .. +0.5
GUSSET_T, GUSSET_LEG = 0.375, 4.0
PIN_HOLE_D = 1.25
PIN_HOLE = (2.0, -2.5)               # (X, Y) on the pin plate
UB_BOLT_D = 7 / 16                   # clearance for 3/8 in bolts
UB_BOLT_PITCH = 1.5
UB_EDGE = 1.0                        # nearest hole centers from the flange's free (bottom) edge
FLANGE_FREE_Z = -4.0
UB_BOLT_X = [UB_W / 2 - UB_BOLT_PITCH / 2, UB_W / 2 + UB_BOLT_PITCH / 2]
UB_BOLT_Z = [FLANGE_FREE_Z + UB_EDGE, FLANGE_FREE_Z + UB_EDGE + UB_BOLT_PITCH]


def upper_mounting_bracket():
    pin = Box(UB_W * IN, PIN_PLATE_L * IN, PIN_T * IN, align=(Align.MIN, Align.MAX, Align.MIN))
    pin = Pos(0, 0.5 * IN, 0) * pin
    flange = Box(UB_W * IN, FLANGE_T * IN, FLANGE_H * IN, align=(Align.MIN, Align.MIN, Align.MAX))
    flange = Pos(0, 0, 0.5 * IN) * flange
    body = pin + flange
    for x0 in (0, UB_W - GUSSET_T):
        tri = Plane.YZ.offset(x0 * IN) * make_face(Polyline((0, 0), (-GUSSET_LEG * IN, 0), (0, -GUSSET_LEG * IN), close=True))
        body = body + extrude(tri, GUSSET_T * IN)
    body = body - Pos(PIN_HOLE[0] * IN, PIN_HOLE[1] * IN, 0) * Cylinder(PIN_HOLE_D / 2 * IN, PIN_T * IN, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x in UB_BOLT_X:
        for z in UB_BOLT_Z:
            body = body - Pos(x * IN, 0, z * IN) * Rot(-90, 0, 0) * Cylinder(UB_BOLT_D / 2 * IN, FLANGE_T * IN, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body.label = "Upper mounting bracket"
    return body
