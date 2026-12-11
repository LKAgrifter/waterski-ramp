from cad.eng_drawing import Sheet, eng_drawing
import inch  # noqa: F401  (prints inches)
from brackets import (IN, UB_W, UB_BOLT_X, UB_BOLT_Z, UB_BOLT_D, FLANGE_FREE_Z, PIN_HOLE, PIN_HOLE_D, PIN_T,
                      GUSSET_T, GUSSET_LEG, upper_mounting_bracket)

Y_FLANGE_FRONT = 0.0   # bolt flange face toward the pin plate (the flange runs Y 0 .. 0.5)


@eng_drawing(out="../drawings/Upper Mounting Bracket.pdf")
def upper_mounting_bracket_drawing():
    part = upper_mounting_bracket()
    sheet = Sheet("A3", scale=1 / 3, title="UPPER MOUNTING BRACKET (DECK BRACKET)", part_number="WSR-BRK-02",
                  material="ASTM A36 STEEL", units="in", revision="B", author=inch.AUTHOR,
                  revisions=[("A", "2026-12-04", "AS BUILT: 17/32 HOLES FOR 1/2 BOLTS"),
                             ("B", "2026-12-11", "HOLES 7/16 FOR 3/8 BOLTS (AS INSTALLED)")],
                  notes=["DIMENSIONS IN INCHES. QTY 4 PER RAMP (2 EACH SIDE OF EACH JACK PIN).",
                         "PARTS: PIN PLATE 1/2 x 4 x 4-1/2; BOLT FLANGE 1/2 x 4 x 4-1/2; 2 GUSSETS 3/8, 4 x 4 RIGHT TRIANGLE.",
                         "PIN PLATE AND FLANGE AT 90 DEG, GUSSETS FLUSH WITH BOTH SIDE EDGES. WELD ALL JOINTS.",
                         "BOLT FLANGE: 4 HOLES 7/16 FOR 3/8 BOLTS, 1-1/2 SQUARE PATTERN, CENTRED ACROSS THE WIDTH, "
                         "NEAREST HOLES 1 FROM THE FREE EDGE. BOLTS THROUGH THE DECK CROSSBEAM BOTTOM FLANGE.",
                         "PIN HOLE 1-1/4 FOR THE 1 JACK PIVOT PIN (THROUGH THE BUSHED HINGE HOLDER OF WSR-BRK-01)."])
    top, front, right, iso = sheet.three_views(part, iso=True)
    top.overall()
    top.dim((0, PIN_HOLE[1] * IN, PIN_T * IN), (PIN_HOLE[0] * IN, PIN_HOLE[1] * IN, PIN_T * IN))
    top.dim((PIN_HOLE[0] * IN, -GUSSET_LEG * IN, PIN_T * IN), (PIN_HOLE[0] * IN, PIN_HOLE[1] * IN, PIN_T * IN))
    top.hole((PIN_HOLE[0] * IN, PIN_HOLE[1] * IN, PIN_T * IN), PIN_HOLE_D * IN, thru=True, label="(1-1/4)", angle=30)
    y = Y_FLANGE_FRONT
    x0, x1 = UB_BOLT_X[0] * IN, UB_BOLT_X[1] * IN
    z0, z1 = UB_BOLT_Z[0] * IN, UB_BOLT_Z[1] * IN
    front.overall()
    front.dim((x0, y, z0), (x1, y, z0), offset=-30)
    front.dim((0, y, z0), (x0, y, z0), offset=-30)
    front.dim((x1, y, FLANGE_FREE_Z * IN), (x1, y, z0), offset=20)
    front.dim((x1, y, z0), (x1, y, z1), offset=20)
    front.hole((x1, y, z1), UB_BOLT_D * IN, thru=True, count=4, thread="%%c7/16", label="FOR 3/8 BOLTS", angle=40)
    return sheet


if __name__ == "__main__":
    upper_mounting_bracket_drawing()
