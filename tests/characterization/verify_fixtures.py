"""Replay labeled hardware cases without a production decoder."""
import argparse
import json
from itertools import groupby
from pathlib import Path

from session import replay


def wheel(payload):
    return int.from_bytes(payload[5:7], 'little')


def check(case, rows):
    assert all(rid == 1 and len(raw) == 11 and raw[0] == rid for _, rid, raw in rows)
    payloads = [raw for _, _, raw in rows]
    first, last = payloads[0], payloads[-1]
    if case.get('final_neutral'):
        assert last[1:5] == bytes([8, 0, 0, 0])
        assert last[7:10] == bytes([255, 255, 255])
    if 'steering_sign' in case:
        assert max(case['steering_sign'] * (wheel(raw) - wheel(first))
                   for raw in payloads) > 500
        assert abs(wheel(last) - wheel(first)) < 200
    if 'pedal_offsets' in case:
        targets = case['pedal_offsets']
        travel = case['minimum_travel']
        assert any(all(raw[i] <= 255 - travel for i in targets) for raw in payloads)
        assert all(raw[i] == 255 for raw in payloads for i in (7, 8, 9) if i not in targets)
    if 'button' in case:
        offset, mask = case['button']
        states = [(raw[offset] & mask) == mask for raw in payloads]
    elif 'hat' in case:
        states = [(raw[1] & 15) == case['hat'] for raw in payloads]
    elif case.get('overlap_with_brake'):
        states = [raw[8] < 240 and
                  (not case.get('with_a') or (raw[1] & 16 and wheel(raw) > wheel(first) + 500))
                  for raw in payloads]
        assert max(wheel(raw) for raw, active in zip(payloads, states) if active) > wheel(first) + 500
    else:
        return
    assert sum(active for active, _ in groupby(states)) == case['cycles']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--source', type=Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    source = args.source or Path(manifest['source'])
    count = 0
    for case in manifest['cases']:
        try:
            meta, rows = replay(source / case['run'])
            assert meta['origin'] == manifest['origin']
            check(case, rows)
        except (AssertionError, ValueError, OSError) as exc:
            raise SystemExit(f"{case['run']} failed: {exc}") from exc
        count += len(rows)
    print(f"{len(manifest['cases'])} hardware fixtures, {count} reports verified")


if __name__ == '__main__':
    main()
