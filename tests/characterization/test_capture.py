import json
import tempfile
import unittest
from pathlib import Path
import session as s


class Synthetic(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root/'events.txt').touch()

    def run_data(self, lines, **extra):
        m = s.store(self.root,'T06',lines,'synthetic',0)
        m.update(exit=0,end_ns=100)
        m.update(extra)
        s.seal(self.root,m)

    def test_replay(self):
        self.run_data(['1 1 0102','2 1 0102','3 7 00'])
        r = s.summary(self.root)
        self.assertEqual(r,s.summary(self.root))
        self.assertEqual([r['unknown'],r['layout_mismatch'],r['consecutive_duplicates']],[1,2,1])
        self.assertEqual((self.root/'raw.bin').read_bytes(),bytes.fromhex('0102010200'))

    def test_empty(self):
        self.run_data([])
        self.assertRaises(ValueError,s.replay,self.root)

    def test_incomplete(self):
        self.run_data(['1 1 00'],exit=4)
        self.assertRaises(ValueError,s.replay,self.root)

    def test_digest(self):
        self.run_data(['1 1 00'])
        (self.root/'raw.bin').write_bytes(b'x')
        self.assertRaisesRegex(ValueError,'integrity',s.replay,self.root)

    def test_index(self):
        self.run_data(['5 1 0102'])
        for invalid in ([[1,1,0,3]],[[1,256,0,2]],[[2,1,0,1],[1,1,1,1]],[[0,1,1,1]]):
            (self.root/'index.jsonl').write_text('\n'.join(map(json.dumps,invalid)))
            (self.root/'sha256.json').write_text(json.dumps(s.digest(self.root)))
            self.assertRaisesRegex(ValueError,'index',s.replay,self.root)

    def test_wrong_target(self):
        self.run_data(['1 1 00'],target=[0x046d,0xc26d,1,4])
        self.assertRaises(ValueError,s.replay,self.root)

    def test_action(self):
        self.run_data(['1 1 00'],action='T99')
        self.assertRaises(ValueError,s.replay,self.root)

    def test_hypothesis(self):
        self.run_data(['1 1 01080000003412ffffff05','2 1 0108000000341200ffff05'])
        r = s.summary(self.root)
        self.assertEqual(r['little'][0],4660)
        self.assertEqual(r['byte_ranges'][7:10],[[0,255],[255,255],[255,255]])

    def test_pedal_trial(self):
        self.run_data(['1 1 01080000003412ffffff05','2 1 0108000000341200ffff05',
                       '3 1 01080000003412ffffff05'])
        self.assertTrue(s.pedal_check(self.root,'T06',2,100))
        self.assertRaises(ValueError,s.pedal_check,self.root,'T07',2,100)

    def test_crosstalk(self):
        self.run_data(['1 1 01080000003412ffffff05','2 1 010800000034120000ff05',
                       '3 1 01080000003412ffffff05'])
        self.assertFalse(s.pedal_check(self.root,'T06',2,100))

    def test_wrong_polarity(self):
        self.run_data(['1 1 0108000000341200ffff05','2 1 01080000003412ffffff05',
                       '3 1 0108000000341200ffff05'])
        self.assertFalse(s.pedal_check(self.root,'T06',2,100))
