# Principles and scope

Safety and stability outrank efficiency, which outranks feature count. Require reproducible evidence and explicit scope approval. This register owns normative requirements. Other documents describe proposed means and checks. A pass requires evidence for the actual target combination.

## Reference setup supplied by the owner, unverified

Development on macOS, MacBook Air M5 ARM64, 16 GB, Codex and Claude Code. Git/GitHub, devkitPro/devkitA64, libnx, C/C++, Python and pytest are candidates. Use Linux or Windows only for a documented macOS blocker.

Test on stock clocks, Switch OLED, emuMMC, HOS 22.5.0, Atmosphère 1.12.1, original G923 Xbox/PC wheel, pedals and power supply, direct dock USB. Keep versions fixed. Record actual versions before drawing conclusions.

## MVP acceptance

ID | Required outcome | Witness
---|---|---
FR-01 | Identify and initialize only the target variant | Repeated cold and hot attachment, reject ambiguous devices
FR-02 | Decode steering, three independent pedals, buttons and paddles | Isolated and simultaneous actions including clutch, compared with labeled traces
FR-03 | Calibrate physical travel once and normalize axes | Endpoints, center, inversion and clamping survive profile switches
FR-04 | Apply configurable per-game mapping | Verified Mario Kart 8 Deluxe profile, repeatable threshold and curve boundaries
FR-05 | Publish compatible controller input without modifying games | Physical race, menu navigation and neutral release on target
FR-06 | Automatic Game Profile Selection by application Program ID | Verify game and navigation selection, suspension, neutral transitions and fault handling below
FR-07 | Provide on-demand diagnostic NRO | Observe inputs, calibrate and export results without ownership conflicts
FR-08 | Recover from disconnect, sleep and faults | Neutralize, discard stale input, reacquire and revalidate before resuming
FR-09 | Fail inactive on indeterminate application identity or invalid configuration | No mapped input or force until valid
NFR-01 | Meet approved resource and latency limits | [Measurement protocol](RESOURCE_BUDGET.md), including baseline comparison
NFR-02 | Remain stable alongside an agreed sysmodule set | Repeat lifecycle and soak tests with each module and combined set, record conflicts
NFR-03 | Automate repeatable checks | [Test matrix](TEST_STRATEGY.md) with independent expectations and retained evidence
NFR-04 | Ship MVP at FFB 0, prevent unsafe output | [Safety review](SAFETY.md) including initialization side effects

## FR-06 — Automatic Game Profile Selection

Keep the wheel available as a conventional virtual controller while connected and validated, including during profile changes with neutral output. Safety faults take precedence. For v1, select the control profile automatically from the existing application's Program ID. Strict foreground detection is optional. A suspended compatible game may retain its driving profile, including while HOME or an applet receives controller input.

Application observation | Required behavior with valid configuration and fresh input
---|---
Compatible Program ID | Select its game profile
Confirmed absence of an application or confirmed Program ID without a matching profile | Select the general navigation profile
Failed, stale or contradictory lookup | Neutralize and remain inactive until resolved under FR-09

Before any profile change, stop mapping, discard queued input and neutralize all buttons and axes. Require successful neutralization before activating the replacement and use only fresh reports thereafter. A corrupt matching profile is a configuration fault. Physical disconnect, invalid or stale reports and internal failures require safe neutralization regardless of profile. Console sleep and recovery remain subject to FR-08.

**Navigation mapping proposal, pending owner approval.** Enable buttons and D-pad only. Keep steering and all three pedals disabled in this profile. This proposal does not remap a suspended game automatically.

## Independent optional gates

Each row needs separate evidence and approval. Failure leaves that capability disabled without delaying the MVP.

ID | Capability | Required demonstration beyond applicable safety checks
---|---|---
OPT-01 | Centering | Restoring direction and bounded return on both sides
OPT-02 | Adjustable resistance | Measured response tracks settings within limits
OPT-03 | Dynamic damping | Stable opposition across speeds and reversals
OPT-04 | Rumble translation | Attributable signal and bounded approximate response
OPT-05 | Analog pedal delivery | Game visibly consumes intermediate values independently
OPT-06 | Shifter | Distinct gears and neutral without aliasing
OPT-07 | Concurrent wheels | Isolated ownership, slots, faults and aggregate budget
OPT-08 | Additional games | Per-title physical matrix, GRID Autosport for analog exploration, Wreckfest for further validation
OPT-09 | Other models | Separate identification, protocol, safety and regression evidence

## Exclusions

TRUEFORCE, universal wheel support, game executable changes, custom adapters, cloud services, remote telemetry, profile store, package management, auto-updates, resident GUI, required overclocking and shipping on other platforms. No title is confirmed.
