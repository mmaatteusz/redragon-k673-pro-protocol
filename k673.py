"""Unofficial Redragon K673 PRO 2.4 GHz battery protocol reference."""
import argparse
import csv
import time
from collections import Counter
from pathlib import Path

VID, PID = 0x3554, 0xFA09
PAGE, USAGE = 0xFF02, 0x0002
MODEL = bytes.fromhex('03 00 00 00 00 BA')
IDENTITY_PREFIX = bytes.fromhex('13 05 01 00 0A')
BATTERY_PREFIX = bytes.fromhex('13 0A 01 00 04 05')


def valid(frame):
    return len(frame) == 20 and frame[0] == 0x13 and sum(frame[:-1]) & 0xFF == frame[-1]


def identity_request():
    packet = bytearray(20)
    packet[:4] = bytes.fromhex('13 05 01 00')
    packet[-1] = sum(packet[:-1]) & 0xFF
    return bytes(packet)


def model_id(frame):
    if valid(frame) and frame.startswith(IDENTITY_PREFIX):
        return frame[5:11]
    return None


def battery(frame):
    if valid(frame) and frame.startswith(BATTERY_PREFIX) and frame[6] <= 100:
        return frame[6], bool(frame[7] & 0x10), frame[7]
    return None


def read_once(timeout=4.0):
    """Only send the observed identity query; never write settings."""
    import hid
    devices = [d for d in hid.enumerate(VID, PID)
               if d.get('usage_page') == PAGE and d.get('usage') == USAGE
               and d.get('interface_number') == 1
               and (d.get('product_string') or '').strip().casefold() == '2.4g wireless receiver']
    if len(devices) != 1:
        raise RuntimeError(f'Expected exactly one matching receiver collection; got {len(devices)}. No query sent.')
    dev = hid.device()
    try:
        dev.open_path(devices[0]['path'])
        if dev.write(identity_request()) != 20:
            raise RuntimeError('Short HID write')
        end = time.monotonic() + timeout
        identified = False
        result = None
        while time.monotonic() < end:
            data = bytes(dev.read(20, max(1, min(200, int((end-time.monotonic())*1000)))))
            model = model_id(data)
            if model is not None:
                if model != MODEL:
                    raise RuntimeError(f'Different keyboard model: {model.hex(" ")}; stopping')
                identified = True
            value = battery(data)
            if value is not None:
                result = value
            if identified and result is not None:
                return result
        raise TimeoutError('No verified model/battery pair. Wake keyboard and retry; no other commands sent.')
    finally:
        dev.close()


def replay(path):
    counts = Counter()
    with open(path, newline='', encoding='utf-8') as file:
        for row in csv.DictReader(file):
            data = bytes.fromhex(row['report_hex'])
            if not valid(data):
                raise ValueError(f'Invalid checksum/length: {row}')
            if model_id(data) == MODEL:
                counts['identity'] += 1
            elif (value := battery(data)) is not None:
                counts[f'battery_{value[0]}_flags_{value[2]:02X}'] += 1
            else:
                counts['other'] += 1
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    read = commands.add_parser('read', help='Send one identity query to a known matching USB receiver')
    read.add_argument('--timeout', type=float, default=4.0)
    rep = commands.add_parser('replay', help='Decode saved reports without touching hardware')
    rep.add_argument('path', type=Path, nargs='?', default=Path(__file__).parent / 'captures' / 'battery-session.csv')
    args = parser.parse_args()
    if args.command == 'read':
        if not 0 < args.timeout <= 30:
            parser.error('--timeout must be in (0, 30] seconds')
        level, cable, flags = read_once(args.timeout)
        print(f'Reported battery: {level}% | cable power flag: {cable} | raw flags: 0x{flags:02X}')
        if cable:
            print('Accuracy of readings below 100% while charging has not been validated.')
    else:
        for name, count in sorted(replay(args.path).items()):
            print(f'{name}: {count}')


if __name__ == '__main__':
    main()
