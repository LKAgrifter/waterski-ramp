# Waterski Ramp Controller

**A complete, open motorized waterski jump ramp: the software _and_ the hardware, documented so you can build
your own.** Everything we designed and built for our ramp is in this repo:

- **Software:** firmware for the **ramp controller**, which drives the lift motor, the water pump and the height
  sensors, and for the handheld **remotes**, which talk to it over LoRa radio. There's also a browser flasher, so
  you can program a board without installing anything.
- **Simulator:** try the ramp without building one. The
  **[ramp simulator](https://lkagrifter.github.io/waterski-ramp-sim/)** runs the real controller firmware in your
  browser with a 3D model of the ramp, and it can drive a real controller board over USB.
- **Hardware:** the controller circuit board (KiCad files and Gerbers ready to order), the steel jack brackets
  (fabrication drawings, CAD and FEA), the motor-to-jack coupler (3D-print files), and photos of the real build.

Both the controller and the remotes run on the off-the-shelf **Heltec WiFi LoRa 32 (V3)** board (ESP32-S3 +
SX1262 LoRa radio + 128x64 OLED). On the ramp, it plugs into the controller PCB below.

![The ramp controller PCB: the Heltec board plugs into the two headers; screw terminals for the relays, height sensors, buttons and current sensor](hardware/images/controller-pcb.jpg)

*The ramp controller PCB ([`hardware/pcb/`](hardware/README.md)). The Heltec board plugs into the two headers.
Screw terminals connect the motor, direction and pump relays, the four height sensors, the buttons and the
current sensor.*

**To build one:** order the PCB from the Gerbers and solder it, flash the Heltec boards from the
[browser flasher](https://lkagrifter.github.io/waterski-ramp/), make the jack brackets from the drawings in
[`hardware/brackets/`](hardware/brackets/README.md), and wire it up following [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md)
("Hardware facts the code depends on").

## The hardware

![The ramp's motor-side jack with the brackets, motor coupler and controller installed](hardware/brackets/photos/ramp-installed-overview.jpg)

The ramp's height is set by two trailer jacks under the deck. A gearmotor drives the jacks through a 3D-printed
coupler, and the controller in the clear box switches the motor, reads the height sensors on the jack and runs the water pump. The hardware
the team designed and built is documented under [`hardware/`](hardware/):

- **Jack brackets** ([`hardware/brackets/`](hardware/brackets/README.md)): the steel brackets that connect each
  jack to the deck. A welded mounting bracket bolts to the jack and carries a bushed pin sleeve, and four upper
  mounting brackets bolt to the deck crossbeam and hold the 1 in pivot pin. Fabrication drawings, STEP and SolidWorks
  files, build and install photos.
- **Bracket FEA** ([`hardware/fea/`](hardware/fea/README.md)): SOLIDWORKS Simulation stress studies of the
  brackets.
- **Motor-to-jack coupler** ([`hardware/coupler/`](hardware/coupler/README.md)): the 3D-printed floating link
  between the motor and the jack's input shaft. STL and STEP files, print and fit notes, and its analysis.
- **Controller PCB** ([`hardware/pcb/`](hardware/README.md)): the KiCad project, BOM and Gerbers for the ramp
  control board, plus its 3D model.

| Mounting bracket and upper mounting brackets, installed | Upper mounting brackets, before they were bolted on |
|---|---|
| ![Mounting bracket and upper mounting brackets on the jack](hardware/brackets/photos/installed-bracket-closeup.jpg) | ![Upper mounting brackets before they were bolted on](hardware/brackets/photos/upper-brackets-before-install.jpg) |

## What's in here

```
firmware/
  Ramp_Control/   Ramp controller sketch (open Ramp_Control.ino in the Arduino IDE)
  Ramp_Remote/    Remote sketch (open Ramp_Remote.ino in the Arduino IDE)
flasher/          Browser flasher page (published to GitHub Pages by the build)
hardware/         PCB, CAD, jack bracket drawings and FEA, motor coupler
docs/             USER_GUIDE.md (how to use it), DEVELOPMENT.md (how it works), ARDUINO_IDE_SETUP.md (step-by-step guide)
tests/host/       PC simulation tests (optional - see tests/host/README.md)
.github/          Automatic build: tests, compiles both sketches, publishes the flasher
```

Each sketch folder is a normal Arduino sketch: every `.ino` file in it opens as a tab and they're compiled
together. You never need anything outside the folder to build it.

## Just want to flash a board? Use the browser flasher

No software to install: open the **flasher page** in Chrome or Edge on a computer, plug in the board, click
*Install*: **https://lkagrifter.github.io/waterski-ramp/**

The page always has the latest firmware from this repo, built automatically. It never erases the board, so saved
settings and the board's Heltec radio license are kept.

## Changing the code: Arduino IDE

Full step-by-step guide with pictures: `docs/ARDUINO_IDE_SETUP.md`. The short version:

1. Install the [Arduino IDE](https://www.arduino.cc/en/software) (2.x).
2. **Add the Heltec boards:** File > Preferences > *Additional boards manager URLs*, add
   `https://resource.heltec.cn/download/package_heltec_esp32_index.json`
   then Tools > Board > Boards Manager, search **Heltec ESP32** and install it.
3. **Install the Heltec library:** Tools > Manage Libraries, search **Heltec ESP32 Dev-Boards** and install it.
   It provides `LoRaWan_APP.h` (radio) and `HT_SSD1306Wire.h` (screen). No other libraries are needed.
4. Tools > Board: **Heltec WiFi LoRa 32(V3)**. Pick the board's USB port under Tools > Port.
5. Open `firmware/Ramp_Control/Ramp_Control.ino` (ramp) or `firmware/Ramp_Remote/Ramp_Remote.ino` (remote)
   and click **Upload**.

Versions known to work: *(fill in: Arduino IDE x.y, Heltec ESP32 board package x.y.z, Heltec ESP32 Dev-Boards x.y.z)*

**Flash the ramp and the remotes from the same version of this repo.** They share a radio message format.

## Making another remote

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

The radio settings (frequency 915 MHz, SF8, 125 kHz, coding rate 4/6) must match on every unit. They're at the
top of both main sketches. 915 MHz is for North America; Europe uses 868 MHz.

## Using it (quick version)

Full instructions for the ramp controller and the remotes, with screenshots of every page: **[docs/USER_GUIDE.md](docs/USER_GUIDE.md)**.

Hold **MENU** to step through the pages: HOME, WATER, SET HEIGHT, MANUAL, DIAGNOSTICS, NETWORK.
HOME only shows status. Heights can only be set on the **SET HEIGHT** page, so a bumped button can't move the
ramp. See `docs/DEVELOPMENT.md` for the full behaviour, safety logic and settings.

## Safety

This controls a large motorized structure. The firmware has several layers of protection (calibration lockout,
per-step motor timeout, sensor fault detection, a manual dead-man on the remote), but **firmware is not a
substitute for hardware safety**: fit a fuse or motor
thermal cutout, and a way to kill power at the ramp.

## License

To be decided.
