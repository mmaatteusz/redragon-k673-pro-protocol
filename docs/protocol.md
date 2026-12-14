# Protocol specification — revision 0.1

## Scope and discovery

The existing BY keyboard battery read (0x4A) did not return usable battery data for the tested K673 PRO. During experimental HID diagnostics, a read-only identity query (0x05) yielded an identity response and often a separate battery notification. A persistent logger repeated the identity query approximately every 15 seconds and recorded vendor reports. The owner observed the level change from 100 to 99 to 98 percent; subsequent integration in BatteryHub was confirmed on physical hardware. The identity request appears to prompt notifications, but a notification is not guaranteed for every request and its timing is not established as a protocol contract.

## USB transport

| Field | Observed value |
|---|---|
| VID:PID | 3554:FA09 |
| USB product | 2.4G Wireless Receiver |
| Interface | 1 |
| Usage page | FF02 |
| Usage | 0002 |
| Input/output length | 20 bytes (including report ID) |
| Report ID | 13 |

This USB ID is shared by other keyboards; VID/PID alone is insufficient to identify a K673. The reference reader requires matching interface/product/usage and a model response. Only the tested Windows HID collection is established.

## Framing

All indices are **zero-based**. All byte strings below are hexadecimal. The last byte is an additive checksum, not a CRC: `sum(frame[0:19]) & 0xFF`. Reject reports not exactly 20 bytes, with a different report ID, or an invalid checksum.

### Identity query (host to receiver)

```
13 05 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 19
```

### Identity reply (receiver to host)

```
13 05 01 00 0A 03 00 00 00 00 BA 00 00 10 00 00 00 00 00 F0
```

The tested model signature is bytes 5–10 inclusive (03 00 00 00 00 BA). The meaning of the other payload bytes is not established. Do not interpret them as a firmware version without further evidence.

### Battery notification (receiver to host)

```
13 0A 01 00 04 05 64 01 00 00 00 00 00 00 00 00 00 00 00 8C
```

| Offset | Meaning / observed value |
|---:|---|
| 0 | Report ID 13 |
| 1 | Notification command 0A |
| 2–4 | Observed fixed bytes 01 00 04; semantic meaning unknown |
| 5 | Battery subtype 05 |
| 6 | Reported battery percentage, decimal 0–100 accepted by parser; only 98–100 observed in included capture |
| 7 | Flags; bit 10 (hex) indicates cable power in earlier charging experiment |
| 8–18 | Zero in observed battery frames; reserved/unknown |
| 19 | Additive checksum |

100% = 64, 99% = 63, 98% = 62 (hex). The parser rejects unrelated subtype 07 and values over 100. Earlier cable tests produced raw flag bytes 01, 11, 10 and 00; the flag bit interpretation is cable presence, not a direct measurement of charging current. These earlier reports are preserved as transcribed fixtures in the original test script, not as timestamped raw cable captures in the published session CSV. Accuracy of live percentages below 100% while connected to cable is unverified. A GUI may prefer last known unplugged level (or unknown) when on cable until this is established.

## Suggested read sequence

1. Enumerate receiver; open only the appropriate vendor collection. Do not open keyboard keystroke collections.
2. Send the exact identity query. Read reports with a bounded timeout.
3. Accept the tested model signature; ignore unrelated notification subtypes. Handle battery and identity arriving in either order. If another model is returned, stop and discard the reading.
4. Return only a validated battery report; a missing reply is unknown, not zero percent.
5. Close the handle. Avoid unnecessary polling and respect sleep/backoff in production applications.

## Reproduction

Run offline replay first. For hardware tests use the exact receiver in 2.4 GHz mode, close BatteryHub and competing HID software, and run `python k673.py read`. Repeat unplugged, then connected to USB power, and after disconnecting. For verification below 100%, compare the indicated cable state and returned percentages against a long discharge/charge session. Record raw frames, firmware if known, and whether the keyboard was awake. Do not probe arbitrary commands or modify settings. Reconnecting and sleep/wake, other hardware revisions, cross-platform HID differences, and low battery behavior remain open verification tasks.

## BatteryHub integration

The independent implementation is not a copy of the Rust driver. The submitted integration uses the existing BY driver and its charging display policy. Fork CI passed unit tests, documentation tests and Windows x64/ARM64 builds and setup checks; ARM64 was cross-compiled. The owner reported successful Windows x64 battery monitoring and cable indication. A separate mouse was initially not displayed but appeared after an application restart; the cause was not established.

- PR: https://github.com/ferloom/Wireless-Device-Battery-Monitor/pull/1282
- CI: https://github.com/mmaatteusz/Wireless-Device-Battery-Monitor/actions/runs/49368711238
