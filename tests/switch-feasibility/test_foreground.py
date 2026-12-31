import unittest
from dataclasses import replace

from foreground import Instance, Sample, eligible


GAME = Instance(1, 7, 1)
HOME = Instance(2, 8, 1)
APPLET = Instance(3, 9, 1)
LIVE = Sample(GAME, GAME, GAME, "hypothetical-live-owner", 10, 12)


class ForegroundTests(unittest.TestCase):
    def test_transitions(self):
        for label, sample, now, barrier, expected in [
            ("playing", LIVE, 12, 0, True),
            ("home suspended", replace(LIVE, owner=HOME), 13, 0, False),
            ("overlay", replace(LIVE, owner=APPLET), 14, 0, False),
            ("resume callback only", LIVE, 15, 14, False),
            ("fresh return", replace(LIVE, started_ms=16, completed_ms=18), 18, 14, True),
            ("loss", None, 19, 18, False),
            ("closed", replace(LIVE, before=None, owner=HOME, after=None), 20, 0, False),
        ]:
            with self.subTest(label=label):
                self.assertEqual(eligible(GAME, sample, now, barrier), expected)

    def test_real_sources_cannot_authorize(self):
        for source in ("pm", "self-focus", "resume", "pdm-history", "unknown"):
            self.assertFalse(eligible(GAME, replace(LIVE, source=source), 12, 0))

    def test_races_and_contradictions(self):
        for change in (dict(owner=None), dict(conflict=True), dict(after=None),
                       dict(before=HOME), dict(after=replace(GAME, pid=10)),
                       dict(owner=replace(GAME, generation=2)),
                       dict(completed_ms=9), dict(completed_ms=13)):
            self.assertFalse(eligible(GAME, replace(LIVE, **change), 12, 0))

    def test_deadline_and_inflight_invalidation(self):
        self.assertTrue(eligible(GAME, LIVE, 59, 0))
        self.assertFalse(eligible(GAME, LIVE, 60, 0))
        self.assertFalse(eligible(GAME, LIVE, 12, 11))
        self.assertFalse(eligible(GAME, LIVE, 12, 10))
