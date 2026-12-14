# Redragon UCAL K673 PRO — 2.4 GHz battery protocol

Independent, unofficial reverse-engineering documentation and a minimal Python reference implementation. The goal is to make the observed HID battery protocol reusable by other projects, without depending on BatteryHub.

**Status:** battery percentages and cable indication confirmed on one physical keyboard and Windows x64 through the BatteryHub implementation. The standalone reader has been tested offline, not yet with a physical receiver. Other operating systems, hardware revisions and layouts remain unverified.

## Quick start

Python 3.9+; offline replay and tests need no third-party packages:

```sh
python k673.py replay
python -m unittest discover -s tests -v
```

For a live read, close competing battery monitors, use the 2.4 GHz receiver, wake the keyboard, and install HIDAPI:

```sh
python -m pip install -r requirements.txt
python k673.py read
```

The reader only sends the observed identity query to a matching collection and verifies the returned model and battery frame. No configuration or firmware commands are sent. Polling can affect sleep; the tool makes a single request.

## Documentation and evidence

- [Protocol specification and reproduction procedure](docs/protocol.md)
- [Capture provenance](captures/README.md)
- [Sanitized capture data](captures/battery-session.csv)
- [Python decoder and reader](k673.py)
- [Offline tests](tests/test_protocol.py)
- [BatteryHub contribution #1282](https://github.com/ferloom/Wireless-Device-Battery-Monitor/pull/1282)
- [Prior device request #462](https://github.com/ferloom/Wireless-Device-Battery-Monitor/issues/462)

| Reported battery | Raw flag | Frames |
|---|---|---:|
| 100% | 01 | 1479 |
| 99% | 01 | 24 |
| 98% | 01 | 42 |

All 4,120 RX reports in the original combined log had valid additive checksums; 4,062 relevant reports are included in the sanitized export. Repeated readings are not independent samples of state-of-charge accuracy. One-percentage-point increments describe the reported values, not physical measurement accuracy.

## Contributing

Reports from additional K673 variants are welcome. Include OS, receiver VID/PID, HID collection, firmware version if known, and sanitized report bytes. Do not send keypress logs, personal identifiers or arbitrary write commands.

Research and hardware testing: mmaatteusz. Analysis, implementation and documentation were AI-assisted. Not affiliated with Redragon. The reference implementation is independent of BatteryHub source code. No license has been selected yet; please contact the repository owner before redistribution or reuse.
