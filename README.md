# AegisLink V2 + LinkRescue

A laptop controls the onboard LED of a Raspberry Pi Pico 2 W over Wi-Fi. The project tests how an embedded controller authenticates commands, handles lost acknowledgements and restores communication after an interruption.

## Hardware demo

[**Watch the 59-second demo**](docs/AegisLink-Demo.mp4) · [Timestamp guide](docs/DEMO.md)

The Pico LED stays off while the dashboard shows `?`. After five timeouts and ten retries, a verified reply confirms the LED state and control resumes.

[![Live Pico 2 W dashboard during the first 21 seconds of a hardware session](docs/dashboard.webp)](docs/AegisLink-Demo.mp4)

## Run the demo

With Python 3.9+ and Tk installed, run `08_DASHBOARD.bat` on Windows or `python dashboard_local.py` in a terminal. Enter **D** to use the simulator. Try LED ON, Lose one reply and Simulate outage. Watch the next verified heartbeat restore the reported state. Stop the server with Ctrl+C.

For hardware, follow the [board setup guide](SETUP.md), then run the same dashboard launcher and enter your board's IP address. Keep one controller active at a time. See [dashboard controls](DASHBOARD.md).

## Architecture

```mermaid
flowchart TD
    UI[Local browser dashboard] <-->|Loopback HTTP| W[Python command worker]
    W --> LOG[CSV session log]
    W <-->|Simulation| S[In-memory LED model]
    W <-->|Authenticated UDP over Wi-Fi| P[Pico 2 W firmware]
    P --> V[Check HMAC, boot ID and sequence]
    V -->|New valid command| L[Set LED or read state]
    V -->|Exact latest retry| C[Return cached ACK]
    L --> A[Authenticated reply]
    C --> A
    A --> P
```

The protocol signs commands and replies with HMAC-SHA256. A boot identifier and sequence number limit replay. When a reply is lost, an identical retry of the latest command can retrieve the cached response. The controller uses bounded retries, then reports an unknown state until it gets a verified response. [Protocol details](docs/PROTOCOL.md)

## Results from the hardware trials

| Test | Observed result |
|---|---|
| Baseline | 72/72 PINGs acknowledged, median 7.355 ms |
| Repeated control | 102/102 commands returned the requested LED state |
| Wi-Fi interruption | Replies resumed after 3/3 observed interruptions |
| Authentication checks | 12 probes across four cases were consistent with rejection |
| Paced load | 555/555 PINGs on time at rates from 2 to 20 Hz |
| Browser dashboard | 254/259 ACKs across the full session, including five PING timeouts during the interruption |

![Hardware response times at four request rates](results/hardware/load.png)

Read the [hardware report](results/hardware/README.md), [dashboard validation](results/README.md) and [120-trial simulation report](results/simulation/README.md). The logs reflect one local setup. Each load level ran for 15 seconds. Maximum throughput remains unmeasured.

## Reproduce

Run `python -m unittest discover -s tests -v` for nine software checks. The [setup guide](SETUP.md) covers the other launchers. After setup, use 06_SECURITY.bat for controlled checks on your own board and 07_LOAD.bat for paced PINGs. Both require the current IP. Run each separately with both dashboards closed. New logs go to experiments. Bundled results are kept separately.

## Scope and limitations

HMAC authenticates messages without encrypting them. The prototype uses one shared key stored locally and on the board. Keep generated credentials and compiled firmware private. Use an isolated or trusted LAN. The LED retains its previous state during an outage. The prototype has no actuator safety interlock. An absent UDP reply alone cannot prove that a packet reached the board.
