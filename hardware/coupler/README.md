# Motor-to-jack shaft coupler

The ramp's height is set by a motor-driven trailer jack. A 250 W AC induction gearmotor turns the jack's input
shaft through a 3D-printed coupler. This page covers that coupler: why it's shaped the way it is, how to print
and fit it, and the strength, fatigue and wear numbers behind it.

![Coupler running, aligned and misaligned](images/coupler-animation.gif)

*The coupler turning with the shafts aligned and then misaligned, with and without the FEA stress overlay.*

> **How this was made.** The coupler geometry, the hand calculations, the CalculiX FEA, the fatigue and wear
> estimates, the report and this page were produced with Claude (Anthropic's AI assistant), working with the
> project owner. Material properties come from the filament datasheets, and fatigue and wear rates are textbook
> estimates for printed plastics, not test data. Treat the numbers as engineering estimates: check them, and
> test the printed parts on the ramp before relying on them.

## Why it's a floating link

The first adapter was a single rigid PLA (with planned ASA) part, printed upright. The motor and jack shafts are never perfectly in
line, so every revolution bent it, and it cracked through the middle.

The current coupler is a **double-pin floating link**: in effect a double U-joint. Three parts make it up:

```
motor shaft (15 mm, keyed)
      |
   [ HUB ]            keyed to the motor shaft, Ø30 stub at its lower end
      |  3/8 in cross bolt through the stub, in slots in the link   (motor-end joint)
   [ LINK ]           Ø52 tube with hourglass bores at both ends
      |  5/16 in bolt through the jack shaft's 0.36 in hole, in slots at 90 deg   (jack-end joint)
jack input shaft (0.971 in)
```

- Each bolt sits in a pair of slots, so the link can rock on it. The two bolts are at 90° to each other, like the
  two pins of a U-joint cross.
- The link's bores are **hourglass-shaped**: they flare out by **6°** (`tilt_ang`) on each side of the bolt, so
  the link can tilt without the bore walls touching the shafts.
- With two joints 53.1 mm apart, the coupler takes **±6° of angular misalignment per joint** and
  **±5.6 mm of parallel offset** (53.1 × tan 6°).
- Speed ripple at 5° of tilt is about ±0.4 %, which the ramp won't notice.
- The 5/16 in bolt in the jack's 0.36 in hole has about 1.2 mm of clearance, which gives roughly 5.6° of free play at
  the jack. That's backlash only; it doesn't load the coupler.

| Aligned (left) vs. 6° misaligned (right) | Jack end, close up |
|---|---|
| ![Section view: aligned vs. 6 degrees misaligned](images/section-aligned-vs-6deg.png) | ![Close-up of the jack-end taper](images/section-jack-end-closeup.png) |

*Half-section views exported from the Fusion model. On the right, the link pivots 6° on the jack bolt and the hub
stays parallel to the jack shaft. At full tilt the flared bore just reaches the jack shaft, above the bolt on one
side and below it on the other.*

Other options looked at and set aside: solid TPU or an ASA/TPU sandwich (too flexible in torsion, creeps), a
single-pin U-joint (can't take parallel offset), a socket-wrench U-joint, and a steel build or an off-the-shelf
jaw coupling. The jaw coupling is the fallback if the printed part doesn't hold up.

## Files

```
coupler/
  stl/
    Coupler_Link.stl          the link
    Coupler_Hub.stl           hub, 0.15 mm key clearance (tight: needed a hammer to fit)
    Coupler_Hub_loose.stl     hub, 0.4 mm key clearance (slides on by hand)
  step/
    Coupler_Assembly.step     link, hub and a reference jack shaft (used by the FEA)
  cad/
    Motor_Shaft_Adapter.f3d   the parametric Fusion design (File > Open in Fusion)
  images/                     pictures on this page
  analysis/
    Coupler_Analysis_Report.pdf    full write-up: hand calcs, FEA, fatigue, wear (12 pages)
    Coupler_Analysis_Report.docx   same report with editable Word equations, for copying into other reports
    fea/                           CalculiX study (see "Re-running the FEA")
```

Both hub STLs, the STEP and the Fusion file have the **4.8 mm set-screw hole**, the 2 mm fillet at the
hub-to-stub step and the 1.6 in jack-hole distance.

`cad/Motor_Shaft_Adapter.f3d` is the parametric Fusion design (bodies Link, Motor Hub and Jack Shaft). Everything
is driven by user parameters (Modify > Change Parameters): change one and the bores, slots and hub follow. To make
the loose hub, set `key_clr` to 0.4 mm and export the Motor Hub body. The main parameters are listed below, so
the part can also be rebuilt in any other CAD program.

| Parameter | Value | What it sets |
|---|---|---|
| `motor_d` / `key_w` / `key_top` | 15 / 5.05 / 17.1 mm | Motor shaft, key width, height over the key |
| `key_clr` | 0.15 mm (loose hub 0.4 mm) | Clearance on the shaft and key |
| `jack_d` | 24.7 mm (0.971 in) | Jack input shaft |
| `jack_pin_d` | 5/16 in | Bolt through the jack shaft |
| `jack_pin_from_end` | 1.6 in | Jack hole centre to shaft end (measured 1.55 in, plus margin) |
| `motor_pin_d` | 9.5 mm (3/8 in bolt) | Cross bolt through the hub stub |
| `link_od` / `hub_od` / `stub_d` | 52 / 40 / 30 mm | Outside diameters |
| `tilt_ang` | 6° | Bore flare and slot length at each joint |
| `hub_floor` | 0 | No floor between the motor shaft and the stub (saves 5 mm) |
| `shoulder_fillet` | 2 mm | Fillet at the hub-to-stub step |
| `set_screw_d` | 4.8 mm | Radial set-screw hole |
| `shaft_gap` | 28.8 mm | Gap between the shaft ends, set by the existing motor bracket |

The pin spacing comes out at 53.14 mm and the link at 84.9 mm long. The jack hole centre is 69.4 mm (2.73 in)
from the motor shaft end.

## Printing

- **Print upright** (shaft axis vertical). Torque puts equal shear on the layer planes whichever way the part
  lies, so printing on its side doesn't help; upright keeps the key, bolt and hoop loads in the strong in-layer
  direction. The FEA shows layer shear is not the weak spot.
- **No supports.** Turn supports off: slicers like to fill the bore with them. Use an outer-only brim.
- **Walls over infill.** The walls carry the load. 5+ walls with gyroid infill is fine; more walls (or 100 %
  infill) around the keyway helps most.
- **Material:**

  | Material | Use | Notes |
  |---|---|---|
  | **Elegoo PA612-CF** | Long-term part | Passes everywhere at full rated torque. Dry it before printing |
  | ASA | Testing, demos | Fine at the expected torque; marginal at the keyway at full rated torque |
  | PETG | Testing | Tougher than ASA, but creeps and is weaker in UV |
  | PA12-CF | Alternative to PA612-CF | Absorbs less moisture |

  For ASA: enclosure, 265–270 °C nozzle, part fan at 30–40 % max, for better layer bonding.

## Fitting

1. Slide the hub onto the motor shaft over the key. Use `Coupler_Hub_loose.stl` if the tight one needs force.
   Tighten the set screw onto the key.
2. Put the link over the hub's stub and push the **3/8 in bolt** through the link's motor-end slots and the stub.
3. Put the link's other end over the jack shaft and push the **5/16 in bolt** through the jack-end slots and the
   jack shaft's hole.
4. Nut both bolts snug, not tight: the link has to rock on them.
5. Grease the bolts and slots. It cuts slot wear 5–10×.

Turn the jack by hand through a full revolution and check the link rocks freely and the bores don't rub.

## Strength

Two torques matter:

- **Rated motor torque** = 250 W / 14.1 rad/s (135 rpm after the 1:10 gearhead) = **17.6 N·m (13 lbf·ft)**.
  The analysis uses this.
- **Expected torque lifting the ramp** ≈ **9.1 N·m (6.7 lbf·ft)**. A PLA version survived, which agrees that
  the real torque is well below rated.

The firmware stops the motor at the limit switches and on its fail-safes, so stall (about 2.5× rated) is not a
design case. If something jams, the coupler is meant to be the part that breaks, not the motor.

**Duty cycle:** 1 mm of ramp travel per jack revolution, 1 ft per height change, 10 changes a day for August to
October = **280,416 revolutions a season** (about 35 h of motor running).

### Results at rated torque

The hub and link were analysed in CalculiX with orthotropic printed-material properties (layers in X-Y, build
direction Z). Safety factor = material strength / FEA stress.

| Location | ASA | ASA SF | PA612-CF | PA612-CF SF |
|---|---|---|---|---|
| Hub keyway at the set-screw hole (von Mises) | 37.9 MPa | 0.98 | 52.6 MPa | 1.62 |
| Hub keyway bearing face (compression) | 42.2 MPa | 1.10 | 42.4 MPa | 2.51 |
| Hub stub bolt hole (layer shear) | 12.6 MPa | 1.35 | 10.6 MPa | 1.87 |
| Hub-to-stub fillet (layer shear) | 5.4 MPa | 3.19 | 4.5 MPa | 4.39 |
| Link motor-end slots (von Mises) | 12.0 MPa | 3.08 | 16.0 MPa | 5.31 |
| Link (layer shear) | 6.3 MPa | 2.71 | 4.3 MPa | 4.60 |

![Safety factors by location](images/safety-factors.png)

- **PA612-CF passes everywhere** at full rated torque. Its shortest fatigue life is about 66 seasons, at the
  keyway corner; everywhere else is over 700 seasons. Wear and UV aging will end its life, not strength.
- **ASA is marginal only at the keyway and the stub bolt hole** at full rated torque. Stresses scale with torque,
  so at the expected 6.7 lbf·ft every ASA safety factor is about **1.9 or more**: fine for testing and demos.
- **The highest hub stress is where the set-screw hole breaks into the keyway.** Moving the set screw off the
  keyway (above the end of the key, or 90° round) would remove it. Worth doing on the next revision.

### Load cases

Each part was loaded with balanced pressures, so it's in equilibrium on its own, and held only by three
statically determinate support points to stop it floating away. The support reactions came out under 19 N
(under 1 % of the applied loads), which confirms the loads balance.

| Hub | Link |
|---|---|
| ![Hub loads](images/hub-loads.png) | ![Link loads](images/link-loads.png) |
| Red: key bearing on the keyway flank (32.6 MPa, 2087 N). Orange: shaft push on the opposite side of the bore. Blue: cosine bearing from the 3/8 in bolt in the stub hole. | Red: hub bolt on the motor-end slot flanks (6.17 MPa, 427 N each). Blue: jack bolt on the jack-end slot flanks (5.28 MPa, 457 N each). |

### Stress plots (PA612-CF)

| Hub, von Mises | Hub, layer shear |
|---|---|
| ![](images/hub-pa612cf-von-mises.png) | ![](images/hub-pa612cf-layer-shear.png) |

| Link, von Mises | Link, layer shear |
|---|---|
| ![](images/link-pa612cf-von-mises.png) | ![](images/link-pa612cf-layer-shear.png) |

ASA plots: [hub](images/hub-asa-von-mises.png), [link](images/link-asa-von-mises.png).

One thing to know when opening the results: the 33.5 MPa across-layer (S33) peak in the hub is at a support
node (node 57283), not real stress. The table above leaves out stresses at the supports and within 1 mm of the
loaded faces. The 0.29 mm maximum displacement in ASA is mostly the hub twisting (about 1°) relative to the
supports.

### Hand calculations

These agree with the FEA to within the usual stress-concentration factors. The report has all of them as
editable equations.

| Check | Formula | Result |
|---|---|---|
| Key force | F = T / r_k = 17,600 / 8.55 | 2060 N |
| Key bearing on the keyway | σ = F / (h·L) = 2060 / (2.1 × 25) | 39 MPa |
| 3/8 in bolt in the solid stub | p_max = 6T / (d·D²) | 12.4 MPa |
| Link slot bearing | F = T / (2 r_c), p = F / (d·t) | 427 N, 4.3 MPa |
| Torsion, hub-to-stub ring (30 / 15.15 mm) | τ = 16TD / (π(D⁴ − d⁴)) | 3.55 MPa (4–5 MPa with the fillet's K_t) |
| 5/16 in jack bolt, shear | F = T / D, τ = F / (πd²/4) | 713 N, 14 MPa |

**Fatigue** uses a Basquin S-N curve (0.75 Su at 10³ cycles, 0.28 Su at 10⁷), a Goodman mean-stress correction
and Miner's rule over the season's revolutions.

**Wear** uses Archard's law with the rocking slide per revolution, s = 4 r_c β + 2βd. Slot wear per season,
nominal / worst case:

| Tilt | ASA | PA612-CF |
|---|---|---|
| 3° | 0.16 / 0.52 mm | 0.03 / 0.10 mm |
| 6° | 0.26 / 0.88 mm | 0.04 / 0.18 mm |

Grease brings these down 5–10×. Check the slots after the first season.

## Re-running the FEA

`analysis/fea/` has the driver used for the results above. It needs Windows and a
[PrePoMax](https://prepomax.fs.um.si/) install, for its gmsh DLL and CalculiX solver (`ccx_dynamic.exe`). PrePoMax
v3.0.0 was used. The script is plain Python with no extra packages.

```
cd hardware/coupler/analysis/fea
set PREPOMAX=D:\PrePoMax v3.0.0\PrePoMax v3.0.0
python run_all.py
```

1. `hub.geo` and `link.geo` mesh the hub and link out of `../../step/Coupler_Assembly.step` (quadratic tets, 1.0 mm
   and 1.25 mm max element size).
2. `run_all.py` writes the CalculiX input decks with the loads above, solves both parts in ASA and PA612-CF, and
   writes the peak stresses by region to `results.json`. `results_reference.json` is the run behind this page.
3. Open the `.frd` result files in PrePoMax or CalculiX GraphiX to look at the plots. They're 100–130 MB each,
   so they're not committed (`.gitignore` in that folder).

To analyse a changed design, export a new `Coupler_Assembly.step` with the same body layout (link at the jack
pin, z = 0; hub above it) and update the geometry constants `G` at the top of `run_all.py` to match.

## Open items

- Move the set screw off the keyway on the next hub revision.
- Field-test the ASA and PETG prints, then switch to PA612-CF.
- Measure the real lifting torque to confirm the 6.7 lbf·ft estimate.
