# Verification plan

For each run retain requirement IDs, revision, configuration, versions, seed, input provenance, expected and observed values, uncertainty, failures and raw artifacts. Mark missing evidence untested. No suites run in foundation.

Tier | Proposed checks | Acceptance evidence
---|---|---
Fully automated | FR-01–04 unit vectors for framing, signedness, limits, calibration, curves, button combinations, pedal thresholds and profile validation | Independent boundary tables including invalid ranges
Fully automated | FR-06 profile transitions with held buttons, steering and pedals across navigation → compatible A → suspended A → compatible B → exit. Include an unmatched ID, lookup failure, corrupt profile and failed neutralization | Navigation on confirmed absence or unmatched ID. Permit A across HOME. Require neutral before each change and only fresh samples after it. No activation on failure or replay of queued state
Fully automated | FR-06–09 scripted backend and IPC, initialization, timeout, truncation, malformed reports, reconnect, profile switch, client death, sleep/resume | Ordered trace, exclusive claim and neutral output on faults
Fully automated | NFR-04 command generation, expiry, saturation, watchdog and fault injection | Mock sink rejects forbidden writes, no claim of motor response
Fully automated | NFR-03 replay regression, corrupted configs, fuzz parsers, static analysis, ASan, UBSan, long randomized sequences | Reproducible seeds, minimized failures and memory diagnostics
Hardware attached | Host CLI on macOS then NRO on Switch, scripted enumeration, repeated reads, replay comparison, IPC snapshots and resource sampling | Export local traces and compare to approved fixtures and [budget](RESOURCE_BUDGET.md)
Physical intervention | FR-02/03/05/08 measured positions, simultaneous pedals, cable removal, sleep and race actions | Synchronized operator labels and video, recovery trace
Human assessment | FR-04/05/06 and NFR-02 steering usability, menus, transitions, coexistence and prolonged gameplay | Per-version review with frame data and incident log

## Golden fixtures

Store immutable binary reports with fixture ID, model and variant, firmware or explicit unknown, capture platform and tool revision, relative monotonic timestamps and units, direction, physical action, expected values and tolerances, source, consent for redistribution and integrity digest. Remove identifying metadata before sharing.

Label actions from independent measurements, video or reviewed manual decoding. Freeze expectations before running the parser. Replay in original order under virtual time and compare each output and transition. Keep synthetic mutations separate. Require independent review for golden changes.

## Automation progression

Evaluate Python/pytest orchestration and GitHub Actions once build targets exist. Run host builds, unit, profile, replay and static checks per change. Schedule sanitizer runs, bounded seeded fuzzing and soak tests. Cross-build for Switch when toolchain use is approved, track binary size trends and publish sanitized evidence only with approval. Hardware runs remain separate, with local export and human gates. No workflow yet.

## Phase 0.1 evidence

Use the [capture matrix](research/MACOS_CHARACTERIZATION_PLAN.md) for FR-01–03 and FR-08. Add offline cases for missing report ID, unknown trailing bytes, generation changes, late completion after timeout and stale telemetry. External tests in the [audit](research/REPOSITORY_AUDIT.md) are research leads only.
