# Phase 0.1 research index

- [R01 and R11 repository audit, revisions and rights](research/REPOSITORY_AUDIT.md)
- [R02, R03 and R09 protocol, Mac implementation and effects](research/G923_PROTOCOL.md)
- [R04 sys-con comparison](research/SYSCON_COMPARISON.md)
- [R05–R08 Switch services and resources](research/SWITCH_FEASIBILITY.md)
- [R10–R12 physical safety and Mac characterization](research/MACOS_CHARACTERIZATION_PLAN.md)
- [Independent gate review](phases/PHASE_0_1.md)

VERIFIED_SOURCE means inspected implementation, DOCUMENTED means attributed statement, INFERRED means engineering judgment, UNVERIFIED means open, CONFLICTING flags divergent evidence and NOT_APPLICABLE excludes transfer. High confidence applies to literal source behavior, moderate to author observations and low to target predictions. No physical validation. Additional primary sources address connection hazards (Logitech), shared opening (Apple) and distribution terms (GNU).

## Original investigation questions

Lead | Investigation focus
---|---
[CesarOvilla/g923-mac-ffb](https://github.com/CesarOvilla/g923-mac-ffb) | macOS USB access, initialization and motor precautions
[cathery/sys-con](https://github.com/cathery/sys-con) | Controller emulation and resident footprint
[o0Zz/sys-con](https://github.com/o0Zz/sys-con) | Compare device handling, coexistence and lineage
[drb1992/LogitechWheelPlugin](https://github.com/drb1992/LogitechWheelPlugin) | Conceptual physical effects and mapping
[aderumier/logitech-trueforce-linux-driver](https://github.com/aderumier/logitech-trueforce-linux-driver) | Motor protocol boundaries and variant differences only
[ZRtmWrJqXcjbqBLIMBYMCeUw/Logitech-G923-Linux-Kernel-Driver](https://github.com/ZRtmWrJqXcjbqBLIMBYMCeUw/Logitech-G923-Linux-Kernel-Driver) | G923 report decoding and mode changes
[medusalix/xone](https://github.com/medusalix/xone) | Xbox transport and initialization hypotheses
[switchbrew/libnx](https://github.com/switchbrew/libnx) | Switch USB, HID, IPC and resource measurement candidates
[Atmosphere-NX/Atmosphere](https://github.com/Atmosphere-NX/Atmosphere) | Atmosphère integration, lifecycle and resource constraints
[github/spec-kit](https://github.com/github/spec-kit) | Specification and acceptance practices worth adopting
