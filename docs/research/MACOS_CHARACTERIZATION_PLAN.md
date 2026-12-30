# R10–R12 — proposed 0.2 runbook (not executed)

Goal: distinguish device modes and label passive input on the M5. No motor test, firmware change, vendor query, driver replacement or OS settings change. Authorization for 0.2, physical clearance and a reviewed capture reader are separate prerequisites.

## Physical gate before connecting

DOCUMENTED [Logitech G923 Xbox guide, p. 4](https://www.logitech.com/assets/65932/3/g923-racing-wheel-qsg.pdf#page=4) describes full travel to both sides and return to center upon connection. Treat reconnection as a fresh hazard. Power alone, mode changes, host sleep/wake, link loss and client crash are UNVERIFIED. Do not deliberately exercise these fault states with active effects.

1. Operator verifies Xbox/PC label, undamaged original supply, wheel firmly clamped, pedals secure, cables routed clear, dry accessible power disconnect outside wheel travel. Clear hands, hair, clothing, objects and bystanders. Close games and output utilities. If any condition fails, stay disconnected.
2. Agree on abort and power cutoff before connection. Only operator connects per manufacturer instructions after clearance. Keep clear throughout calibration. Never hold, restrain or force the rim. Wait for stable rest before touching controls.
3. For repeated or unexpected movement, resistance, abnormal sound, heat, odor, unstable mount, lost monitoring or uncertain state, keep clear and cut supply at the accessible disconnect if safe. Do not reach through the rim or rely on USB removal. Wait for complete rest, isolate USB when safe, record incident and stop. No automatic retry.

## Level 0 — passive inventory

Use a new private local directory for each snapshot. Run first disconnected, then after approved attachment and stable calibration, then after safe removal. These commands inspect registry state. Connection itself is a separate physical event.

```sh
sw_vers > os.txt
uname -m > architecture.txt
system_profiler SPUSBDataType -detailLevel full > usb.txt
ioreg -p IOUSB -l -w 0 > tree.txt
ioreg -r -c IOUSBHostInterface -l -w 0 > interfaces.txt
ioreg -r -c IOHIDDevice -l -w 0 > hid.txt
```

Compare location, time, VID/PID including transient IDs, bcdDevice (not necessarily firmware), configurations, interface numbers, alternate settings, class triples, owner, usage pairs, report descriptor property and exposed endpoint attributes. Preserve exact registry bytes. Record missing fields explicitly. Snapshots can miss transitions. For a second cleared cycle schedule passive registry arrival/removal notifications before connection. Redact unrelated devices and serial numbers in any derived export.

## Level 1 — read only

Only after confirming identity and reviewing the reader for no writes, feature requests, reset or seizure. Prefer native arm64 IOKit/IOHIDManager matching VID, PID, location and joystick usage, [non-seizing open](https://developer.apple.com/documentation/iokit/1588670-iohiddeviceopen) and IOHIDDeviceRegisterInputReportCallback. Retain callback ID separately from bytes to detect ID stripping. Bound buffers using observed descriptor sizes, log truncation and close on removal. HIDAPI shared path with timed reads is an alternative. Raw libusb claims may conflict with Apple ownership. Never detach a system driver. The [Mac audit](G923_PROTOCOL.md) identifies enumeration and input tools as review leads only. No downloaded binary is approved. A reviewed local capture utility still needs preparation before this step.

Operator action | Automated capture and independent expectation
---|---
Rest, center, slow left/right to natural limits, return | Record 10 s neutral, mark angles independently on video, no forced stops. Compare direction, monotonicity, center spread and repeatability
Each pedal released, partial, full, release | Mark physical positions, compare changing channels, polarity and cross-talk. Repeat all pairs and all three together
Each button, hat direction and paddle separately | Log spoken labels and press/release times, derive changed masks without parser. Include wheel plus brake plus paddle and simultaneous buttons
Safe disconnect and separately cleared reconnect | Timestamp removal, end session, compare identity and fresh neutral state. No automatic reopen
Unexpected ID, length or gaps | Preserve original data, flag separately. Compute interarrival median/p95/max and counts per second per ID at rest and motion. Event rate is not USB polling rate

Repeat action sets at least twice. Operator supplies motion and labels. Automate timestamps, storage, consistency checks and summaries. Keep timestamped labels separate from interpretation, have a second review of raw deltas, freeze expectations and reserve one run for blind replay.

## Evidence and decision

Store run manifest (UTC, OS/build, architecture, topology, supply, variant, firmware if known, tool revision, approvals), snapshots, raw binary, index (session, offset, length, ID, monotonic ns, status), action timeline, uncertainties and SHA-256 inventory locally. Do not publish. Accept characterization only with repeatable identity, descriptor coverage or explicit gaps, independently labeled steering, pedals, buttons and paddles, frequency summary, recovery evidence and no unresolved incident. Partial inventory is useful but insufficient for a decoder.

If C26D persists, no readable collection appears, access is denied or endpoint details remain hidden, preserve the error and stop that path. Recheck filters and native architecture offline. Consider a separate Linux/Windows comparison only for a documented macOS blocker.

**Level 2** includes initialization, mode switching, SET_IDLE, ping, feature discovery, output and reset. **Level 3** includes motor enable, gain, spring and effect testing. Both require distinct explicit authorization and prior safety evaluation. Neither belongs to the proposed passive run.
