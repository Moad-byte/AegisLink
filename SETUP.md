# AegisLink V2 + LinkRescue
A single laptop controls the onboard LED of one Raspberry Pi Pico 2 W. Python runs the desktop dashboard and the Arduino sketch runs the endpoint. No breadboard is required.

## First run
Extract the entire ZIP to a writable folder. Use Python 3.9+ with Tk from https://www.python.org/downloads/windows/ . The standard installer normally includes Tk. No pip dependencies. Use one dashboard at a time.

| Windows | Terminal equivalent | Purpose |
|---|---|---|
| 01_START_DEMO.bat | python main.py | In-memory LED simulator |
| 02_CONFIGURE.bat | python main.py configure | Generate local board configuration |
| 03_LIVE.bat | python main.py live | Connect to the Pico |
| 04_TESTS.bat | python -m unittest discover -s tests -v | Python tests including local UDP |
| 05_EXPERIMENT.bat | python experiments/run.py | Run 120 simulated trials |

The demo starts with a PING. Try ON, OFF, Lose 1 reply, then Outage. A heartbeat should restore the connection after the simulated outage. The terminal remains open until you close the app and press a key.

## Physical setup
1. Use a private 2.4 GHz WPA personal network. The laptop must be able to reach the board on UDP 4210. Avoid guest isolation. No port forwarding is needed.
2. Run 02_CONFIGURE locally. The program writes .link-key and firmware/AegisLink/secrets.h. Both contain sensitive material in recoverable form. The key persists across repeat configuration. To rotate it, remove .link-key, configure again and reflash. Never publish generated files, the configured folder or compiled binaries.
3. Install Arduino IDE 2 from https://www.arduino.cc/en/software/ . In File > Preferences > Additional Boards Manager URLs, add this line if absent.

       https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json

4. In Boards Manager install the Raspberry Pi Pico/RP2040/RP2350 package by Earle F. Philhower. Select Raspberry Pi Pico 2 W. In Library Manager install **Crypto by Rhys Weatherley** (provides Crypto.h and SHA256.h).
5. Connect with a Micro-USB data cable. Open firmware/AegisLink/AegisLink.ino and click Verify. Back up any existing sketch before uploading because flashing replaces it. Select the port and Upload. If no serial port appears on first flash, hold BOOTSEL while connecting, release it and select the UF2 board/port before uploading. Reselect the serial port after reset.
6. Open Serial Monitor at 115200. The IP prints every five seconds after joining. Run 03_LIVE and enter that IPv4 address. Check PICO 2 W, Connected, and a physical LED change after ON and OFF. A USB connection supplies power and serial diagnostics. Commands use Wi-Fi.
7. If the address changes, reopen live mode with the new IP. For repeated timeouts check Wi-Fi isolation, address and key match. Reconfigure and reflash after changing credentials. If the IDE cannot find secrets.h, run 02_CONFIGURE in this same copy. If the CSV is locked, close Excel.

## Project map
- controller.py implements the transport, verification and simulated board.
- main.py hosts the Tk dashboard, worker queue, CSV logger and private setup.
- firmware/AegisLink contains the sketch and reusable C++ protocol.
- docs/PROTOCOL.md explains limitations and tests.
- experiments/run.py generates simulated measurements. Real measurements are logged by live mode.

## References
[Arduino-Pico installation](https://arduino-pico.readthedocs.io/en/stable/install.html) · [Wi-Fi](https://arduino-pico.readthedocs.io/en/latest/wifi.html) · [Arduino Crypto](https://rweather.github.io/arduinolibs/classHash.html) · [Python HMAC](https://docs.python.org/3/library/hmac.html)
