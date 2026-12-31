"""Compile a fixed, private C26E selection into a tiny FullKey initializer."""
import json
import os
from pathlib import Path

from offline_input import FullKey, decode, fullkey

# Hand-checked run, zero-based callback, action, expected button mask and X.
# These values are an oracle for the conversion, not the source of the C states.
SELECTION = (
    ("T02", 0, "neutral", 0, 0),
    ("T03", 6621, "left", 0, -12856),
    ("T03", 13858, "center-after-left", 0, 0),
    ("T04", 3674, "right", 0, 14222),
    ("T04", 7768, "center-after-right", 0, 0),
    ("T06", 253, "A", 1, 0),
    ("T06", 1028, "release-A", 0, 0),
    ("T07", 726, "B", 2, 0),
    ("T07", 966, "release-B", 0, 0),
    ("T19-SteeringBrakeA-retry", 1354, "A-B-right", 3, 2352),
    ("T19-SteeringBrakeA-retry", 2725, "final-neutral", 0, 0),
)


def initializer():
    from session import replay
    manifest = json.loads(Path("tests/fixtures/g923-xbox/manifest.json").read_text())
    root = Path(os.environ.get("FIXTURES") or manifest["source"])
    cases = {case["run"] for case in manifest["cases"]}
    lines = []
    previous = None
    for name, index, label, mask, x in SELECTION:
        if previous != name:
            if name not in cases:
                raise ValueError("unlisted fixture")
            meta, rows = replay(root / name)
            if meta["origin"] != "hardware":
                raise ValueError("expected physical fixture")
            previous = name
        _, rid, data = rows[index]
        key = fullkey(decode(rid, data))
        if key != FullKey(mask, x):
            raise ValueError(f"unexpected conversion for {name} at {index}")
        lines.append(f'    {{"{label}", {key.buttons}, {key.left_x}}},')
    return "\n".join(lines)


if __name__ == "__main__":
    print(initializer())
