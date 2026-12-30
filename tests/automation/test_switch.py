import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import switch as s


class Fake:
    def __init__(self):
        self.exists = False
        self.files = {}

    def cwd(self, path):
        self.directory = path

    def nlst(self):
        path = self.directory
        if path == "/switch":
            return ["other"] + (["sys-wheel-phase03"] if self.exists else [])
        return list(self.files)

    def mkd(self, path):
        assert path == s.ROOT[:-1]
        self.exists = True

    def voidcmd(self, cmd):
        assert cmd == "TYPE I"

    def size(self, path):
        return len(self.files[path])

    def transfercmd(self, cmd):
        data = self.files[cmd[5:]]
        sock = io.BytesIO()
        sock.makefile = lambda mode: io.BytesIO(data[:1] if getattr(self, "partial", False)
                                               else data + bytes(32))
        return sock

    def voidresp(self):
        raise s.ftplib.error_temp("426 DBI")

    def storbinary(self, cmd, stream):
        path = cmd[5:]
        assert path.startswith(s.ROOT) and path not in self.files
        self.files[path] = stream.read()

    def delete(self, path):
        del self.files[path]


class Workflow(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.ftp = Fake()
        self.args = SimpleNamespace(action="deploy", test="usb-discovery", apply=True, safe=True, manifest=None)
        self.cfg = dict(host=str(s.ipaddress.IPv4Address(0xC0A80001)), port=5000,
                        transport="ftp", retries=0)
        self.files = {n: n.encode() for n in s.HASH}
        patcher = patch.dict(s.HASH, {n: s.sha(b) for n, b in self.files.items()})
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_action(self):
        with patch.object(s, "protected", return_value={}):
            s.mutate(self.ftp, self.args, self.base, self.files, s.inventory(self.ftp), {})

    def test_config(self):
        for change in [dict(remote="/switch/../"), dict(port=0), dict(retries=10),
                       dict(timeout=-1), dict(transport="ssh")]:
            with self.assertRaises(ValueError):
                s.connect(self.cfg | change)

    def test_connection(self):
        for error in [ConnectionRefusedError, TimeoutError, ConnectionResetError]:
            with patch.object(s.ftplib.FTP, "connect", side_effect=error), self.assertRaises(error):
                s.connect(self.cfg)

    def test_local(self):
        with patch.object(s, "PROBES", self.base):
            with self.assertRaises(FileNotFoundError):
                s.local()
            (self.base / s.NOTICE).write_bytes(b"bad")
            with self.assertRaises(ValueError):
                s.local()

    def test_partial(self):
        self.ftp.partial = True
        with self.assertRaises(ValueError):
            self.run_action()

    def test_restore(self):
        self.args.apply = False
        self.run_action()
        self.assertFalse(self.ftp.exists)
        self.args.apply = True
        self.run_action()
        with self.assertRaises(ValueError):
            self.run_action()
        self.args.action = "rollback"
        self.args.manifest = "../"
        with self.assertRaises(ValueError):
            self.run_action()
        self.args.manifest = next(self.base.iterdir()).name
        name = s.ROOT + "usb-discovery-1.log"
        self.ftp.files[name] = b"0 BEGIN schema=1 probe=usb-discovery run_tick=1\n1 END reason=stop\n"
        s.collect(self.ftp, self.base, s.inventory(self.ftp), {})
        self.assertEqual(next(self.base.glob("*/*.log")).read_bytes(), self.ftp.files[name])
        path = s.ROOT + s.NOTICE
        self.ftp.files[path] = b"bad"
        with self.assertRaises(ValueError):
            self.run_action()
        self.ftp.files[path] = self.files[s.NOTICE]
        self.run_action()
        self.assertEqual(list(self.ftp.files), [name])

    def test_extend(self):
        self.run_action()
        self.args.manifest = next(self.base.iterdir()).name
        with self.assertRaises(ValueError):
            self.run_action()
        self.args.test = "hdls"
        self.run_action()
        self.assertEqual(len(self.ftp.files), 3)

    def test_duplicate(self):
        with patch.object(s, "datetime"), patch.object(s.uuid, "uuid4"):
            s.session(self.base, "a")
            with self.assertRaises(FileExistsError):
                s.session(self.base, "a")

    def test_filter_registration_is_not_detection(self):
        data = b"1 REGISTER index=0 pid=c26d rc=0x00000000\n2 EVENT pid=c26d\n"
        self.assertFalse(s.c26d_observed(data))
        self.assertTrue(s.c26d_observed(data + b"3 IF row=0 vid=046d pid=c26d\n"))
