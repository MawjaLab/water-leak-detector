# SIM-03 — Standby Current (Results)

Status: **Simulated** (LTspice, no measurement). NFR-002 is a measurement requirement — it is closed at bring-up with a real meter, not here.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-03 definition, D-006, MA-001…MA-005), `docs/03-hardware/sim-02-results.md` (value set under test), `docs/01-requirements/requirements.md` (NFR-001, NFR-002, A-003), `docs/02-system-design/system-architecture.md` (D-005, D-007).

| Item | Value |
| ---- | ----- |
| Schematic (source) | `hardware/simulation/sim-03-standby.asc` |
| Solver log (evidence) | `hardware/simulation/sim-03-standby.log` |
| Data export | `hardware/simulation/results/sim-03-results.csv` (36 operating points) |
| Plots | `hardware/simulation/results/sim-03-standby.png`, `sim-03-driver-load.png` |
| Reproduce | `WINEPREFIX=<LTspice wine prefix> LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-03-standby.asc` then `python tools/simulation/plot_sim03.py` |

## What was simulated

Operating-point analysis of the SIM-02 value set — R_part 180 kΩ, Rc1 470 kΩ, Rb 300 kΩ, Re 24 kΩ, Rc2 150 kΩ (all E24) — in the dry state, stepped three ways:

- **V_BAT** = 2.0 / 3.0 / 3.3 V, the full NFR-001 range.
- **R_probe** = 10 MΩ (the MA-003 dry proxy) and 1 TΩ (stand-in for a truly open probe; a genuinely open node cannot be netlisted).
- **R_load** on V(out) = 1 GΩ … 47 kΩ. This is **not a circuit component**. It is a topology-independent stand-in for whatever base network the SIM-05 driver stage will hang on the output, so that stage's standby cost can be bounded before its topology is decided.

The series reverse-protection Schottky is in every run (MA-005). β is fixed at the low sensitivity value (three `.step` levels were already in use); SIM-02 measured 21.2 µA against 21.3 µA standby across β = 40…300, so the standby result is β-insensitive.

Two consistency checks run in post-processing on all 36 points: the three rail branch currents sum to the battery current to within 1 pA, and Q1 is off everywhere (I_C < 1 nA) — i.e. every point really is a dry state.

## Results

Dry state, R_probe = 10 MΩ, no driver attached:

| V_BAT | Circuit rail | Sense path | Reference chain (Rc1/Rb) | Q2 branch (Rc2) | Bias chain total | **Battery total** | of NFR-002 |
| ----- | -----------: | ---------: | -----------------------: | --------------: | ---------------: | ----------------: | ---------: |
| 2.0 V | 1.989 V | 0.20 µA | 2.66 µA | 8.35 µA | 11.02 µA | **11.21 µA** | 4.5 % |
| 3.0 V | 2.982 V | 0.29 µA | 4.26 µA | 16.67 µA | 20.93 µA | **21.22 µA** | 8.5 % |
| 3.3 V | 3.280 V | 0.32 µA | 4.79 µA | 18.37 µA | 23.16 µA | **23.48 µA** | 9.4 % |

Worst case is the 3.3 V corner, as expected for a resistively-biased stage. With a truly open probe the total drops to 23.16 µA — the sense path contributes 0.32 µA at the 10 MΩ proxy and nothing at all when open, confirming SIM-01.

The protection diode drops **10–20 mV** across this range (D-007 / MA-005). As SIM-01 predicted, the datasheet-typical Schottky drop does not apply at microamps; the D-007 rail penalty is set by the alarm current and belongs to SIM-05/SIM-06.

Node voltages in the dry state (Simulated):

| V_BAT | V(sense) | V(b2) | V(ve) | V(out) | Q2 |
| ----- | -------: | ----: | ----: | -----: | -- |
| 2.0 V | 0.035 V | 0.737 V | 0.206 V | 0.736 V | active, V_CE = 0.53 V |
| 3.0 V | 0.053 V | 0.977 V | 0.424 V | 0.482 V | saturated, V_CE = 58 mV |
| 3.3 V | 0.058 V | 1.030 V | 0.474 V | 0.524 V | saturated, V_CE = 51 mV |

## Decision D-006 — standby budget allocation

**Decided (provisionally, pending SIM-06): the planned allocation holds with large margin, and no re-scaling of the bias resistors is needed.**

| Branch | Planned budget @ 3.3 V | Simulated @ 3.3 V | Verdict |
| ------ | ---------------------: | ----------------: | ------- |
| Schmitt bias chain (conducting branch + base network) | ≤ 150 µA | 23.16 µA | **6.5× under** |
| Sense path, dry state | ≤ 10 µA | 0.32 µA | **31× under** |
| Driver stage off-leakage | ≤ 1 µA | base network ≤ 1.4 µA for any network ≥ 47 kΩ; transistor leakage not covered — see finding 4 | **open**, closes in SIM-05 |
| **Planned total** | **≤ 200 µA** | **23.48 µA** | **8.5× under** |

Against the three D-006 decision criteria: (1) total ≤ 200 µA at 3.3 V — met with 11.7 % consumed; (2) enough base drive at the trigger point — established in SIM-02 (the trigger point moves 1.7 % across a 7.5× β range); (3) all values in E24 — yes, by construction.

"All corners" in criterion 1 also covers temperature and resistor tolerance, which are **not** in this simulation. The decision is therefore recorded as provisional and is confirmed — or reopened — by SIM-06.

## Findings

### 1. Battery life is no longer limited by the circuit

At the worst-case 23.48 µA and A-003's ≥ 2200 mAh usable AA capacity, the load alone would run for ≈ 10.7 years (Calculated: 2200 mAh / 23.48 µA ≈ 93 700 h). NFR-002's target is ≥ 1 year, so the requirement is met by roughly an order of magnitude *in the simulation*.

The honest reading is not "10 years of battery life". At tens of microamps, alkaline **self-discharge** — a few percent per year — exhausts the cells long before the load does, and the leakage paths listed under Risks are not modelled. The defensible claim is: the circuit's own draw has stopped being the limiting factor, and NFR-002 is comfortable rather than tight.

### 2. The conducting Q2 branch dominates; the reference chain is cheap

Of the 23.16 µA bias current at 3.3 V, 18.37 µA (79 %) flows through Rc2 and Q2 — the branch that must conduct to hold the alarm off — and only 4.79 µA through the Rc1/Rb reference chain. If standby ever needs cutting, Rc2 is the lever, not the reference divider. That also means the standby current and the output drive capability are the *same* current: lowering it directly weakens the drive available to the SIM-05 driver stage.

### 3. The idle output level is worst at the *low* supply corner

V(out) in the dry state is **0.736 V at 2.0 V**, against 0.524 V at 3.3 V. The direction is counterintuitive and matters: at 2.0 V the tail current falls to 8.35 µA, so the drop across Rc2 (8.35 µA × 150 kΩ = 1.25 V) no longer reaches the rail, and Q2 leaves saturation (V_CE = 0.53 V). The idle level is then set by the resistor, not by V_CE(sat).

Consequence for SIM-05: **the driver's off-margin must be checked at the 2.0 V corner, not at 3.3 V.** A Darlington driver (turn-on ≈ 1.0–1.2 V) still stays off against 0.736 V, but the margin shrinks from ≈ 0.7 V to ≈ 0.3–0.45 V. A single NPN would already be conducting.

### 4. What a driver base network costs in standby is bounded by construction

Because the output branch is fed through Rc2 = 150 kΩ, anything hung on V(out) is current-limited by that resistor. At 3.3 V:

| R_load on V(out) | I through it | Battery total | Increase | V(out) |
| ---------------- | -----------: | ------------: | -------: | -----: |
| none (1 GΩ) | 0.00 µA | 23.48 µA | — | 0.524 V |
| 1 MΩ | 0.51 µA | 23.58 µA | +0.09 µA | 0.513 V |
| 470 kΩ | 1.07 µA | 23.68 µA | +0.20 µA | 0.501 V |
| 220 kΩ | 2.17 µA | 23.88 µA | +0.40 µA | 0.477 V |
| 100 kΩ | 4.32 µA | 24.26 µA | +0.78 µA | 0.432 V |
| 47 kΩ | 7.70 µA | 24.86 µA | +1.38 µA | 0.362 V |

Any base network of 47 kΩ or more adds **at most 1.4 µA** to standby — and pulls the idle level *down*, which improves the driver's off-margin. The D-006 driver row (≤ 1 µA) is therefore satisfiable by any sensible base network.

This bounds the base network only. **It does not cover the driver transistor's own collector-emitter leakage through the buzzer**, which is a separate path from the rail, is device-dependent, and is not in this model (see Risks).

## Pass criteria

| SIM-03 criterion (simulation plan) | Result |
| ---------------------------------- | ------ |
| Meets the D-006 budget at the worst-case supply corner | **Pass** — 23.48 µA at 3.3 V against a ≤ 200 µA planned total (11.7 %), and 9.4 % of the NFR-002 limit |
| Branch split reported (sense path, bias chain, driver leakage) | **Delivered** — sense 0.32 µA, bias chain 23.16 µA; the driver branch is bounded, not yet measured (finding 4) |

## Findings carried forward

1. **SIM-05:** check the driver's off-margin at **2.0 V** where V(out) idles at 0.736 V, not at 3.3 V. The base network may be sized freely down to ≈ 47 kΩ without a standby concern; the driver's collector leakage still has to be accounted for.
2. **SIM-06:** temperature and ±5 % tolerance are untested. V_BE drift moves V(ve) and therefore both the tail current and V(out); leakage roughly doubles per 10 °C. The D-006 decision is provisional until this runs.
3. **Bring-up:** NFR-002 is a measurement requirement. The measured value should be compared against 23.48 µA at 3.3 V; a large excess points at board leakage rather than at the design.
4. **Component selection:** the transistor's V_CE(sat) at ~18 µA sets the idle output level (finding 3), and its I_CBO adds directly to standby. Both need datasheet numbers.

## Risks

| Risk | Detail |
| ---- | ------ |
| Leakage is not modelled | `QNSIM` carries no leakage terms, and the simulation has no PCB model. At 23 µA total, a real 2N3904's I_CBO (tens of nA at 25 °C, roughly doubling per 10 °C) is ~1 %, but **surface leakage across a damp board is unbounded in this model** — and this is a water detector, so condensation on the sense area is a foreseeable state. Mitigations at layout: guard spacing around the sense node, clean flux removal, conformal coating outside the probe area. |
| Provisional against corners | Temperature and tolerance are SIM-06's job; the numbers above are the 25 °C, nominal-resistor case. |
| Provisional against A-001/A-002 | **No longer blocking for G3 (D-012, 2026-08-11)** — the band is accepted as measured rather than re-derived, and this sweep is not reopened. The conditional stands in principle: a moved detection band would change R_part and require a re-run. |
