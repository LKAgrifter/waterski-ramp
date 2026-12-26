# Development notes

How the firmware works, the hardware facts it depends on, and why things are the way they are.
Read this before changing behaviour. Settings are named constants near the top of the main sketches.

## System overview

- **Ramp controller** (`firmware/Ramp_Control`): drives the lift motor through a power relay and a direction
  relay, switches the ramp's water pump, reads four magnetic height sensors (4.0 / 4.5 / 5.0 / 5.5 ft), has its own
  buttons and OLED menu, and is the single source of truth for everything.
- **Remotes** (`firmware/Ramp_Remote`, up to 4): same board, buttons and menu layout. A remote never decides
  anything: it sends requests and shows what the ramp reports.
- **Radio:** LoRa point-to-multipoint, CR 4/6. Region and channel are saved settings; default US/CA 915.0 MHz,
  SF10, 500 kHz, 22 dBm (see [Radio regions](#radio-regions)).

### Radio regions

`RADIO_REGIONS` (main tab of both sketches) lists each region's channels and LoRa settings; the web flasher has the
same table (`REGIONS` in `flasher/bind.js`, same order: keep them in step). The region and channel are picked only in
the web flasher and written into the bind block (`"WSRBIND2"`, see `Radio_Security.ino`); there is deliberately no
menu for them. At start-up `loadRadioSettings()` (`Radio_Region.ino`, identical in both sketches) reads them
**before** `Radio.Init`, so the radio never starts on other settings. No block, an older `"WSRBIND1"` block or bad
values give US/CA 915.0 MHz. Every unit must match. The settings are chosen to be legal for licence-exempt, personal
use (home-built, not sold) in each region:

| Region | Band rules | Channels | Settings |
|---|---|---|---|
| US/CA | FCC 15.247 / ISED RSS-247: a fixed channel must be a digitally modulated (DTS) transmitter: 6 dB bandwidth >= 500 kHz, <= 30 dBm, <= 8 dBm per 3 kHz | 902.5-927.5 MHz (default 915.0) | SF10, 500 kHz, 22 dBm |
| AU/NZ/BR | AU LIPD class licence: 915-928 MHz, 1 W EIRP, <= 25 mW per 3 kHz. NZ SRD GURL: 915-928 MHz, 1 W EIRP, strict limit below 915 MHz. Brazil: 915-928 MHz, 500 kHz minimum for new certifications since Oct 2026 | 920.0-927.0 MHz (default 923.0) | SF10, 500 kHz, 22 dBm |

- Why 500 kHz for a fixed channel in the US: at 125 or 250 kHz it would have to hop (at least 50 channels for
  125 kHz) or drop to Part 15.249's power (about -1 dBm). SF10 at 500 kHz has the same 2.048 ms symbol time as SF8
  at 125 kHz and about 1 dB less link budget (sensitivity roughly -126 vs -127 dBm), with shorter packets.
- 22 dBm (the SX1262's maximum) over ~500 kHz is about 0 dBm per 3 kHz. Antenna gain up to 6 dBi keeps every region
  within its limits.
- The link's timing (4 Hz telemetry plus a command in each gap) only fits SF10/500 kHz or SF8/125 kHz.
- **Not supported yet:** EU/UK (869.4-869.65 MHz at 500 mW ERP is the useful sub-band, but its 10% on-air limit per
  hour needs a low-duty link: the ramp now transmits ~36% of the time), Japan (certified radios required, 13 dBm,
  listen-before-talk), India (200 kHz maximum bandwidth). EU and India also need the 868 MHz board.
- Changing a region's band, bandwidth, spreading factor or power changes compliance: check this section first.
- Home-built units for your own use are licence-exempt if they meet these limits (US: 47 CFR 15.23, up to 5 units).
  Selling units needs radio certification in each country (US: FCC equipment authorization).

### Radio protocol (`LORA_Coms_Ramp.ino` / `LORA_Coms_Remote.ino`)

| Packet | On the air | Direction | When |
|---|---|---|---|
| `TelemetryPacket` | 18 bytes, sender `0xA1` | ramp -> all remotes | every 250 ms (4 Hz), plus an immediate reply to each command |
| `CommandPacket` | 14 bytes, sender `0xB1`-`0xB4` (= `0xB0` + remote ID) | remote -> ramp | on a button action, keep-alives, and every ~150 ms while a manual button is held |

- **Every packet is encrypted and signed** (`Radio_Security.ino`, an identical tab in both sketches): ChaCha20-Poly1305
  (RFC 8439) with the tag cut to 4 bytes, key = SHA-256(`"waterski-ramp/bind/v1:"` + bind phrase). On the air:
  `[sender 1][frame counter 4][encrypted payload][tag 4]`. The structs are only the in-memory form: telemetry is
  packed into 9 bytes, a command into 5 (layout at the top of `LORA_Coms_*.ino`; `packetId`, `remoteId` and
  `txCounter` come from the sender byte and frame counter instead). Airtime at SF10/500 kHz: telemetry ~91 ms, a command ~78 ms, so a command fits in the ~159 ms
  quiet gap after a telemetry packet. (At the old SF8/125 kHz they were ~103 ms and ~91 ms.)
- **Frame counters never repeat** (so no nonce is reused): each unit counts its packets, and reserves blocks of 4096
  in Preferences (`RadioFcnt`), so a reboot starts at the next unused block.
- **No replays:** a receiver only takes a frame counter higher than the last one from that sender (forgotten after
  the sender has been silent 10 s on the ramp / the link has dropped on a remote, so an erased-and-reflashed unit is
  heard again). A remote command is also signed with the frame counter of the last telemetry it heard (not sent);
  the ramp tries its last 16 (`COMMAND_ECHO_WINDOW`, ~4 s). A command recorded earlier matches none of them, even
  after the ramp reboots.
- **Bind phrase sources**, first found wins: `bind_phrase.h` in the sketch folder (`#define BIND_PHRASE "..."`,
  gitignored - never commit a phrase, the repo is public); the block the web flasher writes in the last 4 KB of the
  app partition (`"WSRBIND2"`, length, phrase, remote ID, water mode, radio region, radio channel, random flash
  number, CRC-32; older `"WSRBIND1"` blocks lack the two radio bytes; `flasher/bind.js`
  builds it and adds it to the ESP Web Tools manifest as an extra part); otherwise unbound (the phrase `""`, a public key: works between unbound boards, but
  isn't secure). The NETWORK pages show `Bind:` and a 4-character code (first 2 bytes of SHA-256(key)), plus
  "Bad key" (wrong key or stale echo), "Replayed" and "Old firmware heard" (unencrypted 8 / 19-byte packets).
- **Remote ID and type from the flasher:** the remote card in the flasher picks the ID (1-4) and type (Boat = BOAT
  water mode, Shore = TIMER). `applyFlashedSettings()` (remote main tab) saves them to Preferences on the first boot
  after that flash (it remembers the flash number in `FlashCfgId`), so the NETWORK / WATER pages can still change
  them afterwards. The ramp's block carries none (ID 0, mode 0xFF).
- Tests: `tests/host/tests/radio_security.cpp` checks the crypto against the RFC 8439 vector and Python
  `cryptography` (vectors in `radio_vectors.h`, made by `tests/host/tools/gen_radio_vectors.py`), and the refusals.
  Other tests send and read packets through `tests/host/tests/radio_test.h`.

- Telemetry carries heights (as indexes 0-3), water state and minutes left, motor state, faults, the limit-switch
  mask and an ACK (`ackRemoteId`, `ackSeq`, `ackResult`) answering the last command.
- Commands carry a sequence number (`seq`, 0 = nothing to ACK). The ramp ignores repeats of a seq it has already
  handled, so remotes can resend until they see the ACK.
- `waterCommand`: -1 ignore, 0 off, 1 on (BOAT remote: 1 h timer kept alive), 2 keep-alive (heartbeats from a BOAT
  remote while the water is on; only refreshes water a BOAT remote started), 3 timer tap (TIMER remote: +1 h,
  exactly like a tap on the ramp's Water page). A ramp without TIMER support just ignores 3.
- **Remote manual drive can be switched off** with `ALLOW_REMOTE_MANUAL` (ramp main tab, default true). False = the
  ramp refuses every remote manual request and sets `FLAG_REMOTE_MANUAL_OFF` (0x10) in the telemetry `flags`; the
  remotes' MANUAL page then says "Manual: at the ramp only". Only the ramp needs reflashing. Remote manual is
  also refused while CAL REQUIRED and while the sensor bypass is on.
- **One remote at a time** (`ONE_REMOTE_AT_A_TIME`, ramp main tab, default true): the remote whose height pick or
  manual drive the ramp accepts becomes `controlOwner` until the ramp is idle (motor stopped, no direction change
  pending, not in manual) plus `REMOTE_CONTROL_HOLD_MS` (5 s). Other remotes' height / manual commands get
  `ACK_BUSY` (3); water and bypass commands are unaffected. The owner goes out in telemetry `flags` bits 5-7
  (`FLAG_OWNER_SHIFT`), so remotes can say "Remote N has control". A height pick or manual drive at the ramp's own
  buttons clears the owner (`releaseRemoteControl`). `Control_Source` can't be used for this: auto moves call
  `requestMotorUp/Down()` with the default `SOURCE_LOCAL`. Test: `tests/host/tests/one_remote.cpp`.
- **Manual drive from a remote is level-triggered:** `remoteControlMode` (1 = up, 2 = down) must be repeated in
  every packet. If the ramp hears nothing for `REMOTE_MANUAL_TIMEOUT_MS` (1 s) it stops (dead-man). Releasing the
  button sends `MANUAL_STOP_REPEATS` "stop" packets so it normally stops within one packet.
- `txCounter` on both sides lets each end measure packet loss (NETWORK page).
- **Packet layouts must match on all units.** Change both sketches together and reflash everything.

## Hardware facts the code depends on

| Item | Detail |
|---|---|
| Board | Heltec WiFi LoRa 32 V3 (ESP32-S3, SX1262, 128x64 SSD1306 OLED) |
| Relays (ramp) | **High-level triggered** (HIGH = on). Power relay GPIO 2, direction relay GPIO 3, pump relay GPIO 1. Low-level boards powered at 5 V don't switch off from a 3.3 V pin - that's why. One setting: `RELAY_ON` / `RELAY_OFF`; every write goes through `setRelay()`. |
| Direction relay | Energized = UP, released = DOWN. |
| Pump relay | Its NC contact is wired into the motor supply, so the motor can only run while the pump relay is off (hardware interlock and a "ramp is moving" indicator). |
| Height sensors (ramp) | Magnetic, **normally closed**, wired pin-to-GND with INPUT_PULLUP: HIGH = at that height. GPIO 34 (4 ft), 33 (4.5), 47 (5), 48 (5.5). Setting: `LIMIT_ACTIVE_LEVEL`. A broken wire reads as "triggered" (caught as a sensor fault when two read on). |
| Buttons (both units) | UP GPIO 7, DOWN GPIO 6, MENU/ENTER GPIO 38, BACK/WATER GPIO 39 (INPUT_PULLUP). |
| Height buttons | Resistor ladder (10 k) on GPIO 5. Measured ADC: none ~3200, 4.0 ft ~2980, 4.5 ~2610, 5.0 ~1960, 5.5 ~0. Thresholds halfway between, 4-sample average. |
| Ramp LEDs | GPIO 40 = 4 ft (blue), 19 = 4.5 ft (green), 20 = 5 ft (yellow), 26 = 5.5 ft (red). |
| Water LED (both units) | GPIO 35, the board's white LED: on = water on, 1 s slow blink = paused while moving, off = off. Remote: from telemetry, off without a link. `WATER_LED_ENABLED` turns it off. Test: `water_led.cpp`. |
| Current sense | GPIO 4 (AC current sensor), ramp only. |
| Motor | ~135 rpm x 1 mm/rev = ~2.25 mm/s. A 0.5 ft step (152 mm) is ~68 s if jack travel equals height change. 4 -> 5.5 ft is ~3.4 min. |

## Behaviour and safety rules (decisions made on purpose)

**Menus (both units, identical):** hold MENU (0.5 s) to step HOME -> WATER -> SET HEIGHT -> MANUAL ->
DIAGNOSTICS -> NETWORK -> HOME. The screen times out after 1 minute without a button press (kept on while the ramp is moving; on a remote, while
it reports moving over a live link) and always returns to HOME.
- HOME shows status only. A stray height press there shows "Set height: page 3"; a BACK/WATER press shows
  "Water: page 2".
- **Height buttons only work on SET HEIGHT** (glovebox protection on the remote).
- UP/DOWN motor buttons only work on MANUAL. A press must *start* on that page (armed buttons).
- Hidden GAMES page: hold UP + DOWN together 2 s on HOME (page 1 only). `Games.ino` is the same file in both sketches.
  High scores are saved in Preferences (`GmHi1`-`GmHi5`, written only on a new best); bump `GM_SCORES_VERSION` in
  `Games.ino` when a game's scoring changes, to clear them.
- Heights show **blank** when unknown (never located, CAL REQUIRED, or no ramp link on a remote).
- **Remote ID** (1-4, must be unique per ramp) is a saved setting on each remote: NETWORK page, hold UP + DOWN
  together 2 s to step it. Stored in flash (`Preferences` key `RemoteId`), so one firmware file serves every remote and
  reflashing keeps it (the web flasher never erases).
- **Water mode** is also a saved setting on each remote (`Preferences` key `WaterMode`): WATER page, hold UP + DOWN
  together 2 s to switch; the page title shows it.
  - **BOAT** (default, the original behaviour): BACK toggles. "On" is a 1 h timer that the remote's heartbeats keep
    refreshing, so the water stops within an hour of the remote being switched off or going out of range. For the
    remote that's always powered while its boat is in use.
  - **TIMER**: BACK works like the ramp's own Water page: tap = +1 h (1..12 h), the tap after 12 h = off, hold 1 s =
    off. It sends no keep-alives, so the water runs for the time set even if the remote sleeps or goes away. For
    a shore remote on solar + battery that sleeps between presses. Each tap is its own command (applied once per
    seq); taps made while one is in flight are queued, and dropped if the ramp stops answering.
  - On the ramp, timer water (from the ramp or a TIMER remote) is a fixed timer that BOAT keep-alives never
    stretch. The ramp's Water page shows who set it ("Timer by: REMOTE n").

**Heights are set in hardware:** 4.0 / 4.5 / 5.0 / 5.5 in the code are only names for the four switches. The real height
is wherever each switch is screwed to its aluminum extrusion, so calibrate a height by sliding its switch, not in code:
[height switches](../hardware/height-switches/README.md).

**Position knowledge:** the ramp only *knows* its height while sitting on a sensor. `Ramp_Height` updates only
when a sensor triggers. `Pos_Side` (-1/0/+1) records which side of that sensor the ramp moved to, so picking the
height it just left drives back to it.

**Startup / calibration (`diag.powerLoss`, shown as CAL REQUIRED):**
- No sensor active at power-up -> CAL REQUIRED. The ramp may have been moved while off; the saved height is not
  trusted. Also on a power cut mid-move and on first boot after flashing.
- While CAL REQUIRED, automatic moves and everything from remotes (height picks and manual drive, even with the
  bypass on) are locked out; a remote's MANUAL page shows "CAL: drive at the ramp". Manual drive with the ramp's own
  buttons still works; the first sensor reached clears it.
- Two sensors active at once -> height sensor fault, automatic moves stop.

**Motor sequencing (`Motor_and_Failsafes_Ramp.ino`):**
- Start: pump relay off and direction relay set, wait `Relay_Settle_Delay` (100 ms), then power relay on.
- Stop: power relay off, direction relay released `DIR_RELAY_DROP_MS` (100 ms) later. The direction relay is only
  energized while driving up, so it never sits drawing power.
- Reversal: the motor must have been stopped `Change_Delay` (1 s), counted from when it stopped. Power is never
  applied while a direction change is pending. **The direction relay must never switch under load** (an early
  wiring mix-up did exactly that and damaged one).
- Water: if the water is on, the pump relay drops out before motor power and comes back on
  `WATER_RESUME_DELAY_MS` (1 s) after the motor last ran (also held off through reversals and jogging).

**Stops and timeouts:**
- **Stop overrun:** an automatic move keeps going `STOP_OVERRUN_MS` past the target sensor's first trigger, so it
  parks near the middle of the magnet's range (and still reads after a power cycle). Only after a picked height
  is reached - manual release, remote stop, dead-man and faults stop immediately. Calibrate with Diagnostics:
  "Zone" = time a sensor stays on when driven straight through; set the overrun to about half. "Last stop: OFF sw!"
  means it's too long.
- **4.5 and 5 ft are always approached from below:** a move that comes *down* to 4.5 or 5 ft drives on through the
  sensor until it reads off, reverses (normal 1 s reversal delay), comes back up to it and does the normal stop overrun.
  So it parks in the same spot whichever way it came. **Never at 4 ft**: going past the bottom sensor could crash the
  jack. 4 ft is only reached going down and 5.5 ft only going up, so those are consistent anyway. A sensor that still
  reads on after `UNDERSHOOT_MAX_MS` (20 s, ~45 mm) is stuck or has a broken wire: SENSOR FAULT, motor stopped.
  Changing the pick or driving manually cancels it. In the usage counters such a move is two cycles (one down, one up).
  Test: `motion_undershoot.cpp`.
- **Height picks at the ramp beat remote picks** until the ramp arrives (`localOverrideActive`), including through a
  direction reversal: remote height picks get `ACK_LOCKED`. A fault or manual drive ends it, and a remote's manual drive
  still takes over on purpose. Test: `local_priority.cpp`.
- **Per-step motor timeout** `MOTOR_STEP_TIMEOUT_MS` (100 s): restarts at every sensor reached. Diagnostics shows
  the measured "Step" time; set ~1.5x the slowest step.
- **Motor usage counters** (`MotorUsage motorUse`, bottom of the ramp's Diagnostics list): cycles (= motor runs,
  split height / manual and up / down), run time, height travelled and the average timed step. Saved in Preferences
  (`Use*` keys): cycles and the split when the motor starts, the rest when it stops (`motorUsageStart/Stop`,
  `motorUsageArrived/Step` from `updateHeight`). Test: `tests/host/tests/motor_usage.cpp`.
- **Missed-sensor stop:** an automatic move that reaches a sensor *beyond* its target stops and flags the target
  sensor (a dead sensor would otherwise make it bounce between neighbours).
- Manual drive soft limits use the end sensors directly (`limits[0]` / `limits[3]` active).

**Testing bypass:** `ALLOW_HEIGHT_SAFETY_BYPASS` (master switch, false for real use) lets you hold UP + DOWN together 2 s on the
MANUAL page to ignore the height sensors for manual-only testing. Automatic moves are disabled while it's on; the
motor timeout still applies. It is off after every reboot. **Ramp only:** the remotes have no bypass control
(remote `ALLOW_HEIGHT_SAFETY_BYPASS = false`) and the ramp ignores bypass requests over the radio
(`ALLOW_BYPASS_FROM_REMOTE = false`), so a remote with other firmware can't switch it either. While it is on the
ramp refuses manual drive from remotes too (their MANUAL page shows "BYPASS: ramp btns only"): with the end limits
and sensor faults ignored, only someone standing at the ramp drives it.

**Ladder calibration mode:** `LADDER_CALIBRATION_MODE = true` shows the raw reading on HOME (and Serial at 115200)
and disables height selection. Set back to false afterwards.

**Simulation mode** (ramp only) turns the ramp board into the heart of the PC simulator (separate `waterski-ramp-sim`
repo). The normal firmware switches to it when the simulator page asks: at start-up, straight after `Serial.begin()`
(before the settings are loaded or a sensor or relay is used), the board sends `@SIM?` over USB and listens for
400 ms (`SIM_ASK_MS`). If the page answers `@SIM ON`, the board stays in simulation mode until its next reset or power
cut (`simActive`); otherwise it starts normally, so with nothing connected the only cost is that 0.4 s. A board
already running answers the page's `@HELLO?` with `@NORMAL`, and the page resets it through the USB chip so it asks.
`SIM_MODE = true` (main tab) makes a build that is always in simulation mode: the simulator's emulator uses one; never
put it on the real ramp. In simulation mode the four height sensors are read from USB serial instead of their pins,
and relay changes are reported over USB **instead of switching the relays** (the relay pins stay off, so simulation
mode can't move a real ramp). The screens show "SIM". Everything else is the normal firmware: menus,
buttons, remotes, LoRa, safety logic and timeouts. At boot it waits up to 1 s for the PC's first sensor reading so a
ramp parked on a (virtual) sensor is found like the real one. If the PC goes quiet for 500 ms every sensor reads
off. All the code is in `Sim_Mode_Ramp.ino`, including the serial protocol (`@S` sensors in, `@R` relays and `@T`
status out, `@HELLO` with `SIM_PROTOCOL_VERSION`). Change the protocol in both repos together and bump the version.

## Editing the sketches safely (Arduino IDE rules)

The Arduino IDE glues all tabs of a sketch into one file: **the main tab first, then the others alphabetically**,
and auto-generates function prototypes. That auto-generation is unreliable, so:
- Functions that use custom types (`ControlSource`, `LadderButton`, ...) in their parameters, or have default
  arguments, need a hand-written forward declaration in the main tab (see the "Forward declarations" block).
- Constants and globals used by several tabs live in the main tab.
- Don't use `namespace` or file-scope `static` functions across tabs.
- `Games.ino`, `Radio_Security.ino`, `Radio_Region.ino` and `Boot_Animation.ino` (the boot screen's ramp-jump
  animation) must stay identical copies in both sketch folders (the tests check this).

## Tests

`tests/host/run_tests.py` builds the real sketches for a PC with stand-in libraries and runs ~30 scenario tests
(menus, radio packets, a simulated ramp moving at the real speed with magnetic sensor zones, faults, power cycles,
the games, simulation mode). It needs Python 3 and g++. It catches logic bugs; it cannot catch wiring, real relay timing, radio
range or library-version problems. See `tests/host/README.md`.

## Builds and the browser flasher

- `.github/workflows/firmware.yml` runs on every push to `main` (firmware, flasher or tests changed), on a
  published release, or by hand: host tests first, then `arduino-cli` compiles both sketches for
  `Heltec-esp32:esp32:heltec_wifi_lora_32_V3` (plus a compile-only check of the `SIM_MODE` build), and the
  `flasher/` page plus the binaries are published to GitHub Pages. On a pull request it tests and compiles
  but doesn't publish. On a release, a zip of the binaries is attached too.
- **Pin the board package and library versions** in the workflow (`CORE_VERSION`, `LIBRARY_VERSION`) to the ones
  that work, and use the same in the Arduino IDE guide.
- The flasher (ESP Web Tools 10.1.0, pinned) writes five parts: bootloader at 0x0, partition table 0x8000,
  `boot_app0` 0xE000, app 0x10000, and the bind-phrase block in the last 4 KB of the app partition. It **never
  erases**: `flasher/no-erase.js` makes ESP Web Tools' internal `_startInstall(erase)` always get `false` (and refuses
  to open the installer if a different version lacks it), and the manifests set `new_install_prompt_erase: false`.
- **Heltec radio license:** Heltec's library checks a per-chip license in `Mcu.begin()`. It keeps it in flash, in the
  `app1` partition (the second OTA slot; a `key_data` partition is the fallback). A full flash erase deletes it, and
  the firmware then loops in `Mcu.begin()` printing "Please provide a correct license!" with the chip ID. Both sketches
  power the OLED and draw `drawRadioStartScreen()` ("Starting radio... Stuck on this screen? ...license may be
  missing") just before `Mcu.begin()`, so a stuck board says so (test: `radio_start_screen.cpp`).
  Fix: get the license for that chip ID from resource.heltec.cn/search and send `AT+CDKEY=<the 4 numbers as 32 hex
  digits, no 0x / commas>` over serial; Heltec's library saves it. So: never full-erase these boards, and don't use
  `app1` for anything (OTA updates would write it) without saving the license elsewhere first.
- Each sketch folder has a `sketch.yaml` with the default board for `arduino-cli`; the Arduino IDE ignores it.

## Changing the motor (e.g. DC instead of the AC induction motor)

Everything motor-specific is in `Motor_and_Failsafes_Ramp.ino` plus a few constants:
- **Switching:** `runMotor()` (start sequence), `motorStop()`, `serviceDirRelay()`, and `setRelay()` (all relay
  writes). Today: a power relay plus a direction relay (energized = up). A **DC motor with a reversing relay**
  (DPDT swapping polarity) can keep this exact scheme - just rewire. A **DC motor on a PWM H-bridge** needs new
  start/stop code (direction pin + PWM, ideally a soft start) in those functions; keep the same rules: never
  reverse while powered, settle before applying power.
- **Reversal delay** `Change_Delay` (1 s) lets an induction motor spin down. Keep a delay for DC too (shorter is
  fine with braking).
- **Speed-dependent settings:** `MOTOR_STEP_TIMEOUT_MS` (~1.5x the slowest step), `STOP_OVERRUN_MS` (about half
  the sensor "Zone" time) and `UNDERSHOOT_MAX_MS` (longer than the whole "Zone" time, but well short of a full step).
  Re-measure "Step" and "Zone" from the Diagnostics page after any motor or gearing change.
- **Current sensing:** GPIO 4 is wired for an AC current sensor (not implemented yet). A DC motor needs a DC sensor
  (shunt or Hall) and different reading code.
- **Water interlock:** the pump relay's NC contact in the motor feed is wiring, not code. Rewire it into the new
  motor's supply or drop it (the code still pauses the water while moving).

## Known limitations / ideas

- If an NC sensor wire breaks while the ramp is *between* heights, the ramp believes it's at that height until it
  reaches a real sensor (then two read on -> sensor fault). Diagnostics "Sw on:" shows which sensors read on.
- Current sensing (GPIO 4) is not implemented yet: the overcurrent fault and its screen/radio flags exist, but nothing sets it (TODO in `updateMotorControl()`).
- Remote LEDs: `updateHeightLeds()` and `updateWaterLed()` in its main tab, both from the ramp's telemetry (height LEDs
  as on the ramp: its height when stopped, a strobe in the direction of travel while moving, all off without a link).
  Test: `remote_leds.cpp`.
