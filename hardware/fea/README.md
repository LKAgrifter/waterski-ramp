# FEA: jack brackets

The team checked the as-built jack brackets ([`../brackets/`](../brackets/)) with SOLIDWORKS Simulation:
linear static studies, iterative solver, every body ASTM A36 steel (yield 250 MPa).

![Main mounting bracket, von Mises stress](images/mounting-bracket-von-mises.png)

*Main mounting bracket under side loading: peak von Mises about 42 MPa (4.21e7 N/m²) against A36's 250 MPa
yield, a factor of safety of about 6. Deformation is exaggerated in the plot.*

The upper mounting bracket's result plot isn't here yet: add it to `images/` as `upper-mounting-bracket-von-mises.png`.

## Studies

| Study | Model | Fixtures | Loads |
|---|---|---|---|
| Mounting bracket | `Mounting Bracket Redesign.SLDPRT`, Static 1 (plate + tube body and sleeve body) | Fixed hinge on the sleeve; on flat faces | Force-1: 5000; Force-2: 150 (side load) |
| Upper mounting bracket | `Upper_Mounting_Bracket.SLDPRT`, Static 1 | Fixed (bolt flange) | Bearing load 2500 on the pin hole; Force-1: 2500; Force-2: 150 |
| Bracket assembly | [`FEA Assy - Redesign.SLDASM`](FEA%20Assy%20-%20Redesign.SLDASM), Static 1: one mounting bracket and two upper brackets | Fixed; on flat faces | Pin connector through the sleeve and both pin holes; Force-1: 5000; Force-2: 200 |

The load values were read out of the part files' study data and are in the study's units. The result plots are
in N/m², so they are most likely newtons. Confirm in SOLIDWORKS before quoting them. 5000 on the jack's bracket
is split 2500 to each upper mounting bracket.

## Where the results are

The SOLIDWORKS result files are too big for GitHub: the assembly study's `.CWR` is about 2.2 GB, the two part
studies 56 MB and 89 MB. They're in the team OneDrive, `Waterski Team CAD/Mounting Bracket FEA Comparison/
12-4-26 - Brackets - As Built/`, next to the part files. The studies are saved in the part and assembly files
themselves, so opening those (from `../brackets/cad/` plus the assembly here) and running each study rebuilds
the results.

The assembly looks for its parts next to it: copy the three `.SLDPRT` files from `../brackets/cad/` into this
folder (or point SOLIDWORKS at them when it asks) before opening it.

The study geometry predates the switch to 3/8 in bolts on the upper brackets (it has 17/32 holes). The 7/16 holes
leave more plate round each bolt, but the bearing stress on the smaller bolts and hole walls goes up. Rerun the
upper bracket study with the updated holes, and check the 3/8 in bolts in shear and bearing.

To add more results here, export each plot as an image (right-click the plot > Save As) or a study report
(Simulation > Report) into `images/`, and add a row above.
