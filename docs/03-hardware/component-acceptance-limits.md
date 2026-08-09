# Component Acceptance Limits (L-1 … L-9)

Status: **Calculated**, from Simulated inputs. Nothing here is measured. Every limit is derived from the SIM-08g verification set (`hardware/simulation/results/sim-08-verify-2k2.csv`, 360 runs: 10 supplies × 3 temperatures × 6 tolerance cases × 2 β values, Rb3 = 2.2 kΩ) and from the requirements it has to satisfy.

**What this document is for.** `component-selection-worksheet.xlsx` says which datasheet numbers to look up. This one says **what each number is allowed to be**. Without it, reading a datasheet produces data; with it, reading a datasheet produces a verdict — at the distributor, in one comparison, without coming back to re-derive anything.

**How to use it.** Each limit gives the parameter, the operating point it must be read at, the hard limit, the modelled value, and what happens if the real part exceeds it. A part that violates a limit is not automatically rejected — several limits move the NFR-001 corner rather than breaking the design, and that is stated per limit.

---

## The one equation the whole alarm chain reduces to

    V_buzz = V_BAT − V_F(D1) − V_CE(sat)(Q4)

and BZ-06 requires `V_buzz ≥ V_min(BZ1) + 0.200 V`. Rearranged, that is the design's lower supply corner:

    V_BAT,min = V_min(BZ1) + 0.200 V + V_F(D1) + V_CE(sat)(Q4)

**Check against the simulation before trusting it:** with the modelled worst-case values (V_min = 2.00 V, V_F = 0.2105 V, V_CE(sat) = 0.0551 V) this gives **2.466 V**, which on the 0.1 V supply grid is the **2.5 V** corner SIM-08g reports. The hand equation reproduces the 360-run result, which is why it can be used to convert a datasheet number into a corner voltage without re-running LTspice.

**The sensitivity that follows.** Every millivolt added to `V_F + V_CE(sat) + V_min` moves the lower corner by one millivolt, ~1:1. In cell terms, +100 mV of corner = +50 mV/cell of cut-off, which eats usable alkaline capacity from the top of the discharge curve — how much cannot be stated until the cell datasheet is cited (A-003, still open).

### The binding corner, spelled out

Worst run at V_BAT = 2.5 V: 5 °C, TC 4 (lowest drive), β = 40.

| Quantity | Value | Where it comes from |
| -------- | ----: | ------------------- |
| V_buzz | 2.2344 V | `vbuzz` |
| Headroom over BZ1's 2.0 V minimum | **234.4 mV** | derived |
| BZ-06 required margin | 200 mV | `buzzer-selection-spec.md` |
| **Spare against BZ-06** | **34.4 mV** | derived |
| Q4 V_CE(sat) | 55.1 mV | `drop` |
| D1 V_F | 210.5 mV | `vbat − rail_wet` |
| Total drop | 265.6 mV | derived |
| Buzzer current | 3.238 mA | `ibuzz` |
| Q4 base current | 379.4 µA | `ibase` |
| Forced β (I_C/I_B) | 6.7 | derived |

**34.4 mV is the number to keep in mind for the whole distributor session.** It is the total amount by which the real D1, the real Q4 and the real buzzer may collectively be worse than their models before the 2.5 V corner stops holding with BZ-06's margin intact.

---

## The limits

### L-1 — Total switch-path drop (the master limit)

| | |
| --- | --- |
| **Applies to** | D1 + Q4 together |
| **Operating point** | I ≈ 3.2 mA through Q4, ≈ 3.6 mA through D1, at 5 °C |
| **Hard limit** | **V_F + V_CE(sat) ≤ 300 mV** |
| **Modelled** | 265.6 mV |
| **Spare** | 34.4 mV |
| **If exceeded** | The corner moves 1:1. At 400 mV total the corner is 2.6 V; at 500 mV it is 2.7 V. The design still works — it just stops sounding earlier in the battery's life, and NFR-001 has to be amended a second time |

L-2 and L-3 are this limit split between the two parts. Either may take more than its share if the other takes less; only the sum is binding.

### L-2 — Q4 (2N3906) saturation voltage

| | |
| --- | --- |
| **Read at** | I_C = 3.2 mA, I_B = 380 µA (forced β ≈ 7), 25 °C or lower |
| **Hard limit** | **V_CE(sat) ≤ 89.5 mV**, holding D1 at its modelled 210.5 mV |
| **Modelled** | 55.1 mV (worst of 360 runs at the corner) |
| **The problem you will hit** | Datasheets specify V_CE(sat) at 10 mA and 50 mA, not at 3 mA. At 3 mA with forced β ≈ 7 the real part will be **better** than its 10 mA figure, so the 10 mA number is a conservative upper bound — if it is ≤ 89.5 mV, the limit is met without further argument. Typical 2N3906 specs sit at 250 mV max at 10 mA / I_B = 1 mA, which does **not** clear the limit as a bound. Then read the V_CE(sat)-vs-I_C curve and cite the figure number |
| **If exceeded** | Corner moves 1:1 (see L-1) |

This is the single most sensitive datasheet number in the BOM, and the one to read first.

### L-3 — D1 (1N5817) forward voltage

| | |
| --- | --- |
| **Read at** | I_F = 3.6 mA, 25 °C (and check the curve at 5 °C if it exists — V_F rises as temperature falls, ≈ −2 mV/K, so cold is the worst case) |
| **Hard limit** | **V_F ≤ 244.9 mV**, holding Q4 at its modelled 55.1 mV |
| **Modelled** | 210.5 mV |
| **The problem you will hit** | 3.6 mA is far below a 1 A Schottky's specified test current. Read it off the forward-characteristic curve and record the figure number — this is exactly the case the honesty rules exist for |
| **If exceeded** | Corner moves 1:1. This is also the 0.19–0.21 V that the open "reclaim D-007" decision would recover |

### L-4 — BZ1 minimum operating voltage

| | |
| --- | --- |
| **Read at** | 25 °C, the datasheet's own rated-minimum row |
| **Hard limit** | **V_min ≤ 2.034 V** for the 2.5 V corner to hold with BZ-06's 200 mV margin |
| **Datasheet (to confirm)** | 2.0 V for AI-3035-TWT-3V-R |
| **Spare** | 34 mV |
| **If exceeded** | Corner moves 1:1. A 2.2 V-minimum part puts the corner at 2.7 V |

L-4 is L-1 restated from the buzzer's side; they are the same 34 mV of spare seen from two ends. This is why BZ-04's "confirm on the datasheet page, not from the search listing" matters more than it looks.

### L-5 — Q4 current gain

| | |
| --- | --- |
| **Read at** | I_C = 3.2 mA |
| **Hard limit** | **h_FE(min) ≥ 7** |
| **Modelled** | forced β = 6.7 at the corner; datasheet minimum for a 2N3906 is ~80–100 in this current range |
| **Verdict in advance** | Passes by roughly 12×. **β is not a risk for Q4** — record the number and move on. The parameter that decides this part is L-2 |

### L-6 — Off-state current into Q4's base (the false-alarm defence)

The failure this prevents: a high-side PNP multiplies the pre-driver's off-state current by its own β, turning a µA nuisance into an audible false alarm. Reb = 4.7 kΩ absorbs that current before it can develop enough V_EB to turn Q4 on.

| | |
| --- | --- |
| **Hard limit** | **I_off ≤ 106 µA** (= 0.5 V onset ÷ 4.7 kΩ) |
| **Modelled, inside the operating range (≥ 2.5 V)** | V_EB(dry) = 5.87 mV → I_off ≈ 1.25 µA → **85× margin**; dry-state buzzer current 0.000 µA in all 360 runs |
| **Modelled at 2.0 V** (below the corner, kept for the trail) | V_EB(dry) = 232 mV → I_off ≈ 49 µA → **2.2× margin** |
| **Datasheet contribution** | Q4's I_CBO adds directly to I_off. A 2N3906 specifies ≤ 50 nA at 25 °C; roughly doubling per 10 K gives ~0.2 µA at 40 °C — **0.2 % of the limit**. The transistor is not the leakage risk |
| **What remains** | Surface leakage on a damp board in a *water* detector, which no datasheet covers. Stays a bring-up measurement in the dry state at the lowest supply the bench can set |

### L-7 — Darlington saturation floor (open point 5)

The floor sets how much base drive reaches Q4: `I_base ≈ (rail − V_EB − V_floor)/Rb3 − V_EB/Reb`, so

    dI_base / dV_floor = −1 / Rb3 = −455 µA per volt

| | |
| --- | --- |
| **Modelled** | I_base = 379.4 µA at the corner; floor 0.698–0.740 V (a model figure, which is what open point 5 is about) |
| **Hard limit** | I_base ≥ ~40 µA (the point where forced β reaches a realistic h_FE(min) of ~80) → **the floor may rise ≈ 0.75 V above its modelled value** before Q4 leaves saturation |
| **Consequence** | **Open point 5 is not load-bearing for saturation.** Two datasheet numbers that could be wrong by 0.7 V without breaking anything do not need to be right to three digits. It stays load-bearing only through L-2, because a weaker drive raises V_CE(sat) gradually well before saturation is actually lost — so read the numbers, but read them after L-2, L-3 and L-4 |

### L-8 — Alarm current (NFR-003)

| | |
| --- | --- |
| **Requirement** | ≤ 30 mA total battery current, worst case at 3.3 V |
| **Modelled worst** | 5.415 mA — 18 % of the budget |
| **Of which non-buzzer** | 0.743 mA (Rb3 + Reb + bias) |
| **Hard limit on the real buzzer** | **≤ 29.3 mA at 3.04 V** |
| **Modelled buzzer draw** | 4.41 mA → **6.6× headroom** |
| **Verdict in advance** | The buzzer's *steady* current cannot break NFR-003 by any plausible margin. What the datasheet current figure cannot tell you is the **turn-on inrush**, which acts on L-2, not on this limit |

### L-9 — Standby current (NFR-002)

| | |
| --- | --- |
| **Requirement** | ≤ 250 µA |
| **Modelled worst inside the operating range** | 25.50 µA at 3.3 V → **9.8× margin** |
| **Modelled at 2.0 V** (below the corner) | 54.80 µA → 4.6× margin |
| **Datasheet contribution** | Q1/Q2 β at 10–20 µA sets the bias-chain currents. Since the margin is ~10×, a β that disappoints at low current costs endurance, not compliance |

---

## What this changes about the reading order

The worksheet's "How to use" sheet ranks the lookups by leverage. These limits confirm that ranking and sharpen it:

| Order | Read | Because |
| ----- | ---- | ------- |
| 1 | **Q4 V_CE(sat)** (L-2) | Only 34.4 mV of collective spare, and this is the parameter most likely to be specified only at an unhelpful current |
| 2 | **BZ1 V_min** (L-4) | Same 34 mV seen from the other end, and it is a single datasheet row rather than a curve |
| 3 | **D1 V_F** (L-3) | Same budget again, plus it prices the open "reclaim D-007" decision |
| 4 | Q4 I_CBO (L-6), Q4 h_FE (L-5), Darlington floor (L-7), buzzer current (L-8), Q1/Q2 β (L-9) | All have ≥ 4× margin. Record them for the trail; none of them is going to decide anything |

**Three of nine limits share one 34 mV budget. The other six have margins between 4× and 85×.** That is the whole picture of where this design is tight and where it is not, and it was not visible before the limits were derived.

---

## Two findings that came out of deriving these

**Both were applied on 2026-08-09** (open points 10 and 11), in `system-architecture.md`, `sim-08-results.md` and — a third document neither finding had named — the SIM-08 summary row of `simulation-plan.md`. The findings are kept below as they were written, because they are the record of the defect and of what was proposed before the owner decided. **Do not act on them again**; the current wording is in those three documents and the closure is in the 2026-08-09 journal entry.

### F-1 — The stated Rb3/Reb ratio rule excludes the values that were frozen

`system-architecture.md` (risk table) states the false-alarm defence as **"Reb ≲ 5.4 kΩ and Reb ≳ 5·Rb3"**, and adds that the pair may not be re-valued independently at G3. `sim-08-results.md` finding 3 states the same rule and immediately gives the pair that satisfies it: **Rb3 = 1 kΩ / Reb = 4.7 kΩ**.

Open point 7 then moved Rb3 to **2.2 kΩ** (SIM-08g/h), and the rule was not restated. As written, `Reb ≳ 5·Rb3` now demands **Reb ≥ 11 kΩ**, while the frozen value is **4.7 kΩ** — and SIM-08c/08d show 10 kΩ and 22 kΩ both produce false alarms. The rule as stated would reject the design it is supposed to protect.

**What is actually true:** the pre-run prediction required the on-state drive to dominate the shunt by ~5×; the frozen pair delivers a ratio of ~2.6× at the corner, and the 360-run verification (zero dry-state buzzer current at every corner including 2.0 V) shows that is sufficient. The rule is stale, not the values.

**Recommended fix**, for the owner rather than applied unilaterally, since it edits an approved G2 document: replace the ratio rule with the verified statement — *"Rb3 = 2.2 kΩ with Reb = 4.7 kΩ, verified over 360 corner runs; Reb ≲ 5.4 kΩ is the off-state bound, and the usable region is the SIM-08d plateau {Rb3 ≤ 2.2 kΩ} × {Reb ∈ 2.2…4.7 kΩ}. Substitutions stay inside that plateau."* This matters at G3 and at any stock substitution, which is exactly when someone will read the rule and not the run.

### F-2 — The "~5× headroom" on Reb depends on which side of the corner it is quoted at

`system-architecture.md` and `sim-08-results.md` both give Reb "~5× headroom against the modelled value" without an operating point. From the SIM-08g data the figure is **85× inside NFR-001's operating range** (V_EB(dry) = 5.9 mV against a ~500 mV onset at 2.5 V) and **2.2× at 2.0 V**, which is below the corner. Neither is 5×, and the two differ by a factor of 38.

I could not reconstruct which run or definition produces 5×, so this is reported rather than corrected — the source figure may be from the SIM-08b configuration (Reb = 47 kΩ, 93 µA off-current) that the design no longer uses. Worth one look before G3, because the margin is quoted as reassurance in a risk table and the true value inside the operating range is far better than the one written down.

---

## What these limits do not cover

- **The buzzer's turn-on inrush.** MA-002 models a piezo as 690 Ω. A capacitive load's inrush raises Q4's instantaneous drop above the 55.1 mV modelled here, against 34.4 mV of spare. No datasheet closes it; it is a bench item and it is the assumption in this design that bites hardest.
- **Anything in the detection path.** Rpart and the Schmitt values are untouched by these limits and remain provisional against the A-002/D-003 reconciliation.
- **Board-level leakage**, which L-6 explicitly excludes and bring-up has to measure.
- **Temperature below 5 °C or above 40 °C.** The whole corner set is bracketed to the requirement range; a detector under a sink in an unheated room is a v2 question.
