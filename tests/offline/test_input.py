import hashlib
import json
import os
from itertools import groupby
from pathlib import Path
import struct
import unittest

from offline_input import FullKey, NEUTRAL, decode, fullkey, states
from session import replay

CENTER = bytes.fromhex("01 08 00 00 00 00 80 ff ff ff 05")
HELD = bytes.fromhex("01 11 03 00 00 60 89 00 00 00 05")


def groups(flags):
    return sum(bool(key) for key, _ in groupby(flags))


class Synthetic(unittest.TestCase):
    def test_combined_then_loss(self):
        active = (0, 1, HELD)
        self.assertEqual(list(states([active, None, active])), [FullKey(0x60c3, 2400), NEUTRAL])
        self.assertEqual(list(states([active]))[-1], NEUTRAL)
        self.assertEqual(list(states([])), [NEUTRAL])

    def test_corruption_after_active(self):
        for rid, data in [(2, CENTER), (1, b'\x02'+CENTER[1:]), (1, CENTER[:-1]),
                          (1, CENTER+b'\0'), (1, b'\x01\x09'+CENTER[2:]),
                          (1, CENTER[:-1]+b'\0'), (1, None)]:
            output = states([(0, 1, HELD), (1, rid, data)])
            self.assertNotEqual(next(output), NEUTRAL)
            self.assertEqual(next(output), NEUTRAL)
            with self.assertRaises(ValueError):
                next(output)

    def test_disconnect_exception(self):
        def failed():
            yield (0, 1, HELD)
            raise ConnectionError()
        output = states(failed())
        self.assertNotEqual(next(output), NEUTRAL)
        self.assertEqual(next(output), NEUTRAL)
        with self.assertRaises(ConnectionError):
            next(output)

    def test_threshold_and_shared_button(self):
        for raw, expected in [(240, 0), (239, 1), (0, 1)]:
            report = CENTER[:7] + bytes([raw]) + CENTER[8:]
            self.assertEqual(fullkey(decode(1, report)), FullKey(expected))
            self.assertEqual(fullkey(decode(1, b'\x01\x18'+report[2:])), FullKey(1))

    def test_no_stale_pedal_or_button(self):
        mixed = bytes.fromhex("01 18 00 00 00 00 80 00 ff ff 05")
        release_pedal = bytes.fromhex("01 18 00 00 00 00 80 ff ff ff 05")
        release_button = bytes.fromhex("01 08 00 00 00 00 80 00 ff ff 05")
        for partial in (release_pedal, release_button):
            rows = [(i, 1, data) for i, data in enumerate((mixed, partial, CENTER))]
            self.assertEqual(list(states(rows)), [FullKey(1), FullKey(1), NEUTRAL, NEUTRAL])

    def test_center_and_clamp(self):
        for delta, expected in [(-201,-201), (-200,0), (200,0), (201,201),
                                (-20000,-16000), (20000,16000)]:
            report = CENTER[:5] + struct.pack("<H", 32768+delta) + CENTER[7:]
            self.assertEqual(fullkey(decode(1, report)), FullKey(0, expected))


class HardwareReplay(unittest.TestCase):
    def test_manifest(self):
        manifest = json.loads(Path("tests/fixtures/g923-xbox/manifest.json").read_text())
        source = Path(os.environ.get("FIXTURES", manifest["source"]))
        digest = hashlib.sha256()
        count = 0
        self.assertEqual(len(manifest["cases"]), 39)
        for case in manifest["cases"]:
            name = case["run"]
            with self.subTest(name=name):
                meta, rows = replay(source/name)
                self.assertEqual(meta["origin"], "hardware")
                inputs = [decode(rid, data) for _, rid, data in rows]
                outputs = list(states(rows))
                self.assertEqual(outputs, list(states(rows)))
                self.assertEqual(len(outputs), len(rows)+1)
                self.assertEqual(outputs.pop(), NEUTRAL)
                count += len(rows)
                digest.update(name.encode()+b"\0")
                for key in outputs + [NEUTRAL]:
                    digest.update(struct.pack("<Qhhhh", *key))
                self.check_case(case, inputs, outputs)
        self.assertEqual(count, 39152)
        # Regression fingerprint only. Physical labels and phase log are the oracle.
        self.assertEqual(digest.hexdigest(),
                         "51ee930097c0a33ba92ab596e5d35c83c6362759acadf96344a3f59f84b8ac67")
        print("C26E FullKey replay", count, digest.hexdigest())

    def check_case(self, case, inputs, outputs):
        name = case["run"]
        if case.get("final_neutral"):
            self.assertEqual(outputs[-1], NEUTRAL)
            self.assertEqual(inputs[-1][1:4], (0, 0, 0))
            self.assertFalse(inputs[-1].pressed or inputs[-1].hat)
        if name == "T02":
            self.assertTrue(all(k == NEUTRAL for k in outputs))
        if "steering_sign" in case:
            sign = case["steering_sign"]
            # Recorded peaks from T03 and T04, not physical limits.
            peak = 32768 - 19912 if sign < 0 else 46990 - 32768
            self.assertEqual(max(k.left_x * sign for k in outputs), peak)
            self.assertTrue(all(k.left_x * sign >= 0 for k in outputs))
        if "pedal_offsets" in case:
            targets = case["pedal_offsets"]
            self.assertTrue(any(all(v[i-6] >= case["minimum_travel"] for i in targets)
                                for v in inputs))
            for i in (7, 8, 9):
                axis = [v[i-6] for v in inputs]
                if i not in targets:
                    self.assertFalse(any(axis))
                elif len(targets) == 1:
                    self.assertEqual(set(axis), set(range(256)))
            mask = int(7 in targets) + 2 * int(8 in targets)
            self.assertTrue(any(k.buttons == mask for k in outputs))
            self.assertTrue(all(not k.buttons & ~mask for k in outputs))
            if name == "T12":
                triple = [i for i, v in enumerate(inputs) if min(v[1:4]) >= 16]
                self.assertEqual(triple, list(range(80, 376)) + list(range(583, 766)))
        if "button" in case:
            label = name.split("-")[1] if not name.startswith("T22") else "A"
            wanted = {"LeftPaddle", "RightPaddle"} if label == "BothPaddles" else {label}
            self.assertEqual(groups(wanted <= v.pressed for v in inputs), case["cycles"])
            bits = {"A":1, "B":2, "X":4, "Y":8, "LSB":16, "RSB":32, "Menu":1024,
                    "View":2048, "LeftPaddle":64, "RightPaddle":128, "BothPaddles":192}
            if label in bits:
                mask = bits[label]
                self.assertEqual(groups(k.buttons & mask == mask for k in outputs), case["cycles"])
            else:
                self.assertTrue(all(k.buttons == 0 for k in outputs))
        if "hat" in case:
            mask = [2,6,4,12,8,9,1,3][case["hat"]] << 12
            self.assertEqual(groups(k.buttons == mask for k in outputs), case["cycles"])
        if case.get("overlap_with_brake"):
            self.assertTrue(any(k.left_x > 500 and k.buttons & 2 for k in outputs))
            if not case.get("with_a"):
                self.assertEqual(groups(bool(k.buttons & 2) for k in outputs), case["cycles"])
            if case.get("with_a"):
                self.assertEqual(sum(k.buttons == 3 and k.left_x > 500 for k in outputs),
                                 833 if case.get("holdout") else 140)
