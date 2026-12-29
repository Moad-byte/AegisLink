# AegisLink V2 | Pico 2 W hardware results

**29 December 2026 · Local Wi-Fi · Python controller and Arduino C++ endpoint**

The controller received 555 verified PING acknowledgements within their scheduled intervals. At the highest tested rate, 20 requests per second, the slowest response took 26.06 ms within a 50 ms interval. All 300 requests at this rate completed on the first transmission.

## Paced requests

![Median, 95th percentile and maximum response times](load.png)

| PING/s | On time | Mean (ms) | Median (ms) | P95 (ms) | Max (ms) |
|---:|---:|---:|---:|---:|---:|
| 2 | 30/30 | 7.09 | 7.10 | 8.76 | 9.53 |
| 5 | 75/75 | 7.89 | 7.46 | 10.94 | 20.54 |
| 10 | 150/150 | 8.56 | 7.70 | 14.93 | 28.38 |
| 20 | 300/300 | 8.51 | 7.79 | 14.85 | 26.06 |

The median increased by 0.68 ms from 2 to 20 PING/s. The 95th percentile increased by 6.09 ms, indicating more variation among the slower responses. No slots were skipped, no requests timed out and no retries were recorded. Each rate ran once for 15 seconds in ascending order. Time-varying Wi-Fi conditions may have influenced results. The test used one outstanding PING at a time and did not establish maximum throughput or sustained performance.

## Baseline and LED control

The final three-minute baseline window contained 72 PINGs, all acknowledged on the first attempt. Mean round-trip time was 7.78 ms, median 7.36 ms and P95 10.69 ms. Startup and earlier manual commands were excluded.

The repeated-command session contained 51 ON and 51 OFF commands in alternating order. Each received a first-attempt acknowledgement reporting the expected LED state. Mean latency was 7.33 ms, median 6.85 ms and P95 10.69 ms. The analysis excludes 50 PINGs. Reported states do not independently measure physical LED switching time.

## Connection interruptions

| Trial | First timeout | Next ACK | Gap | Timeouts |
|---|---|---|---:|---:|
| 1 | 01:13:07 | 01:13:27 | 20 s | 8 |
| 2 | 01:13:52 | 01:14:06 | 14 s | 6 |
| 3 | 01:14:28 | 01:14:39 | 11 s | 5 |

Communication resumed after all three interruption periods. The last pre-interruption and first post-interruption responses both reported ON in each trial. A subsequent OFF command was acknowledged each time. The gaps include time without Wi-Fi. The log lacks independent Wi-Fi restoration timestamps, so post-restoration recovery latency is unknown.

## Authentication checks

Valid ON and OFF controls passed before and after the checks. For each of four cases (modified command, different key, stale ON, invalid format), three probes received no response while the sequence remained unchanged and subsequent verified status checks reported OFF. All 12 observations were consistent with rejection. The CSV aggregates each group of three. Device-side records would be needed to confirm receipt and rejection independently of UDP loss.

## Evidence and reproduction

The five original logs are included below. Run `python analyze.py` with Python 3.9+ and Matplotlib installed to validate counts, print timing summaries and regenerate the figure. P95 uses inclusive linear interpolation. Response time includes application processing and network transit in both directions.

- [Baseline](data/pico_20261229_005432.csv)
- [LED control](data/pico_20261229_010512.csv)
- [Interruptions](data/pico_20261229_011241.csv)
- [Authentication](data/security_20261229_012305.csv)
- [Paced requests](data/load_20261229_012709.csv)
