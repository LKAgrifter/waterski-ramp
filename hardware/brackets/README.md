# Jack brackets

Each of the ramp's two trailer jacks connects to the deck through steel brackets the team designed and built: three
part types, all ASTM A36 steel.

| Part | Qty per ramp | What it does | Drawing |
|---|---|---|---|
| **Mounting bracket** (height adjuster mounting bracket, WSR-BRK-01) | 2 (1 per jack) | Bolts to the upper jack's side ear with 5/8 in bolts. Carries the pin sleeve that the deck pin goes through | [Mounting Bracket.pdf](drawings/Mounting%20Bracket.pdf) |
| **Hinge holder** (pin sleeve, WSR-BRK-03) | 2 (1 per mounting bracket) | 2 in OD x 1-1/4 in ID sleeve welded through the mounting bracket. The jack's top pivot | [Hinge Holder.pdf](drawings/Hinge%20Holder.pdf) |
| **Upper mounting bracket** (WSR-BRK-02) | 4 (2 per jack, one each side of the sleeve) | Bolts to the deck crossbeam's bottom flange with 3/8 in bolts. Holds the pin | [Upper Mounting Bracket.pdf](drawings/Upper%20Mounting%20Bracket.pdf) |

| Mounting bracket | Mounting bracket, underside | Upper mounting bracket | Upper mounting bracket, bolt flange |
|---|---|---|---|
| ![Mounting bracket](images/mounting-bracket.png) | ![Mounting bracket underside](images/mounting-bracket-underside.png) | ![Upper mounting bracket](images/upper-mounting-bracket.png) | ![Upper mounting bracket, bolt flange](images/upper-mounting-bracket-back.png) |

**Contents:** [Install](#install) · [Fabrication](#fabrication) · [Design notes](#design-notes) · [Files](#files) ·
[FEA](fea/README.md)

## Install

```
deck crossbeam (bottom flange)
   |  4 x 3/8 in bolts           4 x 3/8 in bolts  |
 [upper mounting bracket]      [upper mounting bracket]
            \___ pin (through 1-1/4 in holes) ___/
                        |
              [hinge holder sleeve]
                        |
              [mounting bracket plate] -- 5/8 in bolts --> upper jack's side ear
```

1. **Upper mounting brackets.** Bolt two of them to the deck crossbeam's bottom flange at each jack, pin
   plates facing each other with the mounting bracket's sleeve between them. Each uses four 3/8 in bolts, with
   washers and nuts, through the 1-1/2 in square pattern. Center the pattern on the flange.
2. **Mounting bracket to jack.** Bolt the mounting bracket's plate to the upper jack's side ear with 5/8 in bolts
   through the plate's two columns of 0.70 in holes (6 per column at 2.2 in pitch). Which holes line up with the
   ear sets where the jack sits on the bracket, so you can move it to change the height range.
3. **Pin.** Press the split bushing(s) into the hinge holder. Line the sleeve up between the two upper mounting brackets and
   push the 1 in pin through bracket, bushing and bracket. Retain it at both ends (washer and cotter pin, or a
   clevis pin's head).

Measure the bolt lengths on the ramp: they depend on the crossbeam flange and jack ear thicknesses.

### Pin and bushing

The jack pivot pin is **1 in**. The hinge holder's 1-1/4 in bore takes split hardened bushings, 1 in ID x 1-1/4 in
OD ([Bailey Hydraulics 153859](https://www.baileyhydraulics.com/Split-Hardened-Bushings-1-I-D-1-1-4-O-D-_6/),
2 in long; also sold 1/2, 1 and 1-1/2 in long). The sleeve is 2-3/4 in long, so stack a shorter bushing with it or
leave it short of the end. The upper mounting brackets' pin holes are 1-1/4 in, so the pin is loose in them.

| Installed on the jack | Installed, from the side | Upper mounting brackets, before bolting on |
|---|---|---|
| ![Installed bracket close-up](photos/installed-bracket-closeup.jpg) | ![Jack and brackets installed](photos/installed-jack-and-brackets.jpg) | ![Upper mounting brackets before they were bolted on](photos/upper-brackets-before-install.jpg) |

## Fabrication

Build from the PDF drawings in [`drawings/`](drawings/); they carry every dimension and weld note. In short:

**Mounting bracket** (weldment, see the drawing's notes):

- Plate: 1/4 x 10 x 16-1/2, corners R1/2. 12 holes 0.70 in for the 5/8 in bolts, a 2 in wide slot (full round
  ends, end centers 3.75 and 10.75 in from the plate end) and a 2 in hole for the sleeve, its center 14.62 in
  from the plate end.
- Tube: 5 x 2 x 1/4 wall rectangular tube, 16-1/2 long, centered under the plate with flush ends. Its bottom
  wall has the same slot, 1-1/2 in wide, and a 2 in hole for the sleeve.
- Hinge holder: 2 OD x 1-1/4 ID x 2-3/4 long, through plate and tube, 1/4 in proud of the plate's top. Its bore
  takes the 1 x 1-1/4 split bushings.
- Welds: tube to plate 1/4 in fillet both sides, full length, plus a slot (plug) weld through the plate slot.
  Sleeve: 1/4 in fillet all around at the plate's top and at the tube's bottom. Check the bushing still fits the bore
  after welding.

**Upper mounting bracket:**

- Pin plate 1/2 x 4 x 4-1/2 with a 1-1/4 in pin hole, centered across the width and 1-1/2 in from its free end.
- Bolt flange 1/2 x 4 x 4-1/2 at 90 deg to it, with **four 7/16 in holes for 3/8 in bolts**: a 1-1/2 in square,
  centered across the width, the two nearest holes 1 in from the flange's free edge.
- Two 3/8 in gussets, 4 x 4 in right triangles, flush with both side edges. Weld all joints.

| Weld coupon test, 75-ton press | Sleeve hole in the tube | Plate and slot on the tube | Plate welded to the tube |
|---|---|---|---|
| ![](photos/weld-coupon-test.jpg) | ![](photos/sleeve-hole-in-tube.jpg) | ![](photos/plate-slot-on-tube.jpg) | ![](photos/plate-welded-to-tube.jpg) |

| Pin plate and flange welded | Weld at the corner | Before the gussets | Gussets welded |
|---|---|---|---|
| ![](photos/upper-bracket-plates-welded.jpg) | ![](photos/upper-bracket-weld.jpg) | ![](photos/upper-bracket-before-gussets.jpg) | ![](photos/upper-bracket-gussets-welded.jpg) |

## Design notes

- **Strength:** under 5,000 lb plus a 150 lb side load, SOLIDWORKS Simulation gives a factor of safety on yield of
  **5.0** for the mounting bracket and **6.1** for the upper mounting bracket. A weld coupon test in a 75-ton press
  confirmed the welds hold past the steel's yield. Details: [`fea/`](fea/README.md).
- **3/8 in bolts on the upper mounting brackets.** They were switched from 1/2 in bolts. The drawing and STEP have
  the 7/16 in holes; the SolidWorks part (`cad/Upper_Mounting_Bracket.SLDPRT`) still has 17/32 in holes. Update the
  hole size there (or use a plain 7/16 in hole) if you edit it in SolidWorks.
- **Rectangular plate.** The mounting bracket is the as-built rectangular plate (Dec 2026). The old SolidWorks
  drawing (`cad/Mounting Bracket Redesign.SLDDRW`) previews the earlier arched-top plate until it's opened and
  updated from the part.

## Files

```
brackets/
  drawings/   PDF fabrication drawings, one per part: build from these
  step/       STEP models for any CAD program (the mounting bracket's plate, tube and sleeve are separate bodies)
  cad/        the team's SolidWorks parts and drawings, as built 2026-12-04
  model/      Python (build123d) source of the STEP files and drawings
  fea/        SOLIDWORKS Simulation studies
  images/     renders on this page
  photos/     build and install photos
```

The STEP files and drawings come from `model/brackets.py`. It was measured from the SolidWorks parts: the
plate, sleeve and upper bracket match their volumes exactly (the upper bracket's only change is the four holes).
To change a size, edit the constant at the top of `brackets.py` and rebuild with the
[text-to-cad](https://github.com/earthtojake/text-to-cad) `cad` tool:

```
cd hardware/brackets/model
cad run export_step.py
cad run mounting_bracket_drawing.py
cad run upper_mounting_bracket_drawing.py
cad run hinge_holder_drawing.py
```
