"""Private phase 0.2 evidence. Only read.c may open a device."""
import argparse, collections, hashlib, json, math, os, platform, plistlib
import statistics, subprocess, time, uuid
from pathlib import Path

TARGET = [0x046d, 0xc26e, 1, 4]
FILES = ['raw.bin', 'index.jsonl', 'meta.json', 'events.txt']
VERSION = '0.2.1'
FIELDS = ('idVendor idProduct bcdDevice bDeviceClass bNumConfigurations DeviceSpeed '
          'bInterfaceNumber bInterfaceClass bInterfaceSubClass bInterfaceProtocol '
          'bNumEndpoints bAlternateSetting bConfigurationValue bEndpointAddress '
          'wMaxPacketSize bInterval VendorID ProductID Transport PrimaryUsage '
          'PrimaryUsagePage DeviceUsagePairs ReportDescriptor MaxInputReportSize').split()


def inventory(vid, pid=None):
    rows = []
    def visit(d, parent=False):
        v = d.get('idVendor', d.get('VendorID'))
        p = d.get('idProduct', d.get('ProductID'))
        keep = parent if v is None else v == vid and pid in (None, p)
        if keep:
            fields = {k: d[k] for k in FIELDS if k in d}
            if fields:
                rows.append(fields)
        for child in d.get('IORegistryEntryChildren', []):
            visit(child, keep)
    for cls in ['IOUSBHostDevice', 'IOHIDDevice']:
        data = subprocess.check_output(['ioreg','-a','-r','-c',cls], timeout=5)
        for root in plistlib.loads(data) if data else []:
            visit(root)
    return json.dumps(rows, default=bytes.hex, sort_keys=True)


def observe(a):
    last = None
    deadline = time.monotonic()+a.seconds
    with a.path.open('x') as out:
        while time.monotonic() < deadline:
            start = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
            state = inventory(a.vid, a.pid)
            now = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
            print(start, now, state if last != state else '=', file=out, flush=True)
            if last != state:
                print(now, 'registry change', len(json.loads(state)), flush=True)
            last = state
            time.sleep(.2)


def digest(root):
    return {f: hashlib.sha256((root/f).read_bytes()).hexdigest() for f in FILES}


def store(root, action, lines, origin, start):
    with (root/'raw.bin').open('xb') as raw, (root/'index.jsonl').open('x') as idx:
        for line in lines:
            t, rid, payload = line.split()
            b = bytes.fromhex(payload)
            print(json.dumps([int(t)-start, int(rid), raw.tell(), len(b)]), file=idx)
            raw.write(b)
    return dict(session=uuid.uuid4().hex, version=VERSION, os=platform.mac_ver()[0],
                arch=platform.machine(), target=TARGET, origin=origin, action=action,
                start_ns=start)


def seal(root, meta):
    (root/'meta.json').write_text(json.dumps(meta))
    (root/'sha256.json').write_text(json.dumps(digest(root)))


def capture(a):
    a.path.mkdir(mode=0o700)
    start = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
    with (a.path/'events.txt').open('x') as log:
        with subprocess.Popen([str(a.reader.resolve())], stdout=subprocess.PIPE,
                              text=True, stderr=log, start_new_session=True) as proc:
            import threading
            timer = threading.Timer(a.seconds, proc.terminate)
            timer.start()
            try:
                meta = store(a.path, a.action, proc.stdout, 'hardware', start)
            finally:
                timer.cancel()
                if proc.poll() is None:
                    proc.terminate()
                proc.wait()
    meta.update(exit=proc.returncode, end_ns=time.clock_gettime_ns(time.CLOCK_MONOTONIC))
    seal(a.path, meta)
    print((a.path/'events.txt').read_text())
    if proc.returncode:
        raise SystemExit(proc.returncode)


def replay(root):
    if digest(root) != json.loads((root/'sha256.json').read_text()):
        raise ValueError('integrity')
    m = json.loads((root/'meta.json').read_text())
    if (m['version'] != VERSION or m['target'] != TARGET or m['exit'] != 0 or
        m['origin'] not in ('synthetic','hardware') or m['action'] not in ACTIONS or
        not m['arch'] or not m['os'] or uuid.UUID(m['session']).hex != m['session']):
        raise ValueError('metadata or incomplete run')
    blob = (root/'raw.bin').read_bytes()
    pos, prev, rows = 0, -1, []
    for line in (root/'index.jsonl').read_text().splitlines():
        t, rid, off, n = json.loads(line)
        if not (all(type(x) is int for x in (t,rid,off,n)) and
                0 <= t <= m['end_ns']-m['start_ns'] and t >= prev and
                off == pos and 0 <= rid <= 255 and 0 < n <= 4096 and pos+n <= len(blob)):
            raise ValueError('index')
        rows.append((t,rid,blob[pos:pos+n]))
        pos, prev = pos+n, t
    if not rows or pos != len(blob):
        raise ValueError('empty or incomplete')
    return m, rows


def summary(root):
    m, rows = replay(root)
    gaps = sorted((b[0]-a[0])/1e6 for a,b in zip(rows, rows[1:]))
    duration = (m['end_ns']-m['start_ns'])/1e9
    result = dict(origin=m['origin'], action=m['action'], count=len(rows),
                  callbacks_per_session_second=len(rows)/duration if duration else None,
                  shapes=dict(collections.Counter(f'{r}:{len(b)}' for _,r,b in rows)),
                  consecutive_duplicates=sum(a[1:]==b[1:] for a,b in zip(rows,rows[1:])),
                  unknown=sum(r!=1 for _,r,_ in rows),
                  layout_mismatch=sum(r==1 and (len(b)!=11 or b[0]!=1) for _,r,b in rows))
    if gaps:
        result['callback_ms'] = [statistics.median(gaps),
            *(gaps[math.ceil(q*len(gaps))-1] for q in (.95,.99,1))]
    data = [b for _,r,b in rows if r==1 and len(b)==11 and b[0]==1]
    if data:
        result['byte_ranges'] = [[min(col),max(col)] for col in zip(*data)]
        for endian in ('little','big'):
            vals = [int.from_bytes(b[5:7],endian) for b in data]
            result[endian] = [min(vals),statistics.median(vals),max(vals)]
    return result


ACTIONS = [f'T{i:02}' for i in range(1,23)]
if __name__ == '__main__':
    os.umask(0o077)
    cli = argparse.ArgumentParser()
    sub = cli.add_subparsers(dest='cmd', required=True)
    for name in ('list','watch','capture','validate','summary'):
        p = sub.add_parser(name)
        if name != 'list':
            p.add_argument('path', type=Path)
        if name in ('list','watch'):
            p.add_argument('--vid',type=lambda s:int(s,16),default=TARGET[0])
            p.add_argument('--pid',type=lambda s:int(s,16))
        if name in ('watch','capture'):
            p.add_argument('--seconds',type=int,default=30)
        if name == 'capture':
            p.add_argument('action',choices=ACTIONS)
            p.add_argument('--reader',required=True,type=Path)
    a = cli.parse_args()
    if not 1 <= getattr(a,'seconds',1) <= 3600:
        cli.error('duration outside 1..3600')
    if a.cmd == 'list':
        print(inventory(a.vid,a.pid))
    elif a.cmd == 'watch':
        observe(a)
    elif a.cmd == 'capture':
        capture(a)
    elif a.cmd == 'validate':
        print(replay(a.path)[0])
    else:
        print(json.dumps(summary(a.path)))


def pedal_check(root, expected_action, tolerance, minimum_travel):
    """Compare physical press/release label with the 0.1 hypothesis only."""
    meta, rows = replay(root)
    targets = dict(T06={7}, T07={8}, T08={9}, T09={7,8}, T10={7,9},
                   T11={8,9}, T12={7,8,9})
    if expected_action != meta['action'] or expected_action not in targets:
        raise ValueError('action mismatch')
    if not 0 <= tolerance < minimum_travel <= 255:
        raise ValueError('invalid thresholds')
    data = [b for _,r,b in rows if r == 1]
    if len(data)<3 or any(len(b)!=11 or b[0]!=1 for b in data):
        raise ValueError('insufficient or incompatible samples')
    for col in (7,8,9):
        series = [b[col] for b in data]
        if col in targets[expected_action]:
            if series[0]-min(series)<minimum_travel or abs(series[-1]-series[0])>tolerance:
                return False
        elif max(series)-min(series)>tolerance:
            return False
    return True
