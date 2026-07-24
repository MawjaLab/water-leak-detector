# Simulation Plan (LTspice)

Sources: `docs/01-requirements/requirements.md` (FR/NFR/A/D IDs), `docs/02-system-design/system-architecture.md` (blocks, D-004/D-005/D-007). Decision numbering continues from the architecture document; this document defines D-006 (D-007 was added later at architecture level).

Everything produced here is **simulated** evidence only. Simulation results never close a requirement — every FR/NFR keeps the bench verification defined in the requirements document. Simulations tell us whether the design is *worth building*, not whether it *works*.

## Simulation Sources

- All LTspice files live in `hardware/simulation/`, one `.asc` per simulation, named after the SIM ID below (e.g. `sim-01-sense-divider.asc`).
- Exported plots go to `hardware/simulation/results/` and are referenced from the results table below.
- `.asc` files are the editable sources and are always committed; exported images never replace them.

## Model Assumptions

| ID | Assumption | Consequence |
| -- | ---------- | ----------- |
| MA-001 | NPN transistors use the LTspice built-in 2N3904 model as a placeholder until component selection | Affected simulations are re-run with the final device model; deltas documented |
| MA-002 | Active buzzer modeled as a resistive load, R = 130 Ω → ≈ 25 mA at the 3.3 V corner, leaving headroom for driver base current and Schmitt bias inside the 30 mA **total** battery budget (NFR-003) | Recalculated from the datasheet when the buzzer is selected; the selected buzzer must keep the SIM-05 total ≤ 30 mA at 3.3 V (≈ rated ≤ 25 mA at 3 V) |
| MA-003 | Probe path modeled as a pure ohmic resistance 0.3 kΩ … ∞ (A-001/A-002, requirements §Derived sizing); no capacitance, no electrode effects | Values stay provisional until the tap-water measurement before G3 |
| MA-004 | Resistor tolerance ±5 % (E24) for corner analysis | Tightened to the real series at component selection |
| MA-005 | Reverse-protection diode (D-007) modeled as a 1N5817-class Schottky using the LTspice library model, in series between the V_BAT source and the circuit rail in **every** simulation | Replaced by the selected diode's model at component selection; V_f and reverse leakage re-checked against its datasheet |

## Simulation Structure

Each simulation states: purpose, analysis type, sweep, and pass criteria. Order matters — later sims reuse values chosen in earlier ones.

### SIM-01 — Sense divider transfer

- **Purpose:** choose the divider partner value; produce the teaching curve for LR-002.
- **Analysis:** DC sweep of R_probe, 300 Ω → 10 MΩ (log), at V_BAT = 3.0 V; both divider orientations (probe high-side vs. low-side) compared, including their dry-state standby draw and the wet-state current at the 300 Ω end.
- **Pass:** monotonic V_sense over the full range with usable separation between the 200 kΩ (FR-001) and 2 MΩ (FR-002) points; orientation recommendation feeds D-006.

### SIM-02 — Schmitt trigger DC transfer

- **Purpose:** find the trigger and release thresholds of the two-BJT Schmitt stage (D-004) and map them back to probe resistances.
- **Analysis:** DC sweep of R_probe through the full divider + Schmitt chain at V_BAT = 3.0 V; extract R_trigger and R_release.
- **Pass:** R_trigger satisfies "triggers at ≤ 200 kΩ" (FR-001) and no trigger at ≥ 2 MΩ (FR-002), with visible hysteresis between trigger and release (FR-004/FR-005).

### SIM-03 — Standby current (feeds D-006)

- **Purpose:** total battery current in the dry state, split per branch (sense path, Schmitt bias chain, driver leakage).
- **Analysis:** operating-point analysis with R_probe = 10 MΩ and open, stepped over V_BAT = 2.0 / 3.0 / 3.3 V.
- **Pass:** meets the D-006 budget (below) at the worst-case supply corner.

### SIM-04 — Hysteresis and chatter behavior

- **Purpose:** show one clean transition per crossing (FR-005) and immediate release once R_probe rises above the release threshold (circuit part of FR-004 — the ≤ 5 s in FR-004 covers drying physics, which is outside the simulation).
- **Analysis:** transient with R_probe ramped slowly through the threshold region in both directions (behavioral resistance). A variant with the optional sense-node capacitor (architecture §Design Constraints for the Next Phases) is compared against the uncapped case.
- **Pass:** exactly one output transition per crossing, no oscillation in the threshold region; with the capacitor variant, the added delay keeps the FR-007 response bound.

### SIM-05 — Alarm stage and response

- **Purpose:** buzzer current and turn-on behavior.
- **Analysis:** transient at V_BAT = 3.3 V (worst-case current) and 2.0 V (worst-case drive — the circuit rail sits at ≈ V_BAT − V_D per MA-005); R_probe stepping ∞ → 100 kΩ (marginal trigger, response time) and ∞ → 0.3 kΩ (maximum wet current); measure **total battery current** and time from step to alarm assertion.
- **Pass:** total alarm current ≤ 30 mA at 3.3 V (NFR-003, with MA-002); assertion ≪ 1 s (FR-007) at both supply corners.

### SIM-06 — Corners

- **Purpose:** hold the detection band, the standby budget and the alarm current at the corners — this is the accepted-risk check from D-004 (V_BE drift) **and** the NFR-001 re-check from D-007 (protection drop: the circuit rail at the 2.0 V battery corner is ≈ 1.8 V, MA-005).
- **Analysis:** SIM-02, SIM-03 and SIM-05 repeated over V_BAT = 2.0 / 3.0 / 3.3 V, temperature 5 / 25 / 40 °C, resistor tolerance ±5 % worst-case (MA-004). Tolerances are applied as a directed worst case per metric — each resistor pushed in the direction that worsens the metric under test, directions documented with the results — not as a full combinatorial or Monte Carlo run.
- **Pass:** FR-001/FR-002 band, the D-006 budget and the NFR-003 alarm total hold at every corner.

## Decision Point D-006 — Standby Budget Allocation

**Question:** how is the 250 µA standby budget (NFR-002) split across the always-on branches, and which resistor scaling achieves it without starving the transistors of base drive?

**Planned allocation (Calculated, to be confirmed by SIM-03):**

| Branch | Planned budget @ 3.3 V | Note |
| ------ | ---------------------: | ---- |
| Schmitt bias chain (conducting branch + base network) | ≤ 150 µA | Sets total chain resistance ≥ ~22 kΩ per conducting path |
| Sense path, dry state | ≤ 10 µA | Target ≈ 0 µA if the probe sits high-side (open when dry) — SIM-01 decides orientation |
| Driver stage off-leakage | ≤ 1 µA | |
| Unallocated reserve | ≤ 39 µA | Explicit headroom inside the planned total, kept free so the branch budgets add up honestly |
| **Planned total** | **≤ 200 µA** | Sum of the rows above; leaves ≥ 20 % margin to NFR-002 for board leakage, humidity and measurement error |

**Decision criteria (all must hold in SIM-03/SIM-06):**

1. Total standby current ≤ 200 µA at V_BAT = 3.3 V, all corners.
2. At the trigger point, the scaled resistors still deliver enough base drive to switch the Schmitt stage cleanly (checked against the 2N3904 model now, against the real datasheet β at component selection).
3. All values realizable in the E24 series (MA-004).

**Fallbacks if the criteria fail:** change divider orientation (SIM-01), re-balance the split between bias chain and margin, or accept a higher-β transistor requirement for component selection. The 250 µA limit itself is **not** negotiable here — raising it would be a requirements change against NFR-002 with its own documented justification.

**Status: open** — decided after SIM-03, recorded here with the simulated branch currents as evidence.

## Results

Filled in during the simulation phase. Plots referenced from `hardware/simulation/results/`.

| Sim | Result summary | Evidence | Status |
| --- | -------------- | -------- | ------ |
| SIM-01 | — | — | open |
| SIM-02 | — | — | open |
| SIM-03 | — | — | open |
| SIM-04 | — | — | open |
| SIM-05 | — | — | open |
| SIM-06 | — | — | open |

## Exit Criteria of the Simulation Phase

- All six simulations pass, D-006 decided and documented.
- Resistor values proposed for the schematic (frozen at G3, not here).
- Open dependency unchanged: A-001/A-002 stay assumptions until the tap-water measurement at breadboard start — SIM values are provisional against that measurement (blocking for G3).
