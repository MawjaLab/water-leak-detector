# SIM-01 — Sense Divider Transfer (Results)

Status: **Simulated** (LTspice, no measurement). Simulation does not close any requirement — FR-001/FR-002 keep their bench verification.

> **Superseded in part by SIM-02:** the R_part = 620 kΩ recommendation below is correct for the divider taken *alone*, but with the Schmitt stage attached R_part also fixes the threshold voltage, which sets the emitter node and therefore the stage's output low level. SIM-02 selects **R_part = 180 kΩ** for that reason — see `sim-02-results.md`, finding 1. The transfer data, the current results and the geometric-mean reasoning in this document remain valid.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-01 definition, MA-001…MA-005, D-006), `docs/01-requirements/requirements.md` (FR-001, FR-002, NFR-002, derived sizing), `docs/02-system-design/system-architecture.md` (D-004, D-007).

| Item | Value |
| ---- | ----- |
| Schematic (source) | `hardware/simulation/sim-01-sense-divider.asc` |
| Solver log (evidence) | `hardware/simulation/sim-01-sense-divider.log` |
| Data export | `hardware/simulation/results/sim-01-results.csv` |
| Plots | `hardware/simulation/results/sim-01-transfer.png`, `sim-01-current.png` |
| Reproduce | `LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-01-sense-divider.asc` then `python tools/simulation/plot_sim01.py` |

## What was simulated

Both divider orientations in one file, each with its own battery and series reverse-protection Schottky (MA-005), so the per-orientation battery current is directly readable:

- **Probe high-side** — probe between rail and sense node, divider partner `R_part` from sense node to ground. V(sense) **rises** as the probe wets.
- **Probe low-side** — `R_part` from rail to sense node, probe from sense node to ground. V(sense) **falls** as the probe wets.

Stepped `.op`: R_probe over 30 points, 300 Ω → 10 MΩ (E6 log spacing plus the exact 200 kΩ and 2 MΩ landmarks), for R_part = 220 kΩ / 470 kΩ / 620 kΩ / 1 MΩ, at V_BAT = 3.0 V. The probe is modeled as a pure resistance (MA-003).

## Results

### Divider partner value

The separation between the FR-001 point (200 kΩ, must trigger) and the FR-002 point (2 MΩ, must not trigger) is what the Schmitt stage later has to resolve. Simulated, high-side orientation, V_BAT = 3.0 V:

| R_part | V_sense @ 200 kΩ | V_sense @ 2 MΩ | **Separation ΔV** | I_batt @ 300 Ω | I_batt @ 10 MΩ |
| ------ | ---------------: | -------------: | ----------------: | -------------: | -------------: |
| 220 kΩ | 1.568 V | 0.297 V | 1.271 V | 13.56 µA | 0.294 µA |
| 470 kΩ | 2.101 V | 0.571 V | 1.531 V | 6.37 µA | 0.287 µA |
| **620 kΩ** | **2.265 V** | **0.710 V** | **1.556 V** | **4.83 µA** | **0.282 µA** |
| 1 MΩ | 2.498 V | 1.000 V | 1.498 V | 3.00 µA | 0.273 µA |

**Recommendation: R_part = 620 kΩ (E24).**

This is not a value found by trial. Maximizing ΔV = V_rail · R_part · [1/(R₁+R_part) − 1/(R₂+R_part)] over R_part gives R_part = √(R₁·R₂) (Calculated) — the *geometric* mean of the two threshold resistances, not the arithmetic one. With R₁ = 200 kΩ and R₂ = 2 MΩ that is 632 kΩ; the nearest E24 value is 620 kΩ. The simulated grid confirms the optimum: 620 kΩ has the largest ΔV, and the curve is flat near the peak — 470 kΩ and 1 MΩ each lose only ≈ 25–60 mV, so the final choice is not sensitive to the exact value.

At 620 kΩ the sense node sits at 75.6 % of the rail at the trigger point and 23.7 % at the no-trigger point — a wide, symmetric window for the Schmitt thresholds (SIM-02).

**Teaching value (LR-002):** "put the divider partner at the geometric mean of the two resistances you must tell apart" is a rule the viewer can reuse, and the log-x transfer plot shows *why* — the divider's steepest region is centered on R_part.

### Orientation

Both orientations produce the same battery current at every point (verified in post-processing: relative difference < 1e-9 across all 120 operating points), and mirrored transfer curves. This corrects a planning assumption in D-006, which expected the high-side probe to draw ≈ 0 µA when dry while the low-side variant would not: **in both orientations the probe sits in series with R_part**, so an open (dry) probe carries no current either way. Orientation is therefore *not* a standby-current decision.

**Recommendation: probe high-side**, on signal polarity: wetting makes V(sense) rise, which is what an NPN-input emitter-coupled Schmitt trigger (D-004) needs to assert. The low-side variant delivers a falling signal and would need an added inversion — extra parts against NFR-004 with no gain for the resistor-role learning objective (LR-003). This recommendation is **provisional until SIM-02 fixes the Schmitt input polarity**; if that stage ends up PNP-input, the low-side orientation becomes the natural match and nothing else in this result changes.

Neither orientation is safer on a broken probe lead: an open lead reads as "dry" in both, so both fail silent (no false alarm, no detection).

### Standby and wet-state current

Sense-path current at R_part = 620 kΩ (Simulated, V_BAT = 3.0 V):

| Probe state | R_probe | I_battery | V_sense (high-side) | Sense-node Thevenin R |
| ----------- | ------: | --------: | ------------------: | --------------------: |
| Maximum wet (derived sizing) | 300 Ω | 4.83 µA | 2.994 V | 0.3 kΩ |
| FR-001 trigger point | 200 kΩ | 3.65 µA | 2.265 V | 151 kΩ |
| FR-002 no-trigger point | 2 MΩ | 1.15 µA | 0.710 V | 473 kΩ |
| Dry proxy (MA-003 sweep end) | 10 MΩ | 0.28 µA | 0.175 V | 584 kΩ |
| Truly dry | open | 0 µA | 0 V | 620 kΩ |

The sense path is **not** a factor in the standby budget: 0.28 µA at the dry proxy is 0.11 % of the 250 µA NFR-002 limit, and even the maximum wet case (4.83 µA) stays inside the ≤ 10 µA that D-006 allocates to this branch. The whole standby budget therefore belongs to the Schmitt bias chain, as D-006 planned — to be confirmed in SIM-03.

### Reverse-protection diode (D-007 / MA-005)

The series Schottky drops **0.3 mV … 5 mV** across the entire sweep, because the sense path never draws more than ≈ 5 µA. The datasheet-typical "≈ 0.3 V Schottky drop" applies at rated current, not here. Consequence: the protection diode is irrelevant for the sense divider and for the standby corner, and the D-007 rail penalty (≈ 1.8 V at the 2.0 V battery corner) will be set almost entirely by the **alarm** current — it must be evaluated in SIM-05/SIM-06, not extrapolated from this simulation.

## Pass criteria

| SIM-01 criterion (simulation plan) | Result |
| ---------------------------------- | ------ |
| V_sense monotonic over the full range | **Pass** — strict monotonicity asserted in post-processing for all four R_part values, both orientations |
| Usable separation between the 200 kΩ and 2 MΩ points | **Pass** — 1.556 V of a 2.996 V rail at R_part = 620 kΩ |
| Orientation recommendation feeds D-006 | **Delivered** — high-side, provisional on the SIM-02 input polarity |

## Findings carried forward

1. **Sense-node loading is the binding constraint for SIM-02 (risk).** The divider is deliberately high-impedance: at the trigger point it delivers only 3.65 µA from a 151 kΩ source. Using a 10 % threshold-shift criterion (chosen here as the loading guideline, not a requirement), the Schmitt input may draw at most ≈ 0.37 µA of base current, which with a low-current β ≈ 100 caps the input transistor's collector current at ≈ 37 µA. That is inside the 150 µA D-006 bias allocation, so a plain two-BJT stage looks feasible — but it is tight, and β at tens of µA is far below the datasheet's high-current figure. SIM-02 must check base-current loading explicitly against the 2N3904 model (MA-001), and re-check against the real device at component selection. Fallbacks if it fails: buffer the sense node (emitter follower / Darlington input) or lower R_part and accept less separation.
2. **D-006 correction.** The "≈ 0 µA if the probe sits high-side" note in the standby allocation is wrong and is corrected in the simulation plan: both orientations draw zero when dry.
3. **Diode drop belongs to the alarm analysis**, not the standby analysis (see above).
4. ~~**All values remain provisional against A-001/A-002** — … blocking for G3.~~ **Superseded 2026-08-11 (D-012): no longer blocking.** The band is accepted as measured rather than re-derived. The mechanism still holds if it were ever revisited: a moved detection band takes R_part with it, directly through the geometric-mean rule.

## Model note

LTspice 26 no longer ships a `1N5817` model in `lib/cmp/standard.dio`. The model used here is the parameter set from LTspice XVII's `standard.dio` (`mfg=OnSemi`, `type=Schottky`), embedded as a local `.model` directive in the `.asc` so the simulation is reproducible without machine-local libraries. It is a placeholder per MA-005 and is replaced by the selected diode's datasheet-based model at component selection.
