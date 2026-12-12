# Third-party notices

The firmware files published on the [web flasher](https://lkagrifter.github.io/waterski-ramp/) are built from
this repo's sketches together with the third-party code below. Each part keeps its own license.

| Component | Used for | License |
|---|---|---|
| [Heltec ESP32 Dev-Boards library](https://github.com/HelTecAutomation/Heltec_ESP32) | LoRa radio, OLED display | MIT (text below) |
| Semtech LoRaMac-node radio drivers, included in the Heltec library | SX1262 radio driver | Revised BSD, see the Heltec library source |
| [Heltec ESP32 board package](https://github.com/Heltec-Aaron-Lee/WiFi_Kit_series), based on [Espressif arduino-esp32](https://github.com/espressif/arduino-esp32) | Arduino core | LGPL-2.1 |
| [Espressif ESP-IDF](https://github.com/espressif/esp-idf) libraries, included in the core | Low-level ESP32-S3 support | Apache-2.0 |
| [ESP Web Tools](https://github.com/esphome/esp-web-tools) | Flasher page (loaded from unpkg, not copied into this repo) | Apache-2.0 |

**LGPL note:** the complete source for these firmware builds is in this repo, and
[`.github/workflows/firmware.yml`](.github/workflows/firmware.yml) shows exactly how they are built, so you can rebuild
them against a modified Arduino core.

**Heltec radio license:** Heltec's `Mcu.begin()` checks a per-board license key that Heltec issues for each
board's chip ID. No keys are included in this repo. See the [user guide](docs/USER_GUIDE.md) if a board reports a
missing license.

## Heltec ESP32 Dev-Boards library

```
The MIT License (MIT)

Copyright (c) 2019 Heltec Automation(TM)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Poster map imagery

The satellite photo under the LoRa range map in [`capstone/`](capstone/README.md) is Google Earth imagery
(Imagery © Google), blurred in this public copy.
