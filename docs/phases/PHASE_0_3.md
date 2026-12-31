# Phase 0.3 — Nintendo Switch technical feasibility

**DEFER.** The owner authorized Phase 0.3 with a fixed target and independent USB, HDLS, application and lifecycle investigation. The current evidence is the macOS baseline, source review, reproducible Switch cross-builds and host simulation. Physical traces now cover USB visibility, HDLS and application presence across a supervised game lifecycle. See the dated checkpoints below.

## Target and preflight

Observed host is Mac17,3 Apple M5 arm64, macOS 27.3 (26C62). The target reported by the owner is Switch OLED, HOS 22.5.0, Atmosphère 1.12.1, emuMMC, stock clocks, original Xbox/PC G923 with original three pedals and direct dock USB. Mario Kart 8 Deluxe is the smoke-test candidate. Record actual console versions, loader context, attached hardware, running sysmodules and anomalies with the first physical trace. Git repository absent. No packages installed or updated.

Package | Installed revision
---|---
devkitPro package manager | pacman 6.0.2-2
devkitA64 | r30-1
GCC | 16.1.0-1
Binutils, ld.bfd and readelf | 2.46.0-1
newlib | 4.6.0.20260123-4
devkitA64 rules | 1.1.1-1
libnx | 4.12.0-1
switch-tools, elf2nro, nacptool and nxlink | 1.13.1-1
GNU Make, Python and Apple clang | 3.81, 3.13.2 and 21.0.0 (clang-2100.5.3.3)

Local cross tools are arm64 and invoked from `/opt/devkitpro`. The current NRO builds use the preinstalled libnx runtime and newlib. The approval basis is the owner's express authorization to develop and compile NRO experiments with devkitPro/libnx, for private testing. Independent C was written for the experiments. No driver, example, external implementation, icon or dependency source was imported. Libnx upstream tag v4.12.0 at `7644c9b26099aa2d2145bc72a21ee24190e92085` is the source reference for the installed package. Preserve its ISC copyright and permission text with local artifacts. Binary distribution would require linked-file and runtime notices review, including newlib and GCC runtime licenses. The packagers are host tools. Atmosphère is the target environment and source reference. [libnx tag](https://github.com/switchbrew/libnx/tree/7644c9b26099aa2d2145bc72a21ee24190e92085) · [Libnx notice](../../experiments/switch-feasibility/NOTICE-libnx.txt) · [Source and license audit](../research/REPOSITORY_AUDIT.md)

Atmosphère 1.11.2 documents basic HOS 22.5.0 support. Installed headers and corresponding libnx source expose the candidate USB HS, HDLS and PM calls. Their major-version branches cover the expected API paths at 22.5.0. The effective service access, host context, IPC result and runtime ABI remain physical-test questions. The SDK's argv-only `nxlinkSetup` links without socket calls. Copy through the owner's existing SD workflow. [Atmosphère changelog](https://github.com/Atmosphere-NX/Atmosphere/blob/6b0c077b4c608a3a2ee712b8dc35fee87ceb62e8/docs/changelog.md) · [libnx USB source](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/usbhs.c) · [libnx HDLS source](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/hiddbg.c)

## Probes and test gates

PoC | State and next evidence
---|---
A USB discovery | `usb-discovery.nro` inventory only. Opens usb:hs, records all Logitech visibility, exact C26D/C26E availability, acquired view and events. Uses bounded observation and logs timestamped descriptors and result codes. Successful initialization and baseline must precede docking.
B Physical capture | C26D descriptors recorded. C26E plus one identified, available input interface permits a separate read-only capture build. C26D persistence stops this route. Another Logitech PID or unexplained absence requires identity review. Compare actual transport bytes to macOS fixtures before decoding or mapping.
C Virtual controller | `hdls.nro` independent synthetic test. Dedicated FullKey3 Bluetooth-style handle, bounded deliberate sequence, neutral and detach, session release. Npad observations distinguish publish acceptance, controller slot and physical coexistence. No USB module is linked.
D Integration and Mario Kart | Both independent paths require successful evidence. The provisional mapping is left X, A accelerator threshold, B brake threshold and diagnostic digital paddles. Preserve clutch internally. Require stale, invalid or missing input to neutralize before testing a local race.
E Application and resources | `application-context.nro` checks PM permissions, application PID and Program ID, NRO-local applet focus/resume events and a PID recheck. All three probes include before/after process memory-accounting samples. Production budgets require measurements in the relevant resident context.

The [operator runbook](../../experiments/switch-feasibility/README.md) contains the copy, execution, recovery and export steps. Development and evidence stay in [experiments](../../experiments/switch-feasibility/), [host tests](../../tests/switch-feasibility/) and [private evidence](../../evidence/phase-0.3/).

### USB acquisition and lifecycle

The Mac observed 046D:C26D → absence → 046D:C26E in both trials. The dock showed persistent C26D. Acquisition and physical input remain untested. The inventory probe records bus and device IDs, service IDs, declared configurations, interface class triples and endpoint fields. Queries provide sequential snapshots and can miss transients. See the [C26D readiness review](../research/G923_PROTOCOL.md#c26d-readiness--phase-03-static-review-only) for the separately gated proposal. [Mac evidence](PHASE_0_2.md)

The conditional capture uses an exact C26E candidate chosen from the Switch trace, current interface revalidation and one interrupt IN endpoint. `usbHsIfOpenUsbEp` opens the descriptor's endpoint and direction. Use one outstanding async transfer with 0x1000-aligned storage sized for the real endpoint and a distinct request ID. Check result, transfer ID, actual size and session identity before accepting bytes. A local wait timeout establishes only that the application deadline elapsed. Treat any later matching transfer report separately. On timeout or removal invalidate the generation, stop submitting and keep transfer storage intact while resolving outstanding ownership. On modern HOS `usbHsEpClose` sends the endpoint Close command and discards its result before releasing the local object. This public wrapper cannot supply evidence of acknowledged cancellation. Verify bounded disconnect, close and subsequent availability on the target before reusing that design. Synchronous IPC stalls and service-side cleanup remain open. [libnx USB wrappers](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/usbhs.c) · [USB host interface](https://switchbrew.org/wiki/USB_services#IClientEpSession)

The IN-only proposal is unapproved. Passive host comparison and a safety review of any implicated request remain alternatives. Any mode change or initialization write requires explicit authorization. Do not infer that an NRO service denial applies to a resident module. A resident module is a separate test only if needed. Its installation requires an exact inventory, unique ID, minimal NPDM, file list and rollback submitted for owner approval.

### Input comparison

The macOS witnesses are 39 immutable physical fixtures, 39,152 reports and independent actions. The initial comparisons are byte 0 report ID 01, length 11, little-endian steering in bytes 5–6, released/pressed pedal endpoints 255/0 in bytes 7–9, buttons, hat, paddles, combinations and unknown bytes. The Xbox button is byte 2 mask 0x40. Bytes 3–4 and 10 should remain available for direct comparison. Byte 10 was 05 in the approved Mac recordings. USB framing may differ from IOKit callbacks. Preserve mismatches and original fixture data. Steering 19,912–46,990 represents partial travel. T03 callback intervals median 1.999 ms, p95 4.002 ms and p99 16.003 ms measure host callbacks only. Mac sessions were sometimes silent at rest. The Switch should separately characterize silence at rest and with a held pedal before choosing a staleness deadline. Full normal travel requires a separately confirmed safe trial if needed. [Fixture manifest](../../tests/fixtures/g923-xbox/manifest.json) · [Independent replay verifier](../../tests/characterization/verify_fixtures.py)

### Application detection

`pmdmntGetApplicationProcessId` returns a process identity. The PM Program ID functions identify that process. The NRO records its own AppletType and focus independently on applet events or operator marks. An application PID can coexist with HOME, an applet or a title-hosted NRO. Self notifications cannot establish a different application's foreground state. A background callback can arrive after resume. The pinned Atmosphère implementation exposes one autoclearing process event and consumes shared lifecycle flags on `GetProcessEventInfo`. The NRO tests only whether it can open pm:shell. Avoid subscribing to or draining shared PM notifications. For v1, use [FR-06](../REQUIREMENTS.md#fr-06--automatic-game-profile-selection). Earlier foreground investigations remain historical evidence. [PM event handle and delivery](https://github.com/Atmosphere-NX/Atmosphere/blob/6b0c077b4c608a3a2ee712b8dc35fee87ceb62e8/stratosphere/pm/source/impl/pm_process_tracker.cpp#L183-L191) · [PM process flags](https://github.com/Atmosphere-NX/Atmosphere/blob/6b0c077b4c608a3a2ee712b8dc35fee87ceb62e8/stratosphere/pm/source/impl/pm_process_manager.cpp#L293-L348)

### Resources

Probe | NRO bytes | ELF text bytes | ELF data bytes | ELF bss bytes
---|---:|---:|---:|---:
USB discovery | 237,624 | 197,275 | 15,016 | 223,872
HDLS | 237,624 | 197,714 | 15,216 | 125,968
Application context | 233,528 | 193,001 | 14,952 | 117,840

Fixed experiment costs include libnx startup, console and a 96 KiB in-memory evidence buffer per NRO. Discovery adds bounded descriptor snapshots. HDLS adds 4 KiB transfer memory. Trace volume and polling vary with observed state. The clang host sanitizer test does not measure Switch costs. Linker maps and compiler stack-usage files describe the build, while applet heap, system accounting, threads, handles and CPU need runtime evidence. `UsedMemorySize` is a process-accounting metric. The HDLS log times synchronous publish calls only. Capture-to-publication latency, report frequency and loss require physical and integrated capture. No periodic SD logging. Production allocation counts and instrumentation overhead are open. Retain ≤1/2 MiB RAM, 0.1% detached ceiling, 0.5%/1% active CPU per core, ≤1/2 ms internal latency, zero normal allocations and zero periodic writes. [Budget](../RESOURCE_BUDGET.md)

## Integrity and automated validation

The Phase 0.2 fixture manifest SHA-256 was `032392dae57989e70b3b84e74b1830a4fead517688206a8905198ef36da4be2d` before changes. Replay validates each capture's recorded SHA-256 and independently labeled expectations. The 39 fixtures, 39,152 reports and 11 synthetic tests passed before implementation. Double replay output matched. The final-session digest list also passed. The [private verification log](../../evidence/phase-0.3/host-verification.txt) contains the post-change runs, build comparisons, 11 simulated HDLS lifecycle scenarios and four trace-analysis cases. Integration-specific sizing, normalization, saturation, threshold, stale-input and USB fault tests remain gated by the capture and integration paths. The simulated cases cover HDLS init, work-buffer attach, device attach, publication and ordered cleanup failures.

The intended console footprint is the new `/switch/sys-wheel-phase03/` directory, the explicitly copied NROs and libnx notice, and explicit per-trial log files. The owner will confirm free space, copied artifact digests, emuMMC operation, normal controller behavior, exact additions and rollback. Preservation of protected console files needs an on-console or SD-side inventory. This workspace has no evidence of a console file modification made by the assistant, experimental resident activation, force requests, wheel output/feature reports, USB mode change or firmware modification.

## Independent verdicts

Evaluation | Verdict | Evidence or blocker
---|---|---
Toolchain | PASS | Reproducible AArch64 ELF and NRO builds, local package inventory
USB discovery | PASS | Trial 2 observed attachment and removal
USB mode | PASS | Identity observed as C26D only, capture gate closed
USB descriptors | PASS | C26D current interface and endpoints recorded
USB acquisition | NO-GO | No proven bounded release of a pending C26D request
Physical input | PENDING | IN capture on Switch needed
Cross-platform consistency | PENDING | Switch bytes and operator labels needed
HDLS access | PASS | Applet service, attach, state and cleanup verified
Virtual controller | PASS | One new FullKey slot, 11 witnessed states, slot restored in applet
Offline parser, mapping and replay | PASS | [Recorded C26E inputs](#offline-input-integration) only
End-to-end integration | PENDING | No physical G923 to HDLS path
Game smoke test | DEFERRED | Integrated input and neutralization must pass
Application identity | PASS | PM identity and closure observed in applet trials
Automatic profile selection | PENDING | Resident selection, navigation fallback and neutral transitions unverified
Resource characterization | CONDITIONAL PASS | Static artifacts measured, runtime CPU, memory and latency pending
Lifecycle | CONDITIONAL PASS | Timeout and sequence cleanup verified, sleep and focus loss pending
Coexistence | CONDITIONAL PASS | Joy-Con slot stable throughout sequence, Pro Controller unavailable
Data integrity | PENDING | Phase 0.2 hashes pass, protected console files and final rollback unverified
Automated regression | CONDITIONAL PASS | Host baseline and HDLS session checks pass, conditional integration checks still pending
Safety compliance | CONDITIONAL PASS | Supervised applet trials only, no wheel writes
Phase 0.4 readiness | DEFERRED | USB path, HDLS and runtime lifecycle evidence required

The global verdict stays **DEFER** until target evidence resolves the independent USB and HDLS paths. Review the [ADR updates](../decisions/README.md#phase-03-experiments) with the physical traces before requesting approval for Phase 0.4.

## Infrastructure checkpoint — 2026-12-30 UTC

The [independent workflow](../AUTOMATION.md) verified all three approved local NROs and replayed 39 fixtures with 39,152 reports. The operator confirmed emuMMC, free space, closed games and disconnected wheel. DBI FTP deployed only the libnx notice and USB discovery to a previously absent directory. The returned files matched the approved bytes and SHA-256. Before and after SHA-256 matched for the GH3 NRO, its TOML, sys-clk configuration and sys-clk executable. The private journal remains local. No remote launch or rollback occurred. This checkpoint establishes transfer integrity only. Physical observations and final recovery remain separate gates.

## USB discovery trial 1 — 2026-12-30 UTC

HOS 22.5.0, Atmosphère flag set, hbmenu applet. USB HS init, both event registrations and both event removals succeeded. Service closed normally. The complete 1,186-byte trace ended at 90.031 s with 1,713 samples, maximum all-query gap 52.849 ms. All four initial views were valid and empty, with no changes, no C26D/C26E events and no operator marks. The operator tried wheel X twice. The probe only handles Switch controller prompts. T16C confirmed the export screen, enabled explicit export and return to hbmenu. DBI readback matched the saved size. Original and analysis remain private.

USB service access and evidence collection PASS. Wheel visibility and mode PENDING. A registered filter does not show a device. The operator confirmed direct dock attachment after launching the probe and observed wheel self-calibration. No hub was used. The exact attachment time relative to the 90-second window is unknown. Calibration alone does not establish successful USB enumeration. For a supervised timing check, mark attachment with a Switch controller during observation and correlate the mark with physical attachment and removal. No claim or active initialization.

## USB discovery trial 2 — 2026-12-30 UTC

Same approved USB NRO in applet mode. T16C marked attachment at 3.833 s and removal at 50.686 s. Operator confirmed direct dock connection, calibration, stable rest and subsequent disconnection. Empty baseline, first visible and available 046D:C26D at 21.181 s, still present at the removal mark, absent at 70.009 s. One C26D event, zero C26E events. No acquired interface observed. The 90.011 s session recorded 1,715 samples with a maximum all-query gap of 52.801 ms rounded up. Both event removals succeeded and usb:hs closed. DBI retrieved 5,394 bytes with matching SHA-256 on readback. Private trace retained separately from trial 1.

Current configuration 1, interface 0 alternate 0, class/subclass/protocol FF/47/D0, interrupt IN 0x81 and OUT 0x01, both 64-byte maximum packets and raw interval 1. Availability does not prove acquisition or report delivery. Persistent C26D stops the USB path. No claim, endpoint transfer, mode change or active initialization. Independent HDLS and application context remain pending.

## NetLoader trials — 2026-12-30 UTC

G923 disconnected, games closed, applet hbmenu. Same approved NROs. T16C 2.5 observed the screens. NetLoader launched the tests and FTPD Classic under unique project paths. The three original traces remain private. The downloaded test binaries matched approved hashes. FTPD closed and hbmenu returned after acquisition.

* HDLS neutral hold. The initial OCR check timed out on the word skip. Reinspection confirmed the running probe before X. Four L marks on index 1 (style 4) cover baseline, hold and recovery. The 30-second hold elapsed without Y. Service cleanup and slot restoration confirmed. No sequence claim.
* HDLS sequence. Only index 0 was present initially. Index 1 was a new FullKey. All 11 requested states were read back including A, B, left X ±16000, combined A+B with positive X and final neutral. Exit neutral, detach, handle check, buffer release and original slot set verified. This does not demonstrate simultaneous physical Joy-Con use during the sequence, gameplay or a resident implementation.
* Application context. HOS 22.5.0, applet type 2. All three PM service initializations returned zero. Both start and operator samples showed own_focus=1, APP_PID rc=0x0000020f and pid=0. No Program ID lookup or PID recheck ran. Baseline collection PASS. Positive application identification and foreground discrimination remain PENDING.

USB remains gated at C26D. No new USB trial, active initialization, mode change or Phase 0.4 work.

## Supervised context and Joy-Con follow-up — 2026-12-30 UTC

Original no-game trace reused. Same approved applet NROs on HOS 22.5.0, G923 disconnected. External observations are single T16C getTitleID calls paired with private screen evidence, not process samples. The owner chose the profile. Mario Kart 8 Deluxe stayed at the title screen. No gameplay or settings actions.

Observed state | External title | In-applet PM evidence
---|---|---
Prior no-game baseline | Not sampled | PID 0, rc 0x20F twice
Open, title visible | 0100152000022000 | NRO not running
HOME, Continue available | Same | NRO not running
Album applet over suspended game | Same | PID 154, both services returned 0100152000022000 twice
Return to title screen | Same | NRO not running
HOME after close, Start available | Empty | Subsequent applet PID 0, rc 0x20F twice

At startup and operator snapshot, pm:dmnt supplied the PID, pm:dmnt and pm:info agreed on Program ID, and both PID rechecks matched with rc 0. All three services including pm:shell initialized successfully in both new runs. No lookup after a failed PID query. Applet type 2, own_focus=1 throughout sampled contexts. No focus/resume callbacks recorded. No shared process events consumed. No polling loop. Presence PASS. Foreground classification from title or PID alone FAIL. Screen evidence is a test oracle only. See ADR-009 for the next gate.

The missing HDLS coexistence case was exercised once. Initial indices 0 and 1 persisted, Joy-Con style 0x04 on index 1, new FullKey on index 2. L marks before, during neutral and after cleanup. The running loop checked slot styles during all 11 witnessed states, without logging physical button transitions during pulses. Final neutral, exit neutral, detach and slot restoration verified. Reuse the earlier timeout evidence. Joy-Con coexistence PASS for this applet, Pro Controller PENDING. No synthetic game input.

## USB lifetime gate — host only

**NO-GO for requesting physical IN execution.** [Review and proposed single request](../research/SWITCH_FEASIBILITY.md#c26d-transfer-lifecycle). A successful completion has a report path. An indefinitely silent endpoint, removal or failed report retrieval has no demonstrated bounded release path. Defer acquisition as well. Require a reviewed lifetime guarantee, memory contract and separate owner authorization. Confirm console availability before any use.

15 host-only lifecycle simulations passed within 48 Python tests. Replayed 39 fixtures and 39,152 reports and verified existing artifact hashes. No hardware access, new NRO, USB discovery or HDLS run. Console automation remains unchanged. This gate does not change earlier observations or authorize Phase 0.4.

### Alternative review — NO-GO retained

The [historical timeout claim and alternatives](../research/SWITCH_FEASIBILITY.md#historical-timeout-claim) do not establish a service deadline. The ABI check passed. Host coverage is now 21 lifecycle tests within 54 Python tests, plus replay of 39 fixtures and 39,152 reports. No console access or physical tests. No request for execution approval.

## Offline input integration

[Host experiment](../../experiments/switch-feasibility/offline_input.py) and [regression](../../tests/offline/test_input.py). Run `scripts/phase03 test` from the root with the private Phase 0.2 cases in their original location or FIXTURES. No device required. The existing replay loader checks hashes, capture completeness, target and row metadata. Only C26E joystick ID 1, 11 bytes including ID, observed hat and bit ranges and observed final byte 05 are accepted. The trailing byte's meaning is unknown. Never apply this parser to C26D.

`decode(rid, raw) → Input → fullkey(value) → FullKey` models HDLS button bits and axes, without a service handle, battery, transport or publication. Each frame is rebuilt from scratch. All choices below are experimental.

| Recorded field | Normalization and provisional mapping |
|---|---|
| Steering 5–6 | Little-endian minus 32768. Treat ±200 codes as center to cover observed rest variation. Clamp left X to ±16000, the earlier HDLS test amplitudes. No angle or full-lock inference. Other axes zero. |
| Accelerator, brake, clutch 7–9 | Independent pressure codes 255 minus byte. At 16 or above, accelerator adds A and brake adds B. This uses the original overlap tolerance, not a driving threshold. Clutch remains internal. |
| Face, directional and auxiliary controls | A/B/X/Y by label, hat 0–7 to cardinal or diagonal D-pad, 8 released. Left/right paddles to L/R, LSB/RSB to stick clicks, Menu/View to Plus/Minus. Xbox, wheel Plus/Minus and dial remain internal. No system button. Simultaneous inputs combine by bitwise OR. |

Two passes per fixture matched in capture order. 39,152 reports produced 39,152 states plus 39 explicit terminal neutrals per pass. All 39 recorded final frames were already neutral. Observed steering peaks were −12856 and +14222. Each isolated pedal covered 0–255. The independent [Phase 0.2 observations](PHASE_0_2.md) and unchanged manifest check direction, hat transitions, button cycles, T12 triple overlap windows, and 140 and 833 right/brake/A samples in T19 and its holdout. The SHA-256 fingerprint in the regression locks ordered output after these checks. It does not supply physical expectations.

On EOF or explicit simulated link loss, emit neutral and stop. Malformed input or an I/O exception yields neutral before propagating the error to a consuming caller. No timing inference from quiet callbacks, real watchdog, calibration, USB acquisition or live HDLS integration. Host result only. 61 Python tests including seven new checks, 11 simulated HDLS scenarios and the private fixture verification passed. The [USB review](../research/SWITCH_FEASIBILITY.md#independent-client-cross-check) remains closed at NO-GO.

## Fixture HDLS readiness

**PASS for one supervised applet replay.** No console access during preparation. The [selector](../../experiments/switch-feasibility/fixture_sequence.py) runs on the Mac, checks each private callback against the original manifest and session integrity, then compares the offline conversion to fixed expected fields. Only generated labels, masks and X values are compiled. No private reports, timestamps or session metadata enter the NRO. This tests a derived sequence, not device decoding on Switch.

| Source and zero-based index | Raw steering | Signed displacement | Mapped X | Normalized accelerator / brake / clutch | Expected |
|---|---:|---:|---:|---|---|
| T02 0 | 32694 | −74 | 0 | 0 / 0 / 0 | Neutral |
| T03 6621 | 19912 | −12856 | −12856 | 0 / 0 / 0 | Left |
| T04 3674 | 46990 | +14222 | +14222 | 0 / 0 / 0 | Right |
| T06 253 | 32814 | +46 | 0 | 255 / 0 / 0 | A |
| T07 726 | 32814 | +46 | 0 | 0 / 255 / 0 | B |
| T19 retry 1354 | 35120 | +2352 | +2352 | 0 / 78 / 0 | Physical A plus brake B, right |

Each non-neutral row is immediately followed by its recorded release. In order, indices 13858, 7768, 1028, 966 and 2725 yielded raw 32803, 32814, 32814, 32814 and 32813. All mapped to zero. Steering is centered integer displacement with the provisional dead zone described above. No conversion to degrees or percentage of full travel. Pedal bytes are inverted, including raw brake 177 in the combined sample. Button masks are 0, 1, 2 or 3. Other axes are zero. The original cadence is replaced with 11 steps of 200 ms, nominally 2.2 seconds.

Run `scripts/phase03 fixture-build` with local fixtures. Build target fixture is opt-in. Two builds matched ELF and NRO byte for byte. The 237624-byte fixture-hdls.nro has SHA-256 `cd7e3a1ac09bd9e4521200c5867b2616ffb74276d7d729dd4736f2d78d20ef29`. The hash pins the artifact, not execution permission. Linked HDLS allowlist passed with no USB, networking or PM calls detected. Prior HDLS hash unchanged. 65 Python checks, 11 host HDLS scenarios and all 39152 fixture reports passed. [Run and recovery](../AUTOMATION.md#fixture-hdls).

### Fixture HDLS hardware result — 2026-12-31 UTC

Single authorized run of the pinned fixture-hdls artifact above. Operator confirmed emuMMC, trusted LAN, Joy-Con availability and disconnected wheel. T16C observed applet hbmenu and no active title. NetLoader launched the probe. The fixture screen was checked before X and neutral attachment before Y. All five HDLS service results were zero. All 11 successive FullKey readings matched the table and interleaved releases in order, with strictly increasing sample numbers. Initial slot 0 remained, slot 1 appeared for the replay and disappeared after final neutral, exit-neutral publication and verified detach. CLEANUP confirmed_by_service=1 and RESTORE slots=1. No distinct Joy-Con slot was recorded in this run.

The single new log resolved a one-digit OCR discrepancy through SD listing and internal tick validation. Log digest and staged NRO hash verified. FTPD exited to hbmenu and its port refused a subsequent connection. Originals retained locally. This validates host-derived replay in an applet only. Live C26D input remains NO-GO, resident operation and gameplay are unverified. No repeat authorized.

### Foreground feasibility — static only

[ADR-009 investigation](../research/SWITCH_FEASIBILITY.md#external-foreground-detection) leaves PM identity PASS and external foreground PENDING. Host unittest suites passed 69 tests (11 characterization, 29 switch-feasibility, 18 automation, 11 offline). No new NRO, console trial or HDLS replay. External trial NO-GO pending a qualifying source. C26D acquisition remains NO-GO and Phase 0.3 stays open.

### Cooperative focus timing — INCONCLUSIVE

One supervised application-context launch from hbmenu applet mode with games closed and wheel disconnected. Local SHA-256 matched `e6d161729b962004ae627b0cb98293e9d7532d7bb388a44478a51e7878dc0dbd`. NetLoader and nxlink completed transfer (exit 0). T16C confirmed the application prompt and all three PM initializations displayed zero. The prompt follows the start sample in the code. Its CONTEXT fields and tick were never recovered.

After physical HOME the operator reported HOME with no unambiguous return to the same session. Automation stopped without further console commands. Neither termination nor suspension was established. No POWER step, snapshot, normal exit, export, FTPD launch, SD readback or confirmed return to hbmenu. Private host records and the initial screen were preserved. No callback order, timestamp differences or lost messages can be inferred. The single launch authorization is spent. Do not resume automation from the stale host launch record. ADR-009 remains open, FR-06 PENDING, C26D NO-GO and Phase 0.4 deferred.

## Technical blocker review

Phase 0.3 remains open. Defer 0.4. This review defines evidence gates only. No approved trial needs repeating. Classification applies to the decision in each row. Resolved means the specified fact or criterion is settled, not that a blocked capability passed.

[Mac characterization](PHASE_0_2.md) and [offline replay](#offline-input-integration) establish C26E decoding and provisional mapping for 39 recordings and 39,152 reports. [Dock inventory](#usb-discovery-trial-2--2026-12-30-utc) establishes persistent C26D and removal. [Joy-Con coexistence](#supervised-context-and-joy-con-follow-up--2026-12-30-utc) and [fixture replay](#fixture-hdls-hardware-result--2026-12-31-utc) were separate applet trials. The latter verified 11/11 readbacks, neutral, detach and slot restoration. Neither establishes live input, resident coexistence, Pro Controller behavior or game compatibility.

### A — C26D acquisition remains NO-GO

[E0 static DMA ownership review](../research/DMA_OWNERSHIP.md) is PARTIAL. Mesosphère holds a physical reference for a live device mapping on the inspected path. Neither its use by usb:hs nor retention through final DMA is established. Report Ring removes retrieval IPC only. No E1.

Element | Classification | Decision
---|---|---
Required capability | Blocked | Obtain attributable wheel samples and safely relinquish ownership even if no input arrives.
Evidence | Resolved | FF/47/D0, interrupt IN 0x81, 64-byte maximum. Neither that maximum nor the C26E 11-byte format specifies a C26D report.
Missing guarantee | Blocked | Require version-matched service implementation or authoritative lifecycle contract proving bounded terminal disposition and last DMA access under silence, unplug, ambiguous submission, blocked IPC and process death. [Previous review](../research/SWITCH_FEASIBILITY.md#alternatives) still stands.
Distinct alternative | Blocked | [Managed input review](../research/SWITCH_FEASIBILITY.md#managed-c26d-input-review) closed without a qualifying C26D provider. [Npad state access](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/include/switch/services/hid.h#L1684) illustrates a consumer interface. It supplies no proof of C26D recognition. A helper wrapping the same requests inherits the blocker.
Risk | Blocked | Premature reuse risks memory corruption. Indefinite retention prevents safe shutdown. Translated states may lose pedals, duplicate input or feed back virtual output.
Acceptance | Resolved | For raw access require the above proof, validated sizes, cache ownership and a bounded release sequence. For managed input require device support, physical source isolation, independent controls, freshness, loss and unsubscribe semantics. That route could satisfy functional input only, never certify raw reads. Separately require labeled C26D evidence before decoder reuse.
Next permitted step | Investigable | Inspect provider support tables or service contracts offline only when a concrete source is available. Reject undocumented support. No physical request.
Withdrawal | Deferred | Before submission, abort on any missing guarantee. Future raw path must stop submissions, prove terminal ownership return, release endpoint then interface then service, and only then reclaim storage. On failed proof prohibit reuse or retry. Containment alone cannot justify launch.

### B — FR-06 policy revised, implementation PENDING

Strict focus is no longer a v1 blocker. Verify selection by existing Program ID, general navigation when absent or unmatched, neutral transitions and fault handling. The following matrix records the superseded strict-focus gate only.

#### Historical external focus assessment

Element | Classification | Decision
---|---|---
Required capability | Blocked | An external resident observer must identify the current input recipient and revoke eligibility on focus loss.
Evidence | Resolved | PM identity survived HOME. [Cooperative timing](#cooperative-focus-timing--inconclusive) was inconclusive. No inference about process death, missing callbacks or external ownership.
Missing guarantee | Blocked | No verified, authorized, non-consuming binding between live input ownership and a specific application lifetime with reliable revocation.
Distinct alternative | Blocked | No verified input-routing owner query or private change subscription in reviewed contracts. [Last active Npad and caller styles](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/include/switch/services/hidsys.h#L263-L274) identify a device or capabilities. [Next return destination](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/include/switch/services/applet.h#L2244) predicts navigation. None identifies the current recipient.
Risk | Blocked | A correct snapshot can become stale before publication. Input could reach HOME or an overlay. Unknown, contradictory or stale evidence must invalidate queued input and leave output neutral and inactive.
Acceptance | Resolved | Require documented observer permissions, lifetime binding, revocation or enforced isolation, then independently witnessed play, HOME, overlay, return, closure and signal loss. No shared PM events. No activation based on the [simulation](../research/SWITCH_FEASIBILITY.md#external-foreground-detection).
Contract review | Blocked | [ADR-009](../decisions/README.md#adr-009--input-routing-contract-review) closes this alternative. INPUT ROUTING CONTRACT: NOT ESTABLISHED. Manual selection requires a separate scope decision and safe deactivation.

### Evidence retention decision

Loss of access to the UI is an evidence collection problem. Even a perfect self trace cannot solve external authorization. Require evidence recovery independent of the UI before reconsidering any disruptive timing trial.

Option | Cost and guarantee | Residual risk
---|---|---
Existing RAM and final export | Low runtime overhead, requires return | Entire trace may be inaccessible
Bounded append with durable checkpoints | SD writes and synchronization delay, recover committed prefix without UI | Perturbs timing, torn tail, no observations while suspended
Acknowledged private host stream | IPC/network and collector overhead, acknowledged prefix survives process loss | Disconnection, buffering, privacy and clock alignment
Independent screen timeline | Host storage and sampling delay, visible transitions survive process loss | Cannot establish callback dispatch or emission time

Instrumentation deferred. Require offline recovery of a session-bound, ordered prefix after abrupt interruption without UI return, explicit gap detection and bounded overhead before proposing any repeat. No option supplies missing event origin timestamps. Resident costs, lifecycle, integrity and integrated safety gates above remain outstanding even after USB acquisition is resolved.

### E2.0 — Static protocol and architecture review

[Linux capture boundaries, protocol sources and architecture options](../research/E2_PROTOCOL.md). Prefer independent direct USB development with sys-con as a reference. Buttons and D-pad only for navigation remain proposed. Passive observation without host IN requests cannot resolve C26D input behavior. No physical approval. E0 PARTIAL, USB Transfer Lifecycle NO-GO, E1 deferred, Phase 0.3 OPEN — BLOCKED.

### E2.1 — Linux environment provisioning and preflight

[Ubuntu ARM64 in UTM](../research/E2_1_LINUX_PREFLIGHT.md) passed environment, SSH automation, toolchain and guest `usbmon` checks. USB passthrough is PARTIAL. The preflight captured virtual root hub traffic with the G923 disconnected. E2-A physical capture readiness is NO-GO. USB Transfer Lifecycle NO-GO. Phase 0.3 OPEN — BLOCKED.

### E2.2 — USB passthrough feasibility

[Backend review and generic USB validation plan](../research/E2_2_USB_PASSTHROUGH.md). Apple Virtualization USB capability is available, QEMU/HVF is viable in principle and USB Passthrough Readiness remains PARTIAL. Linux VM Protocol Investigation Feasibility is CONDITIONAL. A supervised generic accessory is the next proposed witness. E2-A Physical Capture Readiness NO-GO, USB Transfer Lifecycle NO-GO, Phase 0.3 OPEN — BLOCKED.

### E2.3 — Generic USB controller validation, Phase A

[The planned Xbox controller 1914 trial](../research/E2_3_GENERIC_USB_CONTROLLER.md) reached the physical authorization gate. The controller stayed disconnected. The read-only inventory, empty capture and monitor startup were exercised. Fusion 26.0.1 is an installed alternative and UTM remains the selected environment. The physical USB verdicts are pending. USB Transfer Lifecycle NO-GO, Phase 0.3 OPEN — BLOCKED, Phase 0.4 DEFERRED.

[E2.3 Phase B, first supervised session](../research/E2_3_GENERIC_USB_CONTROLLER.md#fase-b--primera-sesión-autorizada) confirmed `045e:0b12` in macOS. The assignment menu was visible to the operator and the controller was left unselected. The guest capture and USB event monitor recorded no traffic or attachment for the controller. Removal from macOS and guest observer cleanup were verified. E2.3 Overall PARTIAL, USB Transfer Lifecycle NO-GO, Phase 0.3 OPEN — BLOCKED, Phase 0.4 DEFERRED.

[E2.3 Phase B, second supervised session](../research/E2_3_GENERIC_USB_CONTROLLER.md#fase-b--segundo-ensayo-autorizado) reached UTM accessory assignment. UTM rejected capture of `045e:0b12` for the Apple Virtualization guest. The guest reported no USB events or captured packets. No interface was opened. Removal and observer cleanup were verified. E2.3 Overall FAIL for this controller and backend. USB Transfer Lifecycle NO-GO, Phase 0.3 OPEN — BLOCKED, Phase 0.4 DEFERRED.
