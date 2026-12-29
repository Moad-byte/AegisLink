# AegisLink V2 | LinkRescue simulation

**30 of 30 single-loss trials received an acknowledgement on the second transmission.** When all three replies were discarded, every trial ended in a timeout. The controller respected its three-transmission limit in all 120 trials.

![Acknowledged trials and retry counts](delivery.png)

## Transmission budget

| Profile | Delay per attempt | ACKs | Timeouts | Total sends | Retries |
|---|---:|---:|---:|---:|---:|
| Baseline | 0 ms | 30/30 (100%) | 0 | 30 | 0 |
| 20 ms delay | 20 ms | 30/30 (100%) | 0 | 30 | 0 |
| One lost reply | 10 ms | 30/30 (100%) | 0 | 60 | 30 |
| Three lost replies | 10 ms | 0/30 (0%) | 30 | 90 | 60 |

Across the four deliberately balanced scenarios, 120 initial transmissions and 90 retries produced 210 sends. The mix was chosen for testing, so the pooled ACK rate cannot estimate reliability on a real network.

## Elapsed time in milliseconds

The first three rows measure time to ACK. The last row measures time until the controller declared a timeout. A missing reply leaves execution at the receiver unconfirmed.

| Profile | Mean | Median | Sample SD | Min | P95 | Max |
|---|---:|---:|---:|---:|---:|---:|
| Baseline | 0.01080 | 0.00900 | 0.00565 | 0.00900 | 0.01355 | 0.04000 |
| 20 ms delay | 20.47043 | 20.45500 | 0.19246 | 20.12500 | 20.75300 | 20.77600 |
| One lost reply | 20.79623 | 20.76100 | 0.22120 | 20.46400 | 21.14600 | 21.18100 |
| Three lost replies | 31.46093 | 31.46750 | 0.29835 | 30.97300 | 32.01365 | 32.05700 |

![Elapsed time distributions with box plots](timing.png)

## Interpretation

The 20 ms delay profile and the single-loss profile both schedule 20 ms of total delay. The second uses two transmissions of 10 ms each. Their medians differ by 0.306 ms. This design cannot isolate the cost of retransmission from timer scheduling and processing overhead.

In the baseline, 0.040 ms was the longest observation, compared with a median of 0.009 ms. The median describes a typical run better than the mean here. The simulator skips real network waits. The 31.4675 ms timeout median reflects three simulated delays and local processing.

## Evidence limits and next measurement

This run measures simulated PING exchanges. It does not establish Wi-Fi latency, duplicate physical actuation, or time to reconnect. The CSV has no recovery timestamps. After flashing the Pico, record 30 steady-state PINGs separately from startup, verify the onboard LED against ON and OFF acknowledgements, and time the first confirmed response after restoring connectivity.

## Reproduce

The [original CSV](simulation_20261228_015928.csv) has 30 distinct trial IDs per profile, from 1 to 30, with no missing fields. The script verifies each outcome and transmission count. Sample SD uses n − 1. P95 uses linear interpolation at index 0.95 × (n − 1) in sorted data. Box edges show quartiles, the inner line shows the median and whiskers extend to observations within 1.5 interquartile ranges. Vertical offsets separate overlapping points.

Run `python -m pip install pandas matplotlib numpy` then `python analyze.py` in this directory. The script regenerates the Markdown and both figures. Source of all measurements is the linked CSV.
