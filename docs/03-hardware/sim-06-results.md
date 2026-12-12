# SIM-06 — Corners (Results)

Status: **Simulated** (LTspice, no measurement). No requirement is closed here — FR-001, FR-002, FR-005, FR-007, NFR-001, NFR-002 and NFR-003 all keep the bench verification defined in the requirements document.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-06 definition, D-006, MA-001…MA-005), `sim-02-results.md` (value set, thresholds), `sim-03-results.md` (standby split), `sim-04-results.md` (C_sense, chatter), `sim-05-results.md` (driver, open buzzer risk), `docs/01-requirements/requirements.md` (FR/NFR), `docs/02-system-design/system-architecture.md` (D-004, D-007).

| Item | Value |
| ---- | ----- |
| Schematics (source) | `hardware/simulation/sim-06a-band.asc`, `sim-06b-standby.asc`, `sim-06c-alarm.asc` |
| Solver logs (evidence) | `hardware/simulation/sim-06{a,b,c}-*.log` |
| Data export | `hardware/simulation/results/sim-06-band.csv` (108 runs), `sim-06-standby.csv` (90 operating points), `sim-06-alarm.csv` (90 runs) |
| Plots | `hardware/simulation/results/sim-06-band.png`, `sim-06-standby.png`, `sim-06-alarm.png` |
| Reproduce | `WINEPREFIX=<LTspice wine prefix> LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-06a-band.asc` (likewise for `b`/`c`) then `python tools/simulation/plot_sim06.py` |

## What was simulated

SIM-02, SIM-03 and SIM-05 repeated on the **complete circuit as designed** — sense divider, C_sense = 100 nF (SIM-04), Schmitt trigger with the SIM-02 value set, Darlington driver with Rbe = 220 kΩ (SIM-05) — over three axes:

- **V_BAT** = 2.0 / 3.0 / 3.3 V (NFR-001 range)
- **Temperature** = 5 / 25 / 40 °C
- **Resistor tolerance** = ±5 % (MA-004), applied as a directed worst case

Three analyses need three source files, so SIM-06 deviates from the plan's "one `.asc` per simulation": `sim-06a-band.asc` (transient ramp, thresholds), `sim-06b-standby.asc` (operating point), `sim-06c-alarm.asc` (transient, alarm). The circuit is identical in all three; only stimulus and analysis differ.

### Tolerance cases

Tolerances are applied as a **directed worst case per metric** — each resistor pushed in the direction that worsens the metric under test — not as a combinatorial or Monte Carlo run. The opposite direction is always run as well, so the data shows whether the direction was chosen correctly.

| TC | R_part | Rc1 | Rb | Re | Rc2 | Rbe | Directed worst case for |
| -- | ------ | --- | -- | -- | --- | --- | ----------------------- |
| 0 | — | — | — | — | — | — | reference |
| 1 | −5 % | −5 % | +5 % | +5 % | — | — | lowest R_trigger (FR-001) |
| 2 | +5 % | +5 % | −5 % | −5 % | — | — | highest R_release (FR-002) |
| 3 | −5 % | −5 % | −5 % | −5 % | −5 % | −5 % | highest currents (NFR-002, NFR-003) |
| 4 | +5 % | +5 % | +5 % | +5 % | +5 % | −5 % | lowest drive (buzzer voltage, response) |

To first order **R_trigger = R_part · Rc1 / Rb**, which is why TC 1 and TC 2 are exact opposites: both thresholds move together, and each direction is the worst case for one of the two requirements. Rc2 and Rbe stay nominal in TC 1/TC 2 because they sit outside the loop that sets the thresholds — SIM-02 measured this directly (candidates 10–12 differ only in Rc2).

SIM-06a runs TC 0–2 (the cases that act on thresholds); SIM-06b and SIM-06c run all five. **Running all five in SIM-06c was not the original plan** — TC 1 and TC 2 were left out as threshold cases that cannot act on the deeply-driven alarm state. That was right for the alarm phase and wrong for the off-state phase: SIM-06b showed TC 2 is the worst case for the driver's off-margin, not the TC 4 that was predicted to be. The case list follows the data, and finding 4 below is the result.

### Driver-detach diagnostic

SIM-06a differs from SIM-02 in two ways at once (C_sense fitted, driver attached), so a series resistor `Rdrv` makes the driver detachable: cases 1–6 run it connected (1 mΩ, electrically a short at 11 µA), cases 7–12 disconnected (1 GΩ). The detached runs separate the supply/temperature/tolerance effect from the driver's loading effect, and give a direct comparison point against SIM-02.

**Cross-checks against the earlier simulations** (all at the nominal corner):

| Quantity | SIM-06 | Earlier | Delta |
| -------- | -----: | ------: | ----: |
| R_trigger, 3.0 V, driver detached | 422 kΩ | 428 kΩ (SIM-02) | −1.4 % |
| R_release, 3.0 V, driver detached | 699 kΩ | 700 kΩ (SIM-02) | −0.1 % |
| Standby total, 3.3 V | 23.78 µA | 23.48 µA (SIM-03) | +1.3 % |
| Alarm current, 3.3 V | 18.83 mA | 18.92 mA (SIM-05) | −0.5 % |
| Buzzer voltage, 2.0 V | 1.053 V | 1.06 V (SIM-05) | −0.7 % |
| Response, 2.0 V | 5.1 ms | 5.1 ms (SIM-05) | 0 % |

Three independently built netlists reproducing the earlier runs to about a percent is the check that this sweep is measuring the same circuit. The standby delta is the driver stage SIM-03 did not have; the rest is the 25 °C simulation temperature against LTspice's 27 °C default.

## Results

### Detection band (SIM-06a)

| Corner | R_trigger | R_release | Hysteresis | Transition width | Output swing | Hysteresis usable |
| ------ | --------: | --------: | ---------: | ---------------: | -----------: | ----------------- |
| 2.0 V / 5 °C | 317 kΩ | 433 kΩ | 15 mV (×0.99) | 0.020 dec vs −0.003 dec | 186 mV | **no** |
| 2.0 V / 25 °C | 325 kΩ | 481 kΩ | 61 mV (×1.04) | 0.002 dec vs 0.019 dec | 385 mV | yes |
| 2.0 V / 40 °C | 333 kΩ | 525 kΩ | 82 mV (×1.11) | 0.002 dec vs 0.046 dec | 518 mV | yes |
| 3.0 V / 5 °C | 352 kΩ | 662 kΩ | 245 mV (×1.43) | 0.000 dec vs 0.154 dec | 919 mV | yes |
| 3.0 V / 25 °C | 376 kΩ | 725 kΩ | 269 mV (×1.51) | 0.000 dec vs 0.178 dec | 845 mV | yes |
| 3.0 V / 40 °C | 394 kΩ | 779 kΩ | 275 mV (×1.55) | 0.000 dec vs 0.191 dec | 791 mV | yes |
| 3.3 V / 5 °C | 371 kΩ | 728 kΩ | 302 mV (×1.53) | 0.000 dec vs 0.186 dec | 881 mV | yes |
| 3.3 V / 25 °C | 395 kΩ | 794 kΩ | 313 mV (×1.59) | 0.000 dec vs 0.200 dec | 807 mV | yes |
| 3.3 V / 40 °C | 413 kΩ | 850 kΩ | 317 mV (×1.63) | 0.000 dec vs 0.211 dec | 752 mV | yes |

Threshold columns are the envelope over all tolerance cases and both β values; the rest come from the single worst run in that corner. "Transition width" is how far R_probe moves while the output crosses from 25 % to 75 % of its swing, against the hysteresis width in the same unit — a Schmitt trigger snaps, so the transition should be far narrower than the hysteresis.

Read directly off the ramp, at all 54 runs with the driver attached: the alarm is **off at 2 MΩ** (FR-002), **on at 200 kΩ** (FR-001), and makes **exactly one transition per crossing**.

### Standby current (SIM-06b)

| Corner | Sense | Chain | Q2 branch | Driver | **Total** | of NFR-002 |
| ------ | ----: | ----: | --------: | -----: | --------: | ---------: |
| 2.0 V / 5 °C | 0.19 µA | 2.52 µA | 4.96 µA | **47.43 µA** | **55.10 µA** | 22.0 % |
| 2.0 V / 25 °C | 0.20 µA | 2.63 µA | 10.61 µA | 0.03 µA | **13.46 µA** | 5.4 % |
| 2.0 V / 40 °C | 0.20 µA | 2.75 µA | 11.21 µA | 0.08 µA | **14.24 µA** | 5.7 % |
| 3.0 V / 5 °C | 0.29 µA | 4.33 µA | 17.43 µA | 0.05 µA | **22.10 µA** | 8.8 % |
| 3.0 V / 25 °C | 0.29 µA | 4.46 µA | 17.60 µA | 0.17 µA | **22.53 µA** | 9.0 % |
| 3.0 V / 40 °C | 0.29 µA | 4.55 µA | 17.66 µA | 0.29 µA | **22.80 µA** | 9.1 % |
| 3.3 V / 5 °C | 0.32 µA | 4.88 µA | 19.22 µA | 0.14 µA | **24.55 µA** | 9.8 % |
| 3.3 V / 25 °C | 0.32 µA | 5.01 µA | 19.38 µA | 0.31 µA | **25.03 µA** | 10.0 % |
| 3.3 V / 40 °C | 0.32 µA | 5.10 µA | 19.45 µA | 0.45 µA | **25.32 µA** | 10.1 % |

Worst tolerance case per corner. The worst total anywhere is **55.10 µA** (2.0 V / 5 °C, TC 2, β = 40) — 22.0 % of the NFR-002 limit and 27.6 % of the D-006 planned total.

### Alarm stage (SIM-06c)

| Corner | Alarm current | Buzzer voltage | Response | Release | Off-state leak |
| ------ | ------------: | -------------: | -------: | ------: | -------------: |
| 2.0 V / 5 °C | 7.64 mA | 0.456 V | 5.7 ms | 9.7 ms | **47.43 µA** |
| 2.0 V / 25 °C | 8.17 mA | 0.664 V | 5.6 ms | 10.0 ms | 2.03 µA |
| 2.0 V / 40 °C | 8.57 mA | 0.856 V | 5.5 ms | 10.2 ms | 1.33 µA |
| 3.0 V / 5 °C | 15.31 mA | 1.918 V | 5.2 ms | 9.9 ms | 0.10 µA |
| 3.0 V / 25 °C | 16.02 mA | 2.024 V | 4.9 ms | 10.0 ms | 0.24 µA |
| 3.0 V / 40 °C | 16.60 mA | 2.077 V | 4.7 ms | 10.1 ms | 0.37 µA |
| 3.3 V / 5 °C | 18.01 mA | 2.254 V | 5.0 ms | 9.8 ms | 0.21 µA |
| 3.3 V / 25 °C | 18.83 mA | 2.320 V | 4.7 ms | 9.9 ms | 0.39 µA |
| 3.3 V / 40 °C | 19.47 mA | 2.367 V | 4.5 ms | 10.0 ms | 0.53 µA |

Where the battery voltage goes during alarm, worst tolerance case:

| Corner | Protection diode (D-007) | Darlington V_CE | Buzzer |
| ------ | -----------------------: | --------------: | -----: |
| 2.0 V / 5 °C | 0.210 V | **1.334 V** | 0.456 V |
| 2.0 V / 25 °C | 0.185 V | 1.151 V | 0.664 V |
| 2.0 V / 40 °C | 0.167 V | 0.977 V | 0.856 V |
| 3.0 V / 25 °C | 0.225 V | 0.751 V | 2.024 V |
| 3.3 V / 40 °C | 0.207 V | 0.726 V | 2.367 V |

## Findings

### 1. The detection band survives every corner, and the reason is structural

The worst trigger point anywhere is **317 kΩ** against the 200 kΩ of FR-001 (1.59× margin), and the worst release point is **850 kΩ** against the 2 MΩ of FR-002 (2.35× margin). Both requirements can also be read directly instead of inferred: the ramp starts at the FR-002 landmark and passes the FR-001 landmark, and at all 54 runs the alarm is off at the first and on at the second.

The band is robust because **R_trigger ≈ R_part · Rc1 / Rb** — a ratio of three resistors fed from the same rail. The supply cancels to first order, so a 65 % supply change moves the trigger point by only 11 % (398 kΩ at 2.0 V, 440 kΩ at 3.3 V, both at 25 °C, nominal, β = 40). What remains is the residual V_BE term D-004 accepted as a risk, and temperature moves the trigger point by about +0.3 %/K. Tolerance contributes the rest: ±5 % on three resistors gives −14 % / +16 % by the formula above, and the data agrees.

This is the answer to the question D-004 was left open on, and it is a pass.

### 2. Everything that fails, fails at 2.0 V, and all of it has one cause

Three separate symptoms appear at the low supply corner:

- the output swing collapses from ~850 mV to 186 mV;
- the hysteresis collapses from 269 mV to 15 mV — 6 % of what this sweep measures at 3.0 V / 25 °C;
- the driver's off-margin disappears (finding 4).

They are one mechanism. Q2's collector current is set by the emitter node, I ≈ V(ve)/Re, and at 2.0 V that current is 4.96–11.2 µA. Through Rc2 = 150 kΩ it develops at most 1.7 V — less than the rail — so **Q2 can no longer saturate**. Its collector sits in the active region, the output low level rises, the swing shrinks, the loop gain that produces regeneration falls with it, and the idle level drifts up toward the driver's turn-on. SIM-03 saw the first hint of this (finding 3 there: V(out) = 0.736 V at 2.0 V); the corner sweep shows what it costs.

At 2.0 V / 5 °C with TC 2 the hysteresis is not merely small but **not measurable**: the release point sits at a *lower* R_probe than the trigger point (ratio ×0.993, hysteresis −0.003 decades against a transition width of 0.020 decades). The stage has stopped being a Schmitt trigger there and is working as a low-gain amplifier. The measurement is conservative in the right direction — the C_sense ramp lag inflates apparent hysteresis, so the true figure is at most this bad.

**Consequence for FR-005:** SIM-04 established that disturbance immunity scales with the hysteresis. At 2.0 V the hysteresis is 6–30 % of the nominal value, so the pickup that causes chatter falls by the same factor. C_sense = 100 nF still attenuates it ×5, but the margin SIM-04 measured is a 3.0 V figure and does not carry to the low corner.

### 3. The Darlington, not the protection diode, eats the low-supply headroom

SIM-05 recorded the buzzer voltage at a 2.0 V battery as 1.06 V and flagged it as an open risk. Across the corners it is **0.456 V** (2.0 V, 5 °C, TC 4) — less than half the figure the risk was written against. The split shows where it goes: the protection diode takes 0.21 V, and the Darlington's saturation takes **1.334 V**.

The diode is not the problem. Two base-emitter drops in series are, and they get worse as temperature falls (V_BE rises ≈ 2 mV/K) and as the drive shrinks (TC 4 gives the Darlington the least base current, so it leaves saturation). Removing D-007 would recover 0.21 V and reopen a decision made for good reasons; changing the driver would recover about 1 V.

### 4. The predicted worst case for the driver off-margin was the wrong one

TC 4 was designed to be the worst case for the driver (least base drive, most shunt). The data says **TC 2** is: at 2.0 V / 5 °C it draws **47.4 µA** through the buzzer branch against the ≤ 1 µA of the D-006 driver row — 47× over the budget, and 23× worse than TC 4 at the same corner (2.05 µA).

The mechanism follows finding 2. TC 2 lowers the reference level V(b2) (Rb −5 %, Rc1 +5 %), which lowers the tail current, which — with Q2 already out of saturation at 2.0 V — raises the idle output to 1.179 V. That is enough to start turning the Darlington on: V_BE(Q3a) = 0.561 V, V_BE(Q3b) = 0.619 V. This is not leakage, it is conduction, and no leakage model would have predicted it.

At 47.4 µA through a 130 Ω buzzer the drop is 6 mV, so nothing sounds — the practical cost is battery drain, not a false alarm. But the off-margin at that corner is gone, and both the temperature and the tolerance directions that produce it are inside the specified operating range.

The finding is also a comment on the method: the directed worst case is a prediction, and this one was wrong. It was caught because the cheap operating-point sweep ran all five tolerance cases instead of only the two predicted to matter.

### 5. Standby, alarm current and response are not close to their limits

- **NFR-002:** worst total 55.10 µA, 22 % of the 250 µA limit. Excluding the TC 2 driver conduction, every other corner is 13–25 µA.
- **NFR-003:** worst alarm current 19.47 mA at 3.3 V / 40 °C, **65 %** of the 30 mA limit.
- **FR-007:** slowest response 5.7 ms at 2.0 V / 5 °C, **0.57 %** of the 1 s bound. Release is ≤ 10.2 ms everywhere, far inside FR-004's 5 s.

The bias chain runs at 25 µA where D-006 allows 200 µA. That headroom is the obvious lever against finding 2 — roughly 4–8× more tail current would keep Q2 saturated at 2.0 V — but it is not a free change: R_part, Rc1, Rb and Re together set the thresholds, so re-scaling for saturation means re-running the SIM-02 value study with a low-supply saturation constraint added. It is a design iteration, not a component swap.

## Pass criteria

| SIM-06 criterion (simulation plan) | Result |
| ---------------------------------- | ------ |
| FR-001/FR-002 band holds at every corner | **Pass** — worst trigger 317 kΩ (1.59× margin), worst release 850 kΩ (2.35× margin); read directly at both landmarks in all 54 runs |
| D-006 budget holds at every corner | **Partial** — planned total met with 3.6× margin (55.10 µA of ≤ 200 µA), bias-chain and sense rows met with 20×/53×; **driver row exceeded 47× at 2.0 V / 5 °C, TC 2** |
| NFR-003 alarm total holds at every corner | **Pass** — 19.47 mA of 30 mA (65 %) at the worst corner |
| Re-check of the SIM-04 chatter margin | **Fail at the low supply corner** — hysteresis falls to 6 % of its 3.0 V value at 2.0 V / 5 °C and is not measurable in the worst tolerance case |
| NFR-001 re-check from D-007 (protection drop at 2.0 V) | **Diode acquitted, requirement at risk** — the diode costs 0.21 V; the Darlington costs 1.33 V, leaving 0.456 V for the buzzer |

## Decision D-006 — status after SIM-06

**Confirmed on the total and on two of three branch rows; the driver row is reopened.**

| Branch | Budget | Worst corner | Verdict |
| ------ | -----: | -----------: | ------- |
| Schmitt bias chain | ≤ 150 µA | 7.49 µA | **20× under** |
| Sense path, dry state | ≤ 10 µA | 0.19 µA | **53× under** |
| Driver stage off-leakage | ≤ 1 µA | 47.43 µA | **exceeded 47×** (2.0 V / 5 °C, TC 2) |
| **Planned total** | ≤ 200 µA | 55.10 µA | **3.6× under** |

The provisional decision recorded after SIM-03 held on everything the bias network controls. What it did not cover is that the driver's off-state is not a leakage question but a bias question, and that it fails at a corner the driver was never simulated at (SIM-05 ran 2.0 V, but not with TC 2). The allocation itself does not need re-scaling; what needs deciding is the 2.0 V behaviour, and that decision belongs with the NFR-001 question below rather than with D-006.

## Open decision handed to the owner

**The circuit detects correctly at 2.0 V but cannot usefully alarm there.** It triggers inside the FR-001/FR-002 band at every corner, and it delivers 0.46–0.86 V to the buzzer — below the operating voltage of any active buzzer likely to be selected. NFR-001 says "functional from 2.0 V to 3.3 V", and on the alarm side that is not met. Three ways out, none of them free:

1. **Amend NFR-001** — raise the lower supply corner to ≈ 2.4 V with documented justification (2×AA alkaline below 1.2 V/cell is nearly exhausted). Cheapest, and honest, but it makes "goes silent as the battery dies" a specified behaviour of a safety-adjacent device, which needs saying out loud in the documentation and the video.
2. **Change the driver** — a ≤ 3 mA piezo buzzer with a single NPN drops ~0.2 V instead of 1.33 V and would also relax NFR-003. This is the option SIM-05 rejected in favour of the Darlington, and finding 3 is new evidence against that decision. Costs: reopening the SIM-05 decision and a new buzzer search.
3. **Re-scale the bias for saturation at 2.0 V** — findings 2 and 5 together: there is 8× standby headroom, and using it would fix the swing, the hysteresis and the off-margin at once. Costs: the SIM-02 value study is re-run with a new constraint, and SIM-03 to SIM-06 with it.

Options 2 and 3 address different symptoms and are not alternatives to each other. Recommendation: **decide option 1 or 3 first** (it sets the supply range everything else is designed against), then let the buzzer search under option 2 confirm or reject MA-002.

## Findings carried forward

1. **G3 / schematic (blocking):** the 2.0 V decision above must be made before the schematic is frozen — options 2 and 3 both change component values.
2. **Component selection (blocking, sharpened from SIM-05):** the buzzer's minimum operating voltage now has to be met against **0.456 V**, not 1.06 V, unless option 1 or 3 changes the corner first.
3. **Component selection:** the transistor's V_CE(sat) at ~19 mA sets finding 3's 1.33 V, and its V_BE at tens of microamps sets where finding 4's conduction starts. Both are datasheet values that this model only approximates.
4. **Bring-up:** measure the alarm current at 3.3 V against 19.5 mA, the standby at 3.3 V against 25.3 µA, and — most importantly — the buzzer voltage and the hysteresis at a 2.0 V lab supply against 0.46 V and 15 mV. The 2.0 V corner is where the model and reality are most likely to disagree.
5. **Bring-up:** the FR-005 chatter test should be run at 2.0 V, not only at 3.0 V. SIM-04's immunity figures are 3.0 V figures.

## Risks

| Risk | Detail |
| ---- | ------ |
| Buzzer is a resistor in this model | MA-002 unchanged. Every current and every voltage-split figure inherits it. A real active buzzer draws a different current and stops working below its rated minimum, which is exactly the quantity findings 3 and 5 turn on. |
| Leakage is not modelled | `QNSIM` carries no leakage terms and there is no PCB model. Finding 4's conduction is a bias effect the model does capture; genuine I_CBO at 40 °C, and surface leakage on a damp board in a *water* detector, are additive to it and unmodelled. |
| β = 40 is a sensitivity case, not a datasheet figure | MA-001. Applied to the milliamp driver stage it is pessimistic beyond the datasheet; applied to the microamp Schmitt stage it is the intended stress case. |
| Tolerance is directed, not exhaustive | Five directed cases, not 3^6 combinations or a Monte Carlo run. Finding 4 is a live example of the limitation: one directed case was predicted wrongly and only the bracketing runs caught it. A corner that no case points at can still exist. |
| Resistor temperature coefficient not modelled | ~100 ppm/K gives ±0.35 % over 5…40 °C, an order of magnitude under the ±5 % tolerance already applied. |
| Ramp is not perfectly quasi-static | With C_sense fitted, τ = 12.7 ms at the sense node against ~0.6 V/s gives a systematic threshold lag of ~1 %, which *widens* apparent hysteresis. The cross-check against SIM-02 bounds it (−1.4 % on the trigger, −0.1 % on the release), and it makes finding 2 conservative. |
| Provisional against A-001/A-002 | **No longer blocking for G3 (D-012, 2026-08-11):** the band is accepted on binary evidence (wet ≈ 13…79 kΩ, dry OL) rather than re-derived, and this sweep is **not** reopened. The conditional stands in principle — if a future measurement moved the detection band, R_part would change and this entire sweep would be re-run — but no such measurement is planned in v1. |

## Model note

`QNSIM` and the `1N5817` model are the local copies described in MA-001 and MA-005, identical to SIM-02…SIM-05. Temperature enters through the model's own parameters (`XTB`, `Eg`, `Xti`); the resistors are ideal with respect to temperature.

On 26 of the 288 initial operating points across the three files, direct Newton iteration did not converge and LTspice fell back to Gmin stepping, which succeeded in every case (visible in the committed logs). That is a solver fallback, not a failed run, and the post-processing assertions below are what confirm the solutions it produced are physical.

Each run carries its own corner coordinates in the output data: `V(vbat)` is the supply, and two tag sources — a voltage source set to the CASE index and a behavioural source set to `temp` — carry the other two axes into the `.raw`. LTspice logs only two of three nested `.step` levels, so reading the coordinates from the data is both necessary and self-checking: a tag that does not snap onto a nominal value means the netlist is not the one the `.asc` describes. Post-processing additionally asserts that all four rail branches sum to the battery current and that Q1 is off at every point of the standby sweep.
