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
    BAT[2×AA battery<br>2.5–3.3 V alarm<br>detects to 2.0 V<br>IF-002]
    PROT[Reverse protection<br>series diode, D-007]
    PROBE[Probe pair<br>IF-001]
    SENSE[Sense divider<br>R_probe + divider partner]
    SCHMITT[Schmitt trigger<br>Q1/Q2 + threshold &<br>hysteresis resistors]
    DRIVE[Pre-driver<br>Q3 Darlington<br>+ Rbe]
    SWITCH[High-side switch<br>Q4 PNP + Rb3, Reb<br>D-009]
    BUZZ[Active piezo buzzer<br>AI-3035-TWT-3V-R<br>IF-003]

    BAT --> PROT
    PROT --> SENSE
    PROT --> SCHMITT
    PROT --> DRIVE
    PROT --> SWITCH
    PROBE --> SENSE
    SENSE --> SCHMITT
    SCHMITT --> DRIVE
    DRIVE --> SWITCH
    SWITCH --> BUZZ
```

## Blocks and Requirement Mapping

| Block | Function | Driving requirements |
| ----- | -------- | -------------------- |
| Probe pair | Exposed conductor pair; water bridges it and forms a variable resistance (≈ 0.08 kΩ … ∞ wet → dry — see IF-001. The 20 kΩ worst-case *detection* maximum in requirements §Derived sizing still rests on A-002, superseded on geometry 2026-08-04 and **not re-derived — and it will not be: P-7 is descoped and the band is accepted as measured, D-012 2026-08-11**) | FR-001, FR-002, A-002 |
| Sense divider | Divider partner resistor turns R_probe into a voltage — the core teaching element | FR-001, FR-002, LR-001, LR-002 |
| Schmitt trigger | Two-BJT emitter-coupled stage; resistor ratios set trigger and release thresholds (hysteresis) | FR-001…FR-005, FR-007, D-004 |
| Pre-driver (Q3) | Darlington from two 2N3904. Turns the Schmitt's microamp output into enough current to drive the high-side switch, and provides the clean off-state a single NPN cannot (SIM-07 finding 1). **Not optional:** the Schmitt output branch is limited by Rc2 to ~11 µA on a 24 kΩ emitter resistor, so drawing the switch's base current directly from it would lift the emitter node and destroy the hysteresis | FR-003, FR-004, NFR-002 |
| High-side switch (Q4) + buzzer | PNP on the rail, buzzer in its collector (D-009, 2026-08-04). Replaces the Darlington's ~0.74 V saturation floor with ~0.05 V, which is what makes NFR-001's 2.5 V corner reachable at all. Rb3 feeds its base from the pre-driver; **Reb is a required part, not a refinement** — it absorbs the pre-driver's off-state current, which a high-side switch would otherwise multiply by its own β into a false alarm | FR-003, NFR-001, NFR-003, NFR-007 |
| Power | 2×AA, unregulated, through the series protection diode (circuit rail = V_BAT − V_D); standby current dominated by the Schmitt bias chain and sense divider | NFR-001, NFR-002, FR-006, D-002, D-005, D-007 |

## Interfaces

| Interface | Type | Direction | Levels | Notes |
| --------- | ---- | --------- | ------ | ----- |
| IF-001 | Probe pair (electrical, sense) | in | ≤ V_BAT, DC | Analog resistance ≈ **0.08 kΩ … ∞** (wet → dry; requirements §Derived sizing, re-derived 2026-08-09 against the built probe — **215 Ω** fully covered at the TrinkwV conductivity cap counting the facing pair, `probe-v3-geometry.md` §3, and ≈ **76 Ω** at the pessimistic end of the outer-leg bracket, §4. The former ≈ 0.3 kΩ came from A-002's assumed wetted area, superseded on geometry). **No design consequence** — Rpart = 180 kΩ dominates the sense path at either value (≈ 15.6 µA both ways; 0.3 kΩ against 0.08 kΩ is 0.12 % of the divider); exposed conductors, SELV; DC excitation → electrolysis accepted (v1) |
| IF-002 | Battery (power) | in | 2.5–3.3 V DC (alarm); detection holds to 2.0 V | 2×AA holder; insertion = power-on (D-005); reverse insertion blocked by the protection diode — the circuit then sees only diode reverse leakage (D-007) |
| IF-003 | Acoustic (alarm) | out | — | ≥ 80 dB @ 10 cm per buzzer datasheet (NFR-007, *inspected* only). Part selected 2026-08-04: **AI-3035-TWT-3V-R**, 100 dB, 2–5 VDC, ≈ 2.9 mA at its operating point (D-010) |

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
| Water resistance assumption wrong (A-001/A-002) | Thresholds and divider must be resized | Measured 2026-08-02 (120 kΩ ± 20 kΩ) and the probe characterised 2026-08-04 (`docs/03-hardware/probe-characterisation.md`). **Still open and now sharper:** the reading is ~20× above what the measured geometry predicts, so it cannot yet re-derive the band; and in A-001's worst-case soft water the same probe would read ≈ 1.2 MΩ and not trigger. ~~Blocking for G3~~ — **no longer blocking (D-012, 2026-08-11): the band is accepted on binary evidence** (wet ≈ 13…79 kΩ over four sessions, dry OL) **and the re-derivation is descoped. The soft-water exposure is not resolved by that — it becomes an accepted, stated v1 limitation** and must be said out loud in the video. This is the largest known limitation of v1 |
| **Electrode polarisation cancels the alarm** — sustained ≈ 9 µA DC lifts the apparent probe resistance past the 700 kΩ release threshold while water is still present | FR-003 / FR-004 fail in the field, silently | Opened 2026-08-04. Headroom 5.8×. Not simulable — MA-003 models the probe as pure ohmic with no electrode effects. Bench test before G3; AC probe excitation is the v2 answer and is already out of scope for v1 |
| Buzzer draws > 30 mA or is too quiet at the lower corner | NFR-003 / NFR-007 fail | **Largely discharged (2026-08-04).** Part selected (D-010): AI-3035-TWT-3V-R, ≈ 2.9 mA at its operating point — 18 % of NFR-003 worst case (5.42 mA total, SIM-08g), rated 100 dB @ 10 cm. Loudness at the 2.5 V corner remains *unquantified* (NFR-007 concession, no SPL meter). Alarm current measured at bring-up |
| **The pre-driver's off-state current is multiplied by Q4's β into a false alarm** | Buzzer sounds with no water present, and standby blows NFR-002 — the worst failure mode this product has | **Created by D-009 and designed out, not tolerated.** SIM-08b reproduced it: 1.74 mA of dry-state buzzer current at 2.0 V / 5 °C / TC 2. Reb = 4.7 kΩ holds V_EB below turn-on at the worst modelled off-current, giving zero dry-state buzzer current in 2 × 360 corner runs. **The defence is the resistor *pair*, so Rb3 and Reb may not be re-valued independently at G3 or at a stock substitution: `Reb ≲ 5.4 kΩ` is the off-state bound, and the usable region is the SIM-08d plateau {Rb3 ≤ 2.2 kΩ} × {Reb 2.2…4.7 kΩ}. Frozen pair: Rb3 = 2.2 kΩ / Reb = 4.7 kΩ, verified over 360 corner runs; a substitute must stay inside that region.** Residual: real leakage above the modelled 93 µA would bring it back. Reb's headroom against the modelled off-state is **85× inside NFR-001's range** (worst dry-state V_EB 5.9 mV against the PNP's ~500 mV turn-on onset, over the 180 SIM-08g runs at ≥ 2.5 V) and **2.2× at 2.0 V**, below the corner — a margin at either operating point, not a proof. Verify in the dry state at bring-up, at the lowest supply the bench can set |
| **Below NFR-001's lower corner the device detects but cannot sound** | User believes a silent detector is a dry one | Inherent to D-009 and to every alternative considered (open point 6). v1 has no low-battery indication (§System Boundary), so the mitigation is documentation and the battery-change interval, not circuitry. A low-battery indicator is a candidate for v2 |
| Slow drying leaves a conductive film → chatter despite hysteresis | FR-005 fail | Size hysteresis in simulation; potentiometer sweep test per FR-005 |
| Exposed probes are handled by people: ESD / contact discharge reaches the Schmitt input | Damaged or degraded input transistor (β loss — the standby budget relies on high β), or false trigger | Sense-node robustness constraint (§Design Constraints); no separate ESD parts planned in v1 |
| Mains-hum pickup (50 Hz) on the high-impedance sense node (≈ 0.1–2 MΩ) via the probe leads | Chatter near the threshold despite DC-sized hysteresis | Keep probe leads short; size the hysteresis window with margin above expected ripple (SIM-02/SIM-04); optional sense-node capacitor (§Design Constraints) |
| Protection drop (D-007) starves the Schmitt stage or the buzzer at the low battery corner | NFR-001 re-check fails; FR-003/NFR-007 marginal at end-of-life cells | **Realised, and resolved the way this row predicted (2026-08-04).** SIM-06 confirmed the starvation; SIM-07 finding 4 showed no driver could fix it at 2.0 V; D-009 recovered 0.65 V with a high-side switch and the NFR-001 lower limit was renegotiated at requirements level, to **2.5 V** rather than the ≈ 2.2 V guessed here. D-007 itself is untouched and still costs ~0.19 V — reclaiming it stays available as a separate decision |

## Open Points

- Numeric trigger/release thresholds and the hysteresis ratio: defined in the simulation phase, frozen at G3, verified at G6 (FR-001, FR-002, FR-004, FR-005).
- Probe geometry final (A-002): fixed at probe design in the schematic phase.
- ~~Active (self-oscillating) buzzer assumed; confirmed at component selection.~~ **Closed 2026-08-04 (D-010):** AI-3035-TWT-3V-R, active piezo, THT, 2–5 VDC, selected against `docs/03-hardware/buzzer-selection-spec.md` after a nine-candidate screen.
- **Reverse-battery protection (D-007):** direction decided — protect with a series Schottky. Open remainder: the concrete diode (V_f, reverse leakage, THT package) at component selection, and the NFR-001 re-check in SIM-06 with MA-005.
- **Buzzer switch-off transient:** whether the selected buzzer needs a diode across it (magnetic transducer kickback protecting the driver transistor) is checked against its datasheet at component selection. **AI-3035 is piezo, i.e. capacitive rather than inductive, so kickback protection is not indicated** — but the same capacitance is an inrush at turn-on, which the ohmic model (MA-002) does not represent. Open for the bench.
- ~~**G2 re-approval (open, 2026-08-04):** D-009 adds a block to this architecture and D-010 fixes a component in it.~~ **Closed — G2 re-approved by the owner on 2026-08-04** against this revision, i.e. with the high-side switch block, the β-multiplication failure mode and the silent-band risk in the table below, and with the buzzer fixed by D-010. The original G2 of 2026-07-25 was granted against the two-block driver.
