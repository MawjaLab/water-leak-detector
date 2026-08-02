# Decision Journal

Every design decision in this project, and **every change to one**, in the order it happened.

The working documents (`requirements.md`, `system-architecture.md`, `simulation-plan.md`) always show the *current* state of a decision — that is what they are for. This journal shows how each decision got there: what was believed first, what evidence changed it, and what it cost. It exists because the development journey is the product here, not only the circuit (LR-004).

**How to read it.** Verification wording follows the engineering-honesty terms used throughout the project: *Assumed*, *Calculated*, *Simulated*, *Inspected*, *Measured*, *Tested*. A decision marked Simulated is not validated — it means the design is worth building, not that it works. Nothing in this journal closes a requirement.

This document is appended to, never rewritten. If an entry turns out to be wrong, a later entry says so; the original stays.

## Decision register — current state

| ID | Decision | Where it lives | Status |
| --- | -------- | -------------- | ------ |
| D-001 | Auto-reset only; no latching alarm, no manual reset in v1 | requirements | holds since 2026-07-22 |
| D-002 | Supply is 2×AA, 3.0 V nominal | requirements | holds since 2026-07-22 |
| D-003 | Detection band: trigger ≤ 200 kΩ, no trigger ≥ 2 MΩ | requirements | **open for re-check** against the 2026-08-02 measurement |
| D-004 | Threshold detection is a discrete two-BJT emitter-coupled Schmitt trigger; no ICs | architecture | holds; V_BE-drift risk discharged by SIM-06 |
| D-005 | No power switch; inserting the batteries powers the device | architecture | holds since 2026-07-25 |
| D-006 | Standby budget allocation across the always-on branches | simulation plan | confirmed on total, bias and sense rows; driver row settled by D-008 |
| D-007 | Reverse-battery protection: series Schottky between battery and rail | architecture | holds since 2026-07-25 |
| D-008 | Driver stays a Darlington; buzzer becomes a low-current active piezo | simulation plan | decided 2026-08-03 |

## Journal

### 2026-07-20 — Project identity

A1 assigned as the brand project ID (month 1 of the Phase 1 analog track). Target audience relabelled from "electronics-beginner" to "electronics-learner", because the brand does not frame itself as beginner content.

### 2026-07-21 — Scope set to a no-fab demo

Two scope decisions taken together, both narrowing v1:

- **Analog-only flow.** The firmware phase and the software directory were removed; Simulation and Breadboard prototype phases were inserted. Consequence: no MCU anywhere in v1.
- **No fabrication in v1.** The deliverable is a *fab-ready* KiCad design plus a 3D render (Inspected), and a soldered perfboard build (Measured) — not a manufactured PCB. G4 was redefined accordingly, and fabrication deferred to v2.

Why this matters later: it is the reason the project can afford a long simulation phase. There is no board on order waiting for a schematic.

### 2026-07-22 — G0 and G1 approved

Idea and requirements approved. FR-001…FR-007, NFR-001…NFR-007, LR-001…LR-004, A-001…A-004 and D-001…D-003 fixed at this point.

**D-003 was flagged as provisional from the day it was made**: the detection band is derived from A-001 (water conductivity) and A-002 (probe geometry), both assumptions, and the decision text itself says the band "is re-checked against the measured water resistance before G3 and may be revised there". That flag is what the 2026-08-02 measurement now acts on.

### 2026-07-23 — Requirements corrected after review (post-G1)

G1 had already been approved, and the requirements changed anyway. Five corrections, all from a project review:

| Change | Reason |
| ------ | ------ |
| NFR-001 upper corner 3.2 V → 3.3 V | Fresh alkaline cells sit near 1.65 V/cell open-circuit at µA loads |
| NFR-003 defined as *total battery current* | Was ambiguous between the buzzer branch and the battery draw |
| NFR-007 rating point clarified | Datasheet loudness applies at nominal voltage; low-voltage loudness is unquantified and accepted |
| Derived sizing: minimum wet probe resistance ≈ 0.3 kΩ added | Wet-state currents had no lower bound before |
| LR-001: DMM drift anticipated | Electrode polarization makes the DC reading drift; used as teaching material rather than hidden |

G1 was re-confirmed against the corrected revision on 2026-07-25. The lesson recorded here: an approved gate is not a frozen document — it is a checkpoint that can be reopened with justification.

### 2026-07-24 — Licenses selected

Hardware CERN-OHL-W-2.0, content CC-BY-SA-4.0.

### 2026-07-25 — G2, and D-007 added *after* the simulation plan was written

Architecture approved. D-004 (discrete two-BJT Schmitt, no ICs) and D-005 (no power switch) recorded.

**D-007 is the first out-of-order decision in the project.** The simulation plan had already been written and had already defined D-006, so the reverse-protection decision took the next free number and sits at architecture level despite arriving later. It came from asking what happens when a user inserts the batteries backwards — which D-005 makes a foreseeable action, since insertion *is* the power switch.

Chosen: series Schottky (1N5817-class). Rejected: silicon diode (≈ 0.6 V drop kills the 2.0 V corner), shunt diode + fuse (fault current, cost, no learning value), P-channel MOSFET (no common THT part enhances fully at 2.0 V).

**Cost of this decision, which only became visible later:** every threshold, base-drive and buzzer check downstream works from V_BAT − V_D, not the battery terminals. At the 2.0 V battery corner the rail is ≈ 1.79 V. That missing 0.21 V is a direct contributor to the alarm failure found in SIM-06 and confirmed in SIM-07 — the decision was correct, and it was not free.

### 2026-07-25 — SIM-01 → SIM-02: the first reversal

SIM-01 recommended **R_part = 620 kΩ**, the geometric mean of the FR-001 and FR-002 landmarks, because that maximizes the voltage separation between them. Sound reasoning on the divider alone.

SIM-02 attached the Schmitt trigger and **overturned it: R_part = 180 kΩ**. With the Schmitt connected, R_part does not only set the divider ratio — it also fixes the threshold voltage, which sets the emitter node, which sets the output low level. At 620 kΩ, V_OL ≈ 1.3 V, unusable for any driver.

SIM-01 also expected sense-node loading to be the binding constraint and set a ≤ 10 % threshold-shift guideline for it. SIM-02 measured 0.3 %. **The predicted constraint was not the real one** — a pattern that repeats twice more in this project.

### 2026-07-25 — SIM-04: C_sense chosen against intuition

C_sense = 100 nF adopted (ceramic or film, never electrolytic). 10 nF is useless at 50 Hz because its reactance is above the node impedance; 1 µF over-filters and drags the thresholds from 428/700 kΩ to 379/778 kΩ.

The framing changed here too: chatter turned out to be a *disturbance* question, not a topology question. An undisturbed quasi-static ramp cannot chatter at all, so the simulation had to inject a 50 Hz disturbance to test FR-005 honestly.

### 2026-07-25 — SIM-05: the driver decided, and a single NPN rejected for the first time

Owner decision: **Darlington from two 2N3904**, so the BOM carries one transistor type.

Rejected then:
- A single Darlington part (MPSA13/BC517) — fewer joints, but a second transistor type and a less transparent teaching object.
- **A single NPN with a very-low-current buzzer** — "simplest, but the available drive caps the buzzer near 1.3 mA at the 2.0 V corner, putting NFR-007 at risk."

Note the reason carefully: the single NPN was rejected in July on **drive**. It comes back twice, and the second rejection is for an entirely different reason.

Also settled here, against convention: **Rbe = 220 kΩ**, not the conventional small bleed resistor. A swept comparison showed 2.2 kΩ gives 31.5 µA idle leak and only 0.22 mA of alarm current, while 220 kΩ gives 1.13 µA and 5.52 mA at the 2.0 V corner. Rbe acts as emitter degeneration against sub-threshold conduction, not as a leakage drain.

### 2026-07-25 — D-006 decided provisionally (SIM-03)

Standby allocation holds without re-scaling any bias resistor: total 23.48 µA at 3.3 V against a ≤ 200 µA planned total. Explicitly marked **provisional**, because criterion 1 says "all corners" and SIM-03 covered supply only — not temperature, not tolerance. Confirmation deferred to SIM-06.

### 2026-07-28 — SIM-06 reopens D-006 and stops the phase

The corner sweep discharged one risk and exposed another.

**Discharged:** D-004's accepted V_BE-drift risk. The detection band holds at every corner (worst trigger 317 kΩ against FR-001's 200 kΩ; worst release 850 kΩ against FR-002's 2 MΩ), because R_trigger ≈ R_part·Rc1/Rb is a resistor ratio on one rail and the supply largely cancels.

**Exposed:** the 2.0 V corner fails, from one cause — the tail current collapses because the reference level scales with the rail while V_BE does not, so Q2 leaves saturation. Consequences: output swing 186 mV, hysteresis 15 mV (6 % of its 3.0 V value), driver off-margin gone (47.4 µA against the ≤ 1 µA D-006 row), buzzer left with 0.456 V.

**D-006's driver row was reopened** — confirmed on total, bias chain and sense path; reopened on the driver.

A methodological correction is recorded here too: the tolerance case list was changed mid-run because a prediction was wrong. TC 1 and TC 2 had been left out of the alarm file as threshold cases that cannot act on a deeply-driven alarm state — correct for the alarm phase, wrong for the off-state phase, where TC 2 turned out to be the worst case. **The case list follows the data, not the plan.**

Three options were put to the owner: amend NFR-001's lower corner, change the driver, or re-scale the bias.

### 2026-08-02 — Probe resistance measured (Measured)

**120 kΩ ± 20 kΩ**, two copper wires of 0.60 mm outer diameter, in normal tap water. Owner measurement, the first physical evidence in the project.

It does not agree with the calculation. A-001/A-002 derived a 20 kΩ worst case and applied a ×10 margin to place FR-001 at 200 kΩ. The measured value is 6× the calculation, in *normal* water, which should read well below the soft-water worst case rather than above it.

The cause is A-002's geometry, not A-001's conductivity: A-002 assumed ~1 cm² of wetted area per electrode, but a 0.60 mm wire immersed ~1 cm has only ≈ 0.19 cm², roughly 5× less. Scaling the 20 kΩ by that gives ≈ 105 kΩ for soft water against 120 kΩ measured in normal water — the numbers agree, which means **the ×10 design margin in D-003 has largely been consumed by the probe geometry**.

The design still triggers at 428 kΩ, so 140 kΩ retains 3.1× margin. What is no longer true is the *requirement's* safety factor. D-003 anticipated exactly this re-check.

**Not yet written into A-002 or D-003** — still needs the wire gap, the immersed length, and whether the reading was initial or settled (copper under DC polarizes; LR-001).

### 2026-08-03 — D-008: option 2 chosen, then half of it rejected on its own evidence

The owner chose **option 2 — change the driver**: a single NPN with a low-current active piezo, which drops ~0.2 V instead of ~1.3 V. Two further goals came with the decision: keep the schematic simple (the project is about showing the process, and resistors are the focus topic), and the probe measurement above.

Because the SIM-02 value set had been chosen *for a Darlington*, the swap was not free, and a full re-scale was authorised: screen new resistor sets, then scan the supply.

**The re-scale was run and the single NPN failed** — 12 candidate value sets, every supply from 2.0 to 3.3 V, 156 runs. Two structural causes, neither fixable by choosing resistors:

1. V_OL = V(ve) + V_CE(sat), and V(ve) — the shared emitter node — is the element that *creates* the hysteresis (D-004), so it cannot be moved to ground. It sits a few hundred mV up and wanders 502…632 mV with supply, temperature and β. A single NPN turns on at ~0.7 V, inside that band, and its off-state current is exponential in the difference. Best measured: 1.62 µA against the ≤ 1 µA row; worst: 1913 µA.
2. The NPN's base-emitter junction clamps V(out) at ~0.7 V, so V_OH cannot rise toward the rail however small Rc2 is. Maximum output swing anywhere: 181 mV.

**So the single NPN was rejected twice, for different reasons.** In July (SIM-05) on insufficient *drive*; in August (SIM-07) on an unachievable *off-state*. The July reason was real but was not the binding one — the third time in this project that the predicted constraint was not the actual constraint.

**The other half of option 2 survived and needed no schematic change at all.** Keeping the Darlington and the SIM-02 value set untouched and changing only the buzzer: the Darlington's saturation drop falls from 1.26 V at the 25 mA class to 0.74 V at 2.4 mA — its structural floor — returning ≈ 0.6 V to the buzzer at every corner. Alarm current drops from 46 % of NFR-003 to 8 %, and stuck-wet endurance rises from ≈ 3 days to ≈ 38 days.

**Decision: the driver stays a Darlington from two 2N3904; the buzzer becomes a low-current active piezo.** MA-002 revised from 130 Ω to 1 kΩ. One BOM line changes; SIM-02 through SIM-06 keep their results.

Also rejected: a single NPN with a level shift (divider or series diode). It restores the off-margin, but at a 1.79 V rail there is only ~0.3–1.0 V of usable swing above the shift while Rc2 must stay large for NFR-002, so base drive collapses — and it adds parts, against the simplicity goal that motivated the change in the first place.

**What option 2 did not do:** fix the 2.0 V corner. At a 2.0 V battery the rail is ≈ 1.79 V and the Darlington floor takes ~0.74 V, leaving 1.09 V — below what a 3 V active piezo needs. The driver change addresses the driver's *drop*; the corner fails on the *rail*. **Option 2 was never an alternative to option 1**, which is what the SIM-06 write-up had suspected when it noted that options 2 and 3 address different symptoms.

## Reversals and supersessions, collected

The entries worth telling as a story, because in each one a well-reasoned decision was overturned by evidence rather than by opinion:

| What was decided | What overturned it | Why the first answer was wrong |
| ---------------- | ------------------ | ------------------------------ |
| R_part = 620 kΩ (SIM-01) | R_part = 180 kΩ (SIM-02) | Correct for the divider alone; with the Schmitt attached, R_part also sets the output low level |
| Sense-node loading is the binding constraint (SIM-01) | 0.3 % shift measured (SIM-02) | The base current only grows *after* the switch, where it deepens saturation instead of moving the threshold |
| Small bleed resistor for Rbe (convention) | Rbe = 220 kΩ (SIM-05) | Rbe works as emitter degeneration against sub-threshold conduction, not as a leakage drain |
| Chatter is a topology question (SIM-04 as planned) | Chatter is a disturbance question (SIM-04 as run) | An undisturbed quasi-static ramp cannot chatter at all |
| TC 1/TC 2 cannot matter in the alarm file (SIM-06 as planned) | TC 2 is the worst off-state case (SIM-06 as run) | Right for the alarm phase, wrong for the off-state phase |
| Single NPN rejected on drive (SIM-05) | Single NPN rejected on off-state (SIM-07) | Drive was real but not binding; the Schmitt's V_OL sits on the NPN's turn-on |
| ×10 margin protects the detection band (D-003) | Margin largely consumed (measurement, 2026-08-02) | A-002's wetted-area estimate was ~5× optimistic for 0.60 mm wire |
| D-006 decided provisionally (SIM-03) | Driver row reopened (SIM-06) | SIM-03 covered supply only; temperature and tolerance were not in it |

A recurring pattern, worth naming in the video: **four times, the constraint that was predicted to bind was not the one that did.** Each time the simulation was set up to measure the predicted constraint *and* report what actually bound, which is the only reason it was caught.

## Still open

| # | Open point | Blocks | Needs |
| - | ---------- | ------ | ----- |
| 1 | NFR-001's lower corner — no driver in this architecture can alarm at a 2.0 V battery | phase exit, G3 | The selected active piezo's minimum operating voltage. One datasheet number |
| 2 | SIM-06 re-run with the selected piezo model | G3 | The part. Alarm rows change; standby and band rows do not |
| 3 | A-002 and D-003 against the 2026-08-02 measurement | G3 | Wire gap, immersed length, initial-vs-settled reading |
| 4 | Buzzer is a resistor in every simulation (MA-002) | component selection | A real active piezo is a switching load with a minimum operating voltage |
| 5 | Darlington floor 0.698–0.740 V is a model figure | component selection | The real pair's V_BE and V_CE(sat) at ~2 mA, from the datasheet |
