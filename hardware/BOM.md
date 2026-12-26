# Bill of materials

Everything we used to build the ramp, with where we got it. Quantities are for one ramp. Paste a link (and the
price, if you like) into each row.

**Contents:** [Controller PCB](#controller-pcb) · [Controller electronics](#controller-electronics) ·
[Remotes](#remotes) · [Lift and brackets](#lift-and-brackets) · [Fasteners](#fasteners)

## PCB (1 for controller + 1 per remote)

Board details, files and ordering: [pcb/README.md](pcb/README.md). KiCad's BOM:
[`Ramp Control PCB.csv`](pcb/Ramp%20Control%20PCB.csv).

| Qty | Part | Spec | Where we got it | Price |
|---|---|---|---|---|
| 1 | Bare PCB | 99 x 99 mm, 2 layers, 1.6 mm, from [`gerbers/`](pcb/gerbers) | | |
| 2 | Female header (J2, J3) | 1x18, 2.54 mm | | |
| 4 | 3-pole screw terminal (relays, current sensor) | 5.08 mm, Phoenix MKDS 1,5/3-5,08 or equal | | |
| 12 | 2-pole screw terminal (buttons, height buttons, sensors) | 5.08 mm, Phoenix MKDS 1,5/2-5,08 or equal | | |
| 5 | Resistor | 10 kΩ, 0805 | | |
| 4 | Resistor (LEDs) | 280 Ω, 0805 | | |
| 4 | LED (height indicators) | 0805 | | |

## Controller electronics

Off-board parts at the ramp. See the [connections table](pcb/README.md#connections) for what goes where.

| Qty | Part | Spec | Where we got it | Price |
|---|---|---|---|---|
| 1 | Heltec WiFi LoRa 32 (V3) | 915 MHz version (US / AU / NZ / BR) | | |
| 3 | Relay module (motor power, direction, pump) | **High-level triggered**, switches from 3.3 V; contacts rated for the motor / pump | | |
| 4 | Magnetic height sensor (4, 4.5, 5, 5.5 ft) | **Normally closed** |https://www.amazon.com/dp/B085XQLQ3N?th=1|$19.98|
| 1 | Aluminum extrusion | Slotted rail for the height sensors, long enough for all four ([height switches](height-switches/README.md)) | | |
| | Screws for the height sensors and rail | To suit the extrusion's slot | | |
| 1 | AC current sensor module | Analog output | | |
| 8 | Push button (UP, DOWN, MENU, BACK/WATER, 4 height buttons) | Momentary, weatherproof |https://www.amazon.com/dp/B0811QKG1R|$8.99|
| 1 | 5 V power supply for the controller | | | |
| 1 | Weatherproof enclosure | With a breather vent | | |
| 1 | Fuse or motor thermal cutout | Required ([Safety](../README.md#safety)) | | |
| 1 | Power kill switch | Required ([Safety](../README.md#safety)) | | |
| | Wire, cable glands, conformal coating | | | |

## Remotes

Per remote (up to 4).

| Qty | Part | Spec | Where we got it | Price |
|---|---|---|---|---|
| 1 | Heltec WiFi LoRa 32 (V3) | Same version as the ramp's | | |
| 8 | Push button (UP, DOWN, MENU, BACK/WATER, 4 height buttons) | Momentary |https://www.amazon.com/dp/B0811QKG1R|$8.99|
| 1 | Battery / power | | | |
| 1 | Case | | | |

## Lift and brackets

Bracket drawings and build notes: [brackets/README.md](brackets/README.md). Coupler: [coupler/README.md](coupler/README.md).

| Qty | Part | Spec | Where we got it | Price |
|---|---|---|---|---|
| 1 | AC gearmotor | 250 W induction gearmotor | | |
| 2 | Trailer jack | With a side mounting ear |https://www.myteeproducts.com/dual-speed-trailer-landing-gear-kit-with-external-gearbox.html?attId=135&attVal=82|$608.99|
| 1 | Motor-to-jack coupler | 3D printed ([coupler](coupler/README.md)) | | |
| | Steel plate for the mounting brackets | ASTM A36, 1/4 in | | |
| | Steel plate for the upper mounting brackets | ASTM A36, 1/2 in | | |
| | Tube for the hinge holders | 2 in OD x 1-1/4 in ID | | |
| 2+ | Split hardened bushing | 1 in ID x 1-1/4 in OD | [Bailey Hydraulics](https://www.baileyhydraulics.com/Split-Hardened-Bushings-1-I-D-1-1-4-O-D-_6/) | |
| 2 | Pivot pin | 1 in, with retainers (washer + cotter pin, or clevis pin) | | |

## Fasteners

Measure lengths on the ramp: they depend on the crossbeam flange and jack ear thicknesses.

| Qty | Part | Spec | Where we got it | Price |
|---|---|---|---|---|
| 16 | Bolt, washers, nut (upper mounting brackets to crossbeam) | 3/8 in | | |
| | Bolt, washers, nut (mounting brackets to jack ears) | 5/8 in | | |
