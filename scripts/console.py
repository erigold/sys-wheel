"""Observable T16C transitions for the applet-only Phase 0.3 trials."""
import argparse
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import time
import uuid

import switch as sw
from switch import require

FTPD = "e915ad08719b2740a4d2708a7224e402f70647a15ee57129590b8fb66138cd0d"
ACTIVE = Path(".local/active.json")


def state(raw):
    t = re.sub(r"\s", "", raw.lower())
    if "appletmode" in t and "netloader" in t and "28280" in t and "waitingfornxlink" in t:
        return "NETLOADER_WAITING"
    if "hbmenu" in t and "appletmode" in t and "netloader" in t and "sdmc" in t:
        return "HBMENU_READY"
    if "dbi:" not in t and (("ftpd" in t and "5000" in t) or
                            ("pasv" in t and "retr" in t and "sys-wheel-phase03" in t)):
        return "FTPD_RUNNING"
    if "mainmenu" in t and "dbi:" in t and "browsesdcard" in t and "exit" in t:
        return "DBI"
    if re.search(r"(?im)^album$", raw.strip()) and "ok" in t and "hbmenu" not in t:
        return "HOME_ALBUM"
    if "export" in t and "evidence" in t and "exit" in t:
        if "saved" in t and "bytes" in t and "sdmc" in t:
            return "SAVED"
        return "TEST_COMPLETED"
    if "cleanup" in t or "result:" in t:
        return "CLEANUP"
    if "virtualpad" in t and "neutral" in t and "detach" in t:
        return "NEUTRAL"
    if "neutral" in t and "hdlsprobe" in t and "attach" in t:
        return "HDLS"
    if "snapshot" in t and "finish" in t and "wheel" in t:
        return "SNAPSHOT" if "recorded" in t else "APPLICATION"
    return "UNKNOWN"


class Console:
    def __init__(self, cfg):
        self.cfg = cfg
        host, _, self.timeout, self.retries = sw.settings(cfg)
        self.host = str(host)
        self.port = cfg.get("t16c_port", 6000)
        require(0 < self.port <= 65535 and cfg.get("netloader_port", 28280) == 28280,
                "invalid port or unsupported nxlink port")
        self.base = Path(cfg.get("evidence", "evidence/phase-0.3")).resolve()
        require(self.base.is_relative_to(Path("evidence").resolve()), "private evidence only")
        self.folder, self.record = sw.session(self.base, "console")
        self.record["events"] = []
        self.log("UNKNOWN")

    def log(self, label, **detail):
        self.record["events"].append(dict(time=time.time(), state=label, **detail))
        sw.save(self.folder / "session.json", self.record)
        print(label, flush=True)

    def request(self, cmd, limit=0):
        with socket.create_connection((self.host, self.port), self.timeout) as sock:
            sock.sendall((cmd + "\r\n").encode("ascii"))
            if limit:
                with sock.makefile("rb") as stream:
                    line = stream.readline(limit)
                    require(line.endswith(b"\n"), "incomplete T16C reply")
                    return line.strip()
            time.sleep(.25)

    def observe(self):
        for attempt in range(self.retries + 1):
            try:
                jpeg = bytes.fromhex(self.request("pixelPeek", 1024002).decode("ascii"))
                require(jpeg.startswith(b"\xff\xd8") and jpeg.endswith(b"\xff\xd9"), "bad JPEG")
                break
            except (OSError, ValueError):
                if attempt == self.retries:
                    raise
                time.sleep(.3)
        self.text = subprocess.run([".local/ocr"], input=jpeg, capture_output=True,
                                   check=True, timeout=15).stdout.decode()
        label = state(self.text)
        self.log(label, image_sha256=sw.sha(jpeg))
        if label != "FTPD_RUNNING":
            Path(".local/current.jpg").write_bytes(jpeg)
            Path(".local/current.txt").write_text(self.text)
        return label

    def wait(self, *expected, seconds=12):
        deadline = time.monotonic() + seconds
        while True:
            screen = self.observe()
            if screen in expected:
                return screen
            if time.monotonic() >= deadline:
                raise TimeoutError(f"expected {expected}, saw {screen}")
            time.sleep(.4)

    def click(self, key, before, *after):
        require(self.observe() == before, f"expected {before}")
        self.log("REQUEST", button=key, source=before)
        self.request("click " + key)
        time.sleep(.45)
        return self.wait(*after)

    def menu(self):
        current = self.observe()
        if current == "DBI":
            current = self.click("B", "DBI", "HOME_ALBUM", "HBMENU_READY")
        if current == "HOME_ALBUM":
            current = self.click("A", current, "HBMENU_READY")
        require(current in ("HBMENU_READY", "NETLOADER_WAITING"), "need applet hbmenu")
        if current == "HBMENU_READY":
            self.click("Y", current, "NETLOADER_WAITING")
        require(self.observe() == "NETLOADER_WAITING", "NetLoader not confirmed")
        require(re.search(r"(?<![.0-9])" + re.escape(self.host) + r"(?![.0-9])",
                          self.text.replace(" ", "")), "NetLoader host mismatch")

    def launch(self, probe):
        require(probe in ("hdls", "fixture-hdls", "application-context", "ftpd"), "unsupported probe")
        ftp = probe == "ftpd"
        path = Path(self.cfg.get("ftpd", ".local/ftpd-classic.nro")) if ftp else (
            sw.PROBES / "build" / (probe + ".nro"))
        digest = FTPD if ftp else sw.HASH[probe + ".nro"]
        require(sw.sha(path.read_bytes()) == digest, "unexpected NRO")
        stage = f"sw-{probe}-{uuid.uuid4().hex}.nro"
        remote = sw.ROOT.removeprefix("/switch/") + stage
        info = dict(probe=probe, sha256=digest, stage=stage, session=self.folder.name,
                    context="applet", remote=remote)
        exe = self.cfg.get("nxlink", "/opt/devkitpro/tools/bin/nxlink")
        retries = self.cfg.get("nxlink_retries", 5)
        timeout = self.cfg.get("nxlink_timeout", 60)
        require(1 <= retries <= 5 and 1 <= timeout <= 90, "nxlink limits")
        self.menu()
        require(sw.sha(path.read_bytes()) == digest, "NRO changed")
        self.log("NRO_TRANSFERRING", **info)
        if not ftp:
            sw.save(ACTIVE, info)
        with (self.folder / "nxlink.log").open("xb") as out:
            result = subprocess.run([exe, "--address", self.host, "--retries", str(retries),
                                     "--path", remote, str(path)], stdout=out,
                                    stderr=subprocess.STDOUT, timeout=timeout)
        self.log("NXLINK_EXIT", code=result.returncode)
        result.check_returncode()
        expected = {"hdls": "HDLS", "fixture-hdls": "HDLS", "application-context": "APPLICATION", "ftpd": "FTPD_RUNNING"}
        self.wait(expected[probe], seconds=18)
        if not ftp:
            self.log("TEST_RUNNING", probe=probe)
        return info

    def export(self):
        info = json.loads(ACTIVE.read_text())
        self.wait("TEST_COMPLETED", "SAVED", seconds=15)
        if self.observe() == "TEST_COMPLETED":
            self.click("X", "TEST_COMPLETED", "SAVED")
        require(self.observe() == "SAVED", "save unconfirmed")
        text = re.sub(r"\s", "", self.text.lower())
        found = set(re.findall(re.escape(info["probe"]) + r"-[0-9]{1,20}\.log", text))
        require(found, "verify saved filename")
        info["candidates"] = sorted(found)
        info["saved"] = found.pop()
        sw.save(ACTIVE, info)
        self.click("PLUS", "SAVED", "HBMENU_READY")

    def retrieve(self):
        info = json.loads(ACTIVE.read_text())
        name = info["saved"]
        require(sw.LOG.fullmatch(name) and name.startswith(info["probe"] + "-"), "log identity")
        try:
            if self.observe() != "FTPD_RUNNING":
                server = self.launch("ftpd")
            else:
                server = None
            ftp = sw.connect(self.cfg)
            try:
                snapshot = sw.inventory(ftp)
                require(snapshot, "missing log")
                # Vision may confuse digits. Never substitute an older session.
                if server:
                    require(snapshot.get(server["stage"]) == FTPD, "FTPD stage mismatch")
                matches = [n for n in info.get("candidates", [name]) if n in snapshot
                           and not any(self.base.glob("*/" + n))]
                require(len(matches) <= 1, "multiple matching exports")
                if matches:
                    info["saved"] = name = matches[0]
                    sw.save(ACTIVE, info)
                elif name in snapshot:
                    raise ValueError("session already collected")
                else:
                    candidates = [n for n in snapshot if sw.LOG.fullmatch(n)
                                  and n.startswith(info["probe"] + "-")
                                  and not any(self.base.glob("*/" + n))]
                    require(len(candidates) == 1, "ambiguous export")
                    actual = candidates[0]
                    print("OCR", name, "SD", actual)
                    a, b = (sw.LOG.fullmatch(n)[2] for n in (actual, name))
                    require(len(a) == len(b) and sum(x != y for x,y in zip(a,b)) <= 2,
                            "verify saved tick")
                    info["ocr"] = name
                    info["saved"] = name = actual
                    sw.save(ACTIVE, info)
                subset = {k: v for k, v in snapshot.items() if k in (name, info["stage"])}
                sw.collect(ftp, self.base, subset, self.cfg, info)
                self.log("EVIDENCE_COLLECTED", sha256=snapshot[name])
            finally:
                ftp.close()
        finally:
            if self.observe() == "FTPD_RUNNING":
                self.click("PLUS", "FTPD_RUNNING", "HBMENU_READY")
        require(self.observe() == "HBMENU_READY", "return unconfirmed")


def run(c, action):
    version = c.request("getVersion", 64).decode()
    require(re.fullmatch(r"\d+(\.\d+)+", version), "T16C version")
    c.log("T16C", version=version)
    if action == "status":
        c.observe()
    elif action == "ready":
        c.menu()
    elif action in ("hdls", "fixture-hdls", "application-context"):
        c.launch(action)
    elif action == "attach":
        c.click("X", "HDLS", "NEUTRAL", "CLEANUP", "TEST_COMPLETED")
    elif action == "sequence":
        c.click("Y", "NEUTRAL", "CLEANUP", "TEST_COMPLETED")
    elif action == "snapshot":
        c.click("X", "APPLICATION", "SNAPSHOT")
        c.click("PLUS", "SNAPSHOT", "TEST_COMPLETED")
    elif action == "export":
        c.export()
    elif action == "retrieve":
        c.retrieve()


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices="status ready hdls fixture-hdls attach sequence export retrieve application-context snapshot".split())
    parser.add_argument("--safe", action="store_true")
    args = parser.parse_args()
    require(args.safe or args.action == "status", "confirm supervised safe conditions")
    console = Console(json.loads(Path(".local/switch.json").read_text()))
    try:
        run(console, args.action)
        console.record["verdict"] = "PASS"
        console.log("COMMAND_COMPLETE", action=args.action)
    except Exception as exc:
        console.record["verdict"] = "FAIL"
        console.log("ERROR", error=str(exc))
        raise
