![AegisLink — authenticated wireless control for the Raspberry Pi Pico 2 W](docs/AegisLink.gif)

# AegisLink

**What should a controller display when a wireless device stops replying?**

In the demo, you can see the LED is off. The laptop sees five unanswered requests. AegisLink shows **`?`** until the Pico confirms its state again. That distinction matters whenever an operator has to decide whether to repeat a command.

A Python controller sends authenticated UDP commands over Wi-Fi to a Raspberry Pi Pico 2 W running Arduino C++. The onboard LED makes the result visible. You can also run the same controller against a simulated device and deliberately discard replies.

[**Full hardware demo · 59 s**](https://github.com/Moad-byte/AegisLink/raw/refs/heads/main/docs/AegisLink-Demo.mp4) · [**Engineering report**](docs/REPORT.md) · [Try the simulator](#try-it-without-hardware) · [Board setup](SETUP.md) · [Protocol](docs/PROTOCOL.md)

## Watch the link fail and recover

[![Short hardware recording with LED control, an unknown state during timeouts, and verified recovery. Select to open the full MP4.](docs/demo-preview.gif)](https://github.com/Moad-byte/AegisLink/raw/refs/heads/main/docs/AegisLink-Demo.mp4)

**[Open or download the silent MP4](https://github.com/Moad-byte/AegisLink/raw/refs/heads/main/docs/AegisLink-Demo.mp4)** · [Video file](docs/AegisLink-Demo.mp4) · [Chapter guide](docs/DEMO.md)

| In the full video | What to look for |
| --- | --- |
| 00:04 | The LED lights up. The verified reply carries the state back to the dashboard. |
| 00:21 | No verified reply arrives. The physical LED stays off while the dashboard switches to `?`. |
| 00:36 | After five timeouts and ten retries, a verified PING confirms OFF. |
| 00:44 | Another ON command demonstrates that control has resumed. |

## Try it without hardware

From the project folder, run **`08_DASHBOARD.bat`** on Windows or use the command below with Python 3.9+ and Tk installed. Enter **`D`** when prompted and open the local URL if the browser does not launch.

```bash
python dashboard_local.py
```

1. Select **LED ON** and wait for a verified ACK, the Pico's acknowledgement.
2. Select **Lose one reply**. The simulator discards the first PING response. Look for two attempts and one retry in the event log.
3. Select **Simulate outage**. All three replies are discarded. Watch the dashboard show `?` until the next successful status check restores ON.
4. Select **LED OFF**, then **Export CSV**. Stop the server with Ctrl+C.

For a real board, use a Micro-USB data cable, a private 2.4 GHz network and the [firmware setup guide](SETUP.md). USB supplies power and serial diagnostics. Commands travel over Wi-Fi.

## What happens to a lost reply?

A device can receive an ON command even if its reply never reaches the laptop. Repeating a command with a fresh sequence number would look like a new request. AegisLink resends the same authenticated message instead.

```mermaid
sequenceDiagram
    participant PC as Python controller
    participant Pico as Pico 2 W
    PC->>Pico: ON · sequence 42
    Pico->>Pico: Set LED and cache ACK 42
    Pico--xPC: ACK 42 lost
    PC->>Pico: Retry ON · same sequence 42
    Pico-->>PC: Return cached ACK 42
    PC->>PC: Verify reply and display ON
```

The example illustrates the protocol. The filmed outage involves PINGs. The [simulation results](results/simulation/README.md) isolate the effect of dropping replies.

- **Session identity.** A fresh challenge retrieves the board's boot ID and last accepted sequence. A reboot changes the boot ID.
- **Message integrity.** Both directions use HMAC-SHA256. The controller checks the session, sequence and command before accepting an ACK.
- **Retry limit.** Each exchange gets up to three transmissions with waits of 350, 550 and 850 ms. A timeout clears the session. The next command starts by synchronizing again.

[Read the packet formats](docs/PROTOCOL.md) · [Python controller](controller.py) · [C++ receiver](firmware/AegisLink/Protocol.h) · [Pico sketch](firmware/AegisLink/AegisLink.ino)

## Measurements

| Experiment | Observed result | Evidence |
| --- | --- | --- |
| Steady-state PING | 72/72 ACKs, 7.36 ms median | [Baseline log](results/hardware/data/pico_20261229_005432.csv) |
| Alternating ON and OFF | 102/102 replies reported the requested state | [Control log](results/hardware/data/pico_20261229_010512.csv) |
| Paced PING | 555/555 within their slots, up to 20 Hz | [Load log](results/hardware/data/load_20261229_012709.csv) |
| Interrupted Wi-Fi | Replies resumed in all three observed trials | [Interruption log](results/hardware/data/pico_20261229_011241.csv) |
| One simulated reply lost | 30/30 recovered on the second send | [Simulation log](results/simulation/simulation_20261228_015928.csv) |

![All 555 round-trip measurements by rate, with the maximum marked in amber](results/load-trace.svg)

**The slower replies changed most.** From 2 to 20 Hz the median rose by 0.68 ms, while the 95th percentile rose by 6.09 ms. Each rate ran once for 15 seconds on one local network. The highest tested rate was 20 Hz.

[**Read the full engineering report**](docs/REPORT.md) · [Hardware](results/hardware/README.md) · [Browser session](results/README.md) · [Simulation](results/simulation/README.md)

## Reproduce the checks

```bash
python -m unittest discover -s tests -v
python results/trace.py
```

The first command runs nine software checks. The second validates the load and browser logs and rebuilds both SVG figures using the Python standard library. For the native C++ comparison, see [host interoperability](docs/PROTOCOL.md#validation).

| Task | Entry point |
| --- | --- |
| Run the desktop simulator | `01_START_DEMO.bat` |
| Configure and test the Pico | `02_CONFIGURE.bat` → flash firmware → `03_LIVE.bat` |
| Run 120 simulated trials | `05_EXPERIMENT.bat` |
| Check your board's handling of invalid requests | `06_SECURITY.bat` |
| Run four paced PING trials | `07_LOAD.bat` |
| Launch the [browser dashboard](DASHBOARD.md) | `08_DASHBOARD.bat` |

Use one controller at a time. New logs go to `experiments/`. Archived measurements live in `results/`.

## Limits

HMAC authenticates messages. Their contents remain visible. Keep the shared key and generated `secrets.h` private. A timeout leaves command execution uncertain. The LED holds its previous value during link loss. This prototype lacks command expiry and an independent safety interlock. Keep it on a trusted test network and use the LED as the output.

## License

[MIT License](LICENSE) · Copyright © 2026 Moad-byte
