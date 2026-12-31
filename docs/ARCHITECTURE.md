# Proposed boundaries

One USB owner → backend → G923 codec → calibrated core state → active mapping → Switch input publisher. A separate safety gate controls device output. All platform capabilities remain hypotheses until demonstrated.

## Responsibilities

- Backends expose discovery and descriptors, exclusive claim/release, bounded read/write with timeout, cancellation and timestamped lifecycle events. Return length and explicit status including busy, timeout, removal and malformed transfer. macOS investigates HIDAPI, libusb and IOKit. Switch investigates usbHs. Mock uses a virtual clock, scripted faults and replay with writes captured in memory.
- Driver matches evidence-backed identities, negotiates initialization, describes capabilities, checks report framing, decodes raw fields, encodes permitted commands and reports device errors. No title knowledge. No assumed PID, transport mode or handshake.
- Portable core takes a capability record and decoded samples, applies physical calibration, normalizes, evaluates mappings and proposes optional effects. Separate safety logic validates requests. No OS, USB API or UI dependency. Prefer simple bounded records over a plugin framework.
- Resident sys-wheel owns gameplay USB, event handling, profile selection, HID publication, safety supervision and minimal diagnostic IPC. No rendering, SDL, editors, test frameworks, heavy parsers or continuous logging. Start with event-driven processing, fixed buffers, minimal threads and no pinned core.
- Host CLI enumerates, captures descriptors and reports, investigates protocol, labels fixtures, replays and runs controlled diagnostics. Share portable codec and transformations where practical. Keep capture storage and test tooling on host.
- sys-wheel-tools NRO provides USB diagnostics, live values, calibration, profile editing, bounded capture, metrics and explicit export. Controlled force tests require separate approval. Connected mode queries versioned snapshots and submits validated configuration through IPC only. No raw USB passthrough.

## Ownership and transitions

Standalone NRO claims directly only with resident absent or after confirmed quiescence, cancellation and release. Require exclusive platform claim, otherwise disable standalone overlap. Busy or uncertain means refuse access. Connected mode leaves ownership unchanged. On exit close sessions, cancel pending work and release owned handles. On client death require confirmed OS cleanup before resident reacquisition. A timeout alone never transfers ownership.

Start inactive. On claim establish a fresh session generation, verify identity and safe initialization, then require a resolved [FR-06 selection](REQUIREMENTS.md#fr-06--automatic-game-profile-selection), validated profile and fresh input before publishing. On invalidation revoke output, neutralize or withdraw controller, invalidate queued generations and apply the [safety sequence](SAFETY.md). Retry with bounded backoff only after release. Test host death and stale callbacks in 0.3.

## Configuration

- Device record holds measured capabilities, axis ranges, minima, maxima, center, inversion and reusable calibration.
- System record controls safety ceilings, logging, diagnostics, global limits and error policy.
- The general navigation profile covers confirmed absence or an unmatched Program ID. A game record binds verified Program ID to logical rotation, sensitivity, dead zones, curves, buttons, pedal modes and thresholds. Optional fields request centering, resistance, damping, intensity and rumble translation within system limits only.

Validate schema version, size, ranges, finite values and identity before activation. Reject duplicate or unsupported fields and attempts to override safety. Neutralize before replacing the sole resident profile. Keep editing, backup and recovery outside gameplay. Corruption requires explicit restoration and validation.

Candidate | Editing and validation | Expected resident cost and recovery
---|---|---
TOML | Readable typed sections, restrict syntax | Parser complexity, restore validated prior revision
JSON | Widely editable, explicit schema checks | Tree allocations unless bounded streaming, reject partial documents
INI | Simple flat edits, define typing and duplicate rules | Small subset possible, migration needs explicit version
Restricted text | Easy small records, custom grammar tests | Bounded scan, maintain migration tooling
Compiled | External editor/compiler, versioned layout | Predictable reads, check length and integrity, regenerate from source

Measure costs before selection.

## Repository evolution

Keep short specifications flat under docs, with decision and phase histories separate. Split research, protocols and compatibility when evidence accumulates. Create core, drivers/logitech/g923, platform/{macos,switch,mock}, apps/{host-cli,diagnostics-nro,sysmodule}, profiles, tools and tests by suite only with real content. Add workflows when runnable.

## Phase 0.1 constraints (proposed)

Separate USB identity changes from HID collection selection. Treat any re-enumeration as a new generation. Joystick and vendor reports may share an interface. Do not treat a deadline as cancellation or release buffers still owned by the service. See [mode evidence](research/G923_PROTOCOL.md) and [Switch probes](research/SWITCH_FEASIBILITY.md).
