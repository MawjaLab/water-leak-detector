# SIM-02 — Schmitt Trigger DC Transfer (Results)

Status: **Simulated** (LTspice, no measurement). Simulation does not close any requirement — FR-001/FR-002/FR-004/FR-005 keep their bench verification.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-02 definition, MA-001…MA-005, D-006), `docs/03-hardware/sim-01-results.md` (R_part starting point, orientation, loading guideline), `docs/01-requirements/requirements.md` (FR-001, FR-002, FR-004, FR-005, NFR-002, derived sizing), `docs/02-system-design/system-architecture.md` (D-004, D-007).

| Item | Value |
| ---- | ----- |
| Schematic (source) | `hardware/simulation/sim-02-schmitt-transfer.asc` |
| Solver log (evidence) | `hardware/simulation/sim-02-schmitt-transfer.log` |
| Data export | `hardware/simulation/results/sim-02-results.csv` (one row per candidate × β), `sim-02-transfer.csv` (curve of the chosen set) |
| Plots | `hardware/simulation/results/sim-02-hysteresis.png`, `sim-02-value-study.png` |
| Reproduce | `WINEPREFIX=<LTspice wine prefix> LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-02-schmitt-transfer.asc` then `python tools/simulation/plot_sim02.py` |

## What was simulated

The sense divider (probe **high-side**, SIM-01) feeding the two-BJT emitter-coupled Schmitt trigger of D-004:

- **Q1** — input transistor, base on the sense node, collector on node `b2`.
- **Q2** — reference transistor, base on `b2`, collector on `out`.
- **Rc1 / Rb** — divider from the rail that sets the reference level on `b2`; also Q1's collector load.
- **Re** — shared emitter resistor (node `ve`), the hysteresis core.
- **Rc2** — output load, read by the SIM-05 driver stage.

Every run includes the series reverse-protection Schottky (MA-005). Transistors use the LTspice 26 `2N3904` parameter set, copied into the schematic locally with `Bf` made steppable (see Model note).

### Method deviation from the plan

The plan specifies a **DC sweep** of R_probe. A `.dc` sweep returns only one branch of a hysteretic circuit — it cannot show trigger and release separately. Instead R_probe is a behavioral resistor driven logarithmically **10 MΩ → 100 kΩ → 10 MΩ** by a ramp source, and the analysis is a transient. The circuit has no reactance beyond the transistor junction capacitances (≈ 4 pF against ≈ 100 kΩ → microseconds) while the ramp takes 1 s per direction, so the sweep is quasi-static: it is a DC transfer curve traced in both directions, and both switching points come from one run. The same technique carries into SIM-04.

## Value study

Three resistor groups trade against each other, so the values were screened as a grid rather than tuned by hand. `Rc1`/`Rb` are sized to place the trigger near R_probe = 632 kΩ — the geometric mean of the FR-001 (200 kΩ) and FR-002 (2 MΩ) landmarks, the same centering rule SIM-01 used for R_part. All candidate values are E24. Twelve candidate sets × two β values = 24 runs; candidates 10–12 repeat set 4 with a larger output load `Rc2`.

**Screening guidelines** — chosen here for the screen, *not* requirements:

| Guideline | Value | Reason |
| --------- | ----- | ------ |
| Trigger and release inside the band | 200 kΩ < R < 2 MΩ | FR-001 / FR-002 must hold with margin |
| Hysteresis ratio R_release / R_trigger | ≥ 1.5 | chatter margin for FR-005 |
| Sense-node loading shift | ≤ 10 % | inherited from SIM-01 finding 1 |
| Standby current | ≤ 150 µA | D-006 allocation for the always-on branches |

Full results: `sim-02-results.csv` and `sim-02-value-study.png`. The four sets that differ only in `Rc2` (all with R_part 180 kΩ / Rc1 470 kΩ / Rb 300 kΩ / Re 24 kΩ) show the deciding trade:

| Cand | Rc2 | R_trigger (β=40 / β=300) | β spread | Hysteresis ratio | V_OL | I_standby |
| ---- | --- | ------------------------ | -------- | ---------------- | ---- | --------- |
| 4 | 82 kΩ | 404 kΩ / 362 kΩ | 10.4 % | 1.73 / 1.98 | 1.28 V | 25.1 µA |
| 10 | 110 kΩ | 404 kΩ / 373 kΩ | 7.8 % | 1.73 / 1.93 | 0.70 V | 25.1 µA |
| **11** | **150 kΩ** | **428 kΩ / 420 kΩ** | **1.7 %** | **1.64 / 1.71** | **0.48 V** | **21.2 µA** |
| 12 | 220 kΩ | 485 kΩ / 484 kΩ | 0.2 % | 1.44 / 1.48 | 0.36 V | 16.7 µA |

## Recommendation

**Candidate 11: R_part = 180 kΩ, Rc1 = 470 kΩ, Rb = 300 kΩ, Re = 24 kΩ, Rc2 = 150 kΩ (all E24).**

| Quantity | β = 40 | β = 300 |
| -------- | -----: | ------: |
| R_trigger (wetting) | 428 kΩ | 420 kΩ |
| R_release (drying) | 700 kΩ | 718 kΩ |
| Hysteresis ratio | 1.64 | 1.71 |
| Threshold voltage on the sense node | 0.818 V | 0.805 V |
| Hysteresis at the sense node | 165 mV | 152 mV |
| Output low / high | 0.48 V / 2.98 V | 0.47 V / 2.98 V |
| Standby current (dry) | 21.2 µA | 21.3 µA |
| Sense-node droop before switching | 1.8 mV | 0.4 mV |

It is chosen over its neighbours because the **trigger point barely depends on transistor gain** — 1.7 % across a 7.5× β range, against 10.4 % for candidate 4. Candidate 12 is even more stable but drops below the hysteresis guideline; candidate 10 keeps more hysteresis but is 4.6× more β-sensitive. Both switching points sit inside the FR-001/FR-002 band with ≥ 2× margin on each side (428 kΩ against the 200 kΩ trigger point, 2 MΩ against the 718 kΩ release point), and standby is ~7× under the D-006 allocation.

Operating points of the recommended set (Simulated, V_BAT = 3.0 V, β = 40):

| State | V(sense) | V(b2) | V(ve) | V(out) | Conducting | I_battery |
| ----- | -------: | ----: | ----: | -----: | ---------- | --------: |
| Dry (10 MΩ) | 0.053 V | 0.977 V | 0.424 V | 0.482 V | Q2 (I_C = 16.7 µA, V_CE = 58 mV) | 21.2 µA |
| Wet (100 kΩ) | 1.016 V | 0.438 V | 0.431 V | 2.979 V | Q1 (I_C = 3.9 µA, V_CE = 7 mV) | 25.0 µA |

## Findings

### 1. R_part moves from 620 kΩ (SIM-01) to 180 kΩ — the threshold voltage is not free

SIM-01 chose R_part = 620 kΩ to maximise the *voltage separation* between the FR-001 and FR-002 points, treating the divider in isolation. With the Schmitt stage attached, R_part also fixes the **threshold voltage**, and that voltage propagates:

- The stage switches when V(sense) ≈ V(b2), so the reference level — and with it the emitter node V(ve) = V(b2) − V_BE — is set by where the threshold has to sit.
- The output low level is V(ve) + V_CE(Q2), so **a higher threshold directly raises V_OL**: 620 kΩ-class thresholds put V_OL near 1.3 V, which no ground-referenced driver can treat as "off".

At 180 kΩ the separation between the two landmark points drops to 1.169 V (Calculated, V_rail = 2.99 V) from the 1.556 V that SIM-01 measured at 620 kΩ — about 25 % less, still a wide margin for a stage whose measured hysteresis is 165 mV. This supersedes SIM-01's R_part recommendation; SIM-01's transfer data and its geometric-mean reasoning remain valid for the divider taken alone.

### 2. Sense-node loading is *not* the binding constraint SIM-01 expected

SIM-01 carried forward a risk: the divider delivers only microamps, so Q1's base current might shift the threshold by more than 10 %. Measured here, before regeneration starts, the sense node droops **1.8 mV (β = 40) / 0.4 mV (β = 300)** below the unloaded divider value — a threshold shift of 0.3 % / 0.1 %, far inside the guideline.

The reason the concern did not materialise: at the moment the loop becomes unstable Q1 is only just conducting, so its base current is tens of nanoamps. The large base current does appear — 14 µA in the fully wet state, dragging V(sense) from an unloaded 1.9 V down to 1.02 V — but that happens *after* switching, as a consequence, and it deepens Q1's saturation rather than disturbing the threshold. An independent check of the same conclusion: base-current loading is the only β-dependent mechanism in this stage, and the trigger point moves only 1.7 % across a 7.5× β range.

### 3. The output low level is set by the emitter node, and Rc2 buys it back

V_OL = V(ve) + V_CE(Q2) can only reach ground if Q2 saturates, and saturating Q2 costs base current that the high-value Rc1/Rb chain (3.3 µA) has to supply. The Rc2 sweep quantifies how far this can be pushed: 82 kΩ leaves Q2 in the active region (V_OL = 1.28 V), while 150 kΩ saturates it (V_CE = 58 mV, V_OL = 0.48 V) at a base current of 1.0 µA — under a third of the chain current, so the reference level holds. Beyond that the hysteresis starts to pay for it (candidate 12).

Saturating Q2 also makes V_OL **β-independent** (0.48 V vs 0.47 V across the β range), which is what stabilises the trigger point in finding 2.

### 4. The Schmitt output cannot drive a plain NPN buzzer driver

Interface specification handed to SIM-05 (Simulated levels, Calculated drive):

| Property | Value |
| -------- | ----- |
| Output high (alarm) | 2.98 V, sourced through Rc2 = 150 kΩ from the rail |
| Output low (idle) | 0.48 V, Q2 saturated |
| Base current available at V(out) ≥ 1.3 V | ≈ 11 µA (Calculated: (2.98 V − 1.3 V) / 150 kΩ) |

A single NPN driver fails on both counts: 0.48 V is not a clean "off" for a 0.6 V base-emitter junction, and ≈ 11 µA of drive at β ≈ 150 yields ≈ 1.7 mA — far short of the ≈ 25 mA the buzzer assumption (MA-002) needs. Two paths, both to be evaluated in SIM-05:

- **Darlington driver** (β ≥ 5000 → ≈ 56 mA capability from 11 µA; turn-on ≈ 1.2 V leaves ≥ 0.7 V of off-margin against V_OL = 0.48 V). Costs one THT part; D-004 rejected the Darlington as the *threshold detector*, not as the driver, so this does not reopen that decision.
- **Low-current buzzer** (≤ 3 mA piezo type) with a single NPN, which would also relax NFR-003.

## Pass criteria

| SIM-02 criterion (simulation plan) | Result |
| ---------------------------------- | ------ |
| R_trigger satisfies "triggers at ≤ 200 kΩ" (FR-001) | **Pass** — trigger at 428 kΩ (β = 40), so any probe path at or below 200 kΩ triggers, with 2.1× margin |
| No trigger at ≥ 2 MΩ (FR-002) | **Pass** — release at 700 kΩ; the stage is off everywhere above it, 2.9× margin |
| Visible hysteresis between trigger and release (FR-004/FR-005) | **Pass** — 428 kΩ → 700 kΩ, ratio 1.64; 165 mV at the sense node |
| Sense-node loading inside the guideline | **Pass** — 0.3 % threshold shift against the ≤ 10 % guideline |
| Standby inside the D-006 allocation | **Pass** — 21.2 µA against ≤ 150 µA (to be confirmed across corners in SIM-03) |

## Findings carried forward

1. **SIM-03 (standby):** the dry-state total is 21.2 µA at 3.0 V, split ≈ 16.7 µA through the Q2 branch, ≈ 3.3 µA through the Rc1/Rb chain, ≈ 0.3 µA through the sense path. This is ~12 % of the NFR-002 limit and needs re-checking at 3.3 V and across the D-006 branch split.
2. **SIM-04 (chatter):** hysteresis is 165 mV at the sense node. The node's Thevenin impedance at the trigger point is ≈ 127 kΩ (Calculated: 180 kΩ ∥ 428 kΩ), so induced hum and probe noise must stay well under that 165 mV — this is the quantitative input for the optional sense-node capacitor.
3. **SIM-05 (driver):** interface specification in finding 4; the driver topology is an open decision.
4. **SIM-06 (corners):** the threshold contains a V_BE term (D-004's accepted risk). The β sensitivity is now bounded (1.7 %), but supply and temperature are untested — V_BE drift moves V(ve) directly, and V_OL with it.
5. **Component selection:** the transistor's low-current β no longer needs to be high (the 1.7 % spread from β = 40 to 300 shows the design is insensitive), but V_CE(sat) at ~17 µA does matter, since V_OL rests on it.
6. ~~**All values stay provisional against A-001/A-002** — the tap-water measurement before G3 is still blocking.~~ **Superseded 2026-08-11 (D-012): no longer blocking.** The detection band is accepted as measured (wet ≈ 13…79 kΩ, dry OL) instead of re-derived, and SIM-02 is **not** reopened. If the band ever did move, R_part would follow and the whole chain above would be re-run — but nothing in v1 will move it.

## Risks

| Risk | Detail |
| ---- | ------ |
| High-impedance nodes | The Rc1/Rb chain carries 3.3 µA and the sense node sits at ≈ 127 kΩ. Surface leakage across a damp PCB — plausible in a *water* detector — competes directly with those currents. Mitigations to consider at layout: guard spacing, no flux residue, conformal coating on the sense area. Not simulated. |
| Model coverage | The shipped 2N3904 model has no low-current β roll-off and no leakage terms, so real-device I_CBO and V_CE(sat) at tens of microamps are unverified. Component selection must check both against the datasheet. |
| Buzzer assumption | MA-002's ≈ 25 mA at 3.3 V drives the driver conclusion in finding 4. A different buzzer changes that conclusion. |

## Model note

`QNSIM` is the `2N3904` parameter set shipped with LTspice 26 (`lib/cmp/standard.bjt`, `mfg=NXP`), copied into the schematic as a local `.model` with `Bf` turned into a stepped parameter. Copying it keeps MA-001's intent while making the gain sweep possible and removing the dependency on a machine-local library.

**β = 300** is the shipped value. **β = 40 is a sensitivity case, not a datasheet figure.** The shipped model omits the low-current recombination parameters (`Ise`/`Ne`), so it holds β near 300 down to the tens of microamps this stage runs at, which is optimistic for a real small-signal NPN. The real device's low-current gain is checked against its datasheet at component selection.

The 1N5817 model is the local copy described in MA-005 (LTspice 26 no longer ships it).
