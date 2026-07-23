# System Architecture

Sources: `docs/01-requirements/requirements.md` (all FR/NFR/LR/A/D IDs referenced below are defined there). Decision numbering continues from the requirements document (D-001…D-003); decisions made at architecture level start at D-004. Everything in this document is *planned* or *calculated* — no simulation or measurement results exist yet.

## System Boundary

**In scope**

- Probe pair (two exposed conductors) as the water sensor
- Sense divider converting the probe-path resistance into a voltage
- Threshold detection with hysteresis (discrete Schmitt trigger, D-004)
- Alarm stage: driver transistor + buzzer
- Power: 2×AA directly, no regulation (NFR-001, D-002)

**Out of scope (v1)**

- Enclosure, microcontroller, firmware, any connectivity (overview §Expected Result)
- Mains connection — battery-powered SELV only (requirements §Constraints)
- AC probe excitation / electrolysis mitigation — accepted v1 limitation, v2 candidate
- Power switch — battery insertion is the on/off (D-005)
- Battery monitoring / low-battery indication

## Block Diagram

```mermaid
flowchart LR
    BAT[2×AA battery<br>2.0–3.2 V<br>IF-002]
    PROBE[Probe pair<br>IF-001]
    SENSE[Sense divider<br>R_probe + divider partner]
    SCHMITT[Schmitt trigger<br>Q1/Q2 + threshold &<br>hysteresis resistors]
    DRIVE[Buzzer driver<br>Q3 + base resistor]
    BUZZ[Active buzzer<br>IF-003]

    BAT --> SENSE
    BAT --> SCHMITT
    BAT --> DRIVE
    PROBE --> SENSE
    SENSE --> SCHMITT
    SCHMITT --> DRIVE
    DRIVE --> BUZZ
```

## Blocks and Requirement Mapping

| Block | Function | Driving requirements |
| ----- | -------- | -------------------- |
| Probe pair | Exposed conductor pair; water bridges it and forms a variable resistance (20 kΩ … ∞, A-001/A-002) | FR-001, FR-002, A-002 |
| Sense divider | Divider partner resistor turns R_probe into a voltage — the core teaching element | FR-001, FR-002, LR-001, LR-002 |
| Schmitt trigger | Two-BJT emitter-coupled stage; resistor ratios set trigger and release thresholds (hysteresis) | FR-001…FR-005, FR-007, D-004 |
| Buzzer driver + buzzer | Switches the buzzer while the trigger condition holds; self-oscillating (active) buzzer assumed | FR-003, FR-004, NFR-003, NFR-007 |
| Power | 2×AA direct, unregulated; standby current dominated by the Schmitt bias chain and sense divider | NFR-001, NFR-002, FR-006, D-002, D-005 |

## Interfaces

| Interface | Type | Direction | Levels | Notes |
| --------- | ---- | --------- | ------ | ----- |
| IF-001 | Probe pair (electrical, sense) | in | ≤ V_BAT, DC | Analog resistance 20 kΩ … ∞; exposed conductors, SELV; DC excitation → electrolysis accepted (v1) |
| IF-002 | Battery (power) | in | 2.0–3.2 V DC | 2×AA holder; insertion = power-on (D-005) |
| IF-003 | Acoustic (alarm) | out | — | ≥ 80 dB @ 10 cm per buzzer datasheet (NFR-007, *inspected* only) |

## Decisions

| ID | Decision | Justification | Consequence |
| -- | -------- | ------------- | ----------- |
| D-004 | Threshold detection is a discrete two-BJT emitter-coupled Schmitt trigger plus a separate driver stage; no ICs | Maximizes the focus topic (LR-003): every resistor has a nameable role — divider partner, collector/threshold resistors, shared emitter resistor (hysteresis core), base resistor, pull-down. All-THT discrete, cheapest option (NFR-004/NFR-005), hysteresis by construction (FR-004/FR-005). Rejected: comparator IC (precise ratiometric threshold, but a black box in a resistor-focused episode); Darlington pair (no hysteresis → FR-005 risk; threshold ∝ h_FE → FR-001/FR-002 verification marginal) | Threshold contains a V_BE term → not ratiometric: drifts with V_BAT (2.0–3.2 V) and temperature (5–40 °C). Accepted because D-003 leaves a 10× band; must be verified by LTspice corner sweep before G3 |
| D-005 | No power switch; inserting the batteries powers the device | NFR-002 targets ≥ 1 year continuous standby, so a switch adds cost (NFR-004) and a part with no learning value | The dry state must be the guaranteed low-current state of the Schmitt trigger; the bias-chain scaling is driven by NFR-002 and confirmed by measurement at bring-up |

## Design Constraints for the Next Phases

- **Standby budget split (planned):** one branch of the Schmitt trigger conducts permanently. Bias chain + sense divider together must stay ≤ 250 µA (NFR-002) at 3.0 V → total DC path resistance ≥ ~12 kΩ per branch, realistically scaled to leave margin. High resistor values reduce available base drive → check against transistor β (datasheet) in simulation.
- **Response time (FR-007):** any filtering added against chatter (FR-005) must keep the sense-path time constant well below 1 s.
- **Divider orientation** (probe high-side vs. low-side) and all resistor values are deliberately **not** fixed here — they are outputs of the simulation phase and are frozen at the schematic (G3).

## Main Risks

| Risk | Impact | Mitigation |
| ---- | ------ | ---------- |
| Schmitt threshold drifts with V_BAT and temperature (V_BE term, D-004) | FR-001/FR-002 violated at corners | LTspice corner sweep (2.0 / 3.0 / 3.2 V; 5–40 °C) before G3; 10× band from D-003 |
| Always-on Schmitt branch exceeds standby budget when resistors can't be scaled high enough for the transistor β | NFR-002 fail | β from datasheet at component selection; verify branch currents in simulation; measure at bring-up |
| Water resistance assumption wrong (A-001/A-002) | Thresholds and divider must be resized | Measure real probe-path resistance in tap water at breadboard start — blocking for G3 |
| Buzzer draws > 30 mA or is too quiet at 2.0 V | NFR-003 / NFR-007 fail | Select active buzzer by datasheet (2.0–3.2 V range); measure alarm current at bring-up |
| Slow drying leaves a conductive film → chatter despite hysteresis | FR-005 fail | Size hysteresis in simulation; potentiometer sweep test per FR-005 |

## Open Points

- Numeric trigger/release thresholds and the hysteresis ratio: defined in the simulation phase, frozen at G3, verified at G6 (FR-001, FR-002, FR-004, FR-005).
- Probe geometry final (A-002): fixed at probe design in the schematic phase.
- Active (self-oscillating) buzzer assumed; confirmed at component selection.
