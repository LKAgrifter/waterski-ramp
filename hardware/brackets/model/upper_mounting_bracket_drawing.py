from cad.eng_drawing import Sheet, eng_drawing
import inch
from inch import fmt, hole_text
from brackets import (IN, UB_W, UB_BOLT_X, UB_BOLT_Z, UB_BOLT_D, UB_BOLT_PITCH, UB_EDGE, FLANGE_FREE_Z, PIN_HOLE,
                      PIN_HOLE_D, PIN_T, FLANGE_T, GUSSET_LEG, upper_mounting_bracket)

# Model frame: X across (0 .. 4); pin plate Y -4.0 .. 0.5, Z 0 .. 0.5; bolt flange Y 0 .. 0.5, Z -4.0 .. 0.5.
Y_FACE = 0.0   # bolt flange face toward the gussets


@eng_drawing(out="../drawings/Upper Mounting Bracket.pdf")
def DWG_WSR_BRK_02():
    part = upper_mounting_bracket()
    sheet = Sheet("A3", scale=0.5, title="UPPER MOUNTING BRACKET (DECK BRACKET)", part_number="WSR-BRK-02",
                  material="ASTM A36 STEEL", units="in", revision="B", author=inch.AUTHOR,
                  revisions=[("A", "2026-12-04", "AS BUILT: 17/32 HOLES FOR 1/2 BOLTS"),
                             ("B", "2026-12-11", "BOLT HOLES 7/16 FOR 3/8 BOLTS")],
                  notes=["DIMENSIONS IN INCHES. QTY 4 PER RAMP (2 PER JACK, ONE EACH SIDE OF THE HINGE HOLDER).",
                         "PARTS: PIN PLATE 1/2 x 4 x 4-1/2; BOLT FLANGE 1/2 x 4 x 4-1/2; 2 GUSSETS 3/8 THICK, 4 x 4 RIGHT TRIANGLES.",
                         "PIN PLATE AND BOLT FLANGE AT 90 DEG. GUSSETS FLUSH WITH BOTH SIDE EDGES. WELD ALL JOINTS.",
                         "BOLT FLANGE HOLES FOR 3/8 BOLTS THROUGH THE DECK CROSSBEAM BOTTOM FLANGE.",
                         "PIN HOLE FOR THE 1 IN JACK PIVOT PIN."])
    top, front, right = sheet.three_views(part, gap=28)
    sheet.view(part, "iso", at=(350, 190), scale=0.25, label="ISOMETRIC 1:4", hidden=False)

    # top view: pin plate
    top.overall()
    top.dim((0, PIN_HOLE[1] * IN, PIN_T * IN), (PIN_HOLE[0] * IN, PIN_HOLE[1] * IN, PIN_T * IN))
    top.dim((PIN_HOLE[0] * IN, -GUSSET_LEG * IN, PIN_T * IN), (PIN_HOLE[0] * IN, PIN_HOLE[1] * IN, PIN_T * IN))
    top.hole((PIN_HOLE[0] * IN, PIN_HOLE[1] * IN, PIN_T * IN), PIN_HOLE_D * IN, thru=True,
             thread=hole_text(PIN_HOLE_D), angle=30)

    # front view: bolt flange
    x0, x1 = UB_BOLT_X[0] * IN, UB_BOLT_X[1] * IN
    z0, z1 = UB_BOLT_Z[0] * IN, UB_BOLT_Z[1] * IN
    y = Y_FACE
    front.dim((0, y, FLANGE_FREE_Z * IN), (0, y, PIN_T * IN), offset=-12)
    front.dim((0, y, FLANGE_FREE_Z * IN), (x0, y, FLANGE_FREE_Z * IN), offset=-10)
    front.dim((x0, y, FLANGE_FREE_Z * IN), (x1, y, FLANGE_FREE_Z * IN), offset=-10)
    front.dim((x1, y, FLANGE_FREE_Z * IN), (x1, y, z0))
    front.dim((x1, y, z0), (x1, y, z1))
    front.hole((x0, y, z1), UB_BOLT_D * IN, thru=True, count=4, thread=hole_text(UB_BOLT_D, "7/16"), angle=135)

    # right view: plate thicknesses and gusset legs
    right.dim((0, -GUSSET_LEG * IN, 0), (0, -GUSSET_LEG * IN, PIN_T * IN), offset=-12)   # pin plate thickness
    return sheet


if __name__ == "__main__":
    DWG_WSR_BRK_02()
