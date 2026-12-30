# NFR-01 measurement protocol

Engineering hypotheses for stock hardware. Ratify limits, sampling windows and instruments in 0.4. Never remove safety checks to meet a target.

Metric | Target | Provisional ceiling
---|---|---
Resident RAM | ≤1 MiB | 2 MiB
CPU detached | Near zero | 0.1% of one core
CPU playing | ≤0.5% of one core | 1% of one core
Added internal processing | ≤1 ms | 2 ms
Normal processing allocations | 0 | 0
Periodic SD writes | 0 | 0
Performance regressions | None detectable | Approved comparison tolerance pending

## Instrumentation proposal

- Record binary bytes separately. Use linker map for static sections, allocator counters for heap live/peak and allocation count, stack high-water marks and reserved sizes per thread. Sample process resident pages where observable, report peak including startup and reconnect, account for shared mappings once. Inventory handles, threads, USB buffers, sessions and queues before/after cycles. Label estimates and missing counters explicitly.
- Sum thread CPU time divided by wall time × 100 per window. Compare detached, attached idle, play and reconnect. Count wakeups, reports and publications per second. Trace allocations and SD writes including diagnostics disabled.
- Timestamp completed input to accepted publication on one monotonic clock including queue delay. Report median, p95, p99 and maximum, sample count and clock resolution. Flag any observed ceiling excursion. Compare synchronized physical action to visible response with high-speed video and report frame uncertainty separately.
- Count gaps using confirmed sequence semantics or independent capture. Separate invalid packets, drops, queue overflow and timeouts. Without a reference mark loss unknown.
- Use bounded counters and export after trials. Quantify instrumentation overhead with paired runs. If measurement precision cannot resolve the limit, leave the result open.

## A/B design

A disables the resident module. B enables it. Match console, versions, dock, clocks, temperature range, game scene, input script, background modules and capture method. Use a common controller for baseline comparisons, then separately exercise the wheel under load and disclose input differences. Repeat with isolated and combined module sets.

Propose five alternating paired runs of ten minutes after equal warmup, reversing start order across pairs, plus extended soak and sleep/reconnect cycles. Establish A/A noise first. Predeclare acceptable paired differences and uncertainty before B. Retain raw frame intervals, tail percentiles, worst spikes, missed frames, hangs, crashes, leaks and recovery failures. Require limits, stability and coexistence together. Matching FPS alone cannot pass.

## Phase 0.1 evidence

[PM and counter analysis](research/SWITCH_FEASIBILITY.md) and [resident comparisons](research/SYSCON_COMPARISON.md) bound what can be inferred. Neither global pool figures nor static heap sizes measure sys-wheel. Retain current provisional thresholds.
