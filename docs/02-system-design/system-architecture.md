# System Architecture

Sources: `docs/01-requirements/requirements.md` (all FR/NFR/LR/A/D IDs referenced below are defined there). Decision numbering continues from the requirements document (D-001…D-003); decisions made at architecture level start at D-004. Everything in this document is *planned* or *calculated* — no simulation or measurement results exist yet.

## System Boundary

**In scope**

- Probe pair (two exposed conductors) as the water sensor
- Sense divider converting the probe-path resistance into a voltage
- Threshold detection with hysteresis (discrete Schmitt trigger, D-004)
- Alarm stage: driver transistor + buzzer
- Power: 2×AA, no regulation; a series reverse-battery protection diode is the only element between battery and circuit rail (NFR-001, D-002, D-007)

**Out of scope (v1)**

- Enclosure, microcontroller, firmware, any connectivity (overview §Expected Result)
- Mains connection — battery-powered SELV only (requirements §Constraints)
- AC probe excitation / electrolysis mitigation — accepted v1 limitation, v2 candidate
- Power switch — battery insertion is the on/off (D-005)
- Battery monitoring / low-battery indication

## Block Diagram

```mermaid
flowchart LR
    BAT[2×AA battery<br>2.0–3.3 V<br>IF-002]
    PROT[Reverse protection<br>series diode, D-007]
    PROBE[Probe pair<br>IF-001]
    SENSE[Sense divider<br>R_probe + divider partner]
    SCHMITT[Schmitt trigger<br>Q1/Q2 + threshold &<br>hysteresis resistors]
    DRIVE[Buzzer driver<br>Q3 + base resistor]
    BUZZ[Active buzzer<br>IF-003]

    BAT --> PROT
    PROT --> SENSE
    PROT --> SCHMITT
    PROT --> DRIVE
    PROBE --> SENSE
    SENSE --> SCHMITT
    SCHMITT --> DRIVE
    DRIVE --> BUZZ
```

## Blocks and Requirement Mapping

| Block | Function | Driving requirements |
| ----- | -------- | -------------------- |
| Probe pair | Exposed conductor pair; water bridges it and forms a variable resistance (≈ 0.3 kΩ … ∞ wet → dry; 20 kΩ is the worst-case *detection* maximum, ~0.3 kΩ the high-conductivity minimum — requirements §Derived sizing) | FR-001, FR-002, A-002 |
| Sense divider | Divider partner resistor turns R_probe into a voltage — the core teaching element | FR-001, FR-002, LR-001, LR-002 |
| Schmitt trigger | Two-BJT emitter-coupled stage; resistor ratios set trigger and release thresholds (hysteresis) | FR-001…FR-005, FR-007, D-004 |
| Buzzer driver + buzzer | Switches the buzzer while the trigger condition holds; self-oscillating (active) buzzer assumed | FR-003, FR-004, NFR-003, NFR-007 |
| Power | 2×AA, unregulated, through the series protection diode (circuit rail = V_BAT − V_D); standby current dominated by the Schmitt bias chain and sense divider | NFR-001, NFR-002, FR-006, D-002, D-005, D-007 |

## Interfaces

| Interface | Type | Direction | Levels | Notes |
| --------- | ---- | --------- | ------ | ----- |
| IF-001 | Probe pair (electrical, sense) | in | ≤ V_BAT, DC | Analog resistance ≈ 0.3 kΩ … ∞ (wet → dry; requirements §Derived sizing); exposed conductors, SELV; DC excitation → electrolysis accepted (v1) |
| IF-002 | Battery (power) | in | 2.0–3.3 V DC | 2×AA holder; insertion = power-on (D-005); reverse insertion blocked by the protection diode — the circuit then sees only diode reverse leakage (D-007) |
| IF-003 | Acoustic (alarm) | out | — | ≥ 80 dB @ 10 cm per buzzer datasheet (NFR-007, *inspected* only) |

## Decisions

| ID | Decision | Justification | Consequence |
| -- | -------- | ------------- | ----------- |
| D-004 | Threshold detection is a discrete two-BJT emitter-coupled Schmitt trigger plus a separate driver stage; no ICs | Maximizes the focus topic (LR-003): every resistor has a nameable role — divider partner, collector/threshold resistors, shared emitter resistor (hysteresis core), base resistor, pull-down. All-THT discrete, cheapest option (NFR-004/NFR-005), hysteresis by construction (FR-004/FR-005). Rejected: comparator IC (precise ratiometric threshold, but a black box in a resistor-focused episode); Darlington pair (no hysteresis → FR-005 risk; threshold ∝ h_FE → FR-001/FR-002 verification marginal) | Threshold contains a V_BE term → not ratiometric: drifts with V_BAT (2.0–3.3 V) and temperature (5–40 °C). Accepted because D-003 leaves a 10× band; must be verified by LTspice corner sweep before G3 |
| D-005 | No power switch; inserting the batteries powers the device | NFR-002 targets ≥ 1 year continuous standby, so a switch adds cost (NFR-004) and a part with no learning value | The dry state must be the guaranteed low-current state of the Schmitt trigger; the bias-chain scaling is driven by NFR-002 and confirmed by measurement at bring-up |
| D-007 | Reverse-battery protection is included: a series Schottky diode between battery and circuit rail (planned implementation; decided 2026-07-25, after D-006 was defined in the simulation plan) | D-005 makes insertion the on-switch, so reverse insertion is a foreseeable user action, and unprotected reverse supply across the BJT junctions is unverified. Owner decision: protect rather than rely on holder mechanics. Series Schottky (1N5817-class, THT, ≈ €0.05 — negligible vs NFR-004) chosen over: silicon diode (≈ 0.6 V drop kills the 2.0 V corner), shunt diode + fuse (fault current, fuse cost, no learning value), P-channel MOSFET (no common THT part enhances fully at 2.0 V; off-focus complexity). Teaching cost is one short beat — real products do this, which fits the brand | Circuit rail = V_BAT − V_D at all corners (≈ 1.8 V worst case at the 2.0 V battery corner, *calculated* from typical Schottky V_f — datasheet value at component selection). NFR-001 stays battery-referenced and must be re-checked with the diode in place (SIM-06, MA-005); see risk table |

## Design Constraints for the Next Phases

- **Standby budget split (planned):** one branch of the Schmitt trigger conducts permanently. Bias chain + sense divider together must stay ≤ 250 µA (NFR-002) at the 3.3 V corner → total DC path resistance ≥ ~13 kΩ per branch, realistically scaled to leave margin. High resistor values reduce available base drive → check against transistor β (datasheet) in simulation.
- **Response time (FR-007):** any filtering added against chatter (FR-005) must keep the sense-path time constant well below 1 s.
- **Divider orientation** (probe high-side vs. low-side) and all resistor values are deliberately **not** fixed here — they are outputs of the simulation phase and are frozen at the schematic (G3).
- **Sense-node robustness:** the probes are touchable conductors, so in either divider orientation the first transistor base must see the probe node only through series resistance (the divider itself provides this — do not bypass it). An optional small capacitor at the sense node (ESD energy absorption, hum filtering) is evaluated in SIM-04; if used, its time constant must stay well below 1 s (FR-007).
- **Internal-rail corner (D-007):** every threshold, base-drive and buzzer check downstream works from the circuit rail V_BAT − V_D(prot), not the battery terminals — worst case ≈ 1.8 V at the 2.0 V battery corner. All simulations include the protection diode in the netlist (MA-005 in the simulation plan).

## Main Risks

| Risk | Impact | Mitigation |
| ---- | ------ | ---------- |
| Schmitt threshold drifts with V_BAT and temperature (V_BE term, D-004) | FR-001/FR-002 violated at corners | LTspice corner sweep (2.0 / 3.0 / 3.3 V; 5–40 °C) before G3; 10× band from D-003 |
| Always-on Schmitt branch exceeds standby budget when resistors can't be scaled high enough for the transistor β | NFR-002 fail | β from datasheet at component selection; verify branch currents in simulation; measure at bring-up |
| Water resistance assumption wrong (A-001/A-002) | Thresholds and divider must be resized | Measure real probe-path resistance in tap water at breadboard start — blocking for G3 |
| Buzzer draws > 30 mA or is too quiet at 2.0 V | NFR-003 / NFR-007 fail | Select active buzzer by datasheet (2.0–3.3 V range, rated ≈ ≤ 25 mA at 3 V per buzzer model assumption MA-002 in `docs/03-hardware/simulation-plan.md`); measure alarm current at bring-up |
| Slow drying leaves a conductive film → chatter despite hysteresis | FR-005 fail | Size hysteresis in simulation; potentiometer sweep test per FR-005 |
| Exposed probes are handled by people: ESD / contact discharge reaches the Schmitt input | Damaged or degraded input transistor (β loss — the standby budget relies on high β), or false trigger | Sense-node robustness constraint (§Design Constraints); no separate ESD parts planned in v1 |
| Mains-hum pickup (50 Hz) on the high-impedance sense node (≈ 0.1–2 MΩ) via the probe leads | Chatter near the threshold despite DC-sized hysteresis | Keep probe leads short; size the hysteresis window with margin above expected ripple (SIM-02/SIM-04); optional sense-node capacitor (§Design Constraints) |
| Protection drop (D-007) starves the Schmitt stage or the buzzer at the 2.0 V battery corner (rail ≈ 1.8 V) | NFR-001 re-check fails; FR-003/NFR-007 marginal at end-of-life cells | SIM-06 with MA-005; buzzer selected for low-voltage operation. If the corner still fails, the NFR-001 lower limit is renegotiated at requirements level (owner decision) — raising the battery cutoff from 2.0 V toward ≈ 2.2 V costs only the steep last stretch of the alkaline discharge curve |

## Open Points

- Numeric trigger/release thresholds and the hysteresis ratio: defined in the simulation phase, frozen at G3, verified at G6 (FR-001, FR-002, FR-004, FR-005).
- Probe geometry final (A-002): fixed at probe design in the schematic phase.
- Active (self-oscillating) buzzer assumed; confirmed at component selection.
- **Reverse-battery protection (D-007):** direction decided — protect with a series Schottky. Open remainder: the concrete diode (V_f, reverse leakage, THT package) at component selection, and the NFR-001 re-check in SIM-06 with MA-005.
- **Buzzer switch-off transient:** whether the selected buzzer needs a diode across it (magnetic transducer kickback protecting the driver transistor) is checked against its datasheet at component selection.
