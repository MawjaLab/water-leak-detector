# SIM-08 — High-side driver study (Results)

Status: **Simulated** (LTspice, no measurement). No requirement is closed here — FR-003, FR-007, NFR-001, NFR-002, NFR-003 and NFR-007 all keep the bench verification defined in the requirements document.

**Outcome (2026-08-04):** the option worked up here was adopted as **D-009** (high-side PNP switch; NFR-001 lower corner amended 2.0 V → 2.5 V) together with **D-010** (buzzer: AI-3035-TWT-3V-R). Both are recorded in `simulation-plan.md`; the requirements change is in `requirements.md` §Post-G1 Changes. This document remains the *evidence*, not the decision. The decisions it supports were carried through G1 re-confirmation and G2 re-approval on 2026-08-04.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-08 definition, D-006, D-008, MA-001…MA-006), `sim-02-results.md` (value set, output levels), `sim-05-results.md` (Darlington decision), `sim-06-results.md` (the 2.0 V corner failure and the TC scheme), `sim-07-results.md` (why a single NPN cannot be turned off, and finding 4), `buzzer-selection-spec.md` (BZ-01…BZ-16, the AI-3035 figures), `docs/01-requirements/requirements.md` (FR/NFR), `docs/02-system-design/system-architecture.md` (D-004, D-007).

| Item | Value |
| ---- | ----- |
| Schematics (source) | `hardware/simulation/sim-08a-highside-pnp.asc`, `sim-08b-highside-corners.asc`, `sim-08c-reb-sizing.asc`, `sim-08d-rb3-reb-space.asc`, `sim-08e-verification.asc`, `sim-08f-response.asc`, `sim-08g-rb3-2k2.asc`, `sim-08h-response-2k2.asc` |
| Solver logs (evidence) | the matching `.log` files in `hardware/simulation/` |
| Data export | `hardware/simulation/results/sim-08-drive.csv` (56 runs), `sim-08-corners.csv` (252), `sim-08-reb.csv` (72), `sim-08-space.csv` (96), `sim-08-verify.csv` (360), `sim-08-response.csv` (144), `sim-08-verify-2k2.csv` (360), `sim-08-response-2k2.csv` (144) |
| Plots | `hardware/simulation/results/sim-08-recovery.png`, `sim-08-space.png`, `sim-08-verify.png`, `sim-08-response.png`, `sim-08-rb3.png` |
| Reproduce | `WINEPREFIX=<LTspice wine prefix> LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-08a-highside-pnp.asc` (likewise for `08b`…`08h`) then `python tools/simulation/plot_sim08.py` |

## Why this simulation exists

The buzzer search of 2026-08-03 ended by retiring its own premise. Nine candidates were screened; the ninth, **AI-3035-TWT-3V-R**, satisfied every categorical criterion in `buzzer-selection-spec.md` — piezo, internally driven, through-hole, 3 VDC rated, 100 dB, ≈ 2.9 mA at its real operating point — and failed by **50 mV of headroom**, because the D-007 Schottky plus the Darlington's saturation floor spend ~0.97 V of a 3.0 V battery. A 2.0 V minimum operating voltage is effectively the floor of what the THT active-piezo class offers, so **no buzzer datasheet can close that gap**.

That moved the constraint off the component and onto the topology, and left an owner decision (open point 6) with four options. This study works up one of them: **make the switch drop less**.

The reason it was worth doing despite SIM-07's verdict is a distinction SIM-07 did not need to draw. SIM-07 rejected the single NPN because the Schmitt's V_OL (502…632 mV over supply, temperature and β) sits on an NPN's ~0.7 V turn-on, so the stage can never turn it *off*. That argument is specific to a **low-side** switch, whose control terminal is referenced to ground. A **high-side** PNP is referenced to the rail: it turns on when the output is low and off when the output is at the rail. It does not meet the same wall, because it is not the same wall.

## The topology, and the part of it that is not optional

```
rail ──┬────────────── Q4 (PNP) emitter
       │                  │ base ── Rb3 ── Darlington collector
      Reb                 │ collector
       └── Q4 base        └───── BUZZER ───── GND
```

Everything from `Rprobe` through `Rc2` is the SIM-02 value set untouched; `Rbe = 220 k` is the SIM-05 value; `C_sense = 100 n` is the SIM-04 value. The buzzer moves from the Darlington collector to the collector of a PNP high-side switch. Two resistors are added: **Rb3** (base feed) and **Reb** (base–emitter shunt).

**The Darlington is not removed.** It becomes the pre-driver that sinks Q4's base current, and that is a hard requirement rather than a convenience:

- The Schmitt output branch is current-limited by `Rc2 = 150 kΩ` to about 11 µA, and the stage's emitter node sits on `Re = 24 kΩ`. Sinking Q4's base current *directly* from `V(out)` would add tens of µA to Q2's emitter current and lift `ve` by ~24 mV per 10 µA — against a hysteresis window of 165 mV at the sense node. A PNP hung straight off this Schmitt does not have a drive problem; it has a **destroyed-hysteresis** problem. A current amplifier between the two stages is mandatory.
- The Darlington also keeps the clean off-state that SIM-07 finding 1 showed a single NPN cannot provide. Its ~1.4 V turn-on clears the V_OL band; nothing about that changes when its collector load changes.

## SIM-08a — what the high side recovers

56 runs: V_BAT 2.0…3.3 V in 0.1 V steps × Rb3 ∈ {2.2 k, 4.7 k, 10 k, 22 k}, at β = 40 and 5 °C, Reb = 47 kΩ, buzzer at MA-002's 1 kΩ so the numbers are directly comparable with SIM-07c.

| V_BAT | low-side Darlington (SIM-07c) | high-side PNP (Rb3 = 4.7 k) | recovered | PNP drop |
| ----- | ---------------------------: | --------------------------: | --------: | -------: |
| 2.0 V | 1.094 V | 1.741 V | **+0.647 V** | 70 mV |
| 2.4 V | 1.483 V | 2.153 V | **+0.670 V** | 51 mV |
| 3.0 V | 2.067 V | 2.753 V | **+0.685 V** | 42 mV |
| 3.3 V | 2.361 V | 3.051 V | **+0.691 V** | 40 mV |

The Darlington floor of ~0.74 V — V_BE of the output device plus V_CE(sat) of the input device, structural and unreachable by resistor scaling — is replaced by a single saturated V_CE of **40…70 mV**. Standby is untouched (11.4 µA at 2.0 V, 23.5 µA at 3.3 V), because the dry state does not depend on what the Darlington's collector is connected to.

Rb3 = 22 kΩ starves the PNP (drop 0.8…1.4 V, worse than the Darlington it replaced); 10 kΩ is marginal at low supply; 2.2 k and 4.7 k are within 26 mV of each other on buzzer voltage while 2.2 k draws twice the base current. **Rb3 = 4.7 kΩ chosen provisionally** — a choice SIM-08d later overturns.

## SIM-08b — the corner bracket, and the failure it found

252 runs: V_BAT (7 values) × temperature (5/25/40 °C) × 12 directed cases — the five tolerance cases of SIM-06 carried over unchanged, plus **TC 5**, new to this topology, which is TC 2 with Rb3 −5 % and Reb +5 % (more off-current reaching the PNP base, weaker shunt to absorb it). Executed as the SIM-02/04/07 ramp, so one run yields both the dry and the wet state.

| V_BAT | worst dry-state buzzer current | worst standby | verdict |
| ----- | -----------------------------: | ------------: | ------- |
| 2.0 V | **1739.55 µA** | **1839.3 µA** | **false alarm** |
| 2.2 V | 0.00 µA | 16.2 µA | pass |
| 2.4 V | 0.00 µA | 17.9 µA | pass |
| 2.6 V | 0.00 µA | 19.6 µA | pass |
| 2.8 V | 0.00 µA | 21.3 µA | pass |
| 3.0 V | 0.00 µA | 23.0 µA | pass |
| 3.3 V | 0.00 µA | 25.5 µA | pass |

Four of the 252 runs sound the buzzer with no water present — all four at **2.0 V, 5 °C, TC 2 or TC 5**. The chain is fully traceable and is the one SIM-06 finding 4 already described: at 2.0 V the dry-state output rises to 1.207 V (Q2 leaves saturation), the Darlington starts conducting and sinks 42…93 µA through Rb3, that develops **0.711 V** across Reb = 47 kΩ, and the PNP turns hard on. The next-worst runs sink 2.1 µA and develop 0.095 V — comfortably off. There is no gradual degradation: the boundary is a cliff.

This is the new failure mode the topology creates, and it is worse than what it replaces. **A high-side PNP multiplies the pre-driver's off-state current by its own β.** In the low-side topology the same 47 µA of Darlington off-conduction was 47 µA in the buzzer — inaudible, out of budget, but silent. Here it becomes 1.74 mA and 7× the NFR-002 standby limit: a detector that cries wolf on flat cells.

## SIM-08c / SIM-08d — the trap, and why one-variable sweeps set it

The obvious fix is to shrink Reb until it can absorb the off-current without developing V_EB. SIM-08c did exactly that at Rb3 = 4.7 kΩ, over six Reb values, at the real candidate's load (690 Ω, the AI-3035 equivalent at its own operating point):

| Reb | dry buzzer current at 2.0 V | buzzer voltage at 2.4 V |
| --- | --------------------------: | ----------------------: |
| 2.2 kΩ | 0.00 µA | 0.000 V |
| 4.7 kΩ | 0.00 µA | 0.586 V |
| 10 kΩ | 1108.59 µA | 2.061 V |
| 22 kΩ | 2145.92 µA | 2.116 V |
| 47 kΩ | 2442.75 µA | 2.123 V |

Read alone, that table says the two requirements are mutually exclusive: every Reb that stops the false alarm also collapses the alarm. **That conclusion is an artefact of sweeping one variable.** In the alarm state the pre-driver sinks `I(Rb3) = (rail − V_EB − V_floor)/Rb3` and Reb steals `V_EB/Reb` of it; the PNP gets only the difference. A shunt small enough to bleed the off-state current is also small enough to bleed the on-state drive — *unless Rb3 comes down with it*. What decides the outcome is the **ratio**, not either value.

Predicted before running (Calculated): the off-state needs `I_leak · Reb < ~0.5 V` at `I_leak` up to 93 µA, so `Reb ≲ 5.4 kΩ`; the on-state needs `(rail − 1.45)/Rb3 ≫ V_EB/Reb`, so `Reb ≳ 5·Rb3` at the 2.4 V corner. Together: **Rb3 ≈ 1 kΩ with Reb ≈ 4.7 kΩ**. *This is the prediction as it was made, at Rb3 ≈ 1 kΩ, and it is left standing as a record. It is **not** the design rule — finding 6 moved Rb3 to 2.2 kΩ, where `Reb ≳ 5·Rb3` no longer holds; finding 3 states the rule that governs substitutions.* SIM-08d tested that against the full 4 × 4 grid (96 runs, TC 5, β = 40, 5 °C), reporting the lowest battery voltage at which the buzzer clears AI-3035's 2.0 V minimum plus the BZ-06 margin of 0.20 V:

| Rb3 \ Reb | 2.2 kΩ | 4.7 kΩ | 10 kΩ | 22 kΩ |
| --------- | -----: | -----: | ----: | ----: |
| 1 kΩ | 2.6 V | **2.6 V** | false alarm | false alarm |
| 2.2 kΩ | 2.6 V | 2.6 V | false alarm | false alarm |
| 4.7 kΩ | never loud enough | 2.8 V | false alarm | false alarm |
| 10 kΩ | never loud enough | never loud enough | false alarm | false alarm |

The predicted corner of the space is the usable one, and it is a plateau rather than a knife edge — four combinations work, and the two best differ by 19 mV of buzzer voltage.

## SIM-08e — verification of Rb3 = 1 kΩ / Reb = 4.7 kΩ (superseded by SIM-08g)

360 runs: 10 supplies × 3 temperatures × 6 tolerance cases × 2 β values, at the AI-3035 load of 690 Ω, with the supply grid refined to 0.1 V where the corner was expected.

| V_BAT | worst V_buzzer | dry buzzer current | worst standby | worst alarm | of NFR-003 | stuck-wet |
| ----- | -------------: | -----------------: | ------------: | ----------: | ---------: | --------: |
| 2.0 V | 1.748 V | 0.00 µA | 54.9 µA | 3.26 mA | 11 % | 28.2 d |
| 2.2 V | 1.955 V | 0.00 µA | 16.2 µA | 3.73 mA | 12 % | 24.5 d |
| 2.3 V | 2.056 V | 0.00 µA | 17.1 µA | 3.97 mA | 13 % | 23.1 d |
| 2.4 V | 2.157 V | 0.00 µA | 17.9 µA | 4.21 mA | 14 % | 21.8 d |
| **2.5 V** | **2.256 V** | 0.00 µA | 18.8 µA | 4.45 mA | 15 % | 20.6 d |
| 2.6 V | 2.356 V | 0.00 µA | 19.6 µA | 4.70 mA | 16 % | 19.5 d |
| 3.0 V | 2.753 V | 0.00 µA | 23.0 µA | 5.67 mA | 19 % | 16.2 d |
| 3.3 V | 3.050 V | 0.00 µA | 25.5 µA | 6.40 mA | 21 % | 14.3 d |

- **No dry-state buzzer current anywhere** in 360 runs, including at 2.0 V. The failure of SIM-08b is designed out, not tolerated.
- **Worst PNP saturation drop: 49 mV** over everything, against the Darlington floor's 740 mV.
- **Worst standby: 54.89 µA**, statistically identical to SIM-06's 55.10 µA and 27 % of the D-006 planned total. The topology change costs nothing in the state the device spends its life in.
- **Lower corner: 2.5 V** with the BZ-06 margin of 0.20 V; **2.3 V** at bare V_min with no margin.

## SIM-08f — FR-007 on the new topology

SIM-08a…08e all used a 2 s logarithmic ramp. That is a quasi-static transfer curve and says **nothing** about response time — it was the right stimulus for thresholds and levels and the wrong one for FR-007. This run repeats the **SIM-05 stimulus unchanged to the millisecond**, so the two numbers are comparable rather than merely similar: dry until 0.1 s, step to 100 kΩ (the *marginal* trigger, the slowest case, because the sense node barely crosses the threshold), 300 Ω at 0.301 s, back to dry at 0.501 s. Assertion and release are read at half the buzzer-current step, the same definition `plot_sim05.py` uses. 144 runs: 4 supplies × 3 temperatures × 6 tolerance cases × 2 β values.

| V_BAT | worst assertion | worst corner | worst release | of the FR-007 bound |
| ----- | --------------: | ------------ | ------------: | ------------------: |
| 2.0 V | 5.75 ms | TC 1, 5 °C, β = 300 | 16.45 ms | 0.57 % |
| **2.5 V** | **5.67 ms** | TC 1, 5 °C, β = 300 | 10.21 ms | 0.57 % |
| 3.0 V | 5.22 ms | TC 1, 5 °C, β = 300 | 10.04 ms | 0.52 % |
| 3.3 V | 4.98 ms | TC 1, 5 °C, β = 300 | 9.89 ms | 0.50 % |

**Worst assertion anywhere: 5.75 ms — 0.57 % of the 1 s FR-007 bound.** The low-side baseline is 5.1 ms (SIM-05, no tolerance) and 5.7 ms (SIM-06, with tolerance); the high-side topology is **within 0.05 ms of the design it replaces**. Worst release 16.45 ms, 0.33 % of the 5 s FR-004 allows for the circuit side. No run failed to assert.

### The worst corner is not the one the run was set up to expect

The schematic comment predicted TC 4 — *lowest drive* — on the reasoning that less base current means slower turn-on. **The data says TC 1**, at every supply. TC 1 is the *lowest R_trigger* case: it moves the Schmitt threshold furthest from the 100 kΩ step, so C_sense has further to charge before the stage trips.

That is a sense-path effect, not a driver effect, and it sharpens SIM-05 finding 1 from a remark into a measurement: the response is dominated by C_sense charging, to the point that **the driver's own drive level does not select the worst case at all**. It also explains why adding a whole switching stage changed the number by 0.05 ms — the new stage's own time constants are sub-microsecond (Reb = 4.7 kΩ against a junction capacitance of ~10 pF), i.e. three orders of magnitude below the thing that actually sets the answer.

## SIM-08g / SIM-08h — which Rb3 to freeze (open point 7)

SIM-08e verified Rb3 = 1 kΩ and passed. But that value was picked in SIM-08d on its advantage at a **2.0 V battery** — which is below the 2.5 V corner the design turned out to have. An advantage in a region the design never operates in is not an advantage. SIM-08d also showed 2.2 kΩ reaching the same grid corner for less current, but at **one** tolerance case out of six.

SIM-08g is SIM-08e with one character changed, and SIM-08h is SIM-08f with the same change; the generated netlists differ from their originals by exactly one line each (`Rb3 dcol pbase {1e3*tb3}` → `{2.2e3*tb3}`), which is what makes this a comparison rather than two studies.

| Criterion | Rb3 = 1 kΩ | Rb3 = 2.2 kΩ |
| --------- | ---------: | -----------: |
| Lower corner (V_min + BZ-06 margin) | 2.5 V | **2.5 V** |
| Lower corner (bare V_min) | 2.3 V | **2.3 V** |
| False alarms, of 360 runs | 0 | **0** |
| Worst standby | 54.89 µA | 54.80 µA |
| Alarm current at 2.5 V | 4.45 mA | **3.89 mA (−13 %)** |
| Alarm current at 3.3 V | 6.40 mA | **5.42 mA (−15 %)** |
| Stuck-wet endurance at 3.3 V | 14.3 d | **16.9 d** |
| FR-007 worst assertion | 5.75 ms | **5.75 ms** |
| Worst release | 16.45 ms | **11.89 ms** |
| Worst PNP drop at/above the corner | 33 mV | 71 mV |
| Worst PNP drop below the corner | 49 mV | **903 mV** |

**Rb3 = 2.2 kΩ is the value to freeze.** It reaches the same corner, keeps the false-alarm defence intact across the full bracket, costs 11…26 mV of buzzer voltage where the design actually operates, and buys 13…15 % of the alarm current back — 16.9 days of stuck-wet endurance against 14.3. FR-007 is bit-identical at 5.75 ms and the release is 4.6 ms *faster*, because a less hard-driven PNP has less stored charge to remove.

**The one place 2.2 kΩ is clearly worse is below the corner.** At a 2.0 V battery the PNP leaves saturation and drops 903 mV, against 49 mV for 1 kΩ. That looks alarming and is not: both values leave the buzzer under its 2.0 V minimum there (0.915 V and 1.748 V), so the device is silent either way. The difference is entirely inside the region the corner already excludes. It is recorded because it is the one asymmetry in the comparison, and because it is the reason the SIM-08d grid preferred 1 kΩ in the first place — the grid was reporting a real difference in a region that had not yet been ruled out.

## Findings

### 1. The high-side switch recovers 0.65…0.69 V, and the recovery survives the corners

The Darlington floor is structural; a saturated PNP's V_CE is not. 740 mV becomes 49 mV worst case. This is the finding the study was opened to test, and it holds across supply, temperature, ±5 % tolerance and a 7.5× β range.

### 2. NFR-001's lower corner moves from ≈ 3.0 V to 2.5 V — with the part already screened

With the same AI-3035-TWT-3V-R that was rejected on 2026-08-03, the lower corner goes from ≈ 2.97 V (fresh cells only) to **2.5 V**, worst corner, margin included. That is inside the range where 2×AA alkaline spends most of its usable life, and it is the range `buzzer-selection-spec.md` §3.1 identified as the real target. **The buzzer search does not need to continue.** What is still required is the requirement change itself: NFR-001's 2.0 V lower corner cannot be met by this architecture and has to be amended with its justification — an owner decision, recorded here as evidence for it, not as it.

### 3. The topology creates a failure mode the low-side one cannot have, and it is designed out by a ratio

A high-side PNP multiplies the pre-driver's off-state current by β. At the one corner where SIM-06 already showed Q2 leaving saturation, that turns a 47 µA nuisance into a 1.74 mA false alarm. The fix is not a value but the **pair**: `Reb ≲ 5.4 kΩ` bleeds the off-current, and Rb3 must come down with Reb or the same shunt bleeds the drive.

**Stated as a rule the design actually satisfies** (corrected 2026-08-09; the earlier wording is kept in §SIM-08c as the pre-run prediction it was): the usable region is the SIM-08d plateau **{Rb3 ≤ 2.2 kΩ} × {Reb 2.2…4.7 kΩ}**, and the frozen pair is **Rb3 = 2.2 kΩ / Reb = 4.7 kΩ**, verified over 360 corner runs in SIM-08g. The pre-run prediction `Reb ≳ 5·Rb3` was derived at Rb3 ≈ 1 kΩ and kept its constant when finding 6 moved Rb3 to 2.2 kΩ; read literally at that value it demands Reb ≥ 11 kΩ, which SIM-08c and SIM-08d both show false-alarms. The prediction was conservative rather than wrong — the frozen pair delivers ~2.6× where it wanted ~5× — but it was written as a constraint, and as a constraint it excludes the design it exists to protect.

### 4. Sweeping one variable produced a false impossibility result

SIM-08c's table says no Reb can satisfy both requirements. It is wrong, and it is wrong in a way that looks like data. The two requirements act on the same divider, so holding Rb3 fixed while sweeping Reb traverses the design space along the one line that misses the usable region. The method correction is worth more than the result: **when two requirements are set by the same two components, a one-variable sweep can only produce a trade-off curve, never the trade-off surface** — and a trade-off curve through the wrong slice is indistinguishable from an impossibility proof.

### 5. What it costs, stated plainly

- **One more transistor type.** The BOM goes from four 2N3904 to four 2N3904 + one 2N3906 — reversing the "one transistor type" property that D-008's Darlington was chosen for (SIM-05).
- **Two more resistors** (Rb3, Reb), against NFR-004's ≤ €3 and the LR-003 goal of a schematic where every resistor has a nameable role. Both new resistors do have one, and it is a good teaching beat: a base feed and a shunt that must be sized *together*.
- **Alarm current roughly doubles**, from 2.40 mA (SIM-07c, 1 kΩ) to 6.40 mA worst case at 3.3 V — still 21 % of NFR-003, but stuck-wet endurance falls from ≈ 38 days to **≈ 14 days**. About 2 mA of that is base drive and shunt current, i.e. the price of the off-state defence in finding 3.
- **FR-007 is unaffected** (SIM-08f): 5.75 ms worst case against 5.7 ms for the low-side design, 0.57 % of the bound. This was carried as an open expectation when the study was first written up and is now a result.

### 6. Rb3 = 2.2 kΩ, not 1 kΩ — and the reason the first choice was wrong is instructive

SIM-08g/h settle it: 2.2 kΩ reaches the same 2.5 V corner with the same zero false alarms and the same 5.75 ms response, for 13…15 % less alarm current.

The 1 kΩ choice was not a slip in reading the SIM-08d grid — the grid genuinely favoured it, on its behaviour at a 2.0 V battery. What changed is that SIM-08e then established the corner at 2.5 V, which retroactively made that whole column of the grid irrelevant. **A selection criterion evaluated before the corner was known was still being applied after it was known.** The cheap defence is the one used here: when a later run fixes an operating limit, re-read the earlier selection against it rather than inheriting the winner.

## What this does not decide

- **D-007 is untouched.** The Schottky still takes ~0.19 V at alarm current, and reclaiming it would move the corner by roughly that much (Calculated). It stays a separate owner decision, deliberately kept separable by reporting buzzer voltage against both rail and battery voltage.
- **The detection band was not re-run.** Nothing in the sense divider or the Schmitt stage changed — the netlists show `Rprobe`, `Rpart`, `Rc1`, `Rb`, `Re`, `Rc2` and `Csense` identical to SIM-02 — so SIM-06a's band result carries over. That claim is exactly as strong as that statement of identity.
- **The 2.0 V corner still fails**, for the reason SIM-07 finding 4 gave: the rail, not the driver. This study makes the failure quiet again (no false alarm) instead of curing it.
- **Nothing here is measured.** Every figure is a model result at MA-001…MA-006.

## Risks

| Risk | Consequence |
| ---- | ----------- |
| The buzzer is a resistor in every simulation (MA-002), now at 690 Ω instead of 1 kΩ | A real active piezo is a switching load drawing current in pulses. Peak current raises the PNP's instantaneous drop above the modelled 49 mV — and this design's whole margin is 256 mV at the corner. This is the assumption that bites hardest, unchanged in kind from SIM-07 |
| β = 40 applied to the PNP as well (MA-006) | Conservative twice over for a switch — it raises the base current needed for saturation and raises V_CE(sat) — but it is a sensitivity case, not a 2N3906 datasheet figure. The real part's V_CE(sat) at ~4 mA is a datasheet value to check at component selection |
| Off-state leakage is not modelled | `QNSIM`/`QPSIM` carry no leakage terms and there is no PCB model. Finding 3's conduction is a bias effect the model does capture; genuine I_CBO at 40 °C and surface leakage on a damp board in a *water* detector are additive, unmodelled — and now multiplied by the PNP's β, which is exactly the mechanism of finding 3 |
| Rb3/Reb tolerance is ±5 % directed, not Monte Carlo | The usable region is a plateau in SIM-08d, which is reassuring, but the corner between "shunts the leak" and "shunts the drive" is set by a resistor ratio and deserves the real E24 series at component selection |
| The 2.0 V false alarm is designed out at *modelled* leakage | If real leakage exceeds the modelled 93 µA at the 2.0 V / 5 °C corner, the false alarm returns. Reb's headroom against the modelled off-state is **85× inside NFR-001's range** (worst dry-state V_EB 5.871 mV against the PNP's ~500 mV turn-on onset, over the 180 SIM-08g runs at ≥ 2.5 V) and **2.2× at 2.0 V** (231.99 mV), below the corner. Quoted with both operating points because the two differ by 38×; either way it is a margin, not a proof |

## Model note

`QNSIM` and the `1N5817` model are the local copies described in MA-001 and MA-005, identical to SIM-02…SIM-07. **`QPSIM` is new (MA-006):** the 2N3906 parameter set shipped with LTspice 26 (`lib/cmp/standard.bjt`, `mfg=NXP`), copied into each `.asc` as a local `.model` with `Bf` as the stepped parameter — the same treatment MA-001 gives the 2N3904, and for the same reason (the shipped model has no low-current β roll-off).

Step coordinates are read from the solver `.log`, which records all three nested `.step` levels for these runs, and are cross-checked against the tag sources carried in the data (`V(ncase)`, `V(ntemp)`) and against `V(vbat)` — a coordinate that does not match its tag means the netlist is not the one the `.asc` describes. In SIM-08d, where `CASE` is a fixed `.param` rather than a `.step` level, the tag source is the only record of it, which is why it is there.
