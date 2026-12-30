"""Summarize USB descriptor observations without assigning an interface owner."""
import argparse
import hashlib
import json
from pathlib import Path


def read_records(data):
    previous = -1
    for line in data.decode("ascii").splitlines():
        tick, kind, *items = line.split()
        tick = int(tick)
        if tick < previous:
            raise ValueError("timestamps are out of order")
        previous = tick
        fields = ({"reason": "trace_limit"} if kind == "INCOMPLETE" and items == ["trace_limit"]
                  else dict(item.split("=", 1) for item in items))
        yield tick, kind, fields


def summarize(data):
    rows = iter(read_records(data))
    _, kind, header = next(rows)
    if kind != "BEGIN" or header.get("schema") != "1" or header.get("probe") != "usb-discovery":
        raise ValueError("expected a schema 1 usb-discovery trace")
    report = {"sha256": hashlib.sha256(data).hexdigest(), "header": header,
              "complete": False, "marks": [], "identity_observations": [],
              "query_views": [], "sampling": None, "service_results": [],
              "cleanup": [], "accounting": []}
    view = None
    identities = None
    limited = False
    for tick, kind, fields in rows:
        if "end" in report:
            raise ValueError("record after END")
        if kind == "MARK":
            report["marks"].append({"ns": tick, **fields})
        elif kind == "QUERY":
            view = {**fields, "interfaces": [], "other_logitech": []}
            report["query_views"].append(view)
        elif kind == "IF":
            view["interfaces"].append({**fields, "endpoints": []})
        elif kind == "OTHER":
            view["other_logitech"].append(fields)
        elif kind == "EP":
            if fields["row"] != view["interfaces"][-1]["row"]:
                raise ValueError("endpoint row reference")
            view["interfaces"][-1]["endpoints"].append(fields)
        elif kind == "SAMPLING":
            report["sampling"] = fields
        elif kind in {"RESULT", "REGISTER", "VERSION_UNAVAILABLE"}:
            report["service_results"].append({"ns": tick, "kind": kind, **fields})
        elif kind in {"DESTROY", "CLOSED"}:
            report["cleanup"].append({"ns": tick, "kind": kind, **fields})
        elif kind == "ACCOUNTING":
            report["accounting"].append({"ns": tick, **fields})
        elif kind == "INCOMPLETE":
            limited = True
        elif kind == "END":
            report["complete"] = data.endswith(b"\n") and not limited
            report["end"] = fields

    for view in report["query_views"]:
        records = view["interfaces"] + view["other_logitech"]
        valid = view["valid"] == "1"
        if view["source"] == "all-logitech":
            observed = sorted({f"{r['vid']}:{r['pid']}" for r in records}) if valid else None
            if identities != observed or not report["identity_observations"]:
                report["identity_observations"].append({
                    "begin_ns": int(view["begin_ns"]), "end_ns": int(view["end_ns"]),
                    "logitech_ids": observed, "rc": view["rc"],
                })
            identities = observed
        if len(records) != int(view["visible"]):
            report["complete"] = False
        view["uncertain"] = not valid or view["possible_limit"] == "1"
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        result = summarize(args.trace.read_bytes())
    except (UnicodeError, ValueError, IndexError, KeyError, TypeError, StopIteration) as exc:
        raise SystemExit(f"Trace malformed: {exc}") from exc
    print(json.dumps(result, indent=2))
