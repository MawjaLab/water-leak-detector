# SIM-04 — Hysteresis and Chatter Behaviour (Results)

Status: **Simulated** (LTspice, no measurement). FR-004, FR-005 and FR-007 keep their bench verification — this run shows the *circuit* side only, not the drying physics.

Sources: `docs/03-hardware/simulation-plan.md` (SIM-04 definition, MA-001…MA-005), `docs/03-hardware/sim-02-results.md` (value set, thresholds, hysteresis), `docs/03-hardware/sim-03-results.md` (node impedance, standby), `docs/01-requirements/requirements.md` (FR-004, FR-005, FR-007), `docs/02-system-design/system-architecture.md` (sense-node robustness, optional capacitor).

| Item | Value |
| ---- | ----- |
| Schematic (source) | `hardware/simulation/sim-04-hysteresis.asc` |
| Solver log (evidence) | `hardware/simulation/sim-04-hysteresis.log` |
| Data export | `hardware/simulation/results/sim-04-results.csv` (16 runs) |
| Plots | `hardware/simulation/results/sim-04-chatter.png`, `sim-04-response.png` |
| Reproduce | `WINEPREFIX=<LTspice wine prefix> LTSPICE_EXE=<path to LTspice.exe> tools/simulation/run-sim.sh hardware/simulation/sim-04-hysteresis.asc` then `python tools/simulation/plot_sim04.py` |

## What was simulated

The SIM-02 value set (R_part 180 kΩ, Rc1 470 kΩ, Rb 300 kΩ, Re 24 kΩ, Rc2 150 kΩ) at V_BAT = 3.0 V, in one 3 s transient that answers three questions:

1. **Clean crossing (FR-005):** R_probe ramps 1 MΩ → 300 kΩ over 1.2 s (through the trigger) and back to 1 MΩ by 2.4 s (through the release) — about 5× slower than SIM-02's ramp. Output transitions are counted with a Schmitt-style detector, so output ripple that never crosses the stage is not miscounted.
2. **Disturbance immunity:** a 50 Hz current `Ihum` is injected into the sense node, stepped 0 / 0.5 / 1 / 2 µA. A current source is the input-referred stand-in for capacitive pickup on a high-impedance node; its polarity is irrelevant because the disturbance has zero mean.
3. **Cost of the optional capacitor (FR-007):** `Csense` from the sense node to ground, stepped 1 pF (stand-in for "no capacitor", so the topology stays identical) / 10 nF / 100 nF / 1 µF. At 2.5 s the probe steps to 100 kΩ and the delay to the output transition is measured.

**Disturbance levels are physically meaningful, not academic.** Capacitive pickup from 230 V / 50 Hz mains through a stray capacitance C gives I = 2πfCV: 0.5 µA corresponds to ≈ 7 pF and 2 µA to ≈ 28 pF (Calculated). Long unshielded probe leads running near mains wiring reach that range.

## Results

| C_sense | I_hum | Ripple at sense, dry | Ripple, wet | Transitions wetting / drying | R_trigger | R_release | Response after step |
| ------- | ----- | -------------------: | ----------: | ---------------------------- | --------: | --------: | ------------------: |
| none (1 pF) | 0 | 0 mV | 0 mV | 1 / 1 | 428 kΩ | 700 kΩ | 0.4 ms |
| none | 0.5 µA | 170 mV | 18 mV | 1 / 1 | 470 kΩ | 620 kΩ | 0.4 ms |
| none | 1.0 µA | 342 mV | 37 mV | 1 / 1 | 529 kΩ | 550 kΩ | 0.4 ms |
| none | 2.0 µA | 684 mV | 73 mV | **49 / 51 — chatter** | 715 kΩ | 441 kΩ | 0.4 ms |
| 10 nF | 0.5 µA | 153 mV | 18 mV | 1 / 1 | 469 kΩ | 621 kΩ | 0.9 ms |
| 10 nF | 2.0 µA | 613 mV | 73 mV | **41 / 43 — chatter** | 672 kΩ | 451 kΩ | 0.9 ms |
| **100 nF** | 0.5 µA | 34 mV | 16 mV | 1 / 1 | 432 kΩ | 688 kΩ | 2.9 ms |
| **100 nF** | 2.0 µA | 134 mV | 64 mV | 1 / 1 | 467 kΩ | 563 kΩ | 2.8 ms |
| 1 µF | 0.5 µA | 3.5 mV | 3.7 mV | 1 / 1 | 378 kΩ | 776 kΩ | 21.4 ms |
| 1 µF | 2.0 µA | 13.5 mV | 13.0 mV | 1 / 1 | 382 kΩ | 775 kΩ | 21.2 ms |

Full grid in `sim-04-results.csv`.

## Findings

### 1. The undisturbed crossing is clean, and it reproduces SIM-02

Without disturbance the circuit makes **exactly one transition per crossing** in both directions, at R_trigger = 428 kΩ and R_release = 700 kΩ. Those are the same numbers SIM-02 measured (428 kΩ / 700 kΩ) at a ramp five times faster — so the thresholds are genuinely quasi-static and not an artefact of the sweep rate. Two independent runs agreeing to the digit is the cross-check this simulation was worth running for.

### 2. A disturbance eats the hysteresis window from both ends

The hysteresis does not simply "hold until it is exceeded" — it narrows progressively, because a positive disturbance peak reaches the trigger threshold early (while drier) and a negative peak reaches the release threshold late (while wetter):

| I_hum | window | width |
| ----- | ------ | ----- |
| 0 | 428 … 700 kΩ | ×1.64 |
| 0.5 µA | 470 … 620 kΩ | ×1.32 |
| 1.0 µA | 529 … 550 kΩ | ×1.04 — nearly closed |
| 2.0 µA | closed | chatter |

This is the practical meaning of FR-005: the requirement is not "does it have hysteresis" but "is the hysteresis wider than the disturbance the probe leads pick up".

### 3. Q1's base clamp suppresses the disturbance once the alarm is on

The naive prediction — chatter as soon as the disturbance exceeds the 165 mV hysteresis — is wrong, and the data says why. Ripple measured at the sense node is **~9× smaller in the wet state than in the dry state** (37 mV vs 342 mV at I_hum = 1 µA). Once Q1 conducts, its base-emitter junction clamps the sense node and the node impedance collapses, so the same injected current produces far less voltage swing.

The circuit therefore tolerates a dry-state disturbance about twice its hysteresis (342 mV against 165 mV) before chattering. That is margin worth knowing about, but it is not margin to design against: it only exists *after* triggering, and the trigger point itself has already moved 100 kΩ drier by then.

### 4. 10 nF is not worth fitting; 100 nF is

The capacitor's reactance at 50 Hz against the ≈ 127 kΩ node impedance sets the attenuation (Calculated reactance, Simulated ripple):

| C_sense | X_C at 50 Hz | Ripple at I_hum = 0.5 µA | Attenuation |
| ------- | -----------: | -----------------------: | ----------: |
| none | — | 170 mV | — |
| 10 nF | 318 kΩ | 153 mV | ×1.1 |
| 100 nF | 31.8 kΩ | 34 mV | ×5 |
| 1 µF | 3.2 kΩ | 3.5 mV | ×49 |

10 nF sits above the node impedance and does essentially nothing. The measured attenuations track the reactance ratio, which is the check that the mechanism is understood rather than curve-fitted.

### 5. Response cost is negligible against FR-007

| C_sense | Response delay | Share of the FR-007 budget |
| ------- | -------------: | -------------------------: |
| none | 0.4 ms | 0.04 % |
| 10 nF | 0.9 ms | 0.09 % |
| 100 nF | 2.9 ms | 0.3 % |
| 1 µF | 21.5 ms | 2.2 % |

Even 1 µF costs 2 % of the 1 s allowed by FR-007. Response time is *not* the reason to keep the capacitor small.

The reason to keep it small is different and shows up in the threshold columns: at 1 µF the RC time constant (≈ 127 ms) is no longer negligible against a slow ramp, so the measured thresholds drift to 379 kΩ / 778 kΩ — the capacitor starts distorting the very thresholds SIM-02 was run to set. At 100 nF that lag is 12.7 ms and the thresholds stay within 2 % of the SIM-02 values.

### 6. Recommendation

**Fit C_sense = 100 nF (ceramic or film), and keep the footprint on the board.** It buys a 5× reduction in pickup, holds a single clean transition at every disturbance level tested, costs 2.9 ms of response and shifts the thresholds by less than 2 %.

The capacitor must **not** be an electrolytic: its leakage current would land directly in the standby budget, where the whole circuit draws 23 µA (SIM-03). A ceramic or film part's leakage is negligible at these levels.

## Pass criteria

| SIM-04 criterion (simulation plan) | Result |
| ---------------------------------- | ------ |
| Exactly one output transition per crossing | **Pass** without disturbance and with pickup up to 1 µA (≈ 14 pF of mains coupling) uncapped; **pass at every level tested** with C_sense = 100 nF. Fails at 2 µA uncapped — recorded as the immunity limit, not as a design failure |
| No oscillation in the threshold region | **Pass** — the transitions are single and monotonic in all non-chattering runs |
| Capacitor variant keeps the FR-007 response bound | **Pass** — 2.9 ms at 100 nF, 21.5 ms even at 1 µF, against a 1 s bound |

FR-004's circuit side is covered by the same data: release happens on the drying ramp with no added latency beyond the RC lag (≤ 12.7 ms at 100 nF), far inside the 5 s the requirement allows. The 5 s itself covers drying physics, which is outside any simulation.

## Findings carried forward

1. **G3 / schematic:** C_sense = 100 nF, ceramic or film, placed at the sense node. Keep the footprint even if a later measurement shows the environment is quiet — an unpopulated footprint costs nothing and cannot be added after fabrication.
2. **SIM-06:** the disturbance immunity scales with the hysteresis, which contains a V_BE term. If temperature or tolerance narrows the hysteresis, the chatter threshold falls with it — worth re-checking at the corners.
3. **Layout:** probe lead length and routing set the pickup. Keep the sense trace short, and keep the probe leads away from mains wiring; this is the design input for the probe-lead guidance in the build instructions.
4. **Bring-up:** the chatter test is a bench test with a potentiometer (FR-005's stated verification). Compare the measured behaviour against the window narrowing in finding 2 — if the bench shows chatter earlier than predicted, the pickup is larger than the 2 µA modelled here.

## Risks

| Risk | Detail |
| ---- | ------ |
| Disturbance model is single-frequency | A pure 50 Hz current at one node. Real pickup is broadband and may couple to both probe leads; a differential disturbance would behave differently. The sweep bounds the magnitude, not the spectrum. |
| ESD is not modelled | The architecture also motivates the capacitor for ESD energy at the touchable probe node. Nothing here says anything about ESD survival — that is an inspection/test item, not a simulation result. |
| Provisional against A-001/A-002 | **No longer blocking for G3 (D-012, 2026-08-11)** — the band is accepted as measured rather than re-derived, so C_sense is not re-checked in v1. The conditional stands in principle: a moved detection band would change R_part, the node impedance with it, and the capacitor value would need re-checking against the new impedance. |
