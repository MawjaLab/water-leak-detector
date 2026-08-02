# SIM-07 — Driver study for D-008 (Results)

Status: **Simulated** (LTspice, no measurement). No requirement is closed here — FR-003, FR-007, NFR-001, NFR-002, NFR-003 and NFR-007 all keep the bench verification defined in the requirements document.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-07 definition, D-006, D-008, MA-001…MA-005), `sim-02-results.md` (value set, output levels), `sim-05-results.md` (Darlington decision, open buzzer risk), `sim-06-results.md` (the 2.0 V failure this study was opened to answer), `docs/01-requirements/requirements.md` (FR/NFR), `docs/02-system-design/system-architecture.md` (D-004, D-007).

| Item | Value |
| ---- | ----- |
| Schematics (source) | `hardware/simulation/sim-07-rescale-study.asc`, `sim-07b-supply-scan.asc`, `sim-07c-darlington-lowcurrent.asc` |
| Solver logs (evidence) | `hardware/simulation/sim-07-rescale-study.log`, `sim-07b-supply-scan.log`, `sim-07c-darlington-lowcurrent.log` |
| Data export | `hardware/simulation/results/sim-07-screen.csv` (72 runs), `sim-07-supply.csv` (84 runs), `sim-07-driver.csv` (56 runs) |
| Plots | `hardware/simulation/results/sim-07-screen.png`, `sim-07-supply.png`, `sim-07-driver.png` |
| Reproduce | `WINEPREFIX=<LTspice wine prefix> LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-07-rescale-study.asc` (likewise for `07b`/`07c`) then `python tools/simulation/plot_sim07.py` |

## Why this simulation exists

SIM-06 ended with an open decision: the circuit detects correctly at a 2.0 V battery but cannot usefully alarm there, because the protection diode and the Darlington's saturation together take 1.54 V of a 1.79 V rail and leave the buzzer 0.456 V. Three ways out were put to the owner. The owner chose **option 2 — change the driver**: replace the Darlington with a single NPN driving a low-current active piezo, which drops ~0.2 V instead of ~1.3 V and would also relax NFR-003.

Two further inputs arrived with that decision and shaped this study:

- **Keep the schematic simple.** The project exists to show the development process, and the electronics focus topic is resistors (LR-003). A driver change that costs fewer parts is worth more here than one that costs more.
- **A measured probe resistance**: 120 kΩ ± 20 kΩ, two copper wires of 0.60 mm outer diameter in normal tap water. That measurement is handled separately (it acts on A-002 and D-003, not on the driver) and is not used in this study; the detection band is left where SIM-02 put it.

The single-NPN driver was *not* a free swap, because the SIM-02 value set was chosen for a Darlington. This study therefore did the full re-scale the owner approved — screen new resistor sets, then scan the supply — before testing the fallback.

## SIM-07 — candidate screen

Twelve candidate value sets × two β values × three supplies = 72 transient runs, at 5 °C (the worst case for V_BE, which is what starves the stage at low rail). Candidates lower Re to raise the tail current and lower the Rc1/Rb chain to give Q2 more base drive, so it can still saturate into a smaller Rc2. The buzzer is modelled at 1 kΩ — about 3 mA at a 3 V rail, the hardest case in the "≤ 3 mA" class.

| Set | R_part / Rc1 / Rb / Re / Rc2 | worst leak | worst swing | verdict |
| --- | ---------------------------- | ---------: | ----------: | ------- |
| 1 | 180k / 470k / 300k / 10k / 47k | 1689.42 µA | 1 mV | **fail** |
| 2 | 180k / 470k / 300k / 6.8k / 33k | 1715.89 µA | 1 mV | **fail** |
| 3 | 180k / 470k / 300k / 4.7k / 22k | 1913.50 µA | 2 mV | **fail** |
| 4 | 180k / 220k / 150k / 10k / 47k | 1637.21 µA | 2 mV | **fail** |
| 5 | 180k / 220k / 150k / 6.8k / 33k | 1702.38 µA | 2 mV | **fail** |
| 6 | 180k / 220k / 150k / 4.7k / 22k | 1727.62 µA | 2 mV | **fail** |
| 7 | 180k / 150k / 100k / 6.8k / 33k | 1706.28 µA | 2 mV | **fail** |
| 8 | 180k / 150k / 100k / 4.7k / 22k | 1729.27 µA | 2 mV | **fail** |
| 9 | 270k / 150k / 100k / 6.8k / 33k | 1706.28 µA | 2 mV | **fail** |
| 10 | 270k / 220k / 220k / 6.8k / 33k | **75.12 µA** | 65 mV | **fail** |
| 11 | 390k / 220k / 220k / 6.8k / 33k | 75.12 µA | 65 mV | **fail** |
| 12 | 270k / 180k / 180k / 4.7k / 22k | 316.23 µA | 41 mV | **fail** |

"Worst" is over both β values and all three supplies. The D-006 driver row is ≤ 1 µA; the best set misses it by 75×, the worst by more than 1900×. Set 10 is the best of them and is the one SIM-07b scans.

The pattern is more informative than the ranking: the sets that lower the Rc1/Rb chain (4–9) do give Q2 more base drive, but they do not help, because the problem is not Q2's saturation. Only sets 10–12, which raise Rb toward Rc1 and so raise the reference level, move the number at all — and they still fail.

## SIM-07b — supply scan of the best candidate

Set 10, supply swept 2.0 → 3.3 V in 0.1 V steps, β 40/300, temperature 5/25/40 °C: 84 runs. Each row is the envelope over all six β/temperature combinations at that supply.

| V_BAT | worst V_OL | worst swing | worst leak | worst standby | verdict |
| ----- | ---------: | ----------: | ---------: | ------------: | ------- |
| 2.0 V | 632 mV | 65 mV | 75.12 µA | 118.7 µA | **fail** |
| 2.1 V | 613 mV | 87 mV | 34.10 µA | 81.9 µA | **fail** |
| 2.2 V | 581 mV | 120 mV | 9.17 µA | 61.6 µA | **fail** |
| 2.3 V | 540 mV | 164 mV | **1.62 µA** | 63.2 µA | **fail** |
| 2.4 V | 508 mV | 181 mV | 2.59 µA | 67.2 µA | **fail** |
| 2.5 V | 502 mV | 168 mV | 4.40 µA | 71.9 µA | **fail** |
| 2.6 V | 508 mV | 155 mV | 7.59 µA | 78.0 µA | **fail** |
| 2.7 V | 518 mV | 142 mV | 13.14 µA | 86.5 µA | **fail** |
| 2.8 V | 531 mV | 129 mV | 22.52 µA | 98.7 µA | **fail** |
| 2.9 V | 545 mV | 116 mV | 37.67 µA | 116.8 µA | **fail** |
| 3.0 V | 560 mV | 105 mV | 60.70 µA | 142.7 µA | **fail** |
| 3.1 V | 575 mV | 94 mV | 94.88 µA | 179.7 µA | **fail** |
| 3.2 V | 590 mV | 84 mV | 163.88 µA | 251.3 µA | **fail** |
| 3.3 V | 604 mV | 71 mV | 273.16 µA | 363.2 µA | **fail** |

There is no supply in the NFR-001 range at which the single-NPN driver works. The off-state current has a **minimum near 2.3 V** and rises in both directions, and even at that minimum it misses the D-006 row by 1.6×. At 3.2 V and above the leak alone pushes total standby past the D-006 planned total.

## SIM-07c — the surviving half: low-current buzzer on the existing Darlington

The single NPN was only half of D-008; the other half was the low-current piezo. This run keeps the SIM-05 Darlington and the **SIM-02 value set exactly as they are** and changes only the buzzer, at β = 40 and 5 °C — the worst case for the Darlington's saturation drop, which is the quantity under test.

| Buzzer | Darlington drop @ 3.0 V | V_buzzer @ 2.0 V | V_buzzer @ 3.0 V | alarm @ 3.3 V | of NFR-003 |
| ------ | ----------------------: | ---------------: | ---------------: | ------------: | ---------: |
| 130 Ω (MA-002 original, ~25 mA class) | 1.260 V | 0.476 V | 1.492 V | 13.90 mA | 46 % |
| **1 kΩ (~2.4 mA)** | **0.740 V** | **1.094 V** | **2.067 V** | **2.40 mA** | **8 %** |
| 1.5 kΩ (~1.6 mA) | 0.723 V | 1.125 V | 2.097 V | 1.63 mA | 5 % |
| 3 kΩ (~0.8 mA) | 0.698 V | 1.172 V | 2.143 V | 0.85 mA | 3 % |

Standby (11.44 µA at 2.0 V → 23.49 µA at 3.3 V) and the driver off-leak (1.99 µA at 2.0 V, 0.08–0.72 µA at ≥ 2.4 V) are **unchanged** from SIM-03/SIM-06, as they must be: the buzzer takes no part in the off-state. The detection band, the hysteresis and the response time are likewise untouched, because no resistor changed.

## Findings

### 1. A single NPN cannot be turned off by this Schmitt stage — at any value set, at any supply

This is a topology result, not a corner result, and it has two independent causes.

**The output low level sits on the driver's turn-on voltage.** In an emitter-coupled Schmitt, V_OL = V(ve) + V_CE(sat)(Q2), and V(ve) — the shared emitter node — is the very element that creates the hysteresis (D-004). It cannot be moved to ground without destroying the function. It sits a few hundred millivolts up and *wanders*: 502–632 mV across the supply scan, and 404–711 mV across the full screen. A single NPN turns on at ~0.7 V, inside that range, and its collector current is exponential in the difference, so a 100 mV drift is roughly a decade of off-state current. That is why the left panel of `sim-07-screen.png` is a straight line on a log axis: the off-state is not a design margin here, it is an exponential function of a node the design cannot hold still.

**The driver clamps the output it is driven by.** The NPN's base-emitter junction pins V(out) at ~0.7 V once it starts conducting, so V_OH can never rise toward the rail no matter how small Rc2 is — more current through Rc2 becomes more base current, not more voltage. The output swing never exceeded **181 mV** in any of the 156 runs. The driver is modulated, never switched.

The Darlington was not an arbitrary choice in SIM-05. Its ~1.2–1.4 V turn-on clears the entire wander band of V_OL, and that is load-bearing.

### 2. The tail-current collapse is real but is not what defeats the single NPN

SIM-06's diagnosis — that at a 1.79 V rail the reference level scales with the supply while V_BE does not, so V(ve) = V(b2) − V_BE collapses — is confirmed: sets 10 and 11, which raise Rb toward Rc1 and lift the reference level, are the only ones that improve the off-state at all, by more than an order of magnitude (1690 µA → 75 µA). Lowering Re and the Rc1/Rb chain (sets 4–9) does essentially nothing.

But finding 1 dominates. Fixing the tail current makes the single NPN less bad, not workable. The full re-scale was worth running precisely because it settles that: the failure is not a resistor-sizing failure that a better screen could have found.

### 3. The low-current buzzer delivers most of D-008's benefit with no schematic change

The Darlington's 1.334 V saturation drop in SIM-06 was measured at 7.64 mA into the 130 Ω model of MA-002. Lightly loaded it falls to its structural floor — the output transistor's V_BE plus the input transistor's V_CE(sat) — which this run measures at **0.698–0.740 V**. Against SIM-06's baseline that returns 0.6 V to the buzzer at every corner, and the alarm current drops from 46 % of NFR-003 to 8 %.

Two consequences beyond the buzzer voltage:

- **Stuck-wet endurance** (requirements §Derived sizing, the justification for the 30 mA figure): 2200 mAh / 2.40 mA ≈ **38 days**, against ≈ 3 days at the original 25 mA class. A leak that is not noticed for a week no longer flattens the cells.
- **NFR-007 becomes the binding buzzer constraint, not NFR-003.** With 22 mA of headroom returned, loudness and minimum operating voltage are what the component search is now trading against — not current.

### 4. The 2.0 V corner cannot be met by any driver in this architecture

At a 2.0 V battery the rail is ≈ 1.79 V after the D-007 Schottky. The Darlington floor takes ~0.73 V and leaves ~1.09 V; a single NPN would leave ~1.6 V but cannot be turned off (finding 1). Neither reaches the ~1.8 V a 3 V active piezo needs. **Option 2 was never an alternative to option 1** — it addresses the driver's *drop*, and the 2.0 V corner fails on the *rail*, which no driver choice changes.

The interpolation that matters for the NFR-001 decision, from `sim-07-driver.csv` at the 1 kΩ buzzer: the buzzer sees 1.483 V at a 2.4 V battery, 1.677 V at 2.6 V, 1.872 V at 2.8 V and 2.067 V at 3.0 V. Where the lower corner should land therefore follows directly from the selected piezo's datasheet minimum, and cannot be fixed before that part exists.

### 5. The measured probe resistance did not enter this study, and should not have

120 kΩ ± 20 kΩ acts on the *detection band* (A-002 geometry, D-003 limits), not on the driver. Mixing it into the driver study would have changed two things at once. It is carried in the findings below as unfinished work.

## Decision recorded

**D-008 (revised, decided by the owner 2026-08-03): the driver stays a Darlington from two 2N3904; the buzzer changes to a low-current active piezo (≤ 3 mA class, modelled at 1 kΩ ≈ 2.4 mA).**

The original D-008 framing — a single NPN — is **rejected on the evidence of SIM-07 and SIM-07b** (findings 1 and 2). Rejecting it costs nothing already built: no resistor value changes, the SIM-02 value set stands, and SIM-02 through SIM-06 keep their results. What changes is one BOM line and MA-002.

Rejected alternatives, and why:

- **Single NPN taken directly from the Schmitt output** — findings 1 and 2; fails at every value set and every supply.
- **Single NPN with a level shift** (resistor divider or series diode on its base) — restores the off-margin, but at the 1.79 V rail there is only ~0.3–1.0 V of usable swing above the shift, and Rc2 must stay large for NFR-002, so the available base current collapses. It also adds parts, against the simplicity goal that motivated the change.
- **Keeping the 25 mA buzzer class** — leaves NFR-003 at 46–63 % used and the stuck-wet endurance at ≈ 3 days, and leaves the buzzer 0.476 V at the 2.0 V corner.

## Findings carried forward

1. **G3 / schematic (blocking, unchanged in substance):** NFR-001's lower corner still has to be decided, and now depends on exactly one number — the selected piezo's minimum operating voltage. Finding 4 gives the buzzer voltage against battery voltage to read it off.
2. **Component selection (blocking, sharpened):** the piezo must be an **active** (self-oscillating) type — a passive piezo needs an AC drive, which would cost an oscillator and break the simplicity goal — rated ≥ 80 dB @ 10 cm (NFR-007) at ≤ 3 mA, with a stated minimum operating voltage. That minimum sets NFR-001.
3. **Component selection:** the Darlington floor of 0.698–0.740 V is a model figure. The real pair's V_BE and V_CE(sat) at ~2 mA set it, and both are datasheet values this model only approximates.
4. **SIM-06 re-run:** the corner sweep was run with the 130 Ω buzzer. It must be repeated with the selected piezo's model before G3 — the alarm rows change, the standby and band rows do not.
5. **Requirements:** the measured 120 kΩ ± 20 kΩ has not yet been written into A-002 or D-003. It needs the wire gap, the immersed length, and whether the reading was initial or settled (copper under DC polarizes, LR-001), because those decide whether the ×10 margin in D-003 survives.

## Risks

| Risk | Detail |
| ---- | ------ |
| Buzzer is still a resistor in this model | MA-002 as revised. A real active piezo is a switching load with a minimum operating voltage and a current that is not proportional to voltage. Every figure in SIM-07c inherits that, and finding 4 — the one the NFR-001 decision rests on — is exactly where the assumption bites hardest. |
| β = 40 is a sensitivity case, not a datasheet figure | MA-001. On the milliamp driver stage it is pessimistic beyond the datasheet; it is retained because the off-state question of finding 1 needs the pessimistic end. |
| Off-state leakage is not modelled | `QNSIM` carries no leakage terms and there is no PCB model. Finding 1's conduction is a bias effect the model does capture; genuine I_CBO at 40 °C and surface leakage on a damp board in a *water* detector are additive and unmodelled. |
| SIM-07c is a single nominal case | No tolerance cases and one temperature. It was run to decide between two drivers, not to qualify a design — that is SIM-06's job, and carried-forward finding 4 keeps it open. |
| Screen used one buzzer value | The candidate screen fixed the buzzer at 1 kΩ. A lower-current piezo would need less base drive and would have moved the numbers, but not the mechanism: finding 1 is about the *off* state, where the buzzer draws nothing either way. |
| Ramp is not perfectly quasi-static | With C_sense fitted, τ = 12.7 ms at the sense node against ~0.6 V/s gives a systematic threshold lag of ~1 %. Unchanged from SIM-06 and immaterial to the driver question. |

## Model note

`QNSIM` and the `1N5817` model are the local copies described in MA-001 and MA-005, identical to SIM-02…SIM-06.

Step coordinates are read from the solver `.log`, which records all three nested `.step` levels for these runs, and are cross-checked against the tag sources carried in the data (`V(ncase)` in SIM-07, `V(ntemp)` in SIM-07b) — a coordinate that does not match its tag means the netlist is not the one the `.asc` describes. SIM-07c additionally asserts that the buzzer's V/I reproduces the stepped `Rbz`, which checks that the model is still the ohmic one MA-002 assumes.
