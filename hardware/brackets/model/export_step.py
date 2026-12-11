"""Writes ../step/*.step from brackets.py (run: cad run export_step.py)."""
from pathlib import Path
from build123d import export_step, Pos
from brackets import mounting_bracket, upper_mounting_bracket, hinge_holder

OUT = Path(__file__).resolve().parent.parent / "step"
OUT.mkdir(exist_ok=True)
export_step(mounting_bracket(), OUT / "Mounting Bracket.step")
export_step(upper_mounting_bracket(), OUT / "Upper Mounting Bracket.step")
export_step(hinge_holder(), OUT / "Hinge Holder.step")
print("wrote", sorted(p.name for p in OUT.glob("*.step")))
