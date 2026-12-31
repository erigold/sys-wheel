# Open architecture decision records

Each row is one ADR. Context identifies the question. Alternatives pair benefits (+) with drawbacks (−). Costs are hypotheses. Record evidence, rationale, date and supersession on resolution. States are PROPOSED, ACCEPTED, REJECTED or DEFERRED. ADR-009 records the approved v1 policy. Implementation choices remain open.

ADR / context | Alternatives and tradeoffs | Resource impact | Risk | Required evidence | State
---|---|---|---|---|---
001 Code base | sys-con fork +existing structure −coupling / independent +control −effort | inherited footprint vs measured minimum | license conflict | lineage, obligations, baseline | PROPOSED
002 Language | C +explicit layout −manual cleanup / C++ +RAII −runtime scrutiny / mixed +interop −ABI work | code size and heap | lifetime errors | matched builds and fault tests | PROPOSED
003 License | permissive +reuse −limited reciprocity / copyleft +sharing −distribution constraints | no direct runtime cost | incompatible terms | dependency and distribution review | PROPOSED
004 Xbox protocol | standard reports +simpler −possible gaps / vendor or mixed +coverage −state complexity | buffers and transactions | wrong variant or unsafe writes | descriptors and labeled cold-start traces | PROPOSED
005 Host USB | HIDAPI +simple −scope / libusb +transfer control −claim issues / IOKit +native −portability | host buffers and copies | OS ownership | access and cancellation trials | PROPOSED
006 Switch USB | usbHs wrapper +reuse −API limits / direct service +control −maintenance | handles and transfer memory | denied claim | dock transfer and release traces | PROPOSED
007 Virtual input | supported service path +isolation −permissions / existing integration +precedent −coupling | slots and publication cost | stuck input | physical recognition and withdrawal | PROPOSED
008 Rumble | routed events +timing −access / omit +safe −lost feature | queue and wakeups | wrong controller | attributed on/off traces | DEFERRED
009 Title | notifications +low idle −missed events / bounded query +recheck −delay | IPC frequency | stale profile | Program ID, navigation fallback and neutral transition traces | ACCEPTED
010 Profiles | TOML/JSON +tooling −parser / INI/subset +small −grammar / compiled +bounded −editor | peak parse memory | corruption | migration, fuzz and peak measurements | PROPOSED
011 IPC | request/reply +simple −copies / shared snapshots +throughput −synchronization | sessions vs pages | stale clients | death and version mismatch tests | PROPOSED
012 Concurrency | event loop +small −blocking / workers +isolation −races | stacks and switches | watchdog starvation | worst-case stalled I/O trace | PROPOSED
013 Budget | fixed envelope +predictable −rigid / measured tiers +adaptable −matrix | RAM and CPU headroom | hidden peaks | repeated A/B data | PROPOSED
014 Minimum firmware | reference only +testable −narrow / wider range +reach −validation cost | compatibility paths | service drift | physical version matrix | DEFERRED
015 Force safety | disabled +lowest risk −no effects / independently bounded +feedback −qualification | timers and supervision | persistent torque | verified loss and cutoff behavior | PROPOSED
016 Coexistence | refuse conflicts +simple −availability / coordinated release +sharing −complexity | handles and IPC | double claim | load order and crash matrix | PROPOSED
017 Multiple wheels | single +bounded −one player / fixed pool +concurrency −contention | per-device buffers and slots | cross-routing | simultaneous load and unplug isolation | DEFERRED

## Phase 0.1 review

Read each row with the original alternatives, costs, risks and required evidence above. No option formally eliminated, no status change. “Exclude” below applies to the next experiment only. Evidence keys refer to [repositories](../research/REPOSITORY_AUDIT.md) (R), [protocol](../research/G923_PROTOCOL.md) (G), [sys-con](../research/SYSCON_COMPARISON.md) (C), [Switch](../research/SWITCH_FEASIBILITY.md) (S) and [Mac plan](../research/MACOS_CHARACTERIZATION_PLAN.md) (M).

Record | Evidence and preliminary recommendation | Uncertainty and next discriminator
---|---|---
ADR 001 | C shows inherited workers and optional MITM. Probe independent path first | Compare extraction maintenance, rights and A/B cost
ADR 002 | C uses C++ over C APIs. Keep C-compatible records | Compare compiler output, cleanup and stack peaks
ADR 003 | R contains mixed grants. Exclude unknown-rights imports | Resolve notices, linkage and distribution scope
ADR 004 | G separates boot and PC mode. Exclude fixed-PID assumptions | M timed identity and input traces
ADR 005 | G shared HID on M4. Prefer native passive inventory | M5 visibility and callback fidelity vs HIDAPI
ADR 006 | S exposes async endpoints and blocking control. Probe usbHs | Prove cancellation, owner release and alignment costs
ADR 007 | C/S HDLS precedent. Probe FullKey without MITM | Verify slots, latency and title acceptance
ADR 008 | C shows readback and interception. Keep disabled | Attribute signals and measure interception cost
ADR 009 | S offers PID lookup without focus proof. Prefer safe event reconciliation | Measure missed transitions and IPC rate
ADR 010 | C has INI reload. Keep parsing off gameplay path | Compare bounded formats and recovery with same profiles
ADR 011 | C control worker costs stack. Start with bounded snapshots | Check client death, transfer size and session limits
ADR 012 | C/S show timed waits and blocking calls. Isolate blocking operations | Stress cancellation and watchdog scheduling
ADR 013 | S dynamic pools, C static heaps. Retain targets | Measure process and external peaks separately
ADR 014 | S records basic 22.5 support. Limit probes to reference | Additional versions require separate matrix
ADR 015 | G/M calibration and infinite slots. Exclude powered effects | Require independent loss safety and expiry evidence
ADR 016 | C shared program ID and broad grants. Refuse conflicts | Verify unique identity, permissions and load orders
ADR 017 | S slot uncertainty and per-handler costs. Keep one wheel | Quantify isolated failure and aggregate usage later

## Phase 0.2 preflight

[Host evidence](../phases/PHASE_0_2.md) supports C and Python for the experimental tool (002) and native IOHID compilation and absence handling (005). A single run loop plus local timer supports preflight only (012). FFB 0 describes software requests (015), not firmware behavior. No production choice, protocol conclusion, resource extrapolation or ADR status change.

### Phase 0.2 physical results

- 004: Two attachments showed C26D then C26E through the Mac's USB hub. ID 01 and 11-byte layout now have local evidence. The transition initiator, C26D protocol and USB endpoint details remain open.
- 005: Native shared IOKit read worked on the M5, including fresh open after removal and reconnection. Hardware callbacks varied with the action. Post-removal close returned kIOReturnBadArgument.
- 012: One native run loop sufficed for experimental HID. Use later Switch evidence to select the resource and cancellation model.
- 015: The operator observed automatic startup rotation and steering resistance without tool-issued output. Mechanical or firmware origin of the resistance was not established.

002 retains the experimental C/Python distinction. 013 retains the existing Switch budget without extrapolating host observations. 001 and other decisions stay open. No status changes.

## Phase 0.3 experiments

The [phase log](../phases/PHASE_0_3.md) records reproducible builds, source review and host simulation. The experiment provides the following evidence for later decisions. Existing ADR states remain in effect.

ADR | Evidence and provisional implication | Required discriminator
---|---|---
ADR-001 | Original C probes compile against installed libnx using its published APIs. This gives an independent experimental baseline. | Compare resident lifecycle and footprint before selecting production lineage.
ADR-004 | Dock C26D persisted. [Mac C26E replay](../phases/PHASE_0_3.md#offline-input-integration) validates only the recorded layout. | Keep distinct decoders and unknown startup ownership. See [protocol review](../research/G923_PROTOCOL.md#c26d-readiness--phase-03-static-review-only).
ADR-006 | Discovery confirmed IF0 interrupt IN 81. No claim. | NO-GO. Caller ID is not a verified deadline. Separate 64-byte candidate request from page storage. Require verified buffer release on all paths. [Review](../research/SWITCH_FEASIBILITY.md#c26d-transfer-lifecycle).
ADR-007 | HDLS neutral, 11 witnesses and detach verified in applet. [Fixture NRO](../phases/PHASE_0_3.md#fixture-hdls-readiness) prepared from host-validated FullKey fields. All 11 derived states verified in one applet run, with neutral exit and slot restoration. | Keep separate resident and lifecycle gates.
ADR-009 | PM identity persists across HOME. | Select by Program ID under FR-06. Strict focus is optional in v1.
ADR-012 | Separate NROs isolate USB from HDLS. Discovery bounds its event wait. USB endpoint and HDLS IPC remain synchronous at their dispatch boundaries. | A bounded local drain can fail. A resident page cannot cover owner loss. No new submission, cleanup or exit claim on unresolved ownership. Require bounded IPC and teardown evidence before hardware trials.
ADR-013 | Baseline ELF/NRO sizes are recorded with buffers and instrumentation identified. | Measure accounting, CPU, allocations and transfer-to-publication latency under the correct context and compare to A/B baseline.
ADR-014 | HOS 22.5.0 is documented by Atmosphère and installed headers compile the candidate API paths. | Validate actual HOS, Atmosphère and launcher mode on the reference emuMMC before widening the firmware matrix.
ADR-015 | Source and linked USB calls enforce discovery-only behavior. Physical power cutoff and autonomous calibration observation remain part of the operator procedure. | Preserve dock attach records. Review any C26D-mode investigation before requesting a separate control-operation approval.
ADR-016 | Joy-Con slot survived the full sequence and original slots returned. | Pro Controller and resident coexistence remain open.

### ADR-009 — Automatic selection accepted for v1

The owner-approved [FR-06](../REQUIREMENTS.md#fr-06--automatic-game-profile-selection) supersedes the strict foreground gate in the historical notes below. Use application presence and Program ID. A driving mapping may therefore affect HOME or applets while the game is suspended. Confirmed absence or a known ID without a profile selects navigation. Lookup failures remain faults. Neutralize before switching. This decision accepts the policy only. Resident selection and fault recovery remain unverified.

Keep the validated virtual controller available across application changes and neutralize before replacing the mapping. The proposed navigation controls (buttons and D-pad only, no steering or pedals) await approval. [E2.0](../research/E2_PROTOCOL.md#profile-selection-and-process-identity) finds the PM queries sufficient in principle without a SaltyNX dependency. No change to the historical focus findings.

### ADR-009 historical follow-up proposal

Build a standalone test application that reports its **own** focus change and resume callbacks with monotonic timestamps, using [libnx applet hooks](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/include/switch/services/applet.h#L40-L79). Compare HOME and return against single external screen and title observations. Record delayed callbacks or missing transitions. No input publication, game modification, resident installation or shared PM event consumption. This tests timing on a cooperative target only. A production decision still needs a separately reviewed read-only system foreground signal observable from outside the game. Remain neutral on unknown, stale or contradictory state.

### ADR-009 — External focus remains unresolved

[Static review and simulated guard](../research/SWITCH_FEASIBILITY.md#external-foreground-detection) retain the independent witness requirement. Reject shared PM events and PDM history as activation sources. Neither polling faster nor observing cooperative resume repairs missing ownership evidence. Prefer private invalidation plus bounded reconciliation only if isolation and revocation are demonstrated. Otherwise remain neutral and inactive. Reuse the existing cooperative probe for timing only under separate approval.

### ADR-009 — Cooperative HOME observation

The [single supervised attempt](../phases/PHASE_0_3.md#cooperative-focus-timing--inconclusive) reached HOME without a confirmed path back to the running probe. End-of-run export depends on continuity, so missing records cannot distinguish callback loss from loss of access to the trace. Require a demonstrated return path or independently preserved evidence before proposing another timing trial. No external focus inference or change to FR-06.

### ADR-009 — Input routing contract review

**INPUT ROUTING CONTRACT: NOT ESTABLISHED**. Close this alternative on the available evidence. No candidate is VERIFIED. Scope is Switch HOS 22.5.0, libnx 4.12.0 (L), Atmosphère 1.12.1 (A). Switchbrew HID revision 15757 and AM revision 15817 (H) are community descriptions, not platform guarantees. H line numbers refer to the retrieved HTML, with section links for navigation.

[Atmosphère SM](https://github.com/Atmosphere-NX/Atmosphere/blob/6b0c077b4c608a3a2ee712b8dc35fee87ceb62e8/stratosphere/sm/source/impl/sm_service_manager.cpp#L613-L626) checks registration and service access for non-initial processes. A service handle does not establish command authorization or a system applet role. No project resident permissions are assumed. The [A HID client](https://github.com/Atmosphere-NX/Atmosphere/blob/6b0c077b4c608a3a2ee712b8dc35fee87ceb62e8/libraries/libstratosphere/source/hid/hid_api.cpp#L42-L58) initializes Npad and configures IDs and styles. This is client setup, not a passive routing monitor.

Interface and evidence | Documented client and observable result | Assessment of safety and revocation | Class
---|---|---|---
[L AM window commands 1 and 2](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/applet.c#L1271-L1278) | Initialized applet reads cached own AppletResourceUserId (ARUID) or caller ARUID via window controller (6+). | Read only. Relationship gives no live recipient binding or invalidation. Foreground rights command 10 returns no identity. | PARTIAL
[L HID CreateAppletResource](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/hid.c#L800-L812) and [mapping](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/hid.c#L49-L64) | HID client supplies PID and ARUID, receives a resource and read-only memory. | Creates session state. Neither supplied identifier is an observation of the selected recipient. No revocation receipt. | PARTIAL
[H hid:sys 500–503](https://switchbrew.org/wiki/HID_services#SetAppletResourceUserId) and [506](https://switchbrew.org/wiki/HID_services#EnableAppletToGetPadInput), lines 3590–3617, 4681–4705 | System HID control client, exact caller restrictions unverified. Set, register, unregister and enable take ARUID and return no owner. Pad enable is 14+. | Mutating, high interference. Zero on Set is described as following focus, with no returned identity. A disable request supplies no proof of revocation ordering. | UNSUITABLE
[L HID style event 106](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/hid.c#L984-L1003) and [H HOME event 101](https://switchbrew.org/wiki/HID_services#AcquireHomeButtonEventHandle), lines 4646–4649 | HID Npad client or hid:sys client respectively. Handles for style or HOME button state, no recipient. | Subscription, not a snapshot. Private delivery and harmless clearing unproven. Neither signal certifies a completed handoff. | UNSUITABLE
[H AM GetCurrentLibraryApplet](https://switchbrew.org/wiki/Applet_Manager_services#GetCurrentLibraryApplet) and [state event](https://switchbrew.org/wiki/Applet_Manager_services#GetAppletStateChangedEvent), lines 1300–1302, 1398–1403 | Application accessor holder. [L creator path](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/applet.c#L2472-L2475) requires SystemApplet. Returns an applet accessor, separate state event and completion query. | Lifecycle only. [L helper](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/source/services/applet.c#L2531-L2544) requests exit or termination after lookup. Never use as observer. | PARTIAL
[L Hidbus status](https://github.com/switchbrew/libnx/blob/7644c9b26099aa2d2145bc72a21ee24190e92085/nx/include/switch/services/hidbus.h#L112-L122) and [H detector state](https://switchbrew.org/wiki/HID_services#InputDetectorState), lines 8344–8366 | Mapped bus status reader sees entry validity named is_in_focus. Detector layout lists source state and sampling number. [Legacy detector commands](https://switchbrew.org/wiki/HID_services#hid:sys) lines 3989–3993 end at 9.2.0. | Passive fields alone identify no recipient. Current detector access and meaning of opaque bits unverified. No revocation contract. | UNSUITABLE

Decision inference for every row above: none demonstrates a current process receiving pad input or distinguishes gameplay, HOME and overlays. [AM library modes](https://switchbrew.org/wiki/Applet_Manager_services#LibraryAppletMode) (H lines 7385–7408) include partial foreground and no UI. Applet presence cannot settle routing. Across suspension, closure and resume, do not assume that resource lifetime, event delivery or completion coincides with input removal or regrant.

Only a version-matched HID/AM routing contract or provider implementation could establish observer permissions, a non-consuming live recipient set bound to process lifetimes, and ordered revocation before another recipient can receive queued input or equivalent enforced isolation. No such guarantee in the reviewed interfaces. Remain inactive and neutral on uncertainty. No physical trial. FR-06 PENDING, C26D NO-GO, Phase 0.3 OPEN — BLOCKED, Phase 0.4 deferred.

### E2.1 — Linux development environment

Use UTM 5.0.9 on the Apple Virtualization backend for the [authorized development VM](../research/E2_1_LINUX_PREFLIGHT.md). This gives native ARM64 execution, a persistent sparse disk and SSH automation on the existing Mac. Apple Virtualization USB accessory assignment exposes the guest bus after the host handoff. An isolated native Linux host with a dedicated port remains the proposed environment for the original enumeration evidence required by E2-A. The VM results carry no Switch lifecycle evidence under ADR-006 or ADR-012. [UTM USB documentation](https://docs.getutm.app/guest-support/sharing/usb/)

UTM `v5.0.9-2` (Apache-2.0), Canonical Ubuntu Server cloud image `20261213` and Ubuntu's signed kernel module are installed locally under E2.1. The raw disk is derived locally with `qemu-img`. The repository contains the procedure and summarized results. Any redistribution of upstream binaries or a VM image would require a license and notices review of the bundled components. [UTM license](https://github.com/utmapp/UTM/blob/v5.0.9-2/LICENSE) · [Canonical image](https://cloud-images.ubuntu.com/releases/noble/release-20261213/)

### E2.2 — USB backend selection for preflight

Keep Apple Virtualization for the existing development VM and the first separately authorized generic USB trial. Its accessory assignment path is present on this host. A second VM would add maintenance and a different USB redirection path. Consider QEMU/HVF after a specific Apple backend limitation is observed and a comparison is approved. Both guest capture paths leave original host enumeration outside the verified evidence. Keep E2-A on the native Linux track and the Switch transfer lifecycle gate closed. [E2.2 comparison and validation plan](../research/E2_2_USB_PASSTHROUGH.md)

### E2.3 — Installed Fusion alternative

Keep the UTM guest for the proposed model 1914 trial. Fusion 26.0.1 is installed on the Mac and exposes an ARM64 USB arbitrator and separate virtual controller options. If UTM shows a specific accessory assignment limitation, consider Fusion before adding a QEMU/HVF guest. A switch needs an approved comparison against the observed limitation. Linux interface ownership and the limits of a guest-side capture still apply under either product. [E2.3 Phase A evidence](../research/E2_3_GENERIC_USB_CONTROLLER.md#vmware-fusion-como-alternativa)

The second E2.3 session confirmed the specific limitation. macOS made the Xbox 1914 available to UTM, and the Apple Virtualization backend returned an error when asked to attach it to the guest. Keep the existing UTM environment for development. Consider Fusion first for a separately authorized comparison of this accessory. [Observed UTM rejection](../research/E2_3_GENERIC_USB_CONTROLLER.md#fase-b--segundo-ensayo-autorizado)
