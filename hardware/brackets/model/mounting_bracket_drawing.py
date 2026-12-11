from cad.eng_drawing import Sheet, eng_drawing
import inch
from inch import fmt, hole_text
from brackets import (IN, BOLT_X, BOLT_Y, BOLT_HOLE_D, PLATE_W, PLATE_L, PLATE_T, CORNER_R, SLOT_W, SLOT_Y0, SLOT_Y1,
                      SLEEVE_Y, SLEEVE_OD, SLEEVE_Z0, SLEEVE_L, TUBE_W, TUBE_H, TUBE_SLOT_W, mounting_bracket)

T = PLATE_T * IN  # plate top face (Z)


@eng_drawing(out="../drawings/Mounting Bracket.pdf")
def DWG_WSR_BRK_01():
    part = mounting_bracket()
    sheet = Sheet("A3", scale=0.2, title="HEIGHT ADJUSTER MOUNTING BRACKET (WELDMENT)", part_number="WSR-BRK-01",
                  material="ASTM A36 STEEL", units="in", revision="A", author=inch.AUTHOR,
                  notes=["DIMENSIONS IN INCHES. QTY 2 PER RAMP (ONE PER JACK). AS BUILT 2026-12-04.",
                         "PARTS: PLATE 1/4 x 10 x 16-1/2; RECT TUBE 5 x 2 x 1/4 WALL x 16-1/2; HINGE HOLDER WSR-BRK-03.",
                         "TUBE CENTERED UNDER PLATE, ENDS FLUSH WITH PLATE ENDS.",
                         "WELD TUBE TO PLATE: 1/4 FILLET BOTH SIDES, FULL LENGTH, AND PLUG WELD THROUGH THE PLATE SLOT.",
                         "HINGE HOLDER EXTENDS 1/4 ABOVE PLATE AND 1/4 BELOW TUBE. 1/4 FILLET ALL AROUND AT BOTH ENDS.",
                         "TUBE BOTTOM WALL: SLOT 1.50 WIDE, SAME CENTERS AS PLATE SLOT (HIDDEN IN TOP VIEW).",
                         "BOLT HOLES FOR 5/8 BOLTS TO THE JACK EAR.",
                         "HINGE HOLDER BORE TAKES 1 ID x 1-1/4 OD SPLIT BUSHINGS FOR THE 1 IN PIN. CHECK FIT AFTER WELDING."])
    top, front, right = sheet.three_views(part, gap=40)
    sheet.view(part, "iso", at=(345, 205), scale=0.125, label="ISOMETRIC 1:8", hidden=False)

    # top view: plate
    top.overall()
    top.dim((-BOLT_X * IN, BOLT_Y[0] * IN, T), (BOLT_X * IN, BOLT_Y[0] * IN, T))
    top.dim((BOLT_X * IN, 0, T), (BOLT_X * IN, BOLT_Y[0] * IN, T))
    top.dim((BOLT_X * IN, BOLT_Y[0] * IN, T), (BOLT_X * IN, BOLT_Y[-1] * IN, T),
            text=f"5X {fmt(BOLT_Y[1] - BOLT_Y[0])} = <>")
    top.dim((0, 0, T), (0, SLEEVE_Y * IN, T), offset=-60)
    top.dim((0, 0, T), (0, SLOT_Y1 * IN, T), offset=-48)
    top.dim((0, 0, T), (0, SLOT_Y0 * IN, T), offset=-36)
    top.dim((-SLOT_W / 2 * IN, SLOT_Y0 * IN, T), (SLOT_W / 2 * IN, SLOT_Y0 * IN, T), offset=-30)
    top.note("SLOT, FULL R ENDS", (0, (SLOT_Y0 - SLOT_W / 2) * IN, T), offset=(-45, -30))
    top.hole((BOLT_X * IN, BOLT_Y[-1] * IN, T), BOLT_HOLE_D * IN, thru=True, count=12,
             thread=hole_text(BOLT_HOLE_D))
    top.hole((0, SLEEVE_Y * IN, T), SLEEVE_OD * IN, thru=True, thread=hole_text(SLEEVE_OD), label="FOR HINGE HOLDER",
             angle=30)
    top.radius((PLATE_W / 2 * IN - CORNER_R * IN, PLATE_L * IN - CORNER_R * IN, T), CORNER_R * IN, angle=45,
               text=f"R{fmt(CORNER_R)} TYP 4 PL")

    # front view: tube under the plate
    front.dim((-TUBE_W / 2 * IN, 0, -TUBE_H * IN), (TUBE_W / 2 * IN, 0, -TUBE_H * IN), offset=-8)
    front.dim((TUBE_W / 2 * IN, 0, -TUBE_H * IN), (TUBE_W / 2 * IN, 0, 0))
    front.dim((PLATE_W / 2 * IN, 0, -TUBE_H * IN), (PLATE_W / 2 * IN, 0, T))

    # right view: hinge holder through plate and tube
    right.dim((0, SLEEVE_Y * IN, SLEEVE_Z0 * IN), (0, SLEEVE_Y * IN, (SLEEVE_Z0 + SLEEVE_L) * IN), orientation="v")
    return sheet


if __name__ == "__main__":
    DWG_WSR_BRK_01()
