from cad.eng_drawing import Sheet, eng_drawing
import inch  # noqa: F401  (prints inches)
from brackets import IN, SLEEVE_OD, SLEEVE_ID, SLEEVE_L, hinge_holder


@eng_drawing(out="../drawings/Hinge Holder.pdf")
def hinge_holder_drawing():
    part = hinge_holder()
    sheet = Sheet("A4", scale=0.5, title="HINGE HOLDER (PIN SLEEVE)", part_number="WSR-BRK-03",
                  material="ASTM A36 STEEL", units="in", revision="A", author=inch.AUTHOR,
                  notes=["DIMENSIONS IN INCHES. QTY 2 PER RAMP (ONE PER WSR-BRK-01).",
                         "CUT FROM 2 OD x 1-1/4 ID TUBE OR BAR, SQUARE ENDS, DEBURR BORE.",
                         "WELDED INTO WSR-BRK-01: SEE THAT DRAWING.",
                         "BORE TAKES 1 ID x 1-1/4 OD SPLIT HARDENED BUSHINGS (BAILEY HYDRAULICS 153859, 2 LONG) FOR A 1 PIN."])
    top, front, right = sheet.three_views(part)
    top.hole((0, 0, SLEEVE_L * IN), SLEEVE_ID * IN, thru=True, angle=30)
    top.diameter((0, 0, SLEEVE_L * IN), SLEEVE_OD / 2 * IN, angle=-30)
    front.dim((SLEEVE_OD / 2 * IN, 0, 0), (SLEEVE_OD / 2 * IN, 0, SLEEVE_L * IN), tol=0.1)  # tolerance prints as given (inches)
    return sheet


if __name__ == "__main__":
    hinge_holder_drawing()
