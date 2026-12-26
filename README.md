# Waterski Ramp Controller

[![Firmware build](https://github.com/LKAgrifter/waterski-ramp/actions/workflows/firmware.yml/badge.svg)](https://github.com/LKAgrifter/waterski-ramp/actions/workflows/firmware.yml)

**An open-source motorized waterski jump ramp: the software _and_ the hardware, documented so you can build your
own. Pair our control system with your hardware, or build brackets using our plans!** Pick a height from the ramp or from a handheld remote out on the boat, and the ramp drives itself there.

**[Flash the firmware](https://lkagrifter.github.io/waterski-ramp/)** ·
**[Try the simulator](https://lkagrifter.github.io/waterski-ramp-sim/)** ·
**[User guide](docs/USER_GUIDE.md)** ·
**[Hardware](hardware/README.md)**

<p align="center">
  <img src="hardware/brackets/photos/ramp-installed-overview.jpg" width="49%" alt="The ramp's jack, brackets, coupler and controller installed">
  <img src="hardware/pcb/images/controller-pcb.png" width="44%" alt="The ramp controller PCB">
</p>

## Why We Built It

The lake used by The Ohio State Waterski Team had a ramp that was equipped with a bottle jack + two pinned supports which allowed manual height changes.
This system worked, but took forever, resulting in the height staying at 5ft. This the project was born with the 
goal of enabling rapid height changes to give new jumpers an opportunity to learn at a lower ramp height. 

## What's in this project

| Part | What you get |
|---|---|
| **Firmware** | Arduino sketches for the **ramp controller** (lift motor, water pump, height sensors) and up to 4 **remotes**, talking over LoRa radio. Both run on the off-the-shelf Heltec WiFi LoRa 32 (V3). |
| **Browser flasher** | [Program a board](https://lkagrifter.github.io/waterski-ramp/) from Chrome or Edge: nothing to install, always the latest build. |
| **Simulator** | The [ramp simulator](https://lkagrifter.github.io/waterski-ramp-sim/) runs the real controller firmware in your browser with a 3D model of the ramp, and can drive a real board over USB. |
| **[Controller PCB](hardware/pcb/README.md)** | KiCad project, Gerbers ready to order, parts list and a connection table for every terminal. |
| **[Jack brackets](hardware/brackets/README.md)** | Fabrication drawings, STEP and SolidWorks files, install steps, build photos and FEA. |
| **[Height switches](hardware/height-switches/README.md)** | Four magnetic switches on an aluminum extrusion. Slide one with a screwdriver to calibrate its height: no software change. |
| **[Motor coupler](hardware/coupler/README.md)** | The 3D-printed link from the motor to the jack: print files and analysis. |
| **[Capstone](capstone/README.md)** | Our OSU senior capstone poster: test results, FEA and radio range. |

## Build your own

1. **Controller board.** Order the PCB from [`Gerbers.zip`](hardware/pcb/gerbers/Gerbers.zip), solder the parts and
   set its two jumpers: [PCB guide](hardware/pcb/README.md).
2. **Firmware.** Flash the ramp controller and each remote with the
   [browser flasher](https://lkagrifter.github.io/waterski-ramp/), then give each remote its own ID
   ([Adding a remote](#adding-a-remote)). The flasher never erases the board, so saved settings and the Heltec
   radio license survive a reflash.
3. **Mechanical.** Make the jack brackets from the [drawings](hardware/brackets/README.md#fabrication) and print
   the [coupler](hardware/coupler/README.md).
4. **Wire and install.** Connect the relays, sensors and buttons using the PCB's
   [connection table](hardware/pcb/README.md#connections) and the
   [wiring rules](docs/DEVELOPMENT.md#hardware-facts-the-code-depends-on), and fit the brackets
   ([install steps](hardware/brackets/README.md#install)). Bought parts: [hardware overview](hardware/README.md#other-parts).
5. **First run.** The ramp starts in CAL REQUIRED: on its MANUAL page, drive it with the ramp's own buttons until it
   reaches a height sensor. Then measure each height and
   [set its switch with a screwdriver](hardware/height-switches/README.md#calibrating-a-height).
   Read [Safety](#safety) before using it with skiers.

## Using it

Hold **MENU** to step through the pages: HOME, WATER, SET HEIGHT, MANUAL, DIAGNOSTICS, NETWORK. HOME only shows
status, and heights can only be set on **SET HEIGHT**, so a bumped button can't move the ramp. Full instructions
with screenshots of every page: **[User guide](docs/USER_GUIDE.md)**.

## Adding a remote

Up to **4 remotes** can talk to one ramp.

1. Build the remote hardware (same board and buttons as the existing remote).
2. Flash it with the browser flasher (or the Arduino IDE). Every remote uses the same firmware.
3. On the new remote, hold MENU to reach the **NETWORK** page, then **hold UP + DOWN together for 2 seconds** to change its ID
   (1 -> 2 -> 3 -> 4). Pick one no other remote uses. It's saved, and kept when you reflash.
4. It shows up on the ramp's NETWORK page.
5. Pick its **water mode**: on the WATER page, **hold UP + DOWN together for 2 seconds** to switch (the page title
   shows WATER (BOAT) or WATER (TIMER)). Also saved and kept when you reflash.
   - **BOAT** (default): for a remote that stays switched on while it's in use. BACK toggles the water; it stays
     on only while this remote is on and in range, and stops within an hour after that.
   - **TIMER**: for a remote that sleeps between presses (e.g. a solar shore remote). BACK sets a timer the same
     way as at the ramp: each tap adds 1 hour (up to 12), the tap after 12 h turns it off, hold BACK 1 s = off.

The **radio region and channel** are picked in the web flasher (default US/Canada, 915.0 MHz; Australia, New Zealand
and Brazil also supported) and must match on every board: see the [user guide](docs/USER_GUIDE.md#setup-and-maintenance).
Europe and the UK aren't supported yet.

## Changing the code

Longer guide (draft): [docs/ARDUINO_IDE_SETUP.md](docs/ARDUINO_IDE_SETUP.md). The short version:

1. Install the [Arduino IDE](https://www.arduino.cc/en/software) (2.x).
2. **Add the Heltec boards:** File > Preferences > *Additional boards manager URLs*, add
   `https://resource.heltec.cn/download/package_heltec_esp32_index.json`
   then Tools > Board > Boards Manager, search **Heltec ESP32** and install it.
3. **Install the Heltec library:** Tools > Manage Libraries, search **Heltec ESP32 Dev-Boards** and install it.
   It provides `LoRaWan_APP.h` (radio) and `HT_SSD1306Wire.h` (screen). No other libraries are needed.
4. Tools > Board: **Heltec WiFi LoRa 32(V3)**. Pick the board's USB port under Tools > Port.
5. Open `firmware/Ramp_Control/Ramp_Control.ino` (ramp) or `firmware/Ramp_Remote/Ramp_Remote.ino` (remote)
   and click **Upload**.

The automatic build uses the latest Heltec board package and library. If a new release breaks the build, pin the
versions (`CORE_VERSION`, `LIBRARY_VERSION`) in [`.github/workflows/firmware.yml`](.github/workflows/firmware.yml).

**Flash the ramp and the remotes from the same version of this repo.** They share a radio message format.

How the firmware works, its safety logic and every setting: [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Repository layout

```
firmware/
  Ramp_Control/   ramp controller sketch (open Ramp_Control.ino in the Arduino IDE)
  Ramp_Remote/    remote sketch (open Ramp_Remote.ino)
flasher/          browser flasher page (published to GitHub Pages by the build)
hardware/         pcb/, brackets/ (with fea/), height-switches/, coupler/: see hardware/README.md
docs/             USER_GUIDE.md, DEVELOPMENT.md, ARDUINO_IDE_SETUP.md
capstone/         class deliverables: the final poster (PDF, PowerPoint)
tests/host/       PC tests of the firmware logic (see tests/host/README.md)
.github/          automatic build: runs the tests, compiles both sketches, publishes the flasher
```

Each sketch folder is a normal Arduino sketch: every `.ino` file in it opens as a tab and they're compiled together.

## Safety

This controls a large motorized structure. The firmware has several layers of protection (calibration lockout,
per-step motor timeout, sensor fault detection, a manual dead-man on the remote), but **firmware is not a
substitute for hardware safety**: fit a fuse or motor thermal cutout, and a way to kill power at the ramp.

## License

To be decided. Third-party code in the firmware builds is credited in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
