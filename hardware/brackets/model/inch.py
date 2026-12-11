"""Shared drawing setup: the models are in mm, the drawings print inches.

US style: two decimal places, no leading zero (.70, 2.25, 10.00), diameter sign written as a text prefix.
"""
import cad.eng_drawing as ed
from ezdxf.layouts import BaseLayout
from brackets import IN

DIA = "\u00d8"   # diameter sign
AUTHOR = "OSU Waterski Team"


def fmt(value_in: float) -> str:
    """An inch value as the drawing prints it: 2 decimals, no leading zero."""
    text = f"{value_in:.2f}"
    return text[1:] if text.startswith("0.") else text


def _fmt_mm(value_mm: float) -> str:
    return fmt(value_mm / IN)


ed._fmt = _fmt_mm

# ezdxf re-detects holes in every filled text path; glyphs whose contours overlap (the O and slash of the
# diameter sign) come out half filled. Font outlines already wind their holes the right way, so keep them.
import ezdxf.addons.drawing.matplotlib as _mpl_backend  # noqa: E402

_to_mpl_path = _mpl_backend.to_matplotlib_path
_mpl_backend.to_matplotlib_path = lambda paths, detect_holes=False: _to_mpl_path(paths, detect_holes=False)

# Linear dimensions are measured by ezdxf (dimlfac scales sheet mm back to model mm):
# scale once more to inches, 2 decimals, leading zeros off (dimzin 4), trailing zeros kept.
for _name in ("add_linear_dim", "add_aligned_dim"):
    _orig = getattr(BaseLayout, _name)

    def _wrapped(self, *a, _orig=_orig, **kw):
        ov = dict(kw.get("override") or {})
        ov["dimlfac"] = ov.get("dimlfac", 1.0) / IN
        ov["dimdec"] = 2
        ov["dimzin"] = 4
        if ov.get("dimtol"):
            ov["dimtzin"] = 4
        kw["override"] = ov
        return _orig(self, *a, **kw)
    setattr(BaseLayout, _name, _wrapped)


def hole_text(dia_in: float, frac: str | None = None) -> str:
    """Hole size text for View.hole(thread=...): '⌀.70', or '⌀7/16' when a fraction reads better."""
    return f"{DIA}{frac if frac else fmt(dia_in)}"
