# Phase gates

Every row excludes work beyond its stated scope. Dependencies require evidence and explicit authorization. GO accepts the reviewed scope, CONDITIONAL GO records unresolved conditions, NO-GO blocks on failure, DEFER leaves review pending. No verdict starts work. On rollback preserve evidence, disable the affected path and return to the last approved baseline.

Phase and objective | Depends on | Scope and deliverable / exclusion | Test → acceptance evidence | Risk → rollback trigger | Verdict
---|---|---|---|---|---
0.0 Project Foundation | brief | specifications / no implementation | cross-review → [checklist](phases/PHASE_0_0.md) | conflicting gates → reopen docs | CONDITIONAL GO
0.1 Repository, License & Protocol Research | 0.0 | pinned source and terms matrix / no reuse | reconcile claims → traceable hypotheses and safe investigation plan | unclear rights → isolate source | [CONDITIONAL GO](phases/PHASE_0_1.md)
0.2 macOS Hardware Characterization | 0.1, powered-test clearance | host probe and fixtures / no force commands | repeat controlled actions → reproducible identity and fields | unexpected movement or ambiguous variant → halt trials | [CONDITIONAL GO](phases/PHASE_0_2.md)
0.3 Nintendo Switch Technical Feasibility | 0.2 | isolated USB, virtual input, title, ownership and resource probes / no product | dock, release, sleep and synthetic input → physical traces and baseline | denied service or stale input → remove probe and revisit design | [DEFER](phases/PHASE_0_3.md)
0.4 Architecture & Resource Budget Approval | 0.3 | ADR review and thresholds / no production | review failure paths → signed core choices and measurable limits | missing critical evidence → reopen probe | DEFER
1.0 Core & G923 Driver | 0.4 | portable pipeline and single profile contract / no resident | golden replay and faults → matching vectors and memory report | unsafe init or mismatch → mock only | DEFER
2.0 Diagnostics NRO | 1.0 | standalone calibration and export, simulated IPC / no live resident dependency | compare host traces → matching values and released claim | leaked handles → disable direct access | DEFER
3.0 Minimal Sysmodule | 2.0 | resident and connected NRO, automatic Program ID and navigation profile selection / no force | hotplug, client death and A/B → neutral recovery and resource logs | conflict or overrun → disable resident | DEFER
4.0 Mario Kart 8 Deluxe Integration | 3.0 | one verified profile / no general editor | menu, race, exit → physical mapping and release evidence | wrong title or stuck control → withdraw profile | DEFER
5.0 Per-Game Profile Management | 4.0 | editing, validation and switching / no added game claim | corrupt and switch profiles → inactive fallback and shared calibration trace | stale mapping → restore reviewed configuration | DEFER
6.0 Resource Optimization & Stability | 5.0 | consolidate MVP / no optional features | soak and paired trials → approved limits and coexistence matrix | instability → revert offending change | DEFER
7.0 Basic Force Feedback & Safety | 6.0, independent clearance | qualify level 1 effects separately, separate level 2 review / no rumble | simulated faults then supervised measurements → bounded response and safe loss | unknown stop → FFB 0 and halt | DEFER
8.0 Game Rumble Translation Feasibility | 6.0, qualified safety before actuation | signal study and optional level 3 / no telemetry | correlate events → attributable trace, physical evidence for output | ambiguous signal → disable translation | DEFER
9.0 Additional Game Compatibility | 6.0 | one title at a time / no universal claim | physical matrix → reproduced per-title results | regression → withdraw affected profile | DEFER
10.0 Release Readiness | 6.0 plus gates for included options | candidate, notices and recovery guide / no automatic publication | clean build, restore and regression → reproducible artifacts, rights clearance and MVP evidence | failed gate → hold candidate | DEFER

## Sequencing rationale

Probe platform permissions and safe release before committing to the driver. Start size, timing and allocation records with the first probes, then repeat on each runtime change. Mock IPC breaks the NRO/resident cycle. Move the minimum profile schema to 1.0 so 4.0 can run before the full editor. Use synthetic title transitions for 5.0. Phases 7–9 branch from 6.0 so optional failures cannot hold the base release. Signal research can precede physical output qualification.
