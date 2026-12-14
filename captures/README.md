# Capture provenance

Source: k673_battery_test_log.txt, supplied by the device owner, collected 13–14 December 2026. SHA-256 of the original file (not distributed): `5472c5814c2162e06a1f728a61ae7a7daa44b2aef7cfbf77e6879290a7b14bbf`.

The original combined file contains 4,120 RX frames, all 20 bytes with valid additive checksums. The export retains 4,062 frames: 2,516 model replies, 1,545 battery reports, and one unrelated 0A/07 notification. 58 other reports were omitted because they are unnecessary for battery research and some contain configuration data. Absolute timestamps, process IDs and free-text log lines were omitted; relative elapsed seconds and session grouping were retained. Session 0 is an untimestamped preliminary excerpt preceding two marked sessions. Repeated reports (including the preliminary excerpt) are not deduplicated and are not independent battery measurements. No data are invented in the CSV.

CSV SHA-256: `18d6a74964b638e8b92cee2bb3373c7f27c5287979437a09a95951f3e4b1ae65`.

The included log only contains battery flags 01. The earlier cable-insertion/removal observations are transcribed in tests/test_protocol.py as historical fixtures from the experimental logger's self-tests; these are not additional rows from the CSV. Synthetic invalid cases and synthetic boundary values are explicitly separated in tests.
