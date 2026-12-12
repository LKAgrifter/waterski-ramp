# Controller PCB

![Ramp controller PCB](images/controller-pcb.png)

A carrier board for the **Heltec WiFi LoRa 32 (V3)**. The Heltec plugs into the two headers and does all the work;
the board breaks its pins out to screw terminals for the relays, height sensors, buttons and current sensor, and
carries four height-indicator LEDs. Through-hole terminals and hand-solder 0805 parts: easy to assemble by hand.

| | |
|---|---|
| Size | 99 x 99 mm, 4 mounting holes |
| Stackup | 2 layers, 1.6 mm |
| Design | KiCad 10, stock libraries only |

## Order and assemble

1. **Order the board:** upload [`gerbers/Gerbers.zip`](gerbers/Gerbers.zip) to any PCB fab (JLCPCB, PCBWay,
   OSH Park...). Default settings: 2 layers, 1.6 mm, any solder mask color.
2. **Solder the parts** from the parts list below. SMD parts first, then the headers and terminal blocks.
3. **Set the two solder jumpers** (see below) to match your relay modules and current sensor.
4. **Plug in the Heltec** the right way round (its 5V pin at the **5V** mark on the silkscreen) and flash it with
   the [browser flasher](https://lkagrifter.github.io/waterski-ramp/).

## Parts

| Qty | Part | Footprint | Designators |
|---|---|---|---|
| 2 | 1x18 female header, 2.54 mm | PinSocket_1x18_P2.54mm_Vertical | J2, J3 |
| 4 | 3-pole screw terminal, 5.08 mm (Phoenix MKDS 1,5/3-5,08 or equal) | TerminalBlock_Phoenix_MKDS-1,5-3-5.08 | PWR_RLY1, DIR_RLY1, PUMP_RLY1, CUR/AUX1 |
| 12 | 2-pole screw terminal, 5.08 mm (Phoenix MKDS 1,5/2-5,08 or equal) | TerminalBlock_Phoenix_MKDS-1,5-2-5.08 | BTN_1-4, H_4-H_5.5, LMT_4-LMT_5.5 |
| 5 | 10 kΩ resistor, 0805 | R_0805 | 10k_1-10k_5 |
| 4 | 280 Ω resistor, 0805 | R_0805 | R280_1-R280_4 |
| 4 | LED, 0805 | LED_0805 | D1-D4 |

The KiCad BOM is [`Ramp Control PCB.csv`](Ramp%20Control%20PCB.csv). Off-board parts (relay modules, sensors,
buttons) and where we got everything are in the [bill of materials](../BOM.md).

## Connections

Every terminal, what it connects to and the Heltec pin it uses. Terminal pins are numbered from the triangle
(pin 1) on the silkscreen.

| Terminal | Connects to | Pins | GPIO |
|---|---|---|---|
| **PWR_RLY1** | Motor power relay module | 1 relay V+, 2 IN, 3 GND | 2 |
| **DIR_RLY1** | Motor direction relay module (energized = UP) | 1 relay V+, 2 IN, 3 GND | 3 |
| **PUMP_RLY1** | Water pump relay module | 1 relay V+, 2 IN, 3 GND | 1 |
| **CUR/AUX1** | AC current sensor module | 1 V+, 2 GND, 3 OUT | 4 |
| **LMT_4, LMT_4.5, LMT_5, LMT_5.5** | Magnetic height sensors (normally closed) | 1 GND, 2 signal | 34, 33, 47, 48 |
| **BTN_1-BTN_4** | UP, DOWN, MENU, BACK/WATER buttons | 1 GND, 2 signal | 7, 6, 38, 39 |
| **H_4, H_4.5, H_5, H_5.5** | Height-select buttons (10 k resistor ladder) | 1 ladder, 2 GND | 5 (analog) |

On-board LEDs D1-D4 show the height: D4 4 ft (GPIO 40), D1 4.5 ft (GPIO 19), D2 5 ft (GPIO 20), D3 5.5 ft (GPIO 26).

The relays must be **high-level triggered** modules, and the pump relay's NC contact goes in the motor supply as a
hardware interlock. These and the other wiring rules the firmware depends on are in
[DEVELOPMENT.md: Hardware facts the code depends on](../../docs/DEVELOPMENT.md#hardware-facts-the-code-depends-on).

## Solder jumpers

| Jumper | Sets | Bridge the center pad to |
|---|---|---|
| **MOTOR_RLY_V1** | Supply for all three relay terminals (V+) | **5V** or **3V3**, to suit your relay modules |
| **Curr_V1** | Supply for the current sensor (CUR/AUX1 pin 1) | **5V** or **3V3**, to suit the sensor |

Bridge one side only. Both jumpers are open as supplied.

## Files

```
pcb/
  Ramp Control PCB.kicad_pro   KiCad project: open this
  Ramp Control PCB.kicad_sch   schematic
  Ramp Control PCB.kicad_pcb   board layout
  Ramp Control PCB.csv         BOM
  gerbers/                     fab outputs; Gerbers.zip is the upload (exported 2026-11-12)
  3d/Ramp Control PCB.step     assembled board, for enclosure design
  mount/                       SolidWorks assembly of the board mount (its part files aren't in the repo yet)
  images/                      the render on this page
```

After changing the board, re-export the Gerbers from KiCad (File > Fabrication Outputs) into `gerbers/` and rebuild
`Gerbers.zip`.
