import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import console as c


class Controls(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.x = c.Console.__new__(c.Console)
        self.x.folder = self.x.base = Path(tmp.name)
        self.x.cfg = {"ftpd": str(self.x.folder / "ftp.nro")}
        self.x.host = "host"
        self.x.log = Mock()
        self.x.observe = Mock(return_value="UNKNOWN")
        self.x.request = Mock()
        active = patch.object(c, "ACTIVE", self.x.folder / "active.json")
        active.start()
        self.addCleanup(active.stop)

    def test_unknown(self):
        with self.assertRaises(ValueError):
            self.x.click("Y", "HBMENU_READY", "NETLOADER_WAITING")
        self.x.request.assert_not_called()
        self.assertEqual(c.state("hbmenu Applet Mode NetLoader"), "UNKNOWN")

    def test_t16c_down(self):
        self.x.request.side_effect = ConnectionRefusedError
        with self.assertRaises(ConnectionRefusedError):
            c.run(self.x, "hdls")
        self.x.observe.assert_not_called()

    @patch("console.time.sleep")
    def test_netloader_timeout_no_second_click(self, sleep):
        self.x.observe.return_value = "HBMENU_READY"
        with patch("console.time.monotonic", side_effect=[0, 20]), self.assertRaises(TimeoutError):
            self.x.menu()
        self.x.request.assert_called_once_with("click Y")

    def test_binary(self):
        with self.assertRaises(FileNotFoundError):
            self.x.launch("ftpd")
        Path(self.x.cfg["ftpd"]).write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.x.launch("ftpd")
        with self.assertRaises(ValueError):
            self.x.launch("../other")
        self.x.observe.assert_not_called()

    @patch("console.subprocess.run")
    def test_nxlink(self, run):
        self.x.menu = Mock()
        self.x.wait = Mock(side_effect=TimeoutError)
        Path(self.x.cfg["ftpd"]).write_bytes(b"mock")
        with patch.object(c, "FTPD", c.sw.sha(b"mock")):
            run.return_value = subprocess.CompletedProcess([], 1)
            with self.assertRaises(subprocess.CalledProcessError):
                self.x.launch("ftpd")
            args = run.call_args.args[0]
            self.assertTrue(args[args.index("--path")+1].startswith("sys-wheel-phase03/sw-ftpd-"))
            (self.x.folder / "nxlink.log").unlink()
            run.return_value = subprocess.CompletedProcess([], 0)
            with self.assertRaises(TimeoutError):
                self.x.launch("ftpd")

    @patch("console.sw.connect")
    def test_recover_ftp(self, connect):
        c.ACTIVE.write_text(json.dumps(dict(probe="hdls", saved="hdls-123.log")))
        self.x.click = Mock()
        self.x.observe.return_value = "FTPD_RUNNING"
        connect.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            self.x.retrieve()
        self.x.click.assert_called_once_with("PLUS", "FTPD_RUNNING", "HBMENU_READY")
        connect.side_effect = None
        with patch("console.sw.inventory", return_value={}), self.assertRaises(ValueError):
            self.x.retrieve()
        connect.return_value.close.assert_called_once()

    def test_screen_priority(self):
        self.assertEqual(c.state("hbmenu Applet Mode NetLoader sdmc:/switch"), "HBMENU_READY")
        self.assertEqual(c.state("Applet Mode NetLoader Waiting for nxlink Port:28280"), "NETLOADER_WAITING")
        self.assertEqual(c.state("HDLS probe attach neutral Virtual pad neutral detach"), "NEUTRAL")
        self.assertEqual(c.state("HDLS probe attach neutral Cleanup accepted"), "CLEANUP")
        self.assertEqual(c.state("Cleanup export evidence exit"), "TEST_COMPLETED")
        self.assertEqual(c.state("DBI: FTPD 5000"), "UNKNOWN")

    def test_incomplete_sequence(self):
        trace = b"0 BEGIN schema=1 probe=hdls run_tick=1\n1 END reason=sequence-witnessed\n"
        result = c.sw.analyze(trace, "hdls-1.log")
        self.assertFalse(result["checks"]["sequence_verified"])
        self.assertFalse(result["checks"]["cleanup"])

    def test_application_pid_failure(self):
        trace = (b"0 BEGIN schema=1 probe=application-context run_tick=1\n"
                 b"1 APP_PID trigger=start rc=0x0000020f pid=0\n2 END reason=operator-stop\n")
        checks = c.sw.analyze(trace, "application-context-1.log")["checks"]
        self.assertEqual(checks["pid_queries"][0]["rc"], "0x0000020f")
        self.assertFalse(checks["programs"])

    def test_ambiguous_ocr(self):
        c.ACTIVE.write_text(json.dumps(dict(probe="hdls", saved="hdls-123.log")))
        self.x.click = Mock()
        self.x.observe.return_value = "FTPD_RUNNING"
        with patch("console.sw.connect"), patch("console.sw.inventory", return_value={
                "hdls-124.log": "a", "hdls-125.log": "b"}), self.assertRaises(ValueError):
            self.x.retrieve()
        self.x.click.assert_called_once()
