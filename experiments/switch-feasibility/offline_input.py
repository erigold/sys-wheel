"""Phase 0.3 host experiment for recorded C26E joystick callbacks only."""
from typing import NamedTuple

# Bit order within the characterized fields, starting at the least significant bit.
FIELDS = ((1, 4, ("A", "B", "X", "Y")),
          (2, 0, ("RightPaddle", "LeftPaddle", "Menu", "View", "RSB", "LSB", "Xbox")),
          (3, 6, ("Plus", "Minus")),
          (4, 0, ("DialCW", "DialCCW", "DialPress")))
HAT = ("Up", "UpRight", "Right", "DownRight", "Down", "DownLeft", "Left", "UpLeft", "")
# libnx HidNpadButton bits. Leave system and unassigned controls internal.
BUTTONS = {"A": 1, "B": 2, "X": 4, "Y": 8, "LSB": 16, "RSB": 32,
           "LeftPaddle": 64, "RightPaddle": 128, "Menu": 1024, "View": 2048}
DPAD = {"Left": 4096, "Up": 8192, "Right": 16384, "Down": 32768}


class Input(NamedTuple):
    steering: int  # signed code displacement, no physical angle calibration
    accelerator: int
    brake: int
    clutch: int
    pressed: frozenset
    hat: str


class FullKey(NamedTuple):
    buttons: int = 0
    left_x: int = 0
    left_y: int = 0
    right_x: int = 0
    right_y: int = 0


NEUTRAL = FullKey()


def decode(rid, raw):
    if type(rid) is not int or rid != 1 or not isinstance(raw, bytes) or len(raw) != 11 or raw[0] != 1:
        raise ValueError("expected C26E ID 1 and 11 bytes")
    hat = raw[1] & 15
    if hat > 8 or raw[2] & 0x80 or raw[3] & 0x3f or raw[4] & 0xf8 or raw[10] != 5:
        raise ValueError("outside characterized C26E layout")
    pressed = frozenset(name for offset, shift, names in FIELDS
                        for bit, name in enumerate(names, shift) if raw[offset] & (1 << bit))
    delta = int.from_bytes(raw[5:7], "little") - 32768
    return Input(0 if abs(delta) <= 200 else delta,
                 255 - raw[7], 255 - raw[8], 255 - raw[9], pressed, HAT[hat])


def fullkey(value):
    buttons = sum(BUTTONS.get(name, 0) for name in value.pressed)
    for direction, mask in DPAD.items():
        if direction in value.hat:
            buttons |= mask
    if value.accelerator >= 16:
        buttons |= BUTTONS["A"]
    if value.brake >= 16:
        buttons |= BUTTONS["B"]
    return FullKey(buttons, max(-16000, min(16000, value.steering)))


def states(rows):
    """One state per valid row plus explicit neutral on EOF, loss or bad input."""
    try:
        for row in rows:
            if row is None:  # explicit link loss, never inferred from callback gaps
                break
            _, rid, raw = row
            yield fullkey(decode(rid, raw))
    except (ValueError, TypeError, OSError):
        yield NEUTRAL
        raise
    yield NEUTRAL
