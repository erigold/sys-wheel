"""Private Phase 0.3 DBI FTP workflow. Run via scripts/phase03."""
import argparse
import ftplib
import hashlib
import ipaddress
import json
import os
import platform
import re
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

PROBES = Path("experiments/switch-feasibility")
sys.path.insert(0, str(PROBES.resolve()))
from fixture_sequence import SELECTION
from summarize_trace import summarize, read_records

ROOT = "/switch/sys-wheel-phase03/"
NOTICE = "NOTICE-libnx.txt"
HASH = {name: digest for digest, name in
        (line.split() for line in (PROBES / "approved.sha256").read_text().splitlines())}
TESTS = ("usb-discovery", "hdls", "application-context")
PROTECTED = ("/switch/gh3-nx/gh3-nx.nro", "/switch/gh3-nx/gh3.toml",
             "/config/sys-clk/config.ini", "/atmosphere/contents/00FF0000636C6BFF/exefs.nsp")
LOG = re.compile(r"(usb-discovery|hdls|fixture-hdls|application-context)-(\d{1,20})\.log")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def local():
    files = {}
    for name in [NOTICE] + [x + ".nro" for x in TESTS]:
        path = PROBES / ("" if name == NOTICE else "build") / name
        data = path.read_bytes()
        require(sha(data) == HASH[name], f"unexpected SHA-256: {name}")
        files[name] = data
    return files


def settings(cfg):
    require(cfg.get("transport") == "ftp" and cfg.get("remote", ROOT) == ROOT, "transport/path")
    host = ipaddress.IPv4Address(cfg["host"])
    require(any(host in ipaddress.ip_network(net) for net in
                ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")), "private LAN required")
    port, timeout, retries = cfg["port"], cfg.get("timeout", 10), cfg.get("retries", 1)
    for n, lo, hi in ((port, 1, 65535), (timeout, 1, 60), (retries, 0, 3)):
        require(type(n) is int and lo <= n <= hi, "invalid connection setting")
    return host, port, timeout, retries


def connect(cfg):
    host, port, timeout, retries = settings(cfg)
    for attempt in range(retries + 1):
        ftp = ftplib.FTP(timeout=timeout)
        try:
            ftp.connect(str(host), port)
            ftp.login()
            return ftp
        except ftplib.all_errors:
            ftp.close()
            if attempt == retries:
                raise
            time.sleep(1)


def names(ftp, directory):
    ftp.cwd(directory)
    items = ftp.nlst()
    ftp.cwd("/")
    if directory == "/switch":
        require(items, "empty switch listing")
    return {x.rstrip("/").split("/")[-1] for x in items} - {".", ".."}


def read(ftp, path, limit=64 << 20):
    ftp.voidcmd("TYPE I")
    size = ftp.size(path)
    require(size is not None and 0 <= size <= limit, f"invalid size {path}")
    # DBI can stream zero padding indefinitely. Close at SIZE, then
    # consume the control reply before issuing another command.
    with ftp.transfercmd("RETR " + path) as sock, sock.makefile("rb") as stream:
        data = stream.read(size)
    try:
        ftp.voidresp()
    except ftplib.error_temp as exc:
        if not str(exc).startswith("426"):
            raise
    require(ftp.size(path) == size, "size changed")
    require(len(data) == size, f"truncated {path}")
    return bytes(data)


def protected(ftp):
    result = {}
    for path in PROTECTED:
        try:
            result[path] = sha(read(ftp, path))
        except ftplib.error_perm as exc:
            if not str(exc).startswith("550"):
                raise
            result[path] = "unconfirmed-550"
    return result


STAGE = re.compile(r"sw-(hdls|fixture-hdls|application-context|ftpd)-[a-f0-9]{32}\.nro")


def inventory(ftp):
    matches = [n for n in names(ftp, "/switch") if n.casefold() == "sys-wheel-phase03"]
    if not matches:
        return None
    require(matches == ["sys-wheel-phase03"], "case collision")
    entries = names(ftp, ROOT.rstrip("/"))
    require(all(n in HASH or STAGE.fullmatch(n) or LOG.fullmatch(n) for n in entries), "unknown file in target")
    return {n: sha(read(ftp, ROOT + n, 1 << 20)) for n in entries}


def save(path, record):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(record, indent=2) + "\n")
    tmp.replace(path)


def session(base, label):
    now = datetime.now(timezone.utc)
    folder = base / (now.strftime("%Y%m%dT%H%M%SZ-") + uuid.uuid4().hex)
    folder.mkdir(parents=True, exist_ok=False)
    return folder, dict(id=folder.name, utc=now.isoformat(), action=label,
                        python=platform.python_version(), host_os=platform.system(),
                        errors=[], verdict="PENDING")


def c26d_observed(data):
    return any(kind in ("IF", "OTHER") and fields.get("vid", "").lower() == "046d"
               and fields.get("pid", "").lower() == "c26d"
               for _, kind, fields in read_records(data))


def probe_checks(probe, rows):
    def entries(kind):
        return [fields for _, event, fields in rows if event == kind]

    services = {e["call"]: e["rc"] for e in entries("RESULT")}
    if probe == "application-context":
        return dict(services=services, contexts=entries("CONTEXT"),
                    pid_queries=entries("APP_PID"), programs=entries("PROGRAM_ID"),
                    rechecks=entries("PID_RECHECK"))

    def slots(stage):
        return {e["index"]: int(e["style"], 16) for e in entries("SLOT") if e["stage"] == stage}

    baseline, during = slots("baseline"), slots("pre-sequence")
    changed = [i for i in during if during[i] != baseline.get(i)]
    restored = len(baseline) == 9 and baseline == slots("after-cleanup")
    checks = entries("ATTACH_CHECK")
    confirmed = (entries("CLEANUP") == [{"confirmed_by_service": "1"}] and
                 bool(checks) and checks[-1]["attached"] == "0" and
                 all(e["expected"] == e["attached"] and int(e["rc"], 16) == 0 for e in checks))
    expected = "neutral A release-A B release-B left center-after-left right center-after-right A-B-right final-neutral".split()
    if probe == "fixture-hdls":
        expected = [label for _, _, label, _, _ in SELECTION]
    witnessed = entries("WITNESS")
    published = entries("PUBLISH")
    ok = (restored and confirmed and len(during) == 9 and len(changed) == 1
          and baseline[changed[0]] == 0 and during[changed[0]] == 1
          and [e["state"] for e in witnessed] == expected
          and [e["state"] for e in published] == ["attach-neutral", *expected, "exit-neutral"]
          and all(int(e["rc"], 16) == 0 for e in published + entries("RESULT"))
          and all(w["index"] == changed[0] and w["buttons"] == p["buttons"]
                  and w["left_x"] == p["left_x"] for w, p in zip(witnessed, published[1:]))
          and all(int(e["buttons"], 16) == 0 and int(e["left_x"]) == 0 for e in published[-2:])
          and rows[-1][2].get("reason") == "sequence-witnessed")
    if ok and probe == "fixture-hdls":
        samples = [int(w["sampling"]) for w in witnessed]
        required = {"hiddbgInitialize", "hiddbgAttachHdlsWorkBuffer", "hiddbgAttachHdlsVirtualDevice",
                    "hiddbgDetachHdlsVirtualDevice", "hiddbgReleaseHdlsWorkBuffer"}
        ok = (services.keys() == required and entries("RESTORE") == [{"slots": "1"}]
              and int(published[0]["buttons"], 16) == int(published[0]["left_x"]) == 0
              and entries("CLOSED") == [{"service": "hid:dbg"}]
              and [c["attached"] for c in checks] == ["1", "1", "0"]
              and all(b > a for a, b in zip(samples, samples[1:]))
              and all(int(w["buttons"], 16) == mask and int(w["left_x"]) == x
                      for w, (_, _, _, mask, x) in zip(witnessed, SELECTION)))
    return dict(services=services, restored=restored, cleanup=confirmed, sequence_verified=ok,
                witnessed=len(witnessed), physical_marks=entries("PHYSICAL_MARK"))


def analyze(data, name):
    probe, tick = LOG.fullmatch(name).groups()
    rows = list(read_records(data))
    _, kind, header = rows[0]
    require(kind == "BEGIN" and header["probe"] == probe and header["run_tick"] == tick
            and header["schema"] == "1", "trace identity")
    if probe == "usb-discovery":
        return summarize(data)
    return dict(header=header, complete=data.endswith(b"\n") and rows[-1][1] == "END" and
                not any(k == "INCOMPLETE" for _, k, _ in rows),
                end=rows[-1][2], records=len(rows), checks=probe_checks(probe, rows))


def collect(ftp, base, snapshot, cfg, launch=None):
    failures = []
    for name in sorted(snapshot):
        match = LOG.fullmatch(name)
        if not match:
            continue
        probe = match[1]
        folder, record = session(base, "collect")
        record.update(test=probe, atmosphere=cfg.get("atmosphere", "unknown"),
                      nro_on_sd=snapshot.get(probe + ".nro"), log=name)
        try:
            data = read(ftp, ROOT + name, 1 << 20)
            (folder / name).write_bytes(data)
            record["sha256"] = sha(data)
            require(sha(data) == snapshot[name], "changed log")
            record["analysis"] = analyze(data, name)
            record["hos"] = record["analysis"]["header"].get("hos", "unknown")
            record["c26d_observed"] = probe == "usb-discovery" and c26d_observed(data)
            if launch:
                record["launch"] = launch
                require(launch["saved"] == name and launch["probe"] == probe and
                        launch["sha256"] == HASH[probe + ".nro"], "launch mismatch")
                record["nro_on_sd"] = snapshot.get(launch["stage"])
                require(record["nro_on_sd"] == launch["sha256"], "staging mismatch")
            else:
                require(record["nro_on_sd"] == HASH[probe + ".nro"], "unverified NRO")
            require(record["analysis"]["complete"], "incomplete trace")
            if probe == "fixture-hdls":
                require(record["analysis"]["checks"]["sequence_verified"],
                        "fixture sequence or cleanup unconfirmed")
            save(folder / "summary.json", dict(test=probe, complete=True,
                 nro_sha256=HASH[probe + ".nro"], c26d_observed=record["c26d_observed"],
                 verdict="PENDING"))
            print(folder, "review required")
        except Exception as exc:
            record["errors"].append(str(exc))
            record["verdict"] = "FAIL"
            failures.append(name)
        finally:
            save(folder / "session.json", record)
    require(not failures, f"review incomplete evidence: {failures}")


def mutate(ftp, args, base, files, before, guards):
    import io
    deploying = args.action == "deploy"
    if not deploying or before is not None:
        if not args.manifest:
            print("Conflict:", before, "requested:", args.test, ROOT)
            raise ValueError("existing directory requires original deployment id")
        require(re.fullmatch(r"\d{8}T\d{6}Z-[a-f0-9]{32}", args.manifest or ""), "manifest id")
        source = base / args.manifest / "session.json"
        old = json.loads(source.read_text())
        require(old["action"] == "deploy" and old["id"] == args.manifest, "deployment required")
        require(old["protected"] == guards, "protected inventory changed")
        require(not (source.parent / "retired").exists(), "retired deployment")
        plan = old["created"]
        require(plan and all(n in HASH and HASH[n] == h for n, h in plan.items()), "invalid ownership")
        require(all(before and before.get(n) == h for n, h in plan.items()), "changed or missing file")
    if deploying:
        source = PROBES
        plan = {n: HASH[n] for n in (NOTICE, args.test + ".nro")}
        if before is not None:
            require(before.get(NOTICE) == HASH[NOTICE], "missing notice")
            del plan[NOTICE]
    for n in plan:
        print("CREATE" if deploying else "DELETE", source if not deploying else
              source / ("" if n == NOTICE else "build") / n, ROOT+n, len(files[n]), plan[n])
    print("Check name conflicts, protected inventory, SIZE + SHA-256 readback. Existing:", before)
    if deploying:
        require(not set(plan).intersection(before or {}), "target already exists")
    elif NOTICE in plan:
        require(not (set(before) & set(HASH) - set(plan)), "remove later deployments first")
    if not args.apply:
        return
    require("unconfirmed-550" not in guards.values(), "incomplete protected inventory")
    require(args.safe, "confirm safety and free space")
    folder, record = session(base, args.action)
    print("session", folder.name)
    path = folder / "session.json"
    record.update(before=before, protected=guards, planned=plan, created={}, removed=[])
    save(path, record)
    try:
        require(inventory(ftp) == before, "target changed")
        expected = dict(before or {})
        if deploying and before is None:
            ftp.mkd(ROOT.rstrip("/"))
        for n, digest in plan.items():
            require(inventory(ftp) == expected, "concurrent change")
            record["in_progress"] = n
            save(path, record)
            if deploying:
                ftp.storbinary("STOR " + ROOT+n, io.BytesIO(files[n]))
                require(read(ftp, ROOT+n, 1 << 20) == files[n], "readback failed")
                record["created"][n] = expected[n] = digest
            else:
                ftp.delete(ROOT+n)
                record["removed"].append(n)
                del expected[n]
            del record["in_progress"]
            save(path, record)
        record["after"] = inventory(ftp)
        require(record["after"] == expected, "inventory mismatch")
        record["protected_after"] = protected(ftp)
        require(record["protected_after"] == guards, "protected data changed")
        record["verdict"] = "PASS" if "unconfirmed-550" not in guards.values() else "CONDITIONAL PASS"
        if not deploying:
            (source.parent / "retired").touch(exist_ok=False)
        print(record["verdict"], record["after"])
    except Exception as exc:
        record["errors"].append(str(exc))
        record["verdict"] = "FAIL"
        raise
    finally:
        save(path, record)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["verify", "switch-status", "deploy", "rollback", "collect"])
    parser.add_argument("--test", choices=TESTS, default=TESTS[0])
    parser.add_argument("--manifest")
    parser.add_argument("--safe", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.action == "verify":
        local()
        print("Approved hashes verified")
        return
    cfg = json.loads(Path(".local/switch.json").read_text())
    base = Path(cfg.get("evidence", "evidence/phase-0.3")).resolve()
    require(base.is_relative_to(Path("evidence").resolve()), "private evidence directory required")
    ftp = connect(cfg)
    try:
        snapshot = inventory(ftp)
        if args.action == "collect":
            require(snapshot and any(LOG.fullmatch(n) for n in snapshot), "no exported logs")
            collect(ftp, base, snapshot, cfg)
        else:
            guards = protected(ftp)
            print("Protected", guards, "Target", snapshot)
            if args.action != "switch-status":
                mutate(ftp, args, base, local(), snapshot, guards)
    finally:
        ftp.close()


if __name__ == "__main__":
    main()
