# Protocol and evaluation
Every UDP datagram is an ASCII body followed by a pipe and 64 lowercase hex characters representing HMAC-SHA256 over the exact body. The key is the ASCII representation of 32 random bytes in hex, with no newline. One device and one controller share the key. Authentication provides integrity while packet contents remain visible.

| Direction | Body |
|---|---|
| Controller to board | H\|randomChallenge |
| Board to controller | S\|echoedChallenge\|bootID\|lastSequence |
| Controller to board | C\|bootID\|sequence\|ON or OFF or PING |
| Board to controller | A\|bootID\|sequence\|command\|LEDbit |

Boot ID and challenge each contain 32 hex digits. The controller verifies the challenge before synchronizing. The board tracks a strictly increasing positive sequence per boot. An identical retry of the most recent accepted command returns its cached ACK. Older commands are ignored. ACKs must match the active command and sequence. After a timeout, state is unknown until a new PING. The LED retains its last state on link loss. A reboot starts it off.

The desktop queue holds five waiting jobs. Manual LED changes precede pending heartbeat checks. Each exchange permits three transmissions with live wait limits of 350, 550 and 850 ms. Idle checks run every 2.5 seconds. A timeout triggers session synchronization on the next command. The board retries Wi-Fi association. The controller requires a new IP entry if DHCP changes the address.

This educational LED prototype has no command expiration, independent safety interlock, encrypted transport, secure key storage or multi-controller coordination. Keep it on a private test network. Do not use it to control moving equipment.

## Validation
Run 04_TESTS for LED state, repeated ACK handling, timeout recovery, stale packets, edited messages, boot changes, invalid keys, malformed input and a loopback UDP exchange. Optional native check on Linux with g++ and OpenSSL development headers, from the project root

    g++ -std=c++17 tests/host.cpp -lcrypto -o /tmp/aegis-host
    python3 tests/interop.py /tmp/aegis-host

This checks the C++ protocol against Python using OpenSSL on the host. The Pico uses Arduino Crypto and needs a separate Arduino build and hardware check.

05_EXPERIMENT records 30 trials per profile. Loss counts represent replies discarded per trial. The simulator skips real socket waits and applies a fixed per-attempt delay. Its elapsed times cannot estimate Wi-Fi performance. Recovery probes between outage trials are excluded from the CSV.

For hardware validation, collect 30 PINGs on a stable network. Alternate ON and OFF and record whether the LED agrees with every ACK. Power-cycle the board and time the first verified recovery. Log address changes separately. Report successful commands divided by attempted commands, median and p95 latency of successful PINGs, timeout count and recovery time. The first exchange includes synchronization. Keep live and simulated measurements separate.
