# Hardware

Everything needed to build the ramp's height-adjustment system: the controller electronics and the mechanical
parts that connect the motor and jacks to the ramp.

![The ramp's motor-side jack with the brackets, coupler and controller installed](brackets/photos/ramp-installed-overview.jpg)

## How it fits together

```
Remote(s) ~~~ LoRa 915 MHz ~~~ Ramp controller (Heltec board on the controller PCB)
                                 |-- power + direction relays --> AC gearmotor --> coupler --> jack
                                 |-- pump relay --> water pump   (its NC contact is also in the motor feed)
                                 |-- 4 magnetic height switches on a rail beside the jack
                                 '-- buttons, height buttons, current sensor

jack --> mounting bracket --> 1 in pin --> upper mounting brackets --> deck crossbeam
```

## What's documented

| | Part | What you get |
|---|---|---|
| <img src="pcb/images/controller-pcb.png" width="220"> | **[Controller PCB](pcb/README.md)**<br>Carrier board for the Heltec | KiCad project, Gerbers ready to order, parts list, connection table, STEP |
| <img src="brackets/images/mounting-bracket.png" width="220"> | **[Jack brackets](brackets/README.md)**<br>Steel brackets from each jack to the deck | Fabrication drawings, STEP, SolidWorks, install steps, build photos, [FEA](brackets/fea/README.md) |
| <img src="coupler/images/section-aligned-vs-6deg.png" width="220"> | **[Motor coupler](coupler/README.md)**<br>3D-printed link from the motor to the jack | STL, STEP and Fusion files, print and fit notes, strength analysis |
| <img src="height-switches/photos/switches-on-extrusion.jpg" width="220"> | **[Height switches](height-switches/README.md)**<br>Magnetic switches that set the four heights | How they're mounted, and how to calibrate each height with a screwdriver |

## Other parts

Bought parts the design uses. Pick ratings to suit your motor and supply. The full shopping list, with where we got
each part, is the **[bill of materials](BOM.md)**.

| Part | Qty | Notes |
|---|---|---|
| Heltec WiFi LoRa 32 (V3) | 1 + 1 per remote | Ramp controller and each remote (up to 4 remotes) |
| Relay module, **high-level triggered** | 3 | Motor power, motor direction, water pump. Must switch off from a 3.3 V signal |
| Magnetic height sensor, **normally closed** | 4 | One per height: 4, 4.5, 5 and 5.5 ft ([mounting and calibration](height-switches/README.md)) |
| Aluminum extrusion, with screws to suit | 1 | The rail the height switches slide on |
| AC current sensor module, analog output | 1 | Motor current, on CUR/AUX1 |
| Push buttons | 8 | At the controller: UP, DOWN, MENU, BACK/WATER and the four height buttons |
| AC gearmotor | 1 | Ours is a 250 W induction gearmotor |
| Split hardened bushing, 1 in ID x 1-1/4 in OD | 2+ | In each hinge holder ([details](brackets/README.md#pin-and-bushing)) |
| Weatherproof enclosure | 1 | With a breather vent; conformal-coat the board |
| Fuse or motor thermal cutout, and a power kill switch | 1 each | Required: the firmware is not a substitute ([Safety](../README.md#safety)) |

## Folder layout

```
hardware/
  BOM.md      bill of materials: every part, with where we got it
  pcb/        controller PCB: KiCad project, gerbers/, 3d/ STEP, mount/
  brackets/   jack brackets: drawings/ (PDF), step/, cad/ (SolidWorks), model/ (source), photos/, fea/
  height-switches/  the four magnetic height switches: mounting, calibration, photos/
  coupler/    motor coupler: stl/, step/, cad/ (Fusion), analysis/
```

The firmware's pin assignments and wiring rules are in
[DEVELOPMENT.md: Hardware facts the code depends on](../docs/DEVELOPMENT.md#hardware-facts-the-code-depends-on).
