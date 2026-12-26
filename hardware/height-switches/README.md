# Height switches

Four magnetic switches tell the ramp controller when the ramp is at 4.0, 4.5, 5.0 or 5.5 ft. They're screwed to an
aluminum extrusion beside the jack, and **where each switch sits on the extrusion is what sets that height**. To
calibrate a height, loosen its switch with a screwdriver and slide it. Nothing changes in the software.

| Switches on the extrusion | The extrusion on the jack |
|---|---|
| ![Black magnetic switches with slotted mounting holes, screwed along an aluminum extrusion beside the jack](photos/switches-on-extrusion.jpg) | ![The extrusion running up the motor-side jack, held by a bracket at the jack's foot](photos/extrusion-on-jack.jpg) |

**Contents:** [How it works](#how-it-works) · [Why it's mechanical](#why-its-mechanical) ·
[Calibrating a height](#calibrating-a-height) · [Troubleshooting](#troubleshooting)

## How it works

```
      moving tube (goes up with the deck)
          |
          |      extrusion (fixed to the jack's foot)
          |        |
          |        |=[5.5 ft switch]
          |        |
          |        |=[5.0 ft switch]
          |        |
      [magnet] ->  |=[4.5 ft switch]    magnet beside a switch = ramp at that height
          |        |
          |        |=[4.0 ft switch]
          |        |
     jack foot ----+
```

- **The extrusion stays still.** A bracket holds its lower end to the foot of the motor-side jack, and it runs up
  alongside the jack.
- **The magnet moves.** It's on the jack's outer tube, which rises and falls with the deck, so it passes each switch
  in turn.
- **The switches are adjustable.** Each one is held by screws and can slide along the extrusion when they're loose.
  Each height has its own switch, so you can move one without changing the other three.
- **The switches are normally closed.** A switch opens when the magnet is beside it. The controller reads that as "at
  this height", and it reads a broken wire the same way, which it catches as a fault when two switches read on at once.

Each switch goes to its own terminal on the controller PCB (LMT_4, LMT_4.5, LMT_5 and LMT_5.5):
[connection table](../pcb/README.md#connections).

## Why it's mechanical

The firmware doesn't measure height. It runs the motor until the chosen switch reads on, so "5.0 ft" in the code is
only the name of a switch. That has some advantages:

- Anyone with a screwdriver and a tape measure can correct a height at the ramp. No laptop, no reflashing.
- The calibration can't be lost in a power cut, a firmware update or a controller swap.
- The ramp and every remote always agree, because there's no height offset stored in any of them.

The CAL REQUIRED message is something else. It means the ramp doesn't know which height it's at, and driving it to any
switch clears it ([user guide](../../docs/USER_GUIDE.md#calibration-and-faults)). It doesn't move the heights.

## Calibrating a height

Do this when you first install the switches, before a tournament, and after any work on the jack, brackets, extrusion
or magnet. You need a screwdriver, a tape measure and a pencil or marker.

> **Keep clear of the ramp while it moves, and switch off its power before you reach in to a switch.** A remote can
> start the motor at any time while the power is on.

1. **Put the ramp in the water as it will be used,** level and with nobody standing on it. Ramp height is measured
   from the water, so a measurement on land doesn't count.
2. **Send the ramp to the height** from the SET HEIGHT page and let it stop by itself. Don't use the MANUAL page to
   get there: it stops at a slightly different point. Coming down to 4.5 or 5.0 ft, the ramp goes past the
   height, pauses about a second and comes back up, so wait until it has finished.
3. **Measure** straight up from the water to the top of the takeoff edge. Write down how far off it is.
4. **Move the ramp to a neighboring height** from the SET HEIGHT page, then **switch off the ramp's power.** Moving
   it away first matters: the controller won't drive back to a height it thinks it's already at.
5. **Mark** where the switch sits on the extrusion, then loosen its screws just enough for it to slide.
6. **Slide the switch by the amount the height was off.** Ramp too low: slide the switch **up**. Ramp too high: slide
   it **down**. Keep it facing the magnet, at the same distance from it as before.
7. **Tighten the screws,** and check that the switch can't slip and its wires are clear of the moving tube.
8. **Switch the power on, send the ramp to the height again and measure.** Repeat until it's right. The deck may not
   move exactly as far as the switch did, so expect a second small adjustment.

Do the same for each height. You can come to a height from above or below: the ramp always finishes a move to 4.5 or
5.0 ft going up, so it stops in the same spot either way. It doesn't do this at 4.0 ft, because
going too low could crash the jack.

> **Take care with the 4.0 ft switch.** It's also what stops the ramp at the bottom. Before sliding it down, check that
> the jack still has room to travel lower, and stand by to cut the power on the first move to it.

### Tournament heights

The names on the buttons are nominal. Set each switch to the exact height your event requires, and have the event's
officials confirm it. The rules also cover the ramp's ratio (height at the takeoff edge divided by the length out of
the water), so check that too. Which ratio and maximum height apply depends on the division: see Rule 9.16.C in the
[AWSA rule book](https://assets.contentstack.io/v3/assets/blteb7d012fc7ebef7f/blta31a03e702b63637/AWSARuleBook.pdf),
and use the current edition.

### The one related software setting

A switch turns on at the edge of the magnet's range, so after reaching the switch the ramp runs on for 2 seconds (about
4.5 mm) to stop nearer the middle. This time is `STOP_OVERRUN_MS`. If DIAGNOSTICS shows "Last stop: OFF sw!", it's too
long for the magnet: see "Stop overrun" in
[DEVELOPMENT.md](../../docs/DEVELOPMENT.md#behaviour-and-safety-rules-decisions-made-on-purpose). Set it before
fine-tuning the switches, because it shifts where the ramp stops. It isn't a way to calibrate heights: it applies to
all four.

## Troubleshooting

| What you see | Likely cause |
|---|---|
| One height is off, the others are right | That switch has slipped or needs adjusting |
| All four are off by about the same amount | The magnet or the extrusion has moved. Fix that instead of moving four switches |
| All four have changed and nothing has moved on the jack | The ramp is floating differently: check for extra weight or water in the floats |
| SENSOR FAULT | Two switches read on at once (loose wire, or switches too close together), the ramp passed a switch without seeing it (switch too far from the magnet), or a switch stayed on while the ramp drove away from it. DIAGNOSTICS lists which |
| MOTOR TIMEOUT | The ramp didn't reach the next switch within 100 seconds: a jam, a dead switch, or a switch too far from the magnet |

What each message means and how to clear it: [user guide](../../docs/USER_GUIDE.md#calibration-and-faults).
