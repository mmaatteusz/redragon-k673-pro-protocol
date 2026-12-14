import unittest
from pathlib import Path
from k673 import battery, identity_request, model_id, MODEL, valid, replay


def frame(raw):
    return bytes.fromhex(raw)


class ProtocolTests(unittest.TestCase):
    def test_request(self):
        self.assertEqual(identity_request().hex(), '1305010000000000000000000000000000000019')

    def test_identity(self):
        p = frame('13 05 01 00 0A 03 00 00 00 00 BA 00 00 10 00 00 00 00 00 F0')
        self.assertEqual(model_id(p), MODEL)
        self.assertIsNone(battery(p))

    def test_captured_levels(self):
        for level, checksum in [(100, 0x8c), (99, 0x8b), (98, 0x8a)]:
            p = bytes([0x13, 0x0a, 1, 0, 4, 5, level, 1] + [0]*11 + [checksum])
            self.assertEqual(battery(p), (level, False, 1))

    def test_historical_cable_fixtures(self):
        # Transcribed from earlier logger self-tests, not the session CSV.
        for flags, checksum in [(0x11, 0x9c), (0x10, 0x9b), (0, 0x8b)]:
            p = bytes([0x13, 0x0a, 1, 0, 4, 5, 100, flags] + [0]*11 + [checksum])
            self.assertEqual(battery(p), (100, bool(flags & 0x10), flags))

    def test_reject_invalid(self):
        p = frame('13 0A 01 00 04 05 64 01 00 00 00 00 00 00 00 00 00 00 00 8C')
        self.assertFalse(valid(p[:-1]))
        self.assertIsNone(battery(p[:-1] + b'\x00'))
        self.assertIsNone(battery(frame('13 0A 01 00 04 07 00 00 00 00 00 00 00 00 00 00 00 00 00 29')))
        for level in [0, 101]:  # Synthetic boundaries, not measured on hardware.
            q = bytearray(p); q[6] = level; q[-1] = sum(q[:-1]) & 255
            self.assertEqual(battery(q), (0, False, 1) if level == 0 else None)

    def test_replay(self):
        counts = replay(Path(__file__).resolve().parents[1] / 'captures' / 'battery-session.csv')
        self.assertEqual(dict(counts), {'identity':2516,'battery_100_flags_01':1479,
                         'battery_99_flags_01':24,'battery_98_flags_01':42,'other':1})


if __name__ == '__main__':
    unittest.main()
