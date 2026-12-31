import unittest
from unittest.mock import patch

from fixture_sequence import initializer, SELECTION
from offline_input import FullKey, decode, fullkey


class FixtureSequence(unittest.TestCase):
    def test_derived_table(self):
        first = initializer()
        self.assertEqual(first, initializer())
        self.assertEqual(len(first.splitlines()), 11)
        self.assertEqual(len(SELECTION), 11)
        for i, (_, _, _, buttons, x) in enumerate(SELECTION):
            self.assertEqual((buttons, x) == (0, 0), i % 2 == 0)
            self.assertLessEqual(abs(x), 16000)
            self.assertIn(buttons, range(4))

    def test_wrong_conversion_blocks_build(self):
        with patch("fixture_sequence.fullkey", return_value=FullKey(2)):
            with self.assertRaisesRegex(ValueError, "unexpected conversion"):
                initializer()

    def test_both_shared_controls(self):
        # A and B held physically, via pedals only, mixed, then both released.
        def sample(face, gas, brake):
            return fullkey(decode(1, bytes([1, face | 8, 0, 0, 0, 0, 128, gas, brake, 255, 5])))
        for args in [(48, 255, 255), (0, 239, 239), (16, 255, 239), (32, 239, 255),
                     (48, 0, 0)]:
            self.assertEqual(sample(*args), FullKey(3))
        self.assertEqual(sample(0, 240, 240), FullKey())


class Trace(unittest.TestCase):
    def test_fixture_witness_and_cleanup(self):
        import switch
        lines = ["BEGIN probe=fixture-hdls schema=1 run_tick=42"]
        for call in ("Initialize", "AttachHdlsWorkBuffer", "AttachHdlsVirtualDevice",
                     "DetachHdlsVirtualDevice", "ReleaseHdlsWorkBuffer"):
            lines.append(f"RESULT call=hiddbg{call} rc=0")
        for stage in ("baseline", "pre-sequence", "after-cleanup"):
            for i in range(9):
                style = int(stage == "pre-sequence" and i == 2)
                lines.append(f"SLOT stage={stage} index={i} style={style}")
        for flag in (1, 1, 0):
            lines.append(f"ATTACH_CHECK expected={flag} attached={flag} rc=0")
        lines.append("PUBLISH state=attach-neutral buttons=0x0 left_x=0 rc=0")
        for i, (_, _, label, mask, x) in enumerate(SELECTION):
            values = f"state={label} buttons={mask:#x} left_x={x}"
            lines.extend([f"PUBLISH {values} rc=0", f"WITNESS {values} index=2 sampling={10+i}"])
        lines.extend(["PUBLISH state=exit-neutral buttons=0x0 left_x=0 rc=0",
                      "CLOSED service=hid:dbg", "CLEANUP confirmed_by_service=1",
                      "RESTORE slots=1", "END reason=sequence-witnessed"])
        trace = "".join(f"{i} {line}\n" for i, line in enumerate(lines))

        def verified(text):
            return switch.analyze(text.encode(), "fixture-hdls-42.log")["checks"]["sequence_verified"]

        self.assertTrue(verified(trace))
        self.assertFalse(verified(trace.replace("2352", "2351")))
        self.assertFalse(verified(trace.replace("slots=1", "slots=0")))
        self.assertFalse(verified(trace.replace("DetachHdlsVirtualDevice rc=0", "DetachHdlsVirtualDevice rc=1")))
        self.assertFalse(verified(trace.replace("sampling=11", "sampling=10")))
