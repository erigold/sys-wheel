# Working agreement

- Read [scope](docs/REQUIREMENTS.md) and [gates](docs/ROADMAP.md). Never advance phases or expand scope without approval. Preserve original evidence.
- Use Git with stable main, feature/*, experiment/* and fix/* branches. Make focused descriptive commits. Push only to the public erigold/sys-wheel repository. Preserve its visibility. Never publish private captures, logs, credentials or machine settings.
- Automate routine work using existing sys-wheel scripts. Never modify GH3-NS or depend on it at runtime. Keep physical safety decisions human.
- Prioritize safety and stability. Never request motor activation in 0.2. Follow [safety gates](docs/SAFETY.md) before any future actuation.
- Keep resident work minimal. Measure each runtime change against the [budget](docs/RESOURCE_BUDGET.md).
- Validate links, IDs and consistency for documentation. For implementation, run applicable [tests](docs/TEST_STRATEGY.md), record evidence and identify skipped checks. Never invent results or infer compatibility.
- Record tradeoffs in [ADRs](docs/decisions/README.md). Before reuse document origin, revision, license obligations and approval. No copying or vendoring during foundation.

- Follow the [automation guide](docs/AUTOMATION.md) and the physical gate. No active initialization, motor requests or unattended input.
- Prefer sys-wheel T16C, hbmenu NetLoader/nxlink and FTPD for supervised Switch trials. Automate builds, launches and evidence retrieval without browsing the carousel. Never send controls from unknown states.
- Keep services on a trusted LAN, close FTPD promptly and preserve protected files. Ask for human action only for physical steps, safety or unresolved state.
