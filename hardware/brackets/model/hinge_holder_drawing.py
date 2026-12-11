from cad.eng_drawing import Sheet, eng_drawing
import inch
from inch import hole_text, DIA, fmt
from brackets import IN, SLEEVE_OD, SLEEVE_ID, SLEEVE_L, hinge_holder


@eng_drawing(out="../drawings/Hinge Holder.pdf")
def DWG_WSR_BRK_03():
    part = hinge_holder()
    sheet = Sheet("A4", scale=0.5, title="HINGE HOLDER (PIN SLEEVE)", part_number="WSR-BRK-03",
                  material="ASTM A36 STEEL", units="in", revision="A", author=inch.AUTHOR,
                  notes=["DIMENSIONS IN INCHES. QTY 2 PER RAMP (ONE PER WSR-BRK-01).",
                         "CUT FROM 2 OD x 1-1/4 ID TUBE (OR BORE 2 IN BAR), SQUARE ENDS, DEBURR THE BORE.",
                         "WELDED INTO WSR-BRK-01, SEE THAT DRAWING.",
                         "BORE TAKES 1 ID x 1-1/4 OD SPLIT BUSHINGS (BAILEY HYDRAULICS 153859) FOR THE 1 IN PIN."])
    top = sheet.view(part, "top", at=(110, 170))   # third angle: top above front
    front = sheet.view(part, "front", at=(110, 112))
    sheet.view(part, "iso", at=(220, 140), scale=0.5, label="ISOMETRIC", hidden=False)
    top.hole((0, 0, SLEEVE_L * IN), SLEEVE_ID * IN, thru=True, thread=hole_text(SLEEVE_ID), angle=60)
    top.diameter((0, 0, SLEEVE_L * IN), SLEEVE_OD / 2 * IN, angle=-45, text=f"{DIA}{fmt(SLEEVE_OD)}")
    front.dim((SLEEVE_OD / 2 * IN, 0, 0), (SLEEVE_OD / 2 * IN, 0, SLEEVE_L * IN), tol=0.1)  # tol prints as given (in)
    return sheet


if __name__ == "__main__":
    DWG_WSR_BRK_03()
