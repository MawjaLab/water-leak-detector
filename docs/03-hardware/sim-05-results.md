# SIM-05 — Alarm Stage and Response (Results)

Status: **Simulated** (LTspice, no measurement). NFR-003 is a measurement requirement and NFR-007 an inspection item — neither is closed here. The buzzer is a resistor in this model (MA-002); nothing in this document says anything about loudness.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-05 definition, D-006, MA-001…MA-005), `docs/03-hardware/sim-02-results.md` (Schmitt value set, output interface), `docs/03-hardware/sim-03-results.md` (idle output level, driver-load bound), `docs/03-hardware/sim-04-results.md` (C_sense = 100 nF), `docs/01-requirements/requirements.md` (FR-003, FR-004, FR-007, NFR-001, NFR-003, NFR-007), `docs/02-system-design/system-architecture.md` (D-004, D-007).

| Item | Value |
| ---- | ----- |
| Schematic (source) | `hardware/simulation/sim-05-alarm-stage.asc` |
| Solver log (evidence) | `hardware/simulation/sim-05-alarm-stage.log` |
| Data export | `hardware/simulation/results/sim-05-results.csv` |
| Plots | `hardware/simulation/results/sim-05-response.png`, `sim-05-alarm-current.png` |
| Reproduce | `WINEPREFIX=<LTspice wine prefix> LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-05-alarm-stage.asc` then `python tools/simulation/plot_sim05.py` |

## What was simulated

The complete signal chain for the first time: sense divider → Schmitt trigger (SIM-02 value set, C_sense = 100 nF from SIM-04) → buzzer driver.

**Driver topology (owner decision, 2026-07-25): a Darlington from two 2N3904** — the same NPN as Q1/Q2, so the whole BOM carries one transistor type. Rejected alternatives are recorded in the simulation plan's SIM-05 entry.

Two design details fall out of the earlier simulations rather than being added:

- **No separate base resistor.** Rc2 = 150 kΩ already limits the drive to ≈ 14 µA at 3.3 V, so it doubles as the driver's base resistor. The Darlington needs no more, because its gain is the product of two transistors.
- **Rbe = 220 kΩ** from the Darlington's mid-node to ground (see finding 2).

Stimulus in one 0.7 s transient: dry until 0.1 s (off-state), then 100 kΩ (marginal trigger, response time), then 300 Ω at 0.3 s (maximum wet, worst-case current), back to dry at 0.5 s (release). Stepped over V_BAT = 2.0 / 3.0 / 3.3 V and β = 40 / 300.

## Results

| V_BAT | β | Idle: total / buzzer branch | Response | Release | Alarm @ 300 Ω: total | Across the buzzer | Darlington V_CE |
| ----- | - | --------------------------: | -------: | ------: | -------------------: | ----------------: | --------------: |
| 2.0 V | 40 | 12.4 µA / 1.13 µA | 4.9 ms | 9.4 ms | 5.59 mA | 0.72 V | 1.10 V |
| 2.0 V | 300 | 12.9 µA / 0.38 µA | 5.1 ms | 9.5 ms | 8.22 mA | 1.06 V | 0.74 V |
| 3.0 V | 40 | 21.4 µA / 0.21 µA | 4.6 ms | 9.4 ms | 15.97 mA | 2.03 V | 0.75 V |
| 3.0 V | 300 | 21.5 µA / 0.18 µA | 4.7 ms | 9.6 ms | 16.10 mA | 2.05 V | 0.73 V |
| 3.3 V | 40 | 23.8 µA / 0.34 µA | 4.4 ms | 9.3 ms | 18.82 mA | 2.33 V | 0.75 V |
| 3.3 V | 300 | 23.8 µA / 0.32 µA | 4.5 ms | 9.4 ms | 18.92 mA | 2.34 V | 0.74 V |

At the marginal trigger point (100 kΩ) the alarm current is slightly lower — 17.0…17.9 mA at 3.3 V — because the probe path itself carries a little of the rail.

## Findings

### 1. NFR-003 and FR-007 are met with margin

**Alarm current: 18.92 mA worst case at 3.3 V, against the 30 mA limit — 63 % of the budget.** The margin comes from the driver's own drop: MA-002 sized the 130 Ω buzzer stand-in for ≈ 25 mA across the full rail, and the Darlington plus protection diode keep about 0.95 V of that rail for themselves.

**Response: 5.1 ms worst case, against the 1 s FR-007 bound — 0.5 % of it.** The delay is dominated by C_sense charging (SIM-04 measured 2.9 ms for the Schmitt alone), not by the driver. Release takes 9.4 ms, far inside the 5 s FR-004 allows for the circuit side.

Standby with the driver attached is 23.8 µA at 3.3 V, against SIM-03's 23.48 µA without it — the driver adds 0.3 µA, confirming SIM-03's prediction that anything hung on V(out) is current-limited by Rc2.

### 2. The bleed resistor works the opposite way round from the usual rule

Standard practice puts a small resistor (a few kΩ) across a Darlington's second base-emitter junction to drain leakage. Here that is exactly wrong, and the swept comparison shows why (V_BAT = 2.0 V, β = 40 — the worst corner):

| Rbe | Idle buzzer branch | Alarm current | V across buzzer |
| --- | -----------------: | ------------: | --------------: |
| 2.2 kΩ | 31.5 µA | 0.22 mA | 0.03 V |
| 10 kΩ | 14.3 µA | 3.32 mA | 0.43 V |
| 47 kΩ | 4.3 µA | 5.12 mA | 0.67 V |
| **220 kΩ** | **1.13 µA** | **5.52 mA** | **0.72 V** |

Both metrics improve together, because Rbe plays two roles at once. In the idle state it is **emitter degeneration for Q3a**: the sub-threshold current the 0.73 V idle level pushes into Q3a's base develops a voltage across Rbe that subtracts from its own V_BE, so a larger Rbe throttles that current exponentially. In the alarm state a smaller Rbe would simply steal drive that the 14 µA budget cannot spare. The usual reasoning — "small bleed resistor, drains leakage fast" — assumes a driver with milliamps of base drive available. This one has microamps.

Rbe = 220 kΩ still does the leakage job it was fitted for: a datasheet-typical I_CBO of ~50 nA develops only 11 mV across it (Calculated), nowhere near Q3b's turn-on. **That effect is not simulated** — the model carries no leakage terms — so Rbe's sizing rests on the simulated degeneration behaviour plus datasheet reasoning for the leakage part.

### 3. The D-006 driver allocation holds except at the extreme corner

The idle buzzer branch draws 0.18–0.34 µA at 3.0 V and 3.3 V, inside the ≤ 1 µA D-006 row. At 2.0 V it rises to 0.38 µA (β = 300) and **1.13 µA (β = 40) — marginally over the row**, because the Schmitt's idle output level is highest at the low supply corner (SIM-03 finding 3: 0.73 V there against 0.52 V at 3.3 V), pushing Q3a further into sub-threshold conduction.

This does not threaten NFR-002: the total at that corner is 12.4 µA, about 5 % of the 250 µA limit. The ≤ 1 µA row is a planning allocation of ours, and the honest options are to record the 1.13 µA as an accepted overshoot of that row, or to re-balance the allocation against the unallocated reserve. **Recommendation: record it, and leave the allocation alone** — re-balancing a row against a total that is 10× under-used would be bookkeeping, not engineering.

### 4. Risk: at a nearly-flat battery the buzzer gets about 1 V

This is the cost of the driver topology, and it is structural rather than a tuning problem:

| At V_BAT = 2.0 V | Voltage |
| ---------------- | ------: |
| Battery | 2.00 V |
| − protection diode D-007 (at 8 mA) | 0.20 V |
| − Darlington V_CE(sat) | 0.74 V |
| **= across the buzzer** | **1.06 V** |

A Darlington's saturation voltage cannot go below one base-emitter drop plus the first transistor's V_CE(sat) — about 0.75 V, whatever the drive. Together with the protection diode, **47 % of the battery voltage is gone before the buzzer sees any of it** at the 2.0 V corner. At 3.3 V the same two drops cost 0.97 V of 3.3 V (29 %), leaving 2.34 V.

Most active buzzers specify a **minimum operating voltage of 1.5–3 V**. If the selected buzzer needs more than ≈ 1.0 V, the alarm will weaken and then stop sounding well before the cells are flat — and NFR-001 requires the device to be functional down to 2.0 V. The simulation cannot settle this: MA-002 models the buzzer as a resistor, which happily conducts at any voltage.

Three ways out, for the record:

1. **Select a buzzer with a minimum operating voltage ≤ 1.0 V** and verify it on the bench at 2.0 V. Cheapest, and keeps the chosen topology — but it is a real constraint on the component search.
2. **Accept reduced function near end of life** and amend NFR-001 with a documented justification (the alarm is loud from 3.3 V down to some measured voltage above 2.0 V).
3. **Reopen the driver topology.** A single NPN drops ≈ 0.2 V instead of 0.74 V, but cannot supply the current — which is what ruled it out. A logic-level MOSFET would drop almost nothing, but no common THT part enhances properly at a 1.8 V gate drive (the same reasoning that rejected a P-MOSFET in D-007).

**This is an owner decision and is not made here.** It is carried into component selection as a hard constraint on the buzzer search, and flagged against NFR-001.

## Pass criteria

| SIM-05 criterion (simulation plan) | Result |
| ---------------------------------- | ------ |
| Total alarm current ≤ 30 mA at 3.3 V (NFR-003, with MA-002) | **Pass** — 18.92 mA, 63 % of the limit |
| Assertion ≪ 1 s (FR-007) at both supply corners | **Pass** — 4.4 ms at 3.3 V, 5.1 ms at 2.0 V |
| Driver off at the 2.0 V idle level, D-006 driver row met | **Pass on the off-state** — the Darlington does not turn on at the 0.73 V idle level (buzzer branch ≤ 1.13 µA against an alarm current of 5.6 mA, a ratio of 5000). **Marginal on the D-006 row** — 1.13 µA against ≤ 1 µA at the 2.0 V / β = 40 corner, see finding 3 |
| Buzzer sounds while the trigger condition holds (FR-003) | **Circuit side shown** — the alarm current is steady for the whole wet phase and stops 9.4 ms after release. Whether the buzzer *sounds* is a bench test |

## Findings carried forward

1. **Component selection — buzzer (blocking):** minimum operating voltage ≤ 1.0 V, or NFR-001 needs amending. Also needed: rated current at 3.0 V to replace MA-002's 130 Ω stand-in, and the ≥ 80 dB @ 10 cm rating for NFR-007.
2. **Component selection — transistors:** V_CE(sat) of the Darlington pair at ~19 mA sets the buzzer's drive; I_CBO sets how well Rbe = 220 kΩ holds the off-state. Both are datasheet values, neither is in this model.
3. **SIM-06:** run the alarm case at temperature and tolerance. V_BE drift moves both the Darlington's turn-on (off-state margin) and its saturation voltage (buzzer drive), and the two move in opposite directions with temperature.
4. **Bring-up:** measure the alarm current at 3.3 V against 18.9 mA, and measure the voltage across the buzzer at 2.0 V against 1.06 V. The second is the number that decides whether finding 4 is a real problem.

## Risks

| Risk | Detail |
| ---- | ------ |
| Buzzer is a resistor in this model | MA-002. A real active buzzer is a switching load with inrush, a minimum operating voltage and a current that varies with supply. Every current figure here inherits that assumption. |
| β = 40 applied to a milliamp stage | The low-β sensitivity case was chosen for the microamp Schmitt stage (MA-001). For the driver, running at 0.5–19 mA, it is pessimistic beyond the datasheet — it brackets the worst case rather than predicting it. The β = 300 column is the more realistic one for this stage. |
| No leakage in the model | Finding 2's leakage argument rests on datasheet reasoning, not on simulation. A high-I_CBO device, or a hot board, weakens the off-state. |
| Inductive kick not modelled | If the selected buzzer is magnetic, its coil needs a flyback diode across it — a standard part this simulation gives no information about, because a resistor does not kick. Decide at component selection. |
