# Phase 0.2 — macOS characterization

**CONDITIONAL GO** for designing bounded Switch probes after explicit approval. Levels 0 and 1 only. Follow the [physical gate](../research/MACOS_CHARACTERIZATION_PLAN.md) before attachment. Stop on anomalous motion, resistance, heat, noise, odor or loss of control. Do not attempt to hold the wheel still.

## A–C preflight

macOS 27.3 (26C62), Apple M5 arm64, Xcode MacOSX.sdk, Apple clang 21.0.0, Python 3.13.2. pytest absent. Native system_profiler advertises SPUSBHostDataType. ioreg USB plane showed two controllers and no peripheral. Filtered inventory empty. No raw inventory of unrelated devices retained.

**CAPTURE TOOL READINESS: PASS** for supervised trials only. [C reader](../../tools/macos-capture/read.c) compiled arm64 with warnings as errors. Source and nm imports reviewed. Manager creates a filtered set without manager open. Exactly one USB 046D:C26E joystick (page 1, usage 4) required, recheck identity and conformance before the only open with options none. Input and removal callbacks, schedule, unschedule and close only. No output, feature, reset, exclusive access or mode APIs. Python reads registry snapshots and invokes only the reviewed reader in the documented procedure. No claim about autonomous firmware or OS traffic.

No match returned 2 without opening other HID devices. One-second registry watch exited normally. Native synthetic test covered byte preservation, termination signal, removal and invalid length. Eleven Python synthetic tests passed. This is a storage and replay check, not physical validation.

## Reproduce from project root, wheel absent

```sh
umask 077
B=$(mktemp -d)
clang -arch arm64 -std=c11 -Wall -Wextra -Werror tools/macos-capture/read.c -framework IOKit -framework CoreFoundation -o "$B/reader"
nm -u "$B/reader" | grep IOHID
clang -arch arm64 -std=c11 -Wall -Wextra -Werror tests/characterization/callback.c -framework IOKit -framework CoreFoundation -o "$B/test"
"$B/test"
PYTHONPATH=tools/macos-capture python3 -B -m unittest discover -s tests/characterization -v
python3 tools/macos-capture/session.py list
python3 tools/macos-capture/session.py watch "$B/watch" --seconds 1
```

## Supervised use only

[Session CLI](../../tools/macos-capture/session.py) list/watch accept optional hexadecimal --vid and --pid. Default Logitech only. Watch records start/end monotonic ns per registry sample and '=' for unchanged observations. Snapshot polling with 200 ms pause plus enumeration time cannot exclude transient identities. Start watch before operator connection. No opening until independent identity and safety confirmation.

After clearance use capture RUN T01 --reader "$B/reader" --seconds 30 with a new private directory per action and only the reviewed binary. Timer sends SIGTERM to stop. Preserve nonzero exits as incidents. Run validate RUN then summary RUN. No automatic reopen. raw.bin preserves callback payload verbatim, index.jsonl rows contain relative ns, separate report ID, offset and byte count. meta.json, events.txt and sha256.json describe each run. Keep operator labels and expectations separate from derived summaries. Callback intervals in ms are median, nearest-rank p95/p99 and maximum. Rate includes reader startup and shutdown. Unknown and layout mismatch counts refer to the 0.1 hypothesis. For T06–T12 call pedal_check with an independent operator label, rest-to-rest motion, tolerance and minimum travel fixed before holdout. No USB polling or end-to-end latency inference.

## Gate register

Assessment | Verdict
---|---
macOS environment | PASS
Capture tool readiness | PASS
Physical safety preparation | PASS
USB discovery | PASS
USB mode characterization | CONDITIONAL PASS
HID shared access | PASS
Input capture | PASS
Steering characterization | CONDITIONAL PASS
Pedal characterization | PASS
Button characterization | PASS
Paddle characterization | PASS
Concurrent inputs | PASS
Reconnection | CONDITIONAL PASS
Report timing | PASS
Golden fixtures | PASS
Automated validation | PASS
Safety compliance | PASS
Phase 0.3 readiness | CONDITIONAL PASS

## First attachment, 2026-12-30 UTC

Private run 20261230T002755Z. Operator confirmed preparation and autonomous sweep with stable return and no anomaly. VERIFIED_HARDWARE registry sequence 046D:C26D (class FF), absent, 046D:C26E (class 00). First sample completions 241597552000 and 242794761000 monotonic ns, roughly 1.20 s apart. Neither exact bus timing nor transition initiator established. No tool-issued switch. C26E at 12 Mb/s, bcdDevice 0x3902, one configuration, IF0 and IF1 HID 03/00/00, two endpoints each, addresses unresolved. HID usage pairs 01/04, FF43/0602, FF43/0604 and FFFD/FD01. Descriptor lengths 168 and 30 bytes. Reader rebuilt from reviewed source. Shared open succeeded. T01 yielded zero callbacks in 12 seconds. Checksums verified, replay correctly rejected empty data. Need a controlled change before interpreting silence.

Operator disclosed a USB hub for this session. Registry confirmed an upstream class 09 hub at 480 Mb/s. G923 downstream link remains 12 Mb/s. Mode transitions and timing apply to this topology only.

T02 operator confirmed center and released pedals. One ID 1 callback, 11 bytes. T03 left excursion and return, 13859 ID 1 callbacks of 11 bytes. Bytes 5–6 showed maximum adjacent step 14 LE vs 65279 BE, supporting LE. Observed 32693 → 19912 → 32803, not travel limits. Operator confirmed stable center and noticeable resistance. No torque measurement or attribution. Use short excursions without holding against return.

T04 right turn and T05 return captured together, operator confirmed stable center. 7769 ID 1 reports, 11 bytes each. LE bytes 5–6 rose from 32893 to 46990 and returned to 32814. Maximum adjacent step 22. Bytes 7–9 stayed FF. Complementary to T03, pending repetition and holdout. No travel or angular calibration claim.

T06 operator confirmed two accelerator cycles and release. SHA-256 replay verified 1029 reports. Only offset 7 changed, all 256 values observed, decreasing with pressure. Two crossings below 40 each followed by recovery above 245. First sample 254, final 255. Bytes 8 and 9 remained 255. Reverse and concurrent isolation pending.

T07 operator confirmed two brake cycles and release. SHA-256 replay verified 967 reports. Only offset 8 changed, all 256 values observed, decreasing with pressure. Two crossings below 200 each followed by recovery above 245. First sample 254, final 255. Bytes 7 and 9 remained 255.

T08 operator confirmed two clutch cycles and release. SHA-256 replay verified 1062 reports. Only offset 9 changed, all 256 values observed, decreasing with pressure. Two crossings below 200 each followed by recovery above 245. First sample 254, final 255. Bytes 7 and 8 remained 255.

T09 verified both orders using original indices 0–431 and T09-retry2 (595 reports). Exclude original remainder and entire T09-retry due to operator corrections. Threshold <240, retry2 brake only → both → accelerator only → neutral, clutch 255 throughout. Final pedal bytes 255/255/255.

T10 retry verified both orders across 891 reports using <240 threshold. Accelerator and clutch overlapped in each cycle, brake remained at 255, final pedal values 255/255/255. Original attempt excluded.

T11 verified both orders across 634 reports using <240 threshold. Brake and clutch overlapped twice, accelerator remained at 255, final pedal values 255/255/255.

T12 verified two three-pedal overlaps in 874 reports. Offsets 7–9 simultaneously below 240 at zero-based indices 80–375 and 583–765. Full release FF/FF/FF at end.

T13-A: 254 reports, two press/release cycles at indices 93/185 and 209/244. Byte 1 toggled 08 → 18 → 08, mask 0x10. Pedals unchanged.

T13-B: 91 reports, two press/release cycles at indices 8/9 and 14/74. Byte 1 toggled 08 → 28 → 08, mask 0x20. Pedals unchanged.

T13-X: 114 reports, two press/release cycles at indices 37/80 and 93/103. Byte 1 toggled 08 → 48 → 08, mask 0x40. Pedals unchanged.

T13-Y: 60 reports, two press/release cycles at indices 16/17 and 34/52. Byte 1 toggled 08 → 88 → 08, mask 0x80. Pedals unchanged.

T13-Menu: 43 reports, two press/release cycles at indices 34/35 and 38/42. Byte 2 toggled 00 → 04 → 00, mask 0x04. Pedals unchanged.

T13-View: 139 reports, two press/release cycles at indices 61/126 and 132/137. Byte 2 toggled 00 → 08 → 00, mask 0x08. Pedals unchanged.

T13-LSB: 46 reports. First callback already pressed, released at 34, pressed at 40 and released at 45. Byte 2 mask 0x20. Pedals unchanged.

T13-RSB: 85 reports, press/release indices 1/82 and 83/84. Byte 2 mask 0x10, distinct from LSB 0x20. Pedals unchanged.

T13-Plus: four reports, byte 3 values 40/00/40/00 hex. All other bytes unchanged. Mask 0x40.

T13-Minus: ten reports, byte 3 mask 0x80. Press/release indices 6/7 and 8/9.

T13-DialPress: four reports, byte 4 values 04/00/04/00 hex. All other bytes unchanged. Mask 0x04.

T13-DialCW: three clockwise detents produced six reports, byte 4 values 01/00 repeated three times with approximately 9–10 ms between each active and neutral callback. Other bytes unchanged.

T13-DialCCW: three counterclockwise detents produced six reports. Byte 4 values 02/00 repeated three times, active-to-neutral callback intervals about 9.8–10.0 ms. Other bytes unchanged.

T14-Up: four reports with byte 1 values 00/08/00/08 hex. Two up presses and releases confirmed.

T14-Right: six reports, two groups with byte 1 value 02 hex alternating with neutral 08. First callback already active.

T14-Down retry: four reports with byte 1 values 04/08/04/08 hex. Two down presses and releases confirmed.

T14-Left: six reports, two groups with byte 1 value 06 hex alternating with neutral 08. First callback already active.

T14-UpRight retry: 21 reports, two 01 hex groups, both with 00 on entry and exit before neutral 08. Transient up observed in both cycles.

T14-DownRight: 14 reports, two diagonal groups with byte 1 value 03 hex, transient 02 on entry and exit, and return to 08.

T14-DownLeft: 45 reports, two diagonal groups with byte 1 value 05 hex, transient 06 on entry and exit, and return to 08.

T14-UpLeft: 16 reports, two diagonal groups with byte 1 value 07 hex, transient 06 and return to 08. Across the labeled T14 trials, the byte 1 low nibble codes are 0 up, 1 up-right, 2 right, 3 down-right, 4 down, 5 down-left, 6 left, 7 up-left and 8 neutral.

T15 left paddle: 55 reports, two active/release groups. Byte 2 mask 0x02. First callback already active.

T16 right paddle: 38 reports, two active/release groups. Byte 2 mask 0x01. First callback already active.

T17 both paddles: 57 reports. Two overlap groups of 20 reports each with byte 2 equal to 03 hex, brief 02 transitions and neutral 00.

T18: 4760 verified reports. Two brake-active groups (<240) of 2212 and 1027 reports with steering maxima 35342 and 35849. Accelerator and clutch stayed 255. Steering baseline 32788 and final 32721, brake released to 255.

T19 first trial: 2820 reports, one observed steering/brake/A overlap (140 reports with steering 35180–35268, brake <240 and A active). No second overlap observed.

T19 retry: 2726 verified reports. Held-out repeat yielded 833 reports with A active, brake <240 and steering 33849–35120 vs initial 32816. Final report neutral buttons and released pedals.

T20: operator confirmed USB unplug. Registry returned empty; removal callback status 0, reader exited 4 as designed. Close returned 0xe00002c2 (kIOReturnBadArgument) after the device had disappeared. Original session hashes verified. Reopen behavior pending T21/T22.

T21 same-port reconnect repeated the observed C26D → absent → C26E sequence. Registry sample completions for C26D and C26E were 4662297456000 and 4663895716000 ns, about 1.60 s apart. Operator confirmed clean autonomous sweep. T22 shared open succeeded after reconnect, but 15 s of untouched rest yielded no callbacks. Use an isolated A press/release to sample neutral after a change.

T22 follow-up: 23 verified reports after reconnect. Twenty with A active, then three neutral reports. Final bytes 01 08 00 00 00 CB 7F FF FF FF 05. Steering 32715 at rest, all pedals FF. Time from reconnection sample to first report includes the operator wait and does not measure device recovery latency.

T13-Xbox: 14 reports, two press/release groups. Byte 2 mask 0x40. First callback already active. Pedals remained released.

## Final evidence and gate

The [fixture manifest](../../tests/fixtures/g923-xbox/manifest.json) indexes 39 private physical recordings without duplicating or editing payloads. Operator labels establish the actions independently. The verifier applies the Phase 0.1 byte hypotheses and regression tolerances directly to raw reports. The T19 repeat and T22 post-reconnect sample are marked as independent repeats. Excluded trials and unreconciled segments remain in the private evidence directory. All original session digests matched. Eleven synthetic tests passed, along with deterministic replay of 39 fixtures and 39,152 reports. Run from the project root.

```sh
PYTHONPATH=tools/macos-capture python3 -B tests/characterization/verify_fixtures.py tests/fixtures/g923-xbox/manifest.json
PYTHONPATH=tools/macos-capture python3 -B -m unittest discover -s tests/characterization -v
```

Report ID 01 and 11-byte layout matched Phase 0.1 in all selected reports. Byte 10 remained 05 in the observed cases, with meaning unresolved. Steering polarity and little-endian storage are supported by opposite excursions. Observed extrema 19912 and 46990 are limited excursions, and physical travel and resolution remain uncalibrated. Independent pedal fields reached 0–255. Samples reflect application callbacks through the USB hub. In T03 the median, nearest-rank p95/p99 and maximum were 1.999, 4.002, 16.003 and 4946.033 ms. Neutral sessions sometimes had no callbacks. Neither event-only transmission, USB polling interval nor physical end-to-end latency was measured.

Phase 0.3 should first verify exact identity, mode transitions and available interfaces at the target dock, then test claim/release and neutral HDLS publication independently. Keep vendor writes outside those probes. If C26D persists, preserve evidence and stop that path. Ambiguous title focus, cancellation semantics, post-removal close handling and Switch resource budgets remain open. Phase 0.3 was not started.

No output/feature writes, USB mode changes by the tool, exclusive claims, motor effects, firmware changes, installs, production code, Switch operations, Git initialization, commits, pushes or publication. Passive observations cannot attribute the automatic mode transition or the felt resistance.
