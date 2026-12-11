from cad.eng_drawing import Sheet, eng_drawing
import inch  # noqa: F401  (prints inches)
from brackets import (IN, BOLT_X, BOLT_Y, BOLT_HOLE_D, PLATE_W, PLATE_L, PLATE_T, CORNER_R, SLOT_W, SLOT_Y0, SLOT_Y1,
                      SLEEVE_Y, SLEEVE_OD, SLEEVE_Z0, SLEEVE_L, TUBE_W, TUBE_H, TUBE_T, TUBE_SLOT_W, mounting_bracket)


@eng_drawing(out="../drawings/Mounting Bracket.pdf")
def mounting_bracket_drawing():
    part = mounting_bracket()
    sheet = Sheet("A3", scale=0.2, title="HEIGHT ADJUSTER MOUNTING BRACKET (WELDMENT)", part_number="WSR-BRK-01",
                  material="ASTM A36 STEEL", units="in", revision="A", author=inch.AUTHOR,
                  notes=["DIMENSIONS IN INCHES. QTY 2 PER RAMP (ONE PER JACK).",
                         "PARTS: 1/4 PLATE 10 x 16-1/2; 5 x 2 x 1/4 WALL RECT TUBE x 16-1/2; HINGE HOLDER WSR-BRK-03.",
                         "TUBE CENTRED UNDER PLATE, ENDS FLUSH WITH PLATE ENDS.",
                         "WELD TUBE TO PLATE: 1/4 FILLET BOTH SIDES, FULL LENGTH, + SLOT (PLUG) WELD THROUGH PLATE SLOT.",
                         "HINGE HOLDER THROUGH PLATE AND TUBE, 1/4 PROUD OF PLATE TOP. 1/4 FILLET ALL ROUND AT PLATE AND TUBE BOTTOM.",
                         "BOLT HOLES TAKE 5/8 BOLTS (JACK EAR). BORE 1-1/4 TAKES 1 ID x 1-1/4 OD SPLIT BUSHINGS FOR THE 1 PIN: CHECK FIT AFTER WELDING.",
                         "PLATE SLOT 2 WIDE, FULL ROUND ENDS, END CENTRES 3.75 AND 10.75 FROM PLATE END. TUBE BOTTOM WALL: SAME, 1-1/2 WIDE.",
                         "AS BUILT 2026-12-04 (SOLIDWORKS: Mounting Bracket Redesign.SLDPRT)."])
    top, front, right, iso = sheet.three_views(part, iso=True)
    top.overall()
    y_mid = BOLT_Y[2] * IN
    top.dim((-BOLT_X * IN, BOLT_Y[0] * IN, PLATE_T * IN), (BOLT_X * IN, BOLT_Y[0] * IN, PLATE_T * IN))
    top.dim((BOLT_X * IN, 0, PLATE_T * IN), (BOLT_X * IN, BOLT_Y[0] * IN, PLATE_T * IN))
    top.dim((BOLT_X * IN, BOLT_Y[0] * IN, PLATE_T * IN), (BOLT_X * IN, BOLT_Y[1] * IN, PLATE_T * IN), text="<> TYP")
    top.dim((0, 0, PLATE_T * IN), (0, SLEEVE_Y * IN, PLATE_T * IN), offset=-75)
    top.hole((BOLT_X * IN, BOLT_Y[-1] * IN, PLATE_T * IN), BOLT_HOLE_D * IN, thru=True, count=12, label="FOR 5/8 BOLTS")
    top.hole((0, SLEEVE_Y * IN, PLATE_T * IN), SLEEVE_OD * IN, thru=True, label="FOR HINGE HOLDER", angle=30)
    top.note("SLOT, NOTE 7", ((SLOT_W / 2) * IN, (SLOT_Y0 + SLOT_Y1) / 2 * IN, PLATE_T * IN), offset=(30, 8))
    top.radius((PLATE_W / 2 * IN - CORNER_R * IN, PLATE_L * IN - CORNER_R * IN, PLATE_T * IN), CORNER_R * IN, angle=45, text="R.5 TYP 4 CORNERS")
    front.dim((-TUBE_W / 2 * IN, 0, -TUBE_H * IN), (TUBE_W / 2 * IN, 0, -TUBE_H * IN))
    front.dim((PLATE_W / 2 * IN, 0, -TUBE_H * IN), (PLATE_W / 2 * IN, 0, PLATE_T * IN))
    front.note("1/4 WALL TUBE, 1/4 PLATE", (TUBE_W / 2 * IN, 0, -TUBE_H / 2 * IN), offset=(20, -12))
    right.dim((0, SLEEVE_Y * IN, SLEEVE_Z0 * IN), (0, SLEEVE_Y * IN, (SLEEVE_Z0 + SLEEVE_L) * IN), orientation="v")
    return sheet


if __name__ == "__main__":
    mounting_bracket_drawing()
