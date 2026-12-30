# Phase 0.3 Switch probes

The [phase log](../../docs/phases/PHASE_0_3.md) records evidence, gate status and decisions. Use the installed devkitPro packages. The experiment source is original C linked against installed libnx. Keep the [libnx notice](NOTICE-libnx.txt) with private artifact copies. Package and source provenance are recorded in the phase log.

## Build and inspect

From the repository root, using the existing devkitPro install at `/opt/devkitpro` or explicit `DEVKITPRO` and `DEVKITA64` overrides.

```sh
make -C experiments/switch-feasibility all
python3 -B experiments/switch-feasibility/verify_build.py \
    experiments/switch-feasibility/build usb-discovery hdls application-context
sh experiments/switch-feasibility/check.sh
```

The build keeps the ELF, linker map, stack-usage files and NRO. Compare double builds by passing different fresh absolute directories as `OUT` and comparing the NRO and ELF with `cmp`. The NRO contains title metadata and no external assets. The artifact check verifies ELF architecture, NRO/ASET structure, unresolved symbols and the linked USB surface. Source review covers call arguments and control flow separately.

## Transfer and recovery

Use the existing homebrew launcher in emuMMC and the owner's existing microSD workflow. Direct SD access requires a full console power-off before removal or insertion. Use an already available reader, or the owner's established SD transfer mechanism. Keep the wheel disconnected throughout transfer. Record the HOS, Atmosphère version, emuMMC indicator and how hbmenu was launched. For the first USB trial use the existing applet-mode hbmenu path with games closed. Do not switch contexts mid-run.

Use only the new directory `/switch/sys-wheel-phase03/` on the SD. Check that it is absent before the first copy and that the volume has at least 2 MiB free. Copy `usb-discovery.nro` and `NOTICE-libnx.txt` into it. Compare the copied NRO SHA-256 to the built artifact before ejecting. An existing non-experiment entry at that path indicates a collision to resolve before copying. Keep a list of added files. The probe creates only `usb-discovery-<run_tick>.log` on explicit export. Its file open is exclusive. A partial or unconfirmed export is evidence to preserve.

For recovery, return to hbmenu with **+** from the export screen, or use the usual OS exit if the probe is unresponsive. If powered-wheel behavior is abnormal, use the independently accessible power disconnect first under the physical gate. After copying evidence to the Mac, remove only the added files and the empty experiment folder at the end of the trials. The NRO needs no persistent service or changes under `/atmosphere/contents/`. Preserve GH3, emuMMC, save data and other projects. A successful return to hbmenu and inspection of the changed paths are required for the operator's recovery record.

## PoC A — discovery

Use a paired Joy-Con or Pro Controller for **all** button prompts, including export. The probe inventories USB interfaces automatically without reading wheel buttons. During observation X only records a marker in memory. On the export screen press X and wait for `Saved ... bytes` and the filename before pressing + to exit. Exiting without export loses the in-memory trace.

Follow the [Phase 0.2 physical gate](../../docs/research/MACOS_CHARACTERIZATION_PLAN.md#physical-gate-before-connecting). Verify a firm mount, clear travel and immediate access to the original supply's power cutoff. Keep people and objects clear. Observe autonomous calibration without restraining the wheel. Unexpected movement or resistance, sound, heat, odor, mount instability or loss of monitoring ends the trial.

1. With the G923 disconnected and games closed, run `usb-discovery.nro`. Confirm `usbHsInitialize` returned 0 and `All Logitech interfaces: 0  rc=0x00000000`, followed by `Observing for 90s`. A service or baseline failure is grounds to export with the wheel disconnected. Avoid other Logitech USB peripherals in the trial.
2. Press **X** to mark the impending attachment. Connect the G923 directly to the dock as previously cleared. Wait about 15 seconds from stable rest. Record whether it calibrated, returned to rest and showed any abnormal behavior. Record the dock port and approximate timing of the operator actions.
3. After stable rest, press **Y** before the safe USB removal. Wait about five seconds to observe absence, then press **+** to finish. Press **X** on the export screen, note the exact saved filename and exit with **+**. Preserve photos of the screen and the exact result code if export fails. Only repeat after reviewing the first trace and applying the same physical gate.
4. Copy the raw log from the SD to a new private run directory under `evidence/phase-0.3/`. Record `shasum -a 256` of the log and of the tested NRO, and retain operator observations next to the trace. Keep the raw original unchanged. Run `python3 -B experiments/switch-feasibility/summarize_trace.py PATH_TO_LOG` to derive a JSON view.

The probe opens `usb:hs`, queries all Logitech interfaces, queries available interfaces with exact C26D and C26E filters and queries the service's acquired view. It registers one availability event for each known VID/PID. Every operation is descriptor inventory or observation. The source has no interface claim, endpoint, control transfer, reset, mode change, HID output or firmware path. Unknown Logitech PIDs are inventory only. The filter cannot identify a wheel presenting a different VID. Report unknown behavior if the baseline remains empty after a confirmed connection.

The trace records each changed query view, the baseline, both operator marks and a summary of the largest elapsed gap between all-query completions. Timestamps are relative to the process clock. Some inter-sample transitions may be missed. The four query views run in sequence. Compare interface keys by bus, device, config, interface and alternate setting. A visible interface missing from the available view could reflect a race, service policy or ownership. The acquired view does not identify the owner of another process's interface. The service provides the current configuration descriptor plus the device's configuration count. Endpoint address direction is decoded from bit 7. `bInterval` and maximum packet attributes are recorded as declared by the descriptor. Query visibility cannot establish total configuration or alternate setting coverage.

The 90-second window bounds the application loop while it is scheduled. Each event wait has a 50 ms deadline. Service IPC itself is synchronous. A trace marked `INCOMPLETE`, failed query or `possible_limit=1` warrants qualification. An applet exit may prevent manual export. The app destroys only registered events and closes `usb:hs` before offering export. C26E plus a suitable available input interface qualifies for separate acquisition preparation. Persistent C26D, an unknown identity or ambiguous ownership ends that route pending review. HDLS remains an independent experiment.

## PoC C — HDLS

Copy `hdls.nro` into the same experiment directory and verify its SHA-256. Use applet-mode hbmenu, games closed and the G923 disconnected. Connect the already paired Joy-Con and Pro Controller before the run. The controls that start or stop the probe use X, Y and + on a physical pad. Virtual input uses A, B and left X only.

1. Press **L** on each physical controller in order while the first screen is waiting. Document the order and physical controller types. Press **X** to request a neutral, dedicated virtual FullKey pad.
2. Press **L** on each physical controller again during the neutral hold. Press **Y** once when ready. The probe requires a single new FullKey slot and the same baseline styles. It sets neutral, pulses A, B, negative and positive left X and combined A+B with positive X, with a neutral state after each pulse. The application schedules each step at 200 ms including the publication call. Keep the experiment in focus throughout the sequence.
3. **+** aborts and requests neutral and detach. The sequence also neutralizes and detaches on completion, observed focus loss, slot change or publish error. After the cleanup message, press **L** on each physical pad once more within eight seconds. Press **+** to open export or wait for that window to finish. Press **X** to save and **+** to exit. Preserve the log as `hdls-<run_tick>.log`.

The log contains the API result, owned handle verification, latest matching Npad sample per step and controller slots before and after. Slot evidence is scoped to the NRO's input context. The NRO cannot update synthetic state while descheduled or blocked in synchronous IPC, and HDLS supplies no expiry in the state payload. Use neutral, detach, service-close and after-cleanup slot observations to evaluate recovery. If cleanup is unconfirmed, end the trial and use the established console recovery path before any further virtual input. Keep sleep and game testing for a later controlled run.

## PoC E — application context

Copy `application-context.nro` and verify its hash. With the G923 disconnected and the HDLS test finished, run in applet-mode hbmenu. Press **X** to record a second snapshot after startup. Press **+**, **X** and **+** to finish, export and exit. Record whether a title was open, whether the launcher was applet mode, and which UI was visible at each operation. Save the `application-context-<run_tick>.log` alongside the prior observations. The first run with games closed establishes a baseline. Leave later comparison with a suspended title, HOME transitions and title-hosted launch to a controlled repeat after reviewing baseline service results.

This probe reads application process identity at startup, on operator request and in applet focus/resume callbacks. It records the current applet's own focus and rechecks the application PID after both Program ID lookups. `pm:shell` is opened and closed as a service-access observation. Its shared, consumptive process notification API stays untouched.
