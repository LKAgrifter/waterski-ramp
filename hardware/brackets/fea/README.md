# Jack bracket FEA

The team checked both as-built [jack brackets](../README.md) with SOLIDWORKS Simulation (linear static, ASTM A36,
yield 250 MPa) under a combined worst case:

- **5,000 lb compressive load:** the ramp's dead weight plus five skiers jumping at once.
- **150 lb lateral side force:** frame twist from a simulated boat wake.

| Bracket | Peak von Mises | Factor of safety (yield) |
|---|---|---|
| Upper mounting bracket | 41 MPa | **6.1** |
| Mounting bracket | 50 MPa | **5.0** |

Peak stress on both parts is at the pin hole. Both have ample margin against yielding.

| Upper mounting bracket | Mounting bracket |
|---|---|
| ![Upper mounting bracket, von Mises stress](images/upper-mounting-bracket-von-mises.jpg) | ![Mounting bracket, von Mises stress](images/mounting-bracket-von-mises.jpg) |

*Deformation exaggerated. Plots in N/m².*

## Studies

| Study | Model | Fixtures | Loads (lb) |
|---|---|---|---|
| Mounting bracket | `Mounting Bracket Redesign.SLDPRT`, Static 1 | Fixed hinge on the sleeve; flat faces | 5,000 compressive; 150 lateral |
| Upper mounting bracket | `Upper_Mounting_Bracket.SLDPRT`, Static 1 | Fixed bolt flange | 2,500 bearing on the pin hole (half of 5,000); 150 lateral |
| Bracket assembly | [`FEA Assy - Redesign.SLDASM`](FEA%20Assy%20-%20Redesign.SLDASM), Static 1 | Fixed; flat faces | Pin connector through the sleeve and both pin holes; 5,000; 200 lateral |

The welds were checked by test rather than FEA: a welded coupon loaded in a 75-ton press. The first sample's welds
failed before the steel; in the final test the welds held past the stock's yield
([photos](../README.md#fabrication)).

## Files and rerunning

The studies are saved in the part and assembly files (`../cad/` and the assembly here). The result files are too
big for GitHub (the assembly's `.CWR` is about 2.2 GB) and stay in the team OneDrive. To rerun: copy the three
`.SLDPRT` files from `../cad/` next to the assembly, open it and run each study.

The study geometry predates the switch to 3/8 in bolts on the upper brackets (it has 17/32 holes). Rerun the upper
bracket study with the 7/16 holes, and check the 3/8 in bolts in shear and bearing.
