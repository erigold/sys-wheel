# Proposed output safety case

FFB 0 means sys-wheel requests no force effects and sends no motor activation commands. It guarantees neither physical de-energization nor absence of calibration, resistance, autonomous motion or hazards. Silence on USB does not establish physical inactivity. Investigate autonomous startup, calibration, persistent effects, power cycling and firmware expiry before powered trials. Unknown behavior blocks the affected test. No motor activation or physical force testing in 0.0.

Level | Capability | Additional gate
---|---|---
0 | No force requests | Verify initialization and idle behavior independently
1 | Centering and resistance | Qualify each separately
2 | Dynamic damping | Validate timing, direction and stale velocity handling
3 | Approximate rumble translation | Verify signal ownership, loss handling and saturation
4 | Telemetry-derived effects | Defer until an authorized viable source exists

Controller rumble is not native wheel feedback. Assume neither wheel commands nor telemetry from Mario Kart. No automatic escalation.

## Independent Safety Controller

Default disarmed. Separate policy and watchdog from effect generation. Deny arbitrary writes, including during initialization. Require reviewed allowlists, explicit arming, current session, valid configuration, fresh heartbeat and verified device state. Check final encoded output against intended direction, aggregate magnitude, rate, duration and expiry before sending. Reject invalid or unbounded commands. Unapproved limits mean zero force. Determine numerical ceilings and watchdog timing from device evidence and a reviewed hazard analysis.

Game suspension alone may retain the v1 input mapping under [FR-06](REQUIREMENTS.md#fr-06--automatic-game-profile-selection). Any suspension still disarms force. This exception applies only to the controller mapping.

On expiry, invalid report, missed heartbeat, communication loss, unplug, console sleep, title change or exit, invalid configuration, emergency stop or internal failure:

1. Latch disarmed, invalidate pending output and neutralize input.
2. If reachable, request a verified bounded stop and check independent confirmation. Treat missing confirmation as unknown physical state.
3. Require an independently accessible physical power cutoff and supervised emergency procedure before any force trial. A crashed process or severed USB cannot guarantee a stop. Verify firmware timeout or independent fail-safe under loss before enabling sustained effects.
4. After resume or recovery require fresh identification, fault clearance, safe baseline and deliberate rearming. Never replay earlier commands.

First simulate every fault, including a stalled supervisor. Require a reviewed physical test plan with abort conditions, independent observation and separate authorization before powered validation. If loss safety remains unproven keep force disabled.

## Phase 0.1 correction

The [physical gate and manufacturer evidence](research/MACOS_CHARACTERIZATION_PLAN.md) establish a connection-time calibration hazard. No command sent, effect cancellation acknowledged, no autonomous movement observed and independently safe physical state are four different claims. Record each separately. FFB 0 remains a product requirement. Record autonomous motion separately from software compliance. Persistent effects and link loss remain open for Phase 7.0. No approved software emergency stop was established.
