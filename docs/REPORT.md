# AegisLink engineering report

**Raspberry Pi Pico 2 W · Python controller · Arduino C++ · 29 December 2026**

[Project](../README.md) · [Test records](../results/hardware/README.md) · [Simulation](../results/simulation/README.md) · [Video guide](DEMO.md)

## What the experiments establish

The controller received a verified reply inside every scheduled interval in a 555-request Wi-Fi test. In a separate interruption test, the controller lost confirmation of the LED state and resumed communication in three out of three trials. A simulator then isolated one failure mode that is hard to distinguish on Wi-Fi. When the first reply was deliberately discarded, the second send recovered all 30 acknowledgements.

These results address three different questions. A reply can be authentic, arrive late, or fail to arrive at all. Each property needs its own measurement.

## 1 · Test setup and decision rules

One laptop sent UDP datagrams on port 4210 to one Pico 2 W over local Wi-Fi. USB supplied power and serial diagnostics. A software simulator used the same Python controller with an in-memory receiver. For physical tests, ON and OFF used the onboard LED so that the operator could compare the board and the reported state.

| Question | Measurement | What counts |
| --- | --- | --- |
| Did the controller receive confirmation? | ACK count | A valid HMAC and the expected session, sequence and command |
| Was the reported state correct? | Matching LED bit | ON returns 1 and OFF returns 0 |
| Was the response timely? | Slot completion | The reply arrives before the next scheduled request |
| Did the link recover? | Next verified ACK | The first confirmed exchange following consecutive timeouts |

Timing uses the controller's clock. It includes network transit, processing and any waits inside the exchange. LED switching latency would require an independent optical measurement. All percentile calculations use linear interpolation at position 0.95 × (n − 1) in sorted data.

## 2 · How much time did replies need?

![All 555 responses plotted in their scheduled order with separate panels for each rate](../results/load-trace.svg)

The [load runner](../measure_link.py) issued one request at a time. It stepped through four rates in ascending order with 15 seconds at each rate. Each section above occupies the same duration. The dots get denser as the request rate rises.

| Rate | Slot | On time | Median | P95 | Maximum | Over 10 ms |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 Hz | 500 ms | 30/30 | 7.10 ms | 8.76 ms | 9.53 ms | 0/30 |
| 5 Hz | 200 ms | 75/75 | 7.46 ms | 10.94 ms | 20.54 ms | 7/75 |
| 10 Hz | 100 ms | 150/150 | 7.70 ms | 14.93 ms | 28.38 ms | 31/150 |
| 20 Hz | 50 ms | 300/300 | 7.79 ms | 14.85 ms | 26.06 ms | 52/300 |

**Deadline choice changes the conclusion.** At 20 Hz all 300 requests finished inside their 50 ms slots. Under a hypothetical 10 ms requirement, 52 replies (17.3%) would have missed the target. Four exceeded 20 ms. This makes a tail measurement useful alongside the median.

The slowest single reply occurred at 10 Hz. P95 was similar at 10 and 20 Hz. The runs were short, sequential and unreplicated, so the data cannot isolate the effect of rate from changing Wi-Fi conditions. The experiment establishes neither saturation throughput nor a worst-case bound.

[Raw load measurements](../results/hardware/data/load_20261229_012709.csv) · [Summary statistics](../results/hardware/README.md)

## 3 · What happened when acknowledgements stopped?

![Five timeouts and the first successful PING in the archived browser session](../results/outage.svg)

**Archived browser session.** Of 259 completed exchanges, 254 returned ACKs (98.07%). The first timeout completed at 01:46:39.832. The next verified PING completed at 01:47:00.540 and reported OFF. The 20.708-second gap includes the interruption and polling schedule. The log does not timestamp Wi-Fi restoration.

The five failed checks account for ten retries. The first successful exchange after them recorded four transmissions and two retries. A session handshake and a command each have their own initial send. The session counter therefore reaches **12 retries**. [Inspect the CSV](../results/dashboard.csv)

**Filmed demonstration.** The separate [recording](DEMO.md) shows five timeouts and ten retries at recovery. The camera shows the LED staying off. The question mark on screen indicates that the laptop lacks a fresh verified state. The two recordings were aligned visually. Use the CSV files for timing.

**Three physical interruptions.** In another run, the LED was ON before each interruption. The next ACK reported ON in all three trials, and a subsequent OFF command succeeded each time.

| Trial | Consecutive timeouts | First timeout to next ACK | Last state before / first state after |
| ---: | ---: | ---: | --- |
| 1 | 8 | 20 s | ON / ON |
| 2 | 6 | 14 s | ON / ON |
| 3 | 5 | 11 s | ON / ON |

[Interruption log](../results/hardware/data/pico_20261229_011241.csv) · [Browser session timeline](../results/README.md)

## 4 · Does a retry recover a lost reply?

The simulator discarded replies after processing the request. This separates a known lost reply from an ambiguous network timeout. Each profile ran 30 times. Delays are per transmission.

| Profile | Verified ACKs | Sends per trial | Median elapsed |
| --- | ---: | ---: | ---: |
| No injected delay | 30/30 | 1 | 0.009 ms |
| 20 ms delay | 30/30 | 1 | 20.455 ms |
| First reply discarded, 10 ms delay | 30/30 | 2 | 20.761 ms |
| Three replies discarded, 10 ms delay | 0/30 | 3 | 31.468 ms to timeout |

With one reply discarded, the first and second sends each incur 10 ms of simulated delay. Their combined delay explains why that profile resembles the 20 ms single-send run. The simulator skips hardware socket waits. Its timeout duration cannot predict the live timeout.

The C++ receiver caches one response. An exact retry of the latest accepted request retrieves that response without advancing the sequence. The sketch writes the current LED value for each reply, including a cached one. Reapplying a fixed LED level is harmless here. A non-idempotent action such as dispensing a dose would require separate safeguards.

[120 trial records](../results/simulation/simulation_20261228_015928.csv) · [Distribution plots](../results/simulation/README.md) · [Receiver](../firmware/AegisLink/Protocol.h)

## 5 · State and authentication checks

The [baseline window](../results/hardware/data/pico_20261229_005432.csv) contained 72 successful first-attempt PINGs. Median latency was 7.36 ms and P95 was 10.69 ms. The [control run](../results/hardware/data/pico_20261229_010512.csv) alternated 51 ON and 51 OFF requests. Each ACK reported the requested state. The analysis excludes 50 interleaved PINGs.

For the [authentication checks](../results/hardware/data/security_20261229_012305.csv), valid controls succeeded before and after four groups of three probes. The groups covered a changed command, a different test key, an older command and malformed input. Each group produced silence, an unchanged sequence and a subsequent verified OFF state. This supports rejection. Without receiver-side logs, UDP loss remains another explanation for silence.

HMAC authenticates visible message contents. The board uses a per-boot identifier and an increasing sequence. The prototype assumes a trusted network, a private shared key and one controller. It has no independent actuator shutdown or command expiry. [Protocol and limitations](PROTOCOL.md)

## 6 · Reproduce and extend

From the repository root, run the following offline checks.

```bash
python -m unittest discover -s tests -v
python results/trace.py
```

The [plot script](../results/trace.py) reads the archived measurements and rebuilds both figures. The [hardware analysis](../results/hardware/analyze.py) requires Matplotlib. The [simulation analysis](../results/simulation/analyze.py) requires NumPy, pandas and Matplotlib. Run each analysis in its own directory to regenerate its outputs. The [native comparison](PROTOCOL.md#validation) checks the C++ protocol against Python on a host computer.

For a stronger follow-up, randomize the order of rates across repeated runs, log the instant Wi-Fi returns on an independent clock, and timestamp the LED with a photodiode. Those additions would separate rate effects, link recovery and physical switching time.
