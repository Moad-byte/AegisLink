# AegisLink hardware demo

[Open the silent video](https://github.com/Moad-byte/AegisLink/raw/refs/heads/main/docs/AegisLink-Demo.mp4) · [Try the simulator](../README.md#try-it-without-hardware)

| Time | What to watch |
| --- | --- |
| 00:00 | Compare the Pico LED with the dashboard as ON and OFF commands arrive. |
| 00:17 | PING requests the current state without changing the LED. |
| 00:21 | The dashboard shows `?` because it has no verified reply. The camera shows the LED is still off. |
| 00:26 | Each timed-out PING used three attempts, including two retries. |
| 00:36 | A verified reply confirms OFF after five timeouts and ten retries. |
| 00:42 | The final ON and OFF commands demonstrate control after recovery. |

The two recordings were aligned using the LED transitions and trimmed for clarity. Use the event log for latency measurements. A timeout alone cannot tell us whether a request or its reply was lost.
