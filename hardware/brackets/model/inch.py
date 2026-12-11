"""Shared drawing setup: the models are in mm, the drawings print inches."""
import cad.eng_drawing as ed
from brackets import IN


def _fmt_in(value_mm: float) -> str:
    text = f"{value_mm / IN:.3f}".rstrip("0").rstrip(".")
    if text.startswith("0."):
        text = text[1:]          # .75, not 0.75 (US drawing style)
    return text or "0"


ed._fmt = _fmt_in
AUTHOR = "OSU Waterski Team"

# Linear dimensions are measured by ezdxf (dimlfac scales sheet mm back to model mm):
# scale them once more to inches, 3 decimals, no leading/trailing zeros.
from ezdxf.layouts import BaseLayout  # noqa: E402

for _name in ("add_linear_dim", "add_aligned_dim"):
    _orig = getattr(BaseLayout, _name)

    def _wrapped(self, *a, _orig=_orig, **kw):
        ov = dict(kw.get("override") or {})
        ov["dimlfac"] = ov.get("dimlfac", 1.0) / IN
        ov.setdefault("dimdec", 3)
        ov["dimzin"] = 12
        kw["override"] = ov
        return _orig(self, *a, **kw)
    setattr(BaseLayout, _name, _wrapped)
