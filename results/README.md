# Browser dashboard validation

[Session export](dashboard.csv) · 29 December 2026 · local clock

The export spans 01:36:51.465 to 01:47:26.790. Of 259 completed exchanges, 254 returned ACKs (98.07%). All four LED commands reported the requested state. Five consecutive PINGs timed out. The session recorded 12 retry attempts, ten during the timeouts and two in the first successful exchange after them.

| Local time | Event | Reported state |
|---|---|---|
| 01:46:12.286 | ON acknowledged | ON |
| 01:46:18.015 | OFF acknowledged | OFF |
| 01:46:39.832 | First timeout | Unknown |
| 01:46:56.963 | Fifth timeout | Unknown |
| 01:47:00.540 | First subsequent verified PING | OFF |
| 01:47:10.855 | ON acknowledged | ON |
| 01:47:14.220 | OFF acknowledged | OFF |

The 20.708-second interval from the first timeout to the next ACK includes the outage and polling schedule. The time of Wi-Fi restoration was not recorded. The [dashboard screenshot](../docs/dashboard.webp) shows the first nine ACKs, before the interruption. The CSV provides reported LED states rather than independent optical measurements.

[Hardware trials](hardware/README.md) · [Simulation](simulation/README.md)
