import unittest

from summarize_trace import summarize


HEADER = b"0 BEGIN schema=1 probe=usb-discovery\n"
EMPTY = (b"10 QUERY source=all-logitech sample=1 begin_ns=5 end_ns=9 rc=0x00000000 "
         b"count=0 visible=0 valid=1 possible_limit=0\n")
XBOX = (b"21 QUERY source=all-logitech sample=2 begin_ns=18 end_ns=20 rc=0x00000000 "
        b"count=1 visible=1 valid=1 possible_limit=0\n"
        b"22 IF row=0 vid=046d pid=c26d interface=0 alt=0\n"
        b"23 EP row=0 addr=81 dir=IN type=interrupt max_packet=64\n")
GAP = (b"31 QUERY source=all-logitech sample=3 begin_ns=28 end_ns=30 rc=0x00000000 "
       b"count=0 visible=0 valid=1 possible_limit=0\n")
PC = (b"41 QUERY source=all-logitech sample=4 begin_ns=38 end_ns=40 rc=0x00000000 "
      b"count=1 visible=1 valid=1 possible_limit=0\n"
      b"42 IF row=0 vid=046d pid=c26e interface=0 alt=0\n")
END = b"50 END reason=operator-stop\n"


class DiscoveryTraces(unittest.TestCase):
    def test_identity_timeline_preserves_observed_gap(self):
        report = summarize(HEADER + EMPTY + XBOX + GAP + PC + END)
        self.assertTrue(report["complete"])
        self.assertEqual([row["logitech_ids"] for row in report["identity_observations"]],
                         [[], ["046d:c26d"], [], ["046d:c26e"]])
        first_interface = report["query_views"][1]["interfaces"][0]
        self.assertEqual(first_interface["endpoints"][0]["addr"], "81")

    def test_missing_query_rows_mark_trace_incomplete(self):
        trace = HEADER + EMPTY + XBOX.splitlines(keepends=True)[0] + END
        self.assertFalse(summarize(trace)["complete"])

    def test_failed_query_is_unknown(self):
        failed = GAP.replace(b"0x00000000", b"0x00000001").replace(b"valid=1", b"valid=0")
        report = summarize(HEADER + EMPTY + XBOX + failed + END)
        self.assertIsNone(report["identity_observations"][-1]["logitech_ids"])
        self.assertTrue(report["query_views"][-1]["uncertain"])

    def test_trace_limit_and_nonmonotonic_times(self):
        report = summarize(HEADER + EMPTY + b"13 INCOMPLETE trace_limit\n")
        self.assertFalse(report["complete"])
        with self.assertRaisesRegex(ValueError, "out of order"):
            summarize(HEADER + XBOX + EMPTY + END)
