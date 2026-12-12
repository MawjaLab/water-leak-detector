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
| D-003 | Detection band: trigger ≤ 200 kΩ, no trigger ≥ 2 MΩ | requirements | **accepted as written for v1 (D-012, 2026-08-11).** Both sides answered by measurement *for this probe in this water*; the re-derivation from a measured cell constant is descoped |
| D-004 | Threshold detection is a discrete two-BJT emitter-coupled Schmitt trigger; no ICs | architecture | holds; V_BE-drift risk discharged by SIM-06 |
| D-005 | No power switch; inserting the batteries powers the device | architecture | holds since 2026-07-25 |
| D-006 | Standby budget allocation across the always-on branches | simulation plan | confirmed on total, bias and sense rows; driver row settled by D-008 |
| D-007 | Reverse-battery protection: series Schottky between battery and rail | architecture | holds since 2026-07-25 |
| D-008 | Driver stays a Darlington; buzzer becomes a low-current active piezo | simulation plan | decided 2026-08-03; **the Darlington is now the pre-driver, not the switch (D-009)** |
| D-009 | High-side PNP switch adopted; NFR-001 lower corner amended 2.0 V → 2.5 V | simulation plan · requirements | decided 2026-08-04; **G1 re-confirmed and G2 re-approved 2026-08-04** |
| D-010 | Buzzer selected: AI-3035-TWT-3V-R | simulation plan | decided 2026-08-04 |
| D-011 | NFR-004 amended: "< €3" → "< $15.00 at a stated reference source" (Digi-Key, qty 1) | requirements | decided 2026-08-09; **G1 re-confirmation withdrawn 2026-08-11 (D-012)** — NFR-004 is now a stated target, not a Must-level requirement |
| D-012 | Scope reset: the probe characterisation programme is descoped, NFR-004 is demoted to a target, and gate re-confirmation is limited to functional Must-level changes | requirements · decision journal | decided 2026-08-11 (owner) |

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

### 2026-08-03 — First buzzer candidate rejected on datasheet inspection (Inspected)

The first part checked against the ≤ 3 mA active-piezo class that D-008 had just adopted was a **Same Sky CLS0271M-L152** (datasheet `cls0271m-l152.pdf` — not archived in this repository). Rejected before any simulation: it is a **speaker**, not a buzzer — 27 mm PET cone, Nd-Fe-B magnet, 8 Ω voice coil, passive electro-dynamic.

Four reasons, the first sufficient on its own:

1. **Passive transducer against a DC output.** The Schmitt stage delivers a static level, so a speaker would click once at turn-on and once at turn-off and stay silent in between. FR-003 ("buzzer sounds continuously while the trigger condition holds") fails by construction. MA-002 requires an *active*, self-oscillating device precisely so that no oscillator is needed.
2. **8 Ω against MA-002's 1 kΩ** (datasheet p. 1: 6.8 / 8 / 9.2 Ω min/typ/max at 1 kHz, 1.0 V). Calculated at the 3.3 V corner: the ≈ 3.1 V rail into 8 Ω would demand ~295 mA if the Darlington saturated at its 0.74 V floor; the ≈ 11 µA of base drive through Rc2 caps it at SIM-05's ≈ 56 mA instead — still 1.9× over NFR-003, with ~148 mW in the Darlington and only ~0.45 V across the coil. Stuck-wet endurance ≈ 1.6 days, against the ≈ 38 days D-008 had just bought.
3. **NFR-007 not inspectable against it.** Rated 89 dB typ at 1.0 W / 50 cm — a different rating point from the required ≥ 80 dB @ 10 cm, and at a power above the part's own 0.2 W maximum input rating.
4. **No minimum operating voltage.** Speakers do not have one. The part therefore cannot answer the question that is blocking the phase exit (open point 1).

Minor: wire leads, Ø 27 mm — an off-board wired part rather than a THT footprint (NFR-005).

**Considered and rejected with it:** adding a discrete astable multivibrator to drive the speaker. Not forbidden by D-004, which bans ICs rather than discrete oscillators, but it is a new architecture block — it reopens G2, adds ~8 parts against NFR-004 and against the simplicity goal that motivated D-008, and still cannot meet NFR-003 into 8 Ω. Noted as a candidate topic for a separate project.

**Checklist for the next candidate**, consolidated here because this rejection showed the criteria are spread across four documents (MA-002, NFR-001, NFR-003, NFR-005, NFR-007): active (self-oscillating) piezo · THT pins · rated voltage covering 3 V · a stated **minimum operating voltage** · rated current ≤ 3 mA · SPL ≥ 80 dB @ 10 cm at the rated voltage. The minimum operating voltage is the one that decides NFR-001's lower corner.

### 2026-08-03 — Three more buzzer candidates screened; all rejected, one usefully (Inspected)

Screened against the checklist above. Datasheets: `AT-1220-TT-11-R.pdf` (PUI Audio), `GT-111P.pdf` (Soberton), `GMD0955YB-1.5V2700.pdf` (Dongguan Inghai).

| Part | Active | THT | Voltage range | Stated V_min | Rated current | SPL @ 10 cm | Verdict |
| ---- | ------ | --- | ------------- | ------------ | ------------- | ----------- | ------- |
| AT-1220-TT-11-R | no | yes | 1–4 Vpk | — | 10 mA max | 78 dBA min | reject — passive |
| GT-111P | no | yes | 1.0–3.0 Vo-p | — | 15 mA max | 80 dB | reject — passive |
| GMD0955YB | **yes** | yes | 1.5–15 VDC | **1.5 V** | 50 mA max | 80 dB min | reject — current |

**Two failed for the same reason as the CLS0271M: they need an external AC drive.** AT-1220-TT-11-R is rated in **Vpk** with a coil resistance of 45 ± 7.5 Ω and a rated frequency of 2048 ± 500 Hz. GT-111P is rated in **Vo-p** "at 2048 Hz square wave, ½ duty" with a coil resistance of 50 ± 7 Ω, and its own p. 3 "Measurement Test Circuit" shows the external NPN, 180 Ω base resistor and flyback diode that the part does not contain. FR-003 fails by construction on a DC output in both cases. AT-1220-TT-11-R fails NFR-007 independently at 78 dBA.

**GMD0955YB is the only active part of the four screened so far** — its item line reads 电磁有源一体蜂鸣器（内含驱动电路）, "electromagnetic active integrated buzzer, with built-in drive circuit". It clears five of six criteria including the blocking one, a stated minimum operating voltage of 1.5 V, and fails on current: 50 mA max by datasheet, ≈ 13 mA at 2 V and ≈ 16 mA at 3 V read from the p. 3 mA–V curve, against MA-002's ≤ 3 mA.

**Why that failure is worse than the number suggests, and the point worth keeping:** the buzzer current is not only an NFR-003 and endurance question — it *sets the Darlington's saturation drop*, which is the entire mechanism by which D-008 bought headroom (SIM-07c: 0.740 V at 2.4 mA, 1.260 V at 25 mA). At ≈ 16 mA the equivalent load is ~190 Ω, close to SIM-07c's 130 Ω row; interpolating that row (Calculated) puts the drop near 1.1–1.2 V, so the buzzer would see roughly 1.5–1.6 V **at a 3.0 V battery**, against its own 1.5 V minimum. A part's low minimum operating voltage is cancelled by the drop its own current creates. The two criteria are not independent.

**The useful result:** active buzzers with a 1.5 V minimum operating voltage exist — not established before this screen. If a *piezo* part at ≤ 3 mA carries the same 1.5 V minimum, SIM-07 finding 4 puts NFR-001's lower corner at **≈ 2.4 V** (buzzer sees 1.483 V at a 2.4 V battery), which would also bring the D-006 driver row back inside spec, since it is met at ≥ 2.4 V. That is the shape of the answer to open point 1, still pending the part.

**Search correction:** all four candidates screened so far are magnetic; none is a piezo. The datasheets confirm the class rule D-008 relied on — magnetic transducers sit at 10–50 mA, piezo at 1–5 mA. Filtering on "piezo" would have excluded all four before opening a PDF.

**Naming is not a reliable filter (LR-004 material).** "SPEAKER", "Transducer (Electro-Mech)" and even "GT MAGNETIC BUZZER" were all passive; the only active part is the one whose sheet says 有源 in a language the search engine was not filtering on. The reliable tells are three: a **DC** voltage rating rather than Vpk/Vo-p, **no** coil-resistance spec, and **no** rated frequency for the drive to supply.

### 2026-08-03 — Three piezo candidates screened; the piezo filter worked, the active filter was lost (Inspected)

Datasheets: `PT-2707.pdf` (Soberton), `AT-2440-TWT-R.pdf`, `AT-1740-TT-3-R.pdf` (both PUI Audio). All three are piezo — the search correction from the previous entry took effect — and all three are **passive**.

| Part | Rating | Current | SPL @ 10 cm | Rated frequency | Verdict |
| ---- | ------ | ------- | ----------- | --------------- | ------- |
| PT-2707 | 3.0 Vp-p | 2 mA max | 80 dB | 2000 ± 500 Hz | reject — passive |
| AT-2440-TWT-R | 3 Vp-p | 1 mA max | 80 dBA min | 4000 ± 500 Hz | reject — passive |
| AT-1740-TT-3-R | 3 Vp-p | 1 mA | 78 dBA min | 4 kHz | reject — passive, and NFR-007 |

Each datasheet states the external drive itself. PT-2707's p. 3 inspection fixture specifies "Input Signal: 3.0 Vp-p, square wave, 2000 Hz" from a Hewlett Packard 33120A **function generator**. AT-2440-TWT-R's feature line is "Piezo Transducer, 3Vp-p rated, 4000Hz" and its measurement method is captioned "(3Vp-p, 4000 Hz square wave)" with a signal generator in the diagram. AT-1740-TT-3-R is "a 17 mm diameter piezoelectric **transducer**" measured through an amplifier and a B&K analyser; it fails NFR-007 independently at 78 dBA.

**The electrical profile is exactly right and unusable.** 1–2 mA at 80 dB is precisely what D-008 specified. But that current is what the *drive* delivers, and obtaining it costs the 2–4 kHz square wave this architecture does not produce — the astable-multivibrator path already rejected earlier today.

**Pattern worth naming (LR-004):** the buzzer search has now run two rounds, and each round fixed one filter while dropping the other. Round one filtered on "buzzer" and got four magnetic parts, three of them passive. Round two filtered on "piezo" and got three piezo parts, all three passive. The two criteria — *piezo* and *actively driven* — are independent, and neither product naming nor a single-keyword search separates them.

**Passive/active tells, now confirmed across both technologies** (this table is what would have saved all seven lookups):

| Passive | Active |
| ------- | ------ |
| Rated in Vp-p / Vo-p / Vpk | Rated in **VDC** |
| Quotes the element's impedance — coil resistance (magnetic) or capacitance (piezo; 21–25 nF in these three) | No element-impedance spec |
| Quotes a **rated frequency** the drive must supply | Frequency is internal, quoted as an output property only |
| Function generator or amplifier in the measurement setup | Battery and ammeter in the measurement setup |

Product naming is a weaker signal but not worthless: **"Transducer" in the name was passive in all five cases** where it appeared (AT-1220, PT-2707, AT-2440, AT-1740, plus "Speaker" for CLS0271M). "Buzzer" is unreliable in both directions.

**Practical shortcut for the next round:** distributor parametric search carries this attribute directly — Digi-Key and Mouser both classify buzzers as *Indicator / Internally Driven* versus *Transducer / Externally Driven*. Setting that to internally driven, technology piezo, and voltage rating DC gives the intersection none of the seven candidates so far has occupied.

### 2026-08-03 — ASI09N40MTRQ: the first active low-current candidate, and the V_min ceiling it produced (Inspected)

Mallory Sonalert **ASI09N40MTRQ**, Revision A (datasheet `ASI09N40MTRQ.pdf` — not archived in this repository). The eighth candidate and the first to be both **active and low-current** — the active/passive tells from the previous entry identify it at a glance: a VDC rating, an "Oscillation Frequency" that is an output rather than a drive requirement, no coil-resistance or capacitance spec, constant tone.

| Criterion | Datasheet | Verdict |
| --------- | --------- | ------- |
| Active (self-oscillating) | Oscillation frequency 4000 ± 300 Hz, internal | pass |
| Rated current ≤ 3 mA | 2 mA max, at rated voltage (5.0 V) | pass |
| SPL ≥ 80 dB @ 10 cm | 80 dB min, at rated voltage (5.0 V) | pass |
| Stated minimum operating voltage | **2.5 V** (operating 2.5–5.5 VDC) | stated |
| Range covers NFR-001 (2.0–3.3 V) | 2.5–5.5 VDC | **fail** |
| THT pins (NFR-005) | **"Type of Connection: SMD"** | **fail** |

Three independent hard fails:

1. **SMD.** Against NFR-005 / DEC-011, and against the build method: the breadboard prototype phase has no way to hold a 10.5 mm SMD block, and the v1 deliverable is a soldered perfboard build. Supplied on 600-piece reels.
2. **The 2.5 V minimum is unreachable anywhere in this design.** From SIM-07c at the 1 kΩ buzzer, the alarm current at the 3.3 V corner is 2.40 mA into 1 kΩ, so the buzzer sees **2.40 V at the very top of NFR-001's range** — short of the part's own minimum at the best corner the architecture can offer, and by ~1 V through most of a 2×AA discharge.
3. **It is a 5 V part.** Both headline figures are quoted at 5.0 V; running it near 2.4 V is 48 % of rated voltage. NFR-007 does concede unquantified loudness "below nominal", but that clause was written for a 3 V-nominal buzzer taken down to 2.0 V, not for a 5 V part at less than half its rating. Rough piezo scaling (Calculated, 20·log₁₀) gives ≈ 72 dB, under the 80 dB target and outside what the requirement meant to accept.

**What this rejection produced — the reusable result.** The Darlington floor plus the D-007 Schottky take ~0.95 V of the battery, which converts the buzzer's minimum operating voltage into a direct disqualification test. From SIM-07c (the 3.3 V row read from the alarm current, 2.40 mA × 1 kΩ; the rest from finding 4):

| Battery | Buzzer sees | Required V_min |
| ------: | ----------: | -------------: |
| 3.3 V (NFR-001 upper corner) | 2.40 V | ≤ 2.40 V |
| 3.0 V (nominal) | 2.067 V | ≤ 2.07 V |
| 2.8 V | 1.872 V | ≤ 1.87 V |
| 2.6 V | 1.677 V | ≤ 1.68 V |
| 2.4 V | 1.483 V | ≤ 1.48 V |

Any candidate with **V_min above ~2.0 V cannot alarm at nominal supply** and is rejected without further reading. More sharply: 2×AA alkaline spends most of its usable life between 2.4 and 3.0 V, so a buzzer that only works above 3.0 V yields a detector that alarms for the first weeks of battery life and then goes silent — the worst available failure mode for this product. **V_min ≤ 1.5 V is the real target**, which is why the GMD0955YB's 1.5 V is the benchmark to match in a piezo.

Two caveats on the table. The datasheet does not state piezo or magnetic — 2 mA at 5 V is piezo-class draw, but the technology is not on the sheet. And every figure derives from MA-002's resistive model, which SIM-07's risk table already flags as biting hardest exactly here; a real switching load will move them. That is what open point 2 exists for.

### 2026-08-03 — AI-3035-TWT-3V-R: the buzzer stops being the constraint (Inspected)

PUI Audio **AI-3035-TWT-3V-R** (`docs/03-hardware/AI-3035-TWT-3V-R.pdf`), the ninth candidate and the first to satisfy every categorical criterion on the checklist.

| Criterion | Datasheet | Verdict |
| --------- | --------- | ------- |
| Piezo | "Piezo Indicator" | pass |
| Active / internally driven | VDC rating, "Tone or Pulse Rate: Continuous", no capacitance spec | pass |
| THT | "Top-Firing Thru-Hole Type", 2 × Ø0.8 pins at 15 mm, hand-solderable | pass |
| Rated voltage | **3 VDC** — exactly D-002's nominal | pass |
| Minimum operating voltage | **2.0 V** (operating 2–5 VDC) | pass, and equal to NFR-001's own lower corner |
| SPL ≥ 80 dB @ 10 cm | 100 dBA min | pass, 20 dB spare |
| Operating temperature | −30 … +70 °C | covers A-004 |
| Rated current ≤ 3 mA | 9 mA max at rated voltage | see below |

**A naming discovery that fixes the search properly.** PUI Audio's prefix is the attribute: **AI- = Audio Indicator (internally driven), AT- = Audio Transducer (externally driven)**. That is why AT-1220, AT-2440 and AT-1740 were all passive. The prefix is a more reliable filter than any word in the description.

**The current spec is not the failure it appears to be.** The 9 mA maximum is quoted at 3 V *applied to the buzzer*, which this circuit never delivers. From the p. 2 typical curve (graph read): ≈ 4.4 mA at 3 V, ≈ 2.9 mA at 2 V. At the ≈ 2.05 V it would actually sit at, typical draw is ≈ 2.9 mA — inside MA-002 — giving 2200 mAh / 2.9 mA ≈ 32 days stuck-wet against D-008's projected 38. NFR-003 is comfortable at any reading. **Method correction worth keeping: the ≤ 3 mA criterion must be evaluated at the voltage the buzzer actually sees, not at the part's rated voltage.** Read the headline instead and this part looks 3× over; read it correctly and it passes.

**What fails is the headroom, and only just.** The Darlington floor (~0.75 V at this current, Calculated from SIM-07c's 0.740 V at 2.4 mA) plus the D-007 Schottky (~0.21 V) take ~0.97 V before the buzzer. So the buzzer sees ≈ 2.05 V at a 3.0 V battery — **50 mV above its own minimum** — and 1.872 V at 2.8 V, where it is silent. NFR-001's lower corner would land at ≈ 3.0 V, i.e. fresh cells only. A 50 mV margin will not survive SIM-06's corners; ±5 % tolerance, 5–40 °C and the β sweep each move more than that alone.

**The finding, and the reason this entry is not just candidate number nine: the constraint has moved off the buzzer and onto the driver.** The entire search was premised on finding a low enough minimum operating voltage. This part reaches 2.0 V — the same figure as NFR-001's own lower corner, effectively the floor of what the class offers — while also being piezo, through-hole, continuous-tone and 20 dB louder than required. It still cannot work, because the driver chain spends a third of the battery voltage. **No buzzer datasheet can fix that**, which retires the framing that open point 1 needs "one datasheet number".

The Darlington's ~0.75 V is structural — V_BE of the output transistor plus V_CE(sat) of the input one — so no resistor re-scaling reaches it, and SIM-06's untried option 3 (re-scale the bias into the standby headroom) does not help here either. What remains is a genuine architecture-or-requirement decision, larger than a component choice: reclaim D-007's 0.21 V by reversing a deliberate decision; find a driver that both saturates properly and can be turned off by this Schmitt (SIM-07 killed the single NPN, and a MOSFET meets the same V_OL-versus-threshold wall); accept a ≈ 3.0 V corner and with it a detector that alarms only while its cells are fresh; or reopen D-002 and the supply itself. **Recorded as an open decision for the owner, not decided here.**

Smaller flags carried to component selection: Ø30 × 20.1 mm and 8 g is a large part for a perfboard leak detector, and the unit price needs checking against NFR-004, which is < €3 for the *whole* prototype.

### 2026-08-04 — SIM-08: the high-side switch works, and it makes the buzzer search unnecessary (Simulated)

Open point 6 listed four ways out of the ~0.97 V the driver chain spends. This is the work-up of one of them — *a driver that saturates properly* — which the open point had recorded as having **no candidate**, on the reasoning that "SIM-07 rejected the single NPN; a MOSFET meets the same wall".

**That reasoning was sound and incomplete.** SIM-07's argument is that the Schmitt's V_OL (502…632 mV over the corners) sits on an NPN's ~0.7 V turn-on, so the stage can never turn it off. That is an argument about a **ground-referenced** switch. A PNP on the high side is **rail-referenced**: it turns on when the output is low and off when the output is at the rail. It does not meet the same wall because it is not the same wall — and nobody had checked, because the low-side result read like a general one.

**Result (five runs, 836 operating points, `sim-08-results.md`):** the Darlington's 740 mV structural floor is replaced by a saturated PNP's **49 mV worst case over 360 corner runs** — a recovery of 0.647 V at a 2.0 V battery rising to 0.691 V at 3.3 V. Standby is unchanged at 54.89 µA against SIM-06's 55.10 µA, because the dry state never depended on what the Darlington's collector was connected to.

**With AI-3035-TWT-3V-R — the part rejected on 2026-08-03 — NFR-001's lower corner moves from ≈ 2.97 V to 2.5 V**, worst corner, with the BZ-06 margin included. 2.5 V is inside the range where 2×AA alkaline spends most of its usable life, which is what the buzzer spec identified as the real target. **The nine-candidate search does not need a tenth candidate.** It needed a different question.

**Two things the study also established, both worth more than the headline.**

**1. The Darlington cannot be removed, and the reason is the Schmitt, not the driver.** The output branch is current-limited by Rc2 = 150 kΩ to ~11 µA, and the shared emitter node sits on Re = 24 kΩ. Sinking the PNP's base current directly from V(out) would lift that node ~24 mV per 10 µA against a 165 mV hysteresis window. A PNP hung straight off this Schmitt does not have a drive problem — it has a **destroyed-hysteresis** problem. So the shape of the answer is a *pre-driver plus a high-side switch*, and the Darlington already is the pre-driver.

**2. The topology creates a failure mode the low-side one cannot have.** A high-side PNP multiplies the pre-driver's off-state current by its own β. At 2.0 V / 5 °C / TC 2 — the exact corner where SIM-06 finding 4 measured 47 µA of Darlington off-conduction because Q2 leaves saturation — that becomes **1.74 mA in the buzzer with no water present**, plus 7× the NFR-002 standby limit. The low-side design was quietly out of budget there; this one cries wolf on flat cells. It is designed out (zero dry-state buzzer current in all 360 verification runs), but it is now a permanent property of the topology and belongs in the risk table, not in a footnote.

**Method finding, and the reason this entry is not just "option 3 works" (LR-004 material).** The first attempt to design the false alarm out swept the shunt resistor Reb alone, at fixed Rb3, and produced a clean table showing that **every Reb value that stops the false alarm also collapses the alarm** — an impossibility result, apparently well evidenced. It is wrong. The two requirements act on the same divider: the pre-driver sinks (rail − V_EB − V_floor)/Rb3 and Reb steals V_EB/Reb of it, so a shunt small enough to bleed the off-state current is small enough to bleed the drive **unless Rb3 comes down with it**. Sweeping one variable traverses the design space along the one line that misses the usable region. **A one-variable sweep of a two-variable constraint can only produce a trade-off curve, and a trade-off curve through the wrong slice is indistinguishable from a proof of impossibility.** The plane sweep found a plateau, exactly where the hand calculation had predicted it before the run.

**FR-007, added the same day (SIM-08f).** The five runs above all used a 2 s quasi-static ramp, which says nothing about response time, so FR-007 was carried as an expectation. Repeating the SIM-05 step stimulus unchanged on the new topology gives **5.75 ms worst case over 144 corner runs, against 5.7 ms for the low-side design** — 0.57 % of the 1 s bound, release 16.45 ms against 5 s. Adding a whole switching stage moved the number by 0.05 ms.

That near-identity has a cause worth keeping, and it is the pattern again in miniature: the run was set up expecting **TC 4** (lowest drive) to be the worst corner, on the reasoning that less base current means slower turn-on. The data says **TC 1** at every supply — the case that moves the *threshold* furthest from the step, so C_sense has further to charge. The response is a **sense-path** property, not a driver property, and the new stage's own time constants (Reb against a ~10 pF junction) sit three orders of magnitude below it. SIM-05 said "dominated by C_sense" as a remark; this measures how completely.

**Rb3 settled the same day (SIM-08g/h).** SIM-08e verified Rb3 = 1 kΩ, but that value had been picked from the SIM-08d grid on its behaviour at a **2.0 V battery** — and SIM-08e then put the corner at 2.5 V, which retroactively made that column of the grid irrelevant. Re-running the full bracket at 2.2 kΩ (one changed character; the generated netlists differ by exactly one line) gives the **same 2.5 V corner, the same zero false alarms in 360 runs, the same 5.75 ms response — for 13…15 % less alarm current**, so stuck-wet endurance is ≈ 17 days instead of ≈ 14, and the release is 4.6 ms faster because a less hard-driven PNP has less stored charge to remove. **Rb3 = 2.2 kΩ is the proposed value.**

The asymmetry, recorded because it is the only one: below the corner 2.2 kΩ is clearly worse — at a 2.0 V battery the PNP leaves saturation and drops 903 mV against 49 mV. It changes nothing, because both values leave the buzzer under its 2.0 V minimum there and the device is silent either way. But it is what the SIM-08d grid had been reporting, and the grid was not wrong; **it was answering a question that a later run had already closed.** The lesson is cheap and general: when a run fixes an operating limit, re-read the earlier component selections against it instead of inheriting their winners.

**What it costs, and what is still not decided.** One more transistor type (four 2N3904 + one 2N3906), reversing the single-type property D-008's Darlington was chosen for; two more resistors; and alarm current from 2.40 mA to 5.42 mA worst case, so stuck-wet endurance falls from ≈ 38 days to ≈ 17. About 2 mA of that is the price of the off-state defence. **Nothing here amends NFR-001** — that is an owner decision and stays open point 6. What changed is its price: ≈ 3.0 V and fresh cells only, against 2.5 V and most of the alkaline discharge, for one transistor and two resistors. D-007 is deliberately untouched and still separable, worth roughly another 0.19 V.

### 2026-08-04 — D-009 and D-010: the option is adopted, and a requirement is amended to fit the design

SIM-08 costed option 3 of open point 6; this is the decision to take it. **The high-side PNP switch is adopted, the buzzer is AI-3035-TWT-3V-R, and NFR-001's lower corner is amended 2.0 V → 2.5 V.**

**The honest shape of this decision is that a requirement moved to fit the design, not the other way round.** That deserves stating plainly rather than being buried in a table, because it is the kind of change that is easy to make look inevitable in hindsight. It is defensible here for one reason: the 2.0 V corner was **never met by any version of this design**, and three independent lines of evidence say it was never reachable — SIM-06 (the circuit detects at 2.0 V but the hysteresis collapses and the buzzer gets 0.456 V), SIM-07 finding 4 (no driver can alarm at a 1.79 V rail), and the nine-candidate screen (the best THT active piezo in existence has a 2.0 V minimum and would need the rail *itself*). The requirement was written in July from the alkaline discharge curve, not from anything the architecture had been shown to deliver. What changed on 2026-08-04 is not the difficulty; it is that the difficulty is now measured.

**What was actually bought.** Before SIM-08 the realistic corner was ≈ 3.0 V — a detector that alarms for the first weeks of cell life and then goes quiet. After it, 2.5 V, verified over 360 runs of supply × temperature × ±5 % tolerance × β. 2×AA alkaline spends most of its usable life above 2.5 V, so the change converts the failure from "alarms only on fresh cells" into "stops alarming near the end of cell life". The architecture risk table predicted this trade on 2026-07-25 and guessed ≈ 2.2 V; the realised figure is 2.5 V.

**What was paid.** A second transistor type in a BOM that D-008 had deliberately kept to one; two more resistors; alarm current 2.40 → 5.42 mA, so stuck-wet endurance falls from ≈ 38 days to ≈ 17; and a **new failure mode** — a high-side switch multiplies the pre-driver's off-state current by its own β — which is designed out but is now permanent in the topology and sits in the architecture risk table with its own bring-up check.

**The exclusion this makes more consequential.** Below 2.5 V the device still *detects* and simply cannot sound. It does not announce that. v1 has no low-battery indication (architecture §System Boundary, decided when the cutoff was 2.0 V and the silent band was the last sliver of the discharge curve). The silent band is now wider. That is not a reason to reverse D-009 — every alternative has the same band or a worse one — but it is a reason the exclusion should be re-argued at G2 rather than inherited, and it is flagged there.

**Gates.** D-009 amends an approved requirement (G1) and adds a block to an approved architecture (G2). Both are recorded with their evidence; **neither is re-approved here.** The owner's re-confirmation is needed before G3, and this entry exists partly so that the re-approval has something to argue with.

**D-010, briefly.** AI-3035-TWT-3V-R passes every criterion in `buzzer-selection-spec.md` §2, with 234 mV of headroom at the corner against the 200 mV BZ-06 margin. It was rejected on 2026-08-03 and selected on 2026-08-04 with no new information about the part — only about the circuit around it. Carried open: the 15 mm pin pitch is not on the 2.54 mm perfboard grid, the part is physically large for this build, and its price is unchecked against NFR-004.

### 2026-08-04 — G1 re-confirmed and G2 re-approved

Both gates re-approved by the owner against the revisions carrying D-009 and D-010.

**G1** was granted on 2026-07-22, re-confirmed on 2026-07-25 after the post-review corrections, and is now re-confirmed a second time — against an amended **NFR-001**, whose lower corner moved 2.0 V → 2.5 V. **G2** was granted on 2026-07-25 against a two-block driver and is now re-approved against a three-block one, with the β-multiplication failure mode and the widened silent band in its risk table.

**What the re-approval is actually approving, stated so the record is not flattering.** Not that the design met the requirement — it never did, at any point, in any version. It is approving that the requirement was wrong: NFR-001's 2.0 V corner was derived in July from the alkaline discharge curve rather than from anything the architecture had been shown to deliver, and three independent lines of evidence (SIM-06, SIM-07 finding 4, the nine-candidate screen) say no version of this architecture could ever have reached it. The amendment records a measured limit in place of an assumed one.

**The pattern this closes.** The project's own lesson from 2026-07-23 was that "an approved gate is not a frozen document — it is a checkpoint that can be reopened with justification." That was written about five editorial corrections. This is the same mechanism used for something with teeth: a Must-level requirement amended, an architecture block added, and a component fixed, all after approval, all with the evidence attached. The gates did their job precisely by being reopened rather than by holding.

**Where this leaves the phase.** The simulation phase exits here — every planned simulation run, D-006, D-008, D-009 and D-010 decided, and a value set proposed for the schematic. **One blocker remains before G3, and it is not a simulation item:** the 2026-08-02 probe measurement (120 kΩ ± 20 kΩ) still has to be written into A-002 and D-003, which needs the wire gap, the immersed length and whether the reading was initial or settled. Until then the *detection-band* results stay provisional and SIM-02/SIM-06 may reopen — the alarm-side results, which is what D-009 and D-010 rest on, do not depend on it.

### 2026-08-04 — The probe is characterised, and the measurement it was supposed to settle is now in question (Inspected + Calculated)

The owner supplied the two missing geometry figures — **wire gap 10 mm, immersed length 4 mm** — and three photographs of the hand-built probe, now in `media/photos/probe-v1-*.jpg`. Full record: `docs/03-hardware/probe-characterisation.md`.

**What the photographs show that the numbers did not.** The electrodes are **flat coils of bare wire on a polystyrene carrier**, not two straight parallel conductors. That matters, because for a coil neither "gap" nor "immersed length" means what it means for parallel wires: the gap varies over the electrode, and a flat coil dipped 4 mm is mostly *fully* submerged, so the wetted wire length is many times 4 mm. The wire tails pass through the carrier into a hot-glued recess and reach the meter through two lever terminals and two probe tips — four extra contact pairs in the measurement chain.

**The finding, which is not the one this task was expected to produce.** Taking the stated geometry at face value, the two-parallel-cylinder cell constant is 279 m⁻¹ (2.8 cm⁻¹) — already **3× A-002's assumed 1 cm⁻¹**, in the direction the 2026-08-02 measurement suggested. But that geometry predicts **5.6 kΩ in typical tap water** and **55.8 kΩ even at A-001's "very soft water" floor**. The measurement is **120 kΩ**. Inverting it, 120 kΩ on this probe implies a conductivity of ≈ 23 µS/cm — *below* the softest water A-001 admits, and close to demineralised. **Tap water is not that.** Something other than bulk conductivity is setting the reading.

The formula is being used outside its validity range (it assumes immersed length ≫ gap; here it is 4 mm against 10 mm) and therefore understates R — but not by the ~21× needed to close the gap. The direction survives the caveat.

**The leading explanation is the one the project wrote into LR-001 in July: electrode polarisation on a DC ohmmeter.** Which makes the still-unrecorded **initial-vs-settled** detail the decisive question rather than a bookkeeping one — a settled DC reading can sit an order of magnitude above the initial one.

**The consequence that matters more than the number, and it is new.** The detector is DC-excited, so **the circuit polarises the water exactly as the multimeter does**. In the wet state the probe carries **≈ 9 µA continuously for as long as the alarm sounds**. If polarisation lifts the apparent probe resistance from 120 kΩ past the **700 kΩ release threshold**, the Schmitt releases and **the alarm stops while the water is still there** — FR-003 and FR-004, with 5.8× of headroom. This is *not* the electrolysis limitation already accepted for v1, which is about probe corrosion and gassing; this is the alarm cancelling itself. **No simulation in this project can find it**, because MA-003 defines the probe as pure ohmic with no electrode effects. It is a bench test, and it is now on the list before G3.

**Where this leaves D-003.** Not reconcilable yet, and the blocker has *moved*: it was "we do not know the probe geometry"; the geometry is now known and is not what stops it. What stops it is that a single resistance reading contains two unknowns — the water's conductivity and the probe's cell constant — and is too high for either alone. Two cheap measurements settle it: re-read the resistance at t ≈ 1 s and t ≈ 60 s, and get the supply-area conductivity from the water utility's published analysis.

**What is safe to say meanwhile.** With this probe in this water the alarm does fire — 120 kΩ sits 3.6× under the 428 kΩ trigger point. But the ×10 margin D-003 was built on is spent, and in A-001's worst-case soft water the same probe would read ≈ 1.2 MΩ and **not trigger at all**. That is precisely the FR-001 failure the margin existed to prevent, and it is now live rather than theoretical.

**Probe-design note for the schematic phase.** Straight parallel conductors are worth more than coils here — not because they perform better, but because their cell constant is *calculable*, so the band can be sized from geometry instead of from one reading in one water. Lengthening the electrodes is the strong lever (4 mm → 15 mm cuts the cell constant ~3.8×); narrowing the gap is the weak one (logarithmic). The foam carrier is worth keeping — it floats, it is visible on camera, and a viewer can copy it without a PCB.

### 2026-08-05 — Component selection gets its acceptance limits, and two documents are found to disagree with the design they describe (Calculated)

Three working documents were produced, none of which decides anything on its own:

- `docs/03-hardware/component-selection-worksheet.xlsx` — every part the circuit needs, the distributor fields to fill in, and a running NFR-004 total that excludes the cells and consumables the requirement excludes.
- `docs/03-hardware/component-acceptance-limits.md` — **L-1 … L-9**, derived from the SIM-08g verification set rather than from the prose summaries of it.
- `docs/03-hardware/probe-measurement-protocol.md` — P-1 … P-5, written because the 2026-08-02 reading was lost to a missing notebook line rather than to a bad meter.

**The alarm chain reduces to one equation, and the reduction is checkable.**

    V_BAT,min = V_min(BZ1) + 0.200 V + V_F(D1) + V_CE(sat)(Q4)

With the modelled worst-case values (2.00 + 0.200 + 0.2105 + 0.0551) it returns **2.466 V**, which on the 0.1 V supply grid is the **2.5 V** corner SIM-08g reports over 360 runs. That agreement is the whole licence for what follows: a datasheet number can now be converted into a corner voltage without re-running LTspice.

**What the limits show that the simulation write-ups did not.** SIM-08 reported margins run by run. Read as limits, the same data separates into two groups that behave completely differently:

- **Three parameters share one budget of 34.4 mV** — Q4's V_CE(sat), D1's V_F and BZ1's minimum operating voltage. Not 34.4 mV each: 34.4 mV *between them*, because all three sit in the same series chain against the same BZ-06 margin. Any one of them may take more only if another takes less.
- **The other six have margins between 4× and 85×.** h_FE, leakage, the Darlington floor, buzzer current, standby.

This was invisible before because no document had ever added the three drops together and compared the sum to the requirement. Each was reported against its own model value, where each looked comfortable.

**One open point is demoted by this, which is worth as much as a closed one.** L-7 works out `dI_base/dV_floor = −1/Rb3 = −455 µA/V`, so Q4's base drive can fall from 379 µA to ~40 µA — the point where forced β reaches a realistic h_FE minimum — before saturation is at risk. **The Darlington floor could be 0.75 V above its modelled value without breaking anything.** Open point 5 has been carried since SIM-05 as "the floor is only a model figure", and after D-009 it was described as load-bearing. It is load-bearing only through L-2, gradually. Two datasheet numbers that could be wrong by 0.7 V do not need reading first.

### F-1 — the stated Rb3/Reb ratio rule excludes the values that were frozen

`system-architecture.md` (approved at G2) and `sim-08-results.md` finding 3 both state the false-alarm defence as **"Reb ≲ 5.4 kΩ and Reb ≳ 5·Rb3"**, with the architecture adding that the pair may not be re-valued independently at G3. The rule was derived in SIM-08c/08d as a *pre-run prediction*, and finding 3 immediately names the pair that satisfies it: Rb3 = 1 kΩ / Reb = 4.7 kΩ.

Open point 7 then moved Rb3 to **2.2 kΩ** and the rule was not restated. As written, `Reb ≳ 5·Rb3` now demands **Reb ≥ 11 kΩ** against a frozen value of **4.7 kΩ** — and SIM-08c/08d show 10 kΩ and 22 kΩ both produce false alarms. **The rule as written would reject the design it exists to protect.**

What is actually true: the prediction wanted the on-state drive to dominate the shunt by ~5×; the frozen pair delivers ~2.6× at the corner, and SIM-08g's 360 runs show zero dry-state buzzer current at every corner including 2.0 V. The rule is stale, not the values.

**Not corrected here**, because it edits a G2-approved document. Proposed replacement, for the owner: *"Rb3 = 2.2 kΩ with Reb = 4.7 kΩ, verified over 360 corner runs; Reb ≲ 5.4 kΩ is the off-state bound; the usable region is the SIM-08d plateau {Rb3 ≤ 2.2 kΩ} × {Reb 2.2…4.7 kΩ}, and substitutions stay inside it."* This matters at G3 and at any stock substitution — which is exactly when someone reads the rule and not the run.

### F-2 — a margin quoted without its operating point

Both `system-architecture.md` and `sim-08-results.md` give Reb "~5× headroom against the modelled value". From the SIM-08g data the figure is **85× inside NFR-001's operating range** (dry-state V_EB = 5.9 mV against a ~500 mV onset at 2.5 V) and **2.2× at 2.0 V**, below the corner. Neither is 5×, and the two differ by a factor of 38.

Which definition produces 5× could not be reconstructed; the likeliest source is the SIM-08b configuration (Reb = 47 kΩ, 93 µA off-current) that the design no longer uses. Reported rather than corrected. It matters because the number appears in a risk table as reassurance, and the true in-range figure is far better than the one written down — an understated margin drives the same bad decisions as an overstated one, just in the other direction.

**The pattern both findings share.** Neither is a design error. In both cases a *statement about* the design outlived the design: a rule kept its old constant after the value it referenced changed, and a margin kept its old operating point after the corner moved. The design was re-verified each time — 360 runs, twice — and the sentences describing it were not. That is a different failure from the six already collected below, and it is the one that survives to G3, because at a gate people read sentences.

### 2026-08-05 — Probe v2 geometry, and the discovery that the leak and the false alarm are the same equation (Calculated)

Full record: `docs/03-hardware/probe-v2-geometry.md`. A proposed geometry whose cell constant can be computed before it is built — which is the only property v1 lacks that matters.

**The use case had been modelled wrongly, and that is upstream of everything else.** The problem statement is a leak behind a washing machine or under a sink: water spreading across a floor. v1's probe was built for the other case — floating in a tray — and was characterised by dipping it. Flat electrodes in a shallow layer need a different model in two respects: the wires sit at an **insulating boundary**, so the current is confined to a half-space and every resistance **doubles** (method of images, a factor absent from the formula as usually quoted); and the wetted length is set by how far the water has spread, not by how deep the probe was pushed.

**The finding, and it closes off a design direction rather than opening one.** Below a crossover depth the geometry stops behaving like two cylinders in a medium and becomes sheet conduction through a layer: `R = d/(σ·h·L)`. **A condensation film obeys exactly that equation, and so does a shallow leak.** They are the same object at different thicknesses. No geometric feature separates them — a probe that detects a 5 µm leak film will alarm on a 5 µm condensation film, because electrically there is nothing to tell apart. **FR-002's false-alarm immunity is therefore not a geometry problem and cannot be solved as one**; it is a threshold problem, and geometry only decides where the layer-thickness boundary falls. That was worth finding before an afternoon went into electrode shapes.

**Three lengths were doing three jobs and had been treated as one.** L_min — the shortest bridged length that must trigger — sets *sensitivity*. L_total sets *coverage* and *film exposure*. Layer depth h decides which regime applies. Making the probe longer does not make it more sensitive to a small puddle; it makes it more likely to find one, and more likely to false-alarm on a film.

**Proposed: d = 3 mm, 1.0 mm stainless 316L rod, L_total = 40 mm, with a stated detection guarantee of L_min = 10 mm bridged.** K = 112 m⁻¹ at L_min, giving 22.4 kΩ at A-001's 50 µS/cm floor — **8.9× of budget against FR-001's 200 kΩ**, and 19.1× against the actual 428 kΩ trigger point. The film trigger threshold is 35 µm in soft water and 3.5 µm in typical tap water.

**What this does to D-003's ×10 margin: it itemises it.** The blanket factor becomes a wetting case stated as a specification (L_min), a polarisation factor that **P-1 measures this evening**, and an end-effect allowance for the fact that L_min/d = 3.3 sits inside the region where the two-dimensional formula understates R — non-conservatively, so it is carried explicitly rather than ignored. The remaining two share 8.9×.

**The evening's measurement now has a decision attached to it.** f_pol ≤ 3: build the recommendation. 3…6: raise L_min to 20 mm or drop to d = 2 mm, paying for it in film immunity. **Above 9: geometry cannot recover it, and the conclusion is that DC excitation itself is the problem** — AC probe excitation moves from a v2 idea into a v1 requirement, which is a G1/G2 question rather than a probe question. A large f_pol would not be a bad result; it would be the measurement that finally explains v1's 22× discrepancy.

**One construction note inverts the obvious priority.** K depends on the gap only through arccosh, so ±0.5 mm on a 3 mm gap costs ~10 %, while the bridged length enters linearly and is set by the water rather than the builder. Build effort belongs on keeping the electrodes straight, parallel and coplanar — not on hitting 3.00 mm.

### 2026-08-05 — The v2 probe is built and measured, and the photographs explain the number the measurement did not (Measured + Inspected)

The owner built the proposed geometry and measured it. Photographs: `media/photos/probe-v2-front.jpg`, `probe-v2-scale-length.jpg`, `probe-v2-scale-gap.jpg`.

**Geometry confirmed from the photographs, against the ruler in the frame:** gap **5.08 mm** (exactly two perfboard pitches — top wire, one row of holes, bottom wire), bridged length **≈ 20.7 mm**, board ≈ 24.6 mm wide, 0.6 mm wire. This is the geometry the prediction was made for, so the comparison is clean.

**Result: 59–79 kΩ in tap water, against a prediction of 1.8 kΩ — 33–44× high.** v1's discrepancy was 22×. The first reading of that is the one recorded above: the discrepancy survived a complete change of geometry, so it is not geometric.

**The photographs supply a second reading, and it is better.** The perfboard is glued to **the polystyrene carrier from v1 — which floats.** A floating probe does not sit *in* the water, it sits *at* the surface under whatever film wets the board. That is the thin-layer regime of `probe-v2-geometry.md` §3, not the deep-water regime the 1.8 kΩ was calculated for. Inverting `R = d/(σ·h·L)` at 500 µS/cm:

| measured | implied water layer |
| -------- | ------------------: |
| 59 kΩ | 86 µm |
| 79 kΩ | 64 µm |

**A 60–90 µm film is exactly what a meniscus leaves on a horizontal board**, and the 59→79 kΩ spread reads as the film thinning by ~20 µm between readings. The same explanation covers v1: its coils on the same floating carrier imply a film of ~170 µm. **One mechanism, two probes, no exotic electrochemistry** — and it predicts that both probes were measured at the surface rather than in the water.

**If that is right, nothing was ever wrong with the probe, the water, the wire or the model** — only with the assumption that putting a probe on water immerses it. The instrument was fine; the boundary condition was not.

**Two secondary observations from the photographs, neither load-bearing but both worth recording.** The wires are unambiguously **silver, not copper** — tinned copper, so the metal in contact with water is tin, not copper (which is better for corrosion, and means the electrolysis discussion applies to tin). And there is **glossy residue** on the board between and below the electrodes, consistent with flux and/or hot-melt glue; rosin is hydrophobic and would locally prevent wetting.

**P-7 was added to the measurement protocol and put ahead of everything else:** push the probe under and read R against depth. **The test is the plateau** — below h\* = 2.82 mm the resistance must stop falling and hold near 1.8 kΩ however much deeper it goes. Polarisation, flux, tin oxide and soft water cannot produce that flattening, because none of them depends on depth. Five minutes decides it.

**The methodological point, which is the fourth pattern.** The measurement was correct, the model was correct, and the number was still wrong — because the *setup* violated an assumption neither of them stated. The geometry document does state it (§3, "valid for h ≳ d"), and it was still not checked against the physical arrangement, because the arrangement was inherited from v1 rather than chosen. **An assumption written into a model is not the same as an assumption checked against the bench.**

### 2026-08-05 — The dwell rule and two controls are added to P-7 (procedure, not result)

Before P-7 was run, three things were written into `probe-measurement-protocol.md` that the procedure had not stated:

**The dwell rule: 10 s at every step, and the same 10 s.** P-7 is a comparison *between depths*, so drift common to all steps cancels. Waiting "until it looks settled" waits a different time at each depth and mixes the time axis into the depth axis — the one error that can fake a plateau or hide one. Two clocks run and only one is short: wetting and trapped air settle in seconds; polarisation takes tens of seconds to minutes and its time constant is unknown until P-1 runs. A longer wait does not give a truer number, it gives a more polarised one. The sweep also goes monotonically deeper without lifting, so polarisation accumulates in one direction only — pushing R *up*, against the falling trend the test looks for. **A plateau found under that bias is stronger evidence, not weaker.**

**C-1, drift at constant depth**, isolates the time clock from the depth clock at the deepest point, and yields a first `f_pol` estimate for free. **C-2, reversibility**, lifts back to floating and pushes under again: if both readings return, the effect is depth-driven and the sweep is trustworthy; if not, something changed *during* the sweep and it has to be repeated.

**And a caveat on the plateau's value, which was nearly a wrong conclusion waiting to happen.** The 1.8 kΩ prediction assumes 500 µS/cm — A-001's *upper* end, never measured for this tap. At A-001's lower end, 50 µS/cm, the same geometry predicts **18 kΩ**. So a plateau anywhere in 1.8…18 kΩ is fully explained by soft water with no interface resistance at all. The outcome table had read a high plateau as "part film, part interface"; that inference does not hold until P-3 or P-6 pins σ. **The existence of the plateau tests the geometry; only its value needs the conductivity.**

Two documentation defects of the third-pattern kind were fixed at the same time: the title still said "(P-1 … P-5)" and the unblock table still listed five tests, both written before P-6 and P-7 existed.

### 2026-08-07 — P-7 is attempted and the wrong electrodes are in the water (Inspected + Measured)

A 15:47 session was recorded: `media/video/2026-08-07-p7-attempt-floating-foam.mp4` (git-ignored; local only). Analysed frame by frame.

**The finding, and it is about the setup rather than the water: the v2 probe was never connected.** The two electrodes in the water were **the multimeter's own mini-grabber hooks**, tips resting on the wet polystyrene block. This is unambiguous in the lifted-out footage at 930 s — two bare silver hook tips on the foam, nothing else conductive near the water. A bare perfboard is laid on the foam at ~740 s and removed within ten seconds; it carries no wires and is not in circuit.

**So the geometry is undefined.** Tip separation was never measured, the wetted metal is a hook tip of unknown immersion, and the conduction path is whatever film wets the foam between the two. **No cell constant and no conductivity can be extracted from any of these readings**, and the plateau criterion — P-7's entire purpose — cannot be evaluated. **P-7 remains unrun and open point 3 is not advanced.**

Meter: Voltcraft ME-32, autorange, kΩ. Four phases:

| phase | t | R | what is happening |
| ----- | - | - | ----------------- |
| A | 0…50 s | OL | dry, setup |
| B | 55…750 s | 180.7 → 78.3 kΩ | floating on the foam, undisturbed |
| C | 755…850 s | 13.1…35.2 kΩ, unstable | foam pressed under with the steel ruler, by hand |
| D | 855…947 s | 33.45 → ~213 → OL | lifted out, drying |

**What phase C is worth, despite everything.** Pressing the probe under drops R from ~78 kΩ to 13…15 kΩ — about **5×** — which is the direction `probe-v2-geometry.md` §3 predicts and the first bench evidence for the film hypothesis at all. It never plateaus, and it could not have: the ruler was hand-held, depth was neither fixed nor measured, and the readings bounce 15.4 → 25.8 → 35.2 → 15.7 with press force. **The right experiment on the wrong electrodes.**

**Phase B is the more interesting result, because the drift runs the wrong way.** 180.7 kΩ at 60 s falls smoothly to 78.3 kΩ at 720 s — a factor of **2.3 down**, asymptoting near 78 kΩ. Electrode polarisation *raises* apparent resistance. The dominant slow process here is therefore **wetting** — water creeping across the foam and the tips — not double-layer growth. Stated as P-1's ratio, `f_pol = R_settled/R_initial = 0.43`, against a §9 budget factor defined as ≥ 1.

**This does not change the budget**, and the temptation to make it do so is the point: phase B is film-on-foam behaviour, not v2-probe electrode behaviour. What it does establish is that **the sign of the drift is not safe to assume**. P-1's tables should have room for a falling reading, and its "R rises by more than ~2×" row is not the only interesting outcome.

**One inference was started and abandoned, and it is recorded because the abandonment is the useful part.** Inverting the 13…15 kΩ floor through the deep-water model gives σ ≈ 60 µS/cm — a clean, plausible, citable-looking number, and meaningless, because that model assumes the v2 geometry and the v2 geometry was not in the water. The arithmetic works on any two numbers you hand it. **A calculation cannot detect that its input came from the wrong object.**

**The fifth pattern, and it is the fourth one moved one step earlier.** 2026-08-05 ended with *an assumption written into a model is not the same as an assumption checked against the bench* — the probe was measured at the surface because the arrangement was inherited rather than chosen. Two days later the protocol had been rewritten specifically to prevent that, with a dwell rule, two controls and a caveat on the plateau value — and **the session still ran on inherited hardware**, because the foam and the clips were what was already on the table from the previous session. The document was fixed; the bench was not. **A procedure only controls the variables it names, and P-7 never says which object to connect** — it says "the probe", and takes for granted that this is obvious.

**What P-7 needs on the next attempt:** the v2 probe actually connected; the board cut off the polystyrene, which is the whole reason the geometry is wrong and which P-7 step 3 already lists as the cleanest option; and the depth held by a weight or a clamp rather than by hand, since the test *is* depth held constant while the meter is read.

**Keep the recording.** The push-down moment — resistance falling 5× as a probe goes under — is the shot the 2026-08-05 entry called the best piece of video in the project. It is real footage of a real effect, and the wrong electrodes do not spoil the picture.

### 2026-08-08 — Probe v3 is built, and it buys coverage with film immunity (Inspected + Calculated)

A new probe was built and photographed (`media/photos/probe-v3-*.jpg`): two hairpin electrodes side by side on a perfboard spine, replacing v2's two straight wires on a board. Model and numbers in `probe-v3-geometry.md`.

**Four parameters were undecidable from the photographs and were answered by the owner**, because the five images are oblique views of a 3D object and disagree with each other about the electrode separation — one shows the wires nearly coincident, another ~20 mm apart, a third ~10–13 mm. Deployment stays **flat on the floor** (the v2 use case is unchanged; the vertical position in the photos is the P-7 sweep, not the service position); topology is **two hairpins side by side, A-A ‖ B-B**, so there is one conducting gap; the gap is **5.08 mm**, unchanged; wetted developed length is **≈ 70 mm per electrode**.

**Because `d` and `a` did not move, most of the v2 model carries over untouched — including the crossover, `h*` = 2.82 mm.** The P-7 depth rows did not need rescaling, which is a small piece of luck and worth noticing: the sweep was designed against a quantity that turned out to be independent of the change.

**What did move is `L`, and it moved on the axis that was already fine.**

| axis | v2 → v3 | verdict |
| ---- | ------- | ------- |
| Sensitivity (`L_min`) | unchanged — 5.6× budget at 10 mm bridged | never was the binding constraint |
| Coverage (`L_total`) | ≈ 20 → ≈ 34 mm per leg | **bought**, a real gain |
| Film immunity | 11.9 µm → **7.0 µm** | **paid**, 1.7× worse |

`probe-v2-geometry.md` §4 wrote this down in advance: *L_total ↑ improves coverage linearly and hurts film immunity linearly, with no effect on sensitivity at all.* v3 walked into the documented trade rather than around it. **Neither side of it is wrong** — coverage is worth having, and the probe now meets a spreading puddle sooner. What matters is that it becomes a decision with numbers on both sides instead of a side effect of building something bigger. **Open point 13 gets 1.7× harder**, and it was already the item with no simulation behind it.

**A new kind of uncertainty appears with this topology, and it is not the sort that more careful measurement fixes.** Four conductors are now in the water, and the two-cylinder formula counts only the facing pair. The outer legs carry current across a wider gap; summed naively they would raise conductance by 2.82×, and the true figure needs a 4-conductor capacitance-matrix solve. So the prediction is a **bracket, 0.52…1.47 kΩ at 500 µS/cm**, not a number.

**That bracket was not worth closing, and the reason is the interesting part.** P-7's verdict is whether R *stops falling* with depth — a statement about the shape of a curve, not its height. A plateau is a plateau wherever it sits. This is the same argument the 2026-08-05 caveat already made about the unmeasured conductivity, and **v3 supplies a second, independent instance of it**: first the height was unknown because σ was unmeasured, now also because the electrode arrangement is not analytically solvable. Two unrelated unknowns, both landing on the value and neither on the verdict. **A test built to read a shape survives things that would destroy a test built to read a number** — which is worth saying out loud, because the instinct on seeing a factor-2.8 bracket is to go and close it.

Combined with σ, the legitimate plateau band is now **0.5…15 kΩ**. P-7's outcome table has been rewritten around that band, and a fourth row added for the case the old table had no entry for: R still falling past 20 mm, meaning the probe is not actually under or air is trapped along the wires.

**The protocol was retargeted rather than rewritten.** The dwell rule, C-1 and C-2 are unchanged — they were written about the *method*, not the probe, and they survived the hardware change without an edit. Three things did change: the procedure now says *hold it down with a weight, not by hand* (hand pressure is what made 2026-08-07's readings bounce between 13 and 35 kΩ); a new step 2 says *check the clips are clear of the water*, because with the probe finally connected a dipped grabber hook is no longer the only path but a **parallel** one, which reads low and still looks plausible; and the recording sheet gained a geometry block, because `L_face ≈ 24.5 mm` is still a photo estimate and it enters K linearly.

### 2026-08-08 — v3 dimensions supplied, and the orientation turns out to be the test (Calculated)

The owner supplied the built dimensions: gap ≈ 5 mm, U width 20 mm, leg length 30 mm, wire 0.6 mm. The gap is taken as **5.08 mm** because the legs sit in perfboard holes and the value is grid-locked to 2 × 2.54 mm; using 5.00 instead changes `arccosh` by 0.6 %.

**The numbers barely moved, and one of them moved for a reason worth recording.** `K` went from the photo-estimate 73.4 m⁻¹ to **60.0 m⁻¹** — not because the estimate was bad, but because the *right length* changed. The earlier figure used `L_face ≈ 24.5 mm`, derived from "≈ 70 mm wetted developed length", which was answered under a **vertical-dip** framing. With the probe flat and fully covered, the facing legs are wetted over their whole 30 mm. Both answers were correct about different quantities; the orientation decided which one the formula wants.

**And that is the finding: for this shape, orientation is not a mounting detail, it is the test.**

- **Flat**, the wetted facing length is fixed at 30 mm the moment water covers the wire. Deeper water changes nothing, so below `h*` the resistance flattens — the signature P-7 exists to find.
- **Vertical**, as the probe is held in `probe-v3-vertical-holding-position.jpg`, pushing deeper wets *more leg*. `L` grows, `K` falls as 1/L, and **R keeps falling for as long as there is dry wire left. There is no plateau to find.**

A vertical run would have produced a smoothly falling curve with no flattening — which the outcome table reads as *"not the deep-water regime at all"*. **The test would have reported a model failure, and the model would have been fine.** Neither the dwell rule, nor the two controls, nor the banded outcome table would have caught it, because all three were written about *how* to read the meter and none about *how the probe sits*. This is the fifth pattern again — a procedure only controls the variables it names — arriving a second time within four days, and caught in the documents rather than at the bench only because the dimensions were written down before the run.

Resulting figures, all substituted into the v2 model rather than re-derived: `h*` = 2.82 mm unchanged (it depends only on `d` and `a`); plateau **1.20 kΩ** at 500 µS/cm and 12.0 kΩ at the soft-water floor; outer-leg bracket 2.84×, so the legitimate band is **0.4 … 12 kΩ**; film trigger **7.9 µm** against v2-as-built's 11.9 µm, so the coverage-for-immunity trade is **1.5×**, not the 1.7× estimated from photographs. Sensitivity is unchanged row for row, as it must be — it depends on `d`, `a` and the *specification* `L_min`, none of which the rebuild touched.

### 2026-08-08 — P-7 attempted a second time: the water was there and the probe was not (Inspected + Measured)

Second attempt at P-7, recorded as `media/video/2026-08-08-p7-attempt-round-bowl.mp4` (14 min 02 s, git-ignored). The v3 probe, lying flat in a round bowl of tap water, Voltcraft ME-32 on autorange. Seven sweep readings, a five-point C-1 series and one C-2 point were entered into `p7-immersion-sweep-worksheet.xlsx`.

**The transcription is faithful — that was checked frame by frame and it matters.** 150 ↔ 151.2 kΩ at t = 20 s, 70 ↔ 70.0 kΩ at t = 240 s, and the C-1 series 21 / 21 / 22 / 23.1 / 23.83 ↔ the video's smooth 21.93 → 23.94 kΩ across 320…680 s. Nothing was mis-copied. **The numbers are right; what they measure is not what the sheet says.**

**The finding: there was water in the bowl, and the electrodes were never in it.** The bowl is round, so the pool collects in the middle; the flat probe slid onto the side slope and sat **above the waterline**. The frames at 110, 120, 140 and 160 s show it there, and the meter reads **OL on the MΩ range at each of those moments**. A probe touching water cannot read OL. That single fact carries the verdict and is independent of anything the picture is or is not clear about.

| t | reading | what it is |
| - | ------- | ---------- |
| 0…170 s | OL / 24…376 kΩ, flickering | hands in the bowl; intermittent contact as the probe is placed |
| 180…300 s | 26.8 → 22.1 kΩ | a damp film on the board at the water's edge |
| 320…680 s | 21.93 → 23.94 kΩ, smooth | six undisturbed minutes; **polarisation on a film, rising 9 %** |
| 700…770 s | ~27.9 kΩ | probe lifted out of the bowl |
| 780…840 s | 1.02 / 8.75 / 10.39 / 8.93 kΩ | **the owner's hand.** Skin across the electrodes |

**The hazard in the last row is the one worth remembering.** 1.02 kΩ sits almost exactly on v3's predicted 1.2 kΩ plateau, and skin resistance lands in 1…10 kΩ — the *same band* the pass criterion occupies. Had those four numbers been entered as rows 5–7, the worksheet would have printed **PLATEAU CONFIRMED** and the project would have carried a false pass into D-003. **The verdict logic cannot distinguish a plateau from a steady grip**, and no amount of arithmetic in the sheet could have caught it; only the video did.

**Why it happened, and this one is mine.** When the worksheet was stripped down on request, the requirement for a **flat-bottomed, straight-sided container** was removed. The reasoning recorded at the time was that it only existed to make the grams-to-depth conversion valid, and the conversion had just been made optional. That reasoning was complete as written and wrong in fact: the requirement had a **second function nobody had written down** — in a curved vessel the pool and a flat probe end up in different places. The owner followed the simplified instructions correctly and the instructions omitted the one line that would have saved the session.

**The sixth pattern, and it is about documents rather than circuits: a requirement is only as safely removable as its written justification is complete.** Pattern three was a *sentence* outliving the number it described. This is its inverse — a **rationale** that was never complete to begin with, so the requirement looked redundant the moment its stated reason lapsed. The tell is identical in both directions: prose that is checked against the thing it describes only when someone happens to look. `probe-measurement-protocol.md` now carries the requirement back with both reasons attached, plus a ten-second check that would have caught this independently: **watch the reading as the water arrives — it must drop.** If it stays at OL, the electrodes are not in the water.

**What is worth keeping, and it is not nothing.** The 320…680 s window is a clean six-minute series on an undisturbed film, **rising 9 %**. Polarisation raises resistance; wetting lowers it. On 2026-08-07 the equivalent series **fell 2.3×** as a film spread across a floating board. Two sessions, two films, opposite signs — which is real evidence about the sign and size of `f_pol` in the two regimes, and it belongs to P-1 rather than P-7. Neither session measured depth; both measured film dynamics, by accident, and the accident is informative.

**P-7 remains unrun after two attempts.** Open point 3, the A-002/D-003 reconciliation, and G3 behind it, are exactly where they were on 2026-08-05.

### 2026-08-09 — The three stale sentences are corrected, and G3's documentation blocker closes (Inspected)

Open points 10, 11 and 12 applied. All three are the *third pattern* — a sentence that outlived the number it was written about — and none of them changes a component, a value or a simulation result. What changes is that the documents now describe the design that exists.

**Open point 10 (F-1) — the ratio rule.** `system-architecture.md` §Main Risks and `sim-08-results.md` finding 3 both stated the false-alarm defence as `Reb ≲ 5.4 kΩ and Reb ≳ 5·Rb3`. Replaced in both with the region the design actually occupies: **the usable region is the SIM-08d plateau {Rb3 ≤ 2.2 kΩ} × {Reb 2.2…4.7 kΩ}, the frozen pair is Rb3 = 2.2 kΩ / Reb = 4.7 kΩ verified over 360 corner runs, and a substitution must stay inside that region.** `Reb ≲ 5.4 kΩ` survives unchanged — it was always the off-state bound and it was never the stale half.

**The pre-run prediction is not deleted, and that is deliberate.** `sim-08-results.md` §SIM-08c still carries `Reb ≳ 5·Rb3` exactly as it was written, now marked as the prediction it was, with a pointer forward. A prediction that a later run overtakes is evidence about how the reasoning went, and this project keeps that on purpose (LR-004). What it may not do is sit in a risk table wearing the grammar of a constraint.

**Open point 11 (F-2) — the margin without an operating point.** Both documents said Reb has "~5× headroom against the model". Recomputed from `sim-08-verify-2k2.csv` rather than from either prose summary: worst dry-state V_EB is **5.871 mV** across the 180 runs at V_BAT ≥ 2.5 V and **231.99 mV** at 2.0 V, against a ~500 mV turn-on onset — **85× inside NFR-001's range, 2.2× below it.** Both figures now appear with their corner attached. The same query confirms the dry-state buzzer current is 6.0 × 10⁻¹² A at its worst over all 360 runs, i.e. zero to the model's resolution.

**Where the 5× came from could not be reconstructed, and the more useful question turned out to be why it was believable.** It sits between the two true figures, which is exactly what a number with no operating point does: it reads as reassuring at either end and is wrong at both. The in-range margin is 17× *better* than the document claimed. An understated margin invites the same bad decision as an overstated one — here, spending design effort defending something that already has 85×.

**Open point 12 — IF-001's wet range.** `≈ 0.3 kΩ … ∞` came from A-002, which has been superseded on geometry since 2026-08-04. Restated as **≈ 0.08 kΩ … ∞**, with both ends of the built probe's bracket named: 215 Ω fully covered at the TrinkwV cap counting the facing pair only, ≈ 76 Ω at the pessimistic end of `probe-v3-geometry.md` §4. **No design consequence** — Rpart = 180 kΩ dominates the sense path either way (≈ 15.6 µA both ways; the difference is 0.12 % of the divider). That is the entire reason this was a documentation item and not a re-simulation.

**Three occurrences turned up that the findings had not named, and one of them matters.** A grep after the edits found the stale ratio rule in a *third* document — the SIM-08 summary row of `simulation-plan.md` — which F-1 had missed because it was written from the two documents the rule was quoted in, not from a search. It is corrected with the same wording. The other two are the same class and harmless: the Building Blocks row of `system-architecture.md` carried the ≈ 0.3 kΩ figure one table above IF-001, and `component-acceptance-limits.md` §F-1/F-2 and `probe-v2-geometry.md` §10 both recorded the defects as *not applied*, which is now false. All four are updated. **The lesson is small and repeatable: a finding written from the documents you happened to read has no idea how many copies exist. Grep for the string, not for the document.**

**One occurrence is deliberately left alone.** `simulation-plan.md` MA-003 still models the probe path as 0.3 kΩ … ∞. That is not a stale statement about the design — it is an accurate statement about what the netlists did, and rewriting it would misreport the simulations. It carries its own provisional flag already.

**Open point 19 — applied the same day, on the owner's instruction.** `requirements.md` §Derived sizing derived the wet floor (≈ 360 Ω, hence ~0.3 kΩ) from A-002's assumed 1 cm² wetted area. It is the *source* of the IF-001 number corrected above, and it was the last place where the superseded geometry still produced a live number. Re-derived from the built probe: **215 Ω** at the TrinkwV cap counting the facing pair, ≈ **76 Ω** with the outer-leg bracket → **~0.08 kΩ**. Recorded in §Post-G1 Changes as the third post-approval change to this document, and **G1 is not reopened by it** — no requirement is stated in terms of the number, no simulation reads it as a constraint, and Rpart = 180 kΩ swamps the difference.

**The detection side of the same assumption was deliberately not touched, and the distinction is the useful part.** The 20 kΩ worst case and the ×10 margin behind FR-001's 200 kΩ rest on A-002 exactly as the wet floor did, and both are *Calculated* from the same model that P-7 has yet to confirm. So the two numbers are equally well known. What separates them is what rests on them: the wet floor is a stated bound nothing reads, the trigger threshold is a Must-level requirement everything reads. **The wet floor could move today only because nothing depends on it; the trigger threshold cannot, because everything does.** Correcting both would have looked tidier and would have quietly pre-empted D-003 — the reconciliation P-7 exists to enable.

**And the correction immediately produced two more of its own kind**, inside the hour: `system-architecture.md` IF-001 and its Building Blocks row had just been written to say "the ≈ 0.3 kΩ figure in requirements follows from A-002" — true when written, false as soon as requirements was updated. Both now cite the re-derived figure, and the Building Blocks row states plainly that the *detection* maximum is the part still waiting. **A cross-reference to a number is itself a sentence that can outlive it**, which is the third pattern one level up: it is not only values that go stale, but the pointers to them. Fixing a stale reference is what created the next one.

**What this does and does not unblock.** G3's blocker (b) is closed. Blocker (a) — the A-002/D-003 reconciliation — is untouched and still needs P-7, which remains unrun after two attempts. The gate is now waiting on one thing instead of two, and that thing is five minutes at a sink.

### 2026-08-09 — Component selection starts: the buzzer's two limits close, and the datasheet says three things the project did not (Inspected)

First entries in `docs/03-hardware/component-selection-results.md`. The AI-3035-TWT-3V-R datasheet was already in the repo, so this cost nothing but reading it properly — **Revision F, 2024-07-23**, five pages, where the 2026-08-03 screen had worked from pages 1–2.

**L-4 passes, and it is the number the whole design rests on.** "Operating Voltage Range 2 ~ 5 VDC" (p. 1) against a hard limit of ≤ 2.034 V: **34 mV spare**, the 2.5 V corner holds, and BZ-04's "confirm on the datasheet page, not from the search listing" is now satisfied against a named revision. **L-8 passes too, and in the stronger form**: 9 mA is a *maximum* at rated voltage, so even a part drawing all of it, plus the 0.743 mA of non-buzzer branches, is 9.74 mA — **32 % of NFR-003**. That verdict needs no operating-point argument and no graph reading, which is why it is worth stating that way.

**Finding 1 — there is no specified maximum at the operating point, and it lands on L-2 rather than on L-8.** The 9 mA is specified at 3 VDC only; every other current figure comes from a curve captioned *Typical*. At the corner the typical part draws ≈ 3.05 mA (graph read) against MA-002's modelled 3.238 mA, so **MA-002 is a good model of the typical part** — but the max-to-typical ratio at the one voltage where both exist is ≈ 2.3×, which would put the worst part near **7 mA at the corner**. Whether that ratio scales down with voltage is not answerable from the sheet.

The consequence is not the one it looks like. NFR-003 is untouchable here. What moves is **Q4's V_CE(sat), which L-2 specifies at I_C = 3.2 mA and which rises with collector current** — the 34.4 mV budget. **This is the same coupling that rejected the GMD0955YB on 2026-08-03**, when the finding was that a buzzer's current sets its driver's saturation drop and the two criteria are therefore not independent. It was recorded then as a lesson about *rejecting* a part; it turns out to apply just as much to the part that was *selected*. **L-2 must now be read at up to ~7 mA, not only at 3.2 mA.** Also arithmetic: stuck-wet endurance at 9.74 mA is ≈ 9.4 days, not the ≈ 17 quoted from the model — the ≈ 17 is the typical part and should not be quoted bare.

**Finding 2 — NFR-007's low-corner concession can be partly discharged, by inspection, for free.** The architecture records loudness at 2.5 V as *unquantified*. True of measurement; too pessimistic as a statement of what is known, because p. 2 plots SPL against supply voltage down to 2 V. The drop from rated to corner is ≈ **3 dB**, so a part meeting its own 100 dBA minimum delivers ≈ 97 dB there — ≈ **17 dB above the requirement**, which also settles that no SPL meter needs buying for this project.

**The reason that is quoted as a difference and not as a level is itself the point.** The graph's axis says **dB/30cm** while the specifications table and the test fixture both say **10 cm** — a contradiction inside one document, and 30 cm sits ~9.5 dB below 10 cm. The curve reads ≈ 100 dB at 3 V, matching the 10 cm spec, so the axis label is the likely error. **A difference between two points on one curve does not depend on which distance the axis means; a level read off it does.** Choosing the form of the answer that is immune to the defect is cheaper than resolving the defect, and it is the same move `probe-v3-geometry.md` §4 made when it read the shape of the P-7 curve instead of its height.

**Finding 3 — the passive/active tell table gets its first false positive.** The p. 1 measurement fixture shows a **function generator** feeding an input, which is exactly the *passive* tell built on 2026-08-03 from seven candidates. The part is unambiguously active on every other signal — `AI-` prefix, VDC rating, continuous tone, "Power Source Voltage" axis, no impedance spec — so this is almost certainly one fixture drawing reused across PUI's `AI-` and `AT-` lines.

**The failure mode is worth naming because it predicts where the next one will be.** Four of the five tells are *specifications*, which a manufacturer states about a part; this one is an *illustration*, which a manufacturer draws once and reuses across a family. **Specifications are per-part, artwork is per-template**, and a tell drawn from artwork inherits that. The tell that actually decided this part — the `AI-`/`AT-` prefix — is also the only one that costs no reading at all.

**Three build facts that were assumptions until now** (p. 3): Ø30 × 20.1 mm and 15 mm pin pitch confirm BZ-13 and BZ-14, and the pins are Ø0.8 mm, so they pass through 1.0 mm perfboard holes and the *pitch* is the entire problem — 15 mm → 15.24 mm is 6 × 2.54, i.e. 0.12 mm of splay per pin. And the part is **polarised with only the "+" pin marked** (Rev D removed the negative mark), so on the high-side topology "+" goes to Q4's collector. A reversed active indicator is silent, which would read at bring-up as a dead circuit rather than a wrong orientation.

**Three stale strings were also found inside `component-selection-worksheet.xlsx`** — the document that exists to be read at the distributor, which is precisely where F-1 predicted the stale ratio rule would do harm. `Datasheet checks` D34 and `How to use` C26 both carried `Reb ≳ 5·Rb3`; `Datasheet checks` E14 still called the Darlington floor "now load-bearing", which L-7 demoted on 2026-08-05. All three corrected in place. **The 2026-08-09 grep that caught the markdown copies could not see these, because a spreadsheet is a zip archive and `grep` does not open it.** Fourth instance of the third pattern in one day, and the first that needed a different tool to find at all.

**What is not done.** BZ-12 — the unit price, the one hard criterion in `buzzer-selection-spec.md` §2 left open when D-010 was taken — is still unchecked, as are stock and lead time, and every other part in the BOM. No price has been entered for any line, so the NFR-004 roll-up has not started.

### 2026-08-09 — Digi-Key set as the reference; four limits close, three turn out to be unclosable, and NFR-004 fails (Inspected)

Owner set **Digi-Key** as the BOM reference distributor. Datasheets for Q4 and D1 are now in the repo (`2N3906-fairchild.pdf`, `1N5817-vishay-88525.pdf`) so the citations resolve without a network. Full record: `component-selection-results.md`.

**Four limits closed by inspection, all comfortably.** L-4 (buzzer V_min 2.0 V, 34 mV spare) and L-8 (9 mA max = 32 % of NFR-003) earlier today; now **L-5** — the 2N3906's h_FE is 80 minimum at 1 mA against a required 7, **≥ 11×** — and **L-6**, I_CEX ≤ 50 nA at 25 °C, about **0.13 % of the 106 µA limit** even doubled to 40 °C. Both confirm what the limits predicted in advance. Two incidental closures came free: **V_EBO = 5.0 V** against the 3 V a reversed battery applies, so D-007's fault case cannot break down Q4's junction; and D-007's "the circuit then sees only diode reverse leakage" finally has numbers — **≈ 4 µA typical** at the real 15 %-of-rated condition (Fig. 4), against a **specified 1.0 mA** bound that is quoted at the full 20 V. Neither is dangerous, and they answer different questions, so both are recorded.

**And then the three that matter cannot be closed at all.**

| Part | Design point | Lowest specified maximum | Current ratio | Over its limit by |
| ---- | -----------: | ------------------------ | ------------: | ----------------: |
| Q4 — 2N3906 V_CE(sat) | 3.2 mA | 250 mV @ 10 mA | 3.1× | 2.8× |
| D1 — 1N5817 V_F | 3.6 mA | 450 mV @ 1.0 A | **278×** | 1.8× |

**L-2 was half-anticipated and L-3 was not.** L-2's own text predicted the 250 mV problem and prescribed the fix: read the V_CE(sat)-vs-I_C curve. The curve exists, spans 1–200 mA, and covers the design point — **but it sits under "Typical Characteristics", and a typical cannot discharge an acceptance limit**, which is a statement about the worst part that may arrive. L-3 is worse: Fig. 3's current axis **starts at 10 mA and the operating point is 3.6 mA**, so the curve does not reach it at all. Its lowest plotted point reads ≈ 0.20 V at 10 mA, consistent with MA-005's modelled 210.5 mV — *consistent with, not confirming*, and quoted that way.

**The pattern, and it is the result worth keeping (LR-004).** Every part in the 34.4 mV budget specifies its maxima only at currents this design never uses. The reason is structural rather than accidental: **guaranteed numbers live at the top of a part's range**, where drops are large and a maximum is cheap to promise, while the typical curves reach part of the way down and stop. This design runs two to three orders of magnitude lower — 3.2 mA in a 200 mA transistor, 3.6 mA in a 1 A rectifier. **Nobody specifies a 1 A Schottky at 3.6 mA, except that the part was chosen precisely for its low drop, which is the property that goes unspecified at its own operating point.** The selection criterion and the specification coverage point in opposite directions.

**L-4 is the exception, and why is instructive:** a minimum operating voltage is a *stated row*; a saturation voltage and a forward drop are *curves*. The limits that closed are rows; the limits that did not are curves.

**What this costs, stated without softening: D-009's headline claim — NFR-001's lower corner is 2.5 V — is Simulated, and component selection cannot raise it to Inspected.** The corner becomes a bring-up measurement: three voltages at one operating point with a meter the project already owns. That measurement was always on the list. What changed is that it is now the *only* route to the number, not a confirmation of a datasheet argument. **The design is verifiable exactly where it has margin (4×…85×) and unverifiable exactly where it is tight (34.4 mV)** — the opposite of convenient, and a real finding rather than a gap in the work.

**NFR-004 fails, and one line does it.** Digi-Key, checked today: the AI-3035-TWT-3V-R is **$4.29 at quantity 1** ($3.278 at 10, $2.9584 at 25; 5,117 in stock; 25-week factory lead time). **That single part exceeds the entire < €3 budget**, and the conclusion needs no exchange rate — $4.29 stays above €3.00 unless EUR/USD passes 1.43. With the four active lines priced (buzzer, 4 × 2N3904BU at $0.28, 2N3906BU at $0.27, 1N5817-T at $0.22) the running total is **$5.90**, with the eight resistors, Csense, holder, terminal block and perfboard still unpriced. It can only rise.

**BZ-12 was the one hard criterion left open when D-010 was taken, and it is the one that fails.** The 2026-08-04 entry recorded the price as "unchecked against NFR-004" and moved on, because the part had just rescued the 2.5 V corner. Five days later it is the only criterion the part misses — a reminder that the criterion deferred because everything else passed is the one worth checking first.

**The requirement's own ambiguity is part of this, and it is not an excuse.** NFR-004 names a number and **neither a quantity nor a source**. Digi-Key at quantity 1 is close to the most expensive way to buy these parts. As written the requirement was never testable, and today is the first time anything tried to test it. **Recorded as an owner decision** — amend NFR-004 with a stated reference, keep €3 and reopen the buzzer (which reopens D-010 and probably the corner), price the same BOM at a hobby distributor, or accept and record the overrun.

**D-011, decided the same day.** The owner chose to amend NFR-004 and give it a reference rather than reopen the buzzer. Full BOM at Digi-Key quantity 1: **$12.81** — 4.3× the old €3. New requirement: **"< $15.00 at a stated reference source"**, the reference being Digi-Key, quantity 1, single prototype, USD list price on the date of the check, components + perfboard, excluding cells, wire and solder. **Met, with $2.19 spare.**

**The reference is the substantive change, not the number, and the reason is worth keeping.** Every other NFR in the document names the condition it is measured at — NFR-003 says "worst case 3.3 V", NFR-007 names its distance and its rating point. NFR-004 was the only cost requirement and the only one that named no condition at all, so it was **not a requirement in the sense the others are**: it could not be passed or failed, only estimated against. Setting the number to $15 without fixing that would have produced the same defect one order of magnitude up. **A number without its measurement condition is not a specification** — which is the same lesson F-2 taught this morning about a margin quoted without its operating point, arriving from the requirements side instead of the verification side.

**The honesty cost is stated in the requirement itself:** quantity 1 at a broadline distributor is close to the most expensive way to buy these parts, and the priced lines fall 20–73 % at quantity 10. $15.00 is a verifiable ceiling, not what the circuit is worth, and it must not be quoted as "this project costs $15" without its condition.

**What pricing the BOM revealed that no requirement asked for.** The buzzer ($4.29) and the perfboard ($3.49) are **61 % of the cost, and each alone exceeds the old €3 budget**. The eight resistors — the focus topic of the whole episode (LR-003) — are **$0.80, about 6 %**. **The parts this project is about are nearly free; the money is in the transducer and the substrate.** That inversion is a better on-camera beat than the total, and it was invisible until someone added the lines up.

**One more listing-versus-datasheet divergence, which is BZ-04's point made again.** Digi-Key gives the buzzer's operating temperature as −20…+80 °C; the datasheet says −30…+70 °C. They disagree in both directions and the datasheet wins; both cover A-004 comfortably. The listing does, however, **independently confirm "100 dB @ 3 V, 10 cm"** — which supports this morning's reading that the p. 2 graph's "dB/30cm" axis label is the error rather than the specification.

### 2026-08-09 — P-7 attempted a third time: the probe never touched water, and the dry board is not open circuit (Inspected + Measured)

Two recordings, both analysed frame by frame: `media/video/2026-08-09-p7-setup-flat-in-dry-bowl.mp4` (42 s) and `media/video/2026-08-09-p7-attempt-vertical-dry-bowl.mp4` (8 min 06 s). Both git-ignored, local only.

**P-7 was not run, and this time not one of the three conditions in open point 16 was met.**

| P-7 requires | This session |
| ------------ | ------------ |
| Probe **immersed**, water added monotonically | **The bowl is dry for all 8 minutes.** Frames at 150, 250, 350, 445 and 484 s show bare dry ceramic — no water, no meniscus |
| Probe **flat** | **Vertical.** Taped to the bowl rim by its leads, hanging down the inside wall in air |
| **Flat-bottomed, straight-sided** container | The same round bowl as 2026-08-08 |
| Depth **increasing** | Depth never changed. Nothing was poured |
| R **falls**, then plateaus | R **rises**, monotonically |

**The single fact that settles it, in the same form as the previous two sessions: the probe is hanging in air over an empty bowl.** No reading taken under that condition can be an immersion measurement, whatever it says. Nothing about the plateau criterion is testable here, and **open point 3, the A-002/D-003 reconciliation, and G3 behind it are exactly where they were on 2026-08-05.**

**But the session measured something real, and it is arguably worth more than a fourth failed sweep would have been.**

The full series, read off the meter (Voltcraft ME-32, autorange; units confirmed from the display's own kΩ/MΩ indicator on zoomed frames):

| t | R | what it is |
| - | - | ---------- |
| 0…20 s | OL | probe dry, nothing connected yet |
| 40…110 s | 53.9 … 161.2 kΩ, unstable | hands in frame, leads being taped |
| **130…410 s** | **64.0 → 68.6 kΩ, smooth and monotonic** | **undisturbed, +7.2 % over 280 s** |
| 430 s | OL on the **MΩ** range | the path breaks |
| 440…484 s | 1.25 → 25.48 → 23.99 → 23.55 **MΩ** | megohms — effectively open |

**Finding: the dry v3 board reads 64–69 kΩ across its electrodes with no water anywhere near it.** Two bare wires 5.08 mm apart in air must read open. They do not. The board was in water the day before, so the overwhelmingly likely cause is **residual moisture in the perfboard substrate and around the solder joints**, drying out over the eight minutes — which is exactly what the rise and then the collapse to megohms at 430 s describe. Whatever the mechanism, **the board carried a ~65 kΩ conduction path that had nothing to do with the water under test.**

**Why that matters more than it looks.** `probe-v3-geometry.md` §9 lists the pre-flight check as *"a dry wire-to-wire touch must read ~0 Ω"* — continuity along each electrode. **Nobody ever wrote down the converse: with the electrodes dry and apart, the board must read OL.** This session performs that check by accident and **the board fails it.** A parallel path of ~65 kΩ would barely disturb P-7 itself (against a 1.2 kΩ plateau it is a 1.8 % error), but it sits right on top of every "film" reading the project has recorded — 78…180 kΩ on 2026-08-07, 21…28 kΩ on 2026-08-08, 54…161 kΩ in this session's first two minutes. **The film-thickness inversions of 2026-08-05 (59 kΩ → 86 µm, 79 kΩ → 64 µm) assumed the entire measured conductance was water. That assumption has never been tested, and it now has a competing explanation of the same order of magnitude.**

**The seventh pattern, and it is the fifth one moved one step earlier again.** 2026-08-08 ended with *a requirement is only as safely removable as its written justification is complete*. This is its neighbour: **a pre-flight check is only as good as the failure it was written to catch.** The continuity check was written to catch a broken electrode, so it tests conduction *along* a wire and is silent about conduction *between* wires — the fault that actually turned up. Both checks take one probe touch and one second; only one of them was ever specified. **The protocol now carries both, and the dry-board OL check must pass before water goes anywhere near the bowl.**

**A third drift series, and the first with no water in the system (open point 18).** 2026-08-07 fell 2.3× as a film spread; 2026-08-08 rose 9 % on a static film; this one rises 7.2 % with **nothing wet in the vessel at all**. That makes it a control the other two lack — it isolates the board's own behaviour from anything the water does, and it belongs to P-1 rather than P-7.

**One inconsistency, recorded rather than explained.** In the 42-second setup clip the probe lies flat in the same dry bowl and the meter reads **OL**; two minutes later, hanging in air, the same probe reads 64 kΩ. The likeliest reading is that the leads were not yet attached in the first clip — a hand is holding them against the board at 40 s — but the footage does not settle it. It is not load-bearing for anything; it is noted because a 65 kΩ path that appears between two shots is worth a second look at the bench.

**Media renamed to the project convention the same day.** Eleven camera-default filenames (`PXL_2026…`) in `media/photos/` and `media/video/` became descriptive names — `probe-v3-scale-u-width.jpg`, `2026-08-08-p7-attempt-round-bowl.mp4`, and so on — matching `probe-v2-*` and `2026-08-07-p7-attempt-floating-foam.mp4`. Every reference in `probe-v3-geometry.md`, `probe-measurement-protocol.md` and this journal was updated in the same pass and all paths verified to resolve. **The journal is append-only for its reasoning, not for broken file paths**; a citation that no longer points at anything is worse than an edited one, so the paths were corrected in place and the change is recorded here.

### 2026-08-09 (evening) — Fourth P-7 attempt; the dry board is cleared; the wire is silver-plated; and the owner proposes that 62 kΩ *is* the answer (Inspected + Measured)

`media/video/2026-08-09-p7-attempt-suspended-above-water.mp4`, 17 min 19 s, git-ignored. Three separate items came out of this session and only one of them is a failed test.

**1. The setup is now nearly right, and that is real progress.** Three of the four open-point-16 conditions are met for the first time: a **flat-bottomed, straight-sided** clear dish (16b), the probe **taped to a wooden block instead of held** so nothing touches it during the run (16c), the clips well clear of the water, and **water genuinely poured** — the bottle is visible at 45–75 s.

**What remains is one fault, and it causes the other.** The perfboard hangs from the block on two wires with the hairpin legs pointing down, and at 1030 s it casts a clear shadow on the dish floor: **the electrodes are suspended in air above a shallow layer of water.** So the probe is also still **vertical** (16a), which `probe-v3-geometry.md` §5 says forbids a plateau even when immersed.

The meter settles it without reference to any frame. Over the full 17 minutes: OL → 82.5 → 142.1 → 84.4 → 179.5 → 86.4 → 96.0 → **62.7** at 90 s, then a slow monotonic climb through 68.5 · 68.8 · 68.6 · 68.1 · 71.4 · 70.5 · 77.6 · 78.4 → **79.6 kΩ** at 1035 s. It **never enters the 0.4…12 kΩ band and it rises by 27 % instead of falling.** The protocol's own ten-second check — *watch the reading as the water arrives, it must drop* — returns the wrong sign. **P-7 remains unrun after four attempts.**

**2. Open point 22 is closed, and the answer is the benign one.** The owner confirms the dry board reads **OL** between the electrodes. So the 64–69 kΩ measured in open air that morning was **residual moisture**, not a permanent leakage path — and the morning recording corroborates it independently: at 430 s the reading collapsed from 68.6 kΩ to OL and then 23–25 MΩ, which is a board finishing drying while the camera ran. **There is no built-in defect in the board.** The new step-0 pre-flight stays, because a board that was in water yesterday reads 65 kΩ today and that is worth catching, but the alarming reading of it is retired.

**3. The electrode metal is corrected: silver-plated copper, not tinned copper.** The owner supplied the stock: **Conrad Components 607615**, *Kupferdraht, versilbert* — electrolytic copper with a **silver-plated** surface, unlacquered, 0.60 mm outer diameter, 40 m, MPN 1516006/40.

**This supersedes the 2026-08-05 entry**, which read the bright finish off the photographs as "tinned copper, so the metal in contact with water is tin". The inference was reasonable and wrong; the original stands above, as the journal's rules require. **What was actually right in that entry is the part that mattered — the metal in contact with water is not copper**, so the corrosion and electrolysis discussion never applied to copper. It applies to **silver**.

**And that correction lands directly on top of item 4 below, which is why it is not cosmetic.** A silver electrode in chloride-bearing tap water forms a silver-chloride layer, and **Ag/AgCl is the classic *non-polarisable* reference-electrode pair** — the standard choice precisely *because* its interface impedance is low and stable at small currents. That is evidence **against** a large polarisation term at this probe, and it comes free with knowing the material. It does not settle the question — a fresh silver surface in low-chloride water polarises like anything else, and the plating is a few µm thick over copper — but it changes which way the prior points.

**4. H-1 — the owner's hypothesis: the probe cannot reach 0.4…12 kΩ, and ~62 kΩ is what this geometry actually gives.** Recorded as a named hypothesis because it is testable, it is the first competing explanation anyone has offered for four sessions of consistent readings, and **the evidence for it is better than the project's own model has acknowledged.**

**Where it is right.** In four sessions and roughly 45 minutes of undisturbed data, **nothing has ever read below ~13 kΩ**. The single occasion electrodes were unambiguously pushed *into* water — 2026-08-07 phase C, the meter's own grabber hooks under the foam — bottomed out at **13…15 kΩ**, already ~10× above what the model predicts for a probe of that scale. Every reading since has sat in the 60–80 kΩ band with remarkable consistency across three different physical arrangements. A model that has never once been confirmed, against an observation that keeps reproducing, deserves the doubt.

**Where the attribution has to change, and the arithmetic is not close.** It cannot be the *geometry*. With `K` = 60.0 m⁻¹, a bulk reading of 62 kΩ requires **σ = K/R = 9.7 µS/cm** — below A-001's soft-water floor of 50 µS/cm and in demineralised-water territory, against German tap water at typically 300–800 µS/cm. Turned the other way, producing 62 kΩ at 500 µS/cm needs **K ≈ 3100 m⁻¹, about 52× the built geometry** — which for `K = 2·arccosh(d/2a)/(π·L)` would mean a facing length of 0.6 mm rather than 30 mm. **The geometric hypothesis misses by roughly a factor of 50, and no plausible error in `d`, `a` or `L` covers that.**

**Where it is very likely right, and this is the version worth testing.** Any real probe reads

    R_measured = K/σ + R_interface

and **an interface term of ~60 kΩ reproduces every observation this project has.** It is fixed rather than scaling with the water, which explains why three different geometries in three different vessels all landed in the same band. **The hypothesis is not "the geometry gives 62 kΩ" but "the interface gives ~60 kΩ and the geometry is a small correction on top of it."** Same number, completely different consequences.

**What decides it is P-6, and P-6 does not need P-7 to succeed first.** The dilution series plots `R(n) = (K/σ_tap)·n + R_interface` against dilution factor `n`: **the slope is the geometry and the intercept is the interface**, and the two separate without an absolute conductivity figure. Its outcome table already carries this branch — *"straight line with a large intercept → interface-dominated"*. Critically, P-6 needs the probe dipped consistently into five cups; it does **not** need depth control, a plateau, or the immersion geometry that has now defeated four sessions. **If H-1 is right, P-6 is a much easier experiment than the one that keeps failing** — and it should probably be run first.

**Why this is not a disaster if it is true, which is worth saying plainly.** A ~60 kΩ series term still sits **7× below the 428 kΩ trigger point**, so the detector still fires on water. What changes is the *story*, not the function: the probe would be reading its own interface rather than the water, the reading would be largely insensitive to water conductivity — arguably **better** for FR-001/FR-002 robustness across A-001's 50…500 µS/cm range — and D-003's band would need re-deriving around a fixed offset instead of a scaling one. It would also move **AC excitation from a v2 idea to a v1 question**, which `probe-v2-geometry.md` §9 already anticipated as the outcome if the polarisation factor came in large.

**The methodological point, and it is the one the project keeps relearning.** For four sessions the 60–80 kΩ readings have been filed as *artefacts* — film, foam, damp board, air — because the model said the real answer was 1.2 kΩ. Each individual attribution was defensible. But **an artefact that reproduces at the same value across three geometries, two vessels and four sessions is not behaving like an artefact**, and the owner is right to say so. The correct response is not to accept 62 kΩ as the geometry, and not to keep explaining it away either: it is to run the one measurement that tells bulk and interface apart.

### 2026-08-11 — D-012: the probe programme is descoped and the project goes back to being a learning project (owner decision)

**The trigger is not a technical finding. It is the owner's judgement that this project has drifted from a learning project into a product programme**, and the record supports it. Since 2026-08-05 the phase has produced one built probe, four failed measurement sessions and twenty-four open points, while the three phases the series exists to teach — schematic, KiCad, PCB — have not started. The deliverable here is a video series about how engineers work, on a board that will never be fabricated in v1 (LR-004, and the no-fab scope set 2026-07-21). Work that a product would need and a *lesson* does not is out of scope, and this entry says which work that is.

**What is deliberately not cut, because it is the product.** The eight simulations, the decision register, the reversals table and this journal stay exactly as they are. SIM-07 rejecting the single NPN, SIM-08 recovering 0.65 V with a high-side switch, F-1 finding a rule that excluded the values it was written to protect — those are the episodes. Nothing below removes a simulation, a decision or a measurement that was actually made.

**1. Open point 3 closes on the evidence that already exists — as a binary result, not a derivation.** D-003 asks two questions: does the circuit trigger on water, and does it stay silent when dry. Both are now answered by measurement for **this probe in this water**:

- **Wet:** every reading across four sessions, three geometries and two vessels falls in **≈ 13…79 kΩ**. The worst of them is **2.5× below FR-001's 200 kΩ** and **5.4× below the 428 kΩ trigger point** (`sim-02-results.md`).
- **Dry:** **OL** (open point 22, confirmed 2026-08-09 evening), against FR-002's 2 MΩ.

What is *not* answered, and is recorded rather than claimed: the probe's cell constant, the conductivity of the test water, and therefore **whether the band transfers to other water**. A-001's worst-case soft water remains the stated exposure — this probe would read ≈ 1.2 MΩ there and not trigger. That stays in the architecture risk table as an accepted v1 limitation, not as a blocker. **D-003 is accepted for the water it was measured in; it is not validated in general, and the documents must not say otherwise.**

**2. NFR-004 is demoted from a Must-level requirement to a stated target, and the G1 re-confirmation is withdrawn.** A per-unit cost budget has an addressee only if something is manufactured; nothing here will be. D-011's substantive finding is kept and is worth a video beat — *a cost figure that names neither quantity nor source cannot be verified at all* — but its gate consequence is dropped. The $12.81 BOM stays recorded as the measured figure.

**3. Open point 9 — the self-cancelling alarm — is demoted from a blocking bench test (P-2) to a bring-up observation.** No measurement at alarm current exists and none is claimed. What exists: the observed drift over ~45 min of logging in three sessions is at most **2.3×**, and reaching the 700 kΩ release threshold from the worst wet reading of 79 kΩ takes **8.9×**. That is not proof, and the mechanism is real. It moves rather than disappears — FR-003 and FR-004 are bench Tests that sound the alarm on a wet probe by construction, so a self-cancelling alarm shows up there **without a separate protocol**. If it appears, it appears at G5 with the alarm actually running, which is a better test than P-2 anyway.

**4. One bench test survives the cut: the condensation/film false alarm (open point 13), now written up as P-8.** It is kept while P-1…P-7 are dropped for three reasons: it is the only remaining item that can still move a *threshold*, it is a genuine field failure mode for a leak detector, and it is passive — a probe in a closed humid box, logged over some hours, with none of the depth control, plateau or immersion geometry that defeated four sessions. It blocks G3 because the schematic should not freeze ahead of it, and it costs no attended time, so it runs while the schematic is drafted.

**5. P-1 through P-7 are descoped.** The protocol document stays in the repository, marked as descoped, because the reasoning in it is good and the four failed attempts are a lessons-learned chapter on their own. H-1 (open point 23) stays open and **unanswered** — it is a real hypothesis with real evidence behind it, and v1 will ship without knowing whether it is true.

**6. Gate re-confirmation is limited to functional Must-level changes.** G1 has been re-confirmed twice with a third pending over a price number. From here: G1 and G2 reopen only if a functional Must-level requirement changes. Documentation corrections are logged in this journal and reviewed at end of day, not gated.

**What the cut costs, stated plainly.** Three things stop being knowable in v1: the cell constant, the water's conductivity, and whether D-003 transfers beyond tap water. H-1 stays a hypothesis. AC excitation stays a v2 idea. FR-001 and FR-002 remain *open* and are verified at bring-up by resistor substitution and then tap water — which is where their verification method always pointed, and is exactly what the four sessions were trying to short-circuit.

**And the honest reading of why this phase took so long, which belongs in lessons-learned rather than here.** It was not the rigour. Four of the lost sessions failed on lab technique — wrong electrodes in the water, a round bowl, a probe hanging in air over an empty dish — and a minimal project would have hit every one of them. Descoping does not fix that; the step-0 pre-flight and the ten-second "the reading must drop" check do, and both stay.

### 2026-08-11 — The schematic is drawn, and it is checked against the simulation rather than eyeballed (Inspected)

**First CAD in the project.** `hardware/cad/water-leak-detector.kicad_sch` (KiCad 9) draws the SIM-08g topology; `water-leak-detector-schematic.pdf` is the plotted view. Full notes, designator mapping and open items: `docs/03-hardware/schematic-notes.md`.

**The part worth recording is not that a schematic exists — it is how the obvious failure mode was closed.** A schematic that quietly differs from the circuit that was simulated invalidates eight simulations at once, and it is exactly the kind of drift that survives a visual review: one swapped transistor terminal, one resistor on the wrong side of a node. So the drawing is not the evidence. `tools/validation/compare-schematic-netlist.py` reduces the KiCad netlist and `sim-08g-rb3-2k2.net` to a partition of (device, terminal) pairs into nets and requires the two to be **identical**, then compares the nine passive values numerically. **Result: 11 nets, 41 terminals, identical; all values match.** The check is committed and stays useful after every future edit — that is why it, and not the generator that produced the first revision, is what the repository keeps.

**Two designators had to move, and it is a small honesty item rather than a detail.** KiCad annotation needs `<prefix><number>`, which `Rpart`, `Rc1` and `Q3a` are not. The resistors become R1…R8 with the simulation name kept visible in the Value field (`R1 / Rpart 180k`), which the priced BOM already used. The Darlington pair `Q3a`/`Q3b` becomes **Q3 and Q5**. **Q4 deliberately keeps its number** — it is Q4 in D-009, in SIM-08 and in four acceptance limits, and renumbering it to make the Darlington contiguous would have broken more than it tidied. The mapping table is in the schematic notes.

**ERC: 5 violations, all `lib_symbol_mismatch`, all on the five BJTs** — the 2N3904/2N3906 library symbols are *derived* symbols and the schematic's embedded cache holds them flattened. No electrical meaning; one GUI action clears it before G3. The first ERC run reported **88** violations: 82 off-grid endpoints, because the first placement used whole millimetres instead of KiCad's 1.27 mm connection grid. Connectivity was already correct — the netlist comparison passed before the grid was fixed — but off-grid geometry makes the sheet hostile to edit in the GUI, where a dragged symbol snaps to grid and silently breaks a connection. Fixed by snapping every coordinate; **that is the actual reason to care about that warning class**, and it is worth a line in the video.

**What this does not do.** It does not approve anything: G3 stays open, footprints are not assigned, and **P-8 is still ahead of the freeze** — if condensation turns out to reach the trigger, the threshold moves and this schematic changes with it. The schematic is *Inspected* against the simulation, and the simulation is still *Simulated*.

### 2026-08-11 — The detailed BOM is written, and it makes the shape of the design visible in one table (Inspected)

`docs/03-hardware/bom-detailed.html` → `bom-detailed.pdf`, 7 pages. Every part gets two blocks: **the characteristics this project depends on** — each with its operating point, the acceptance limit it must meet, the datasheet figure and the verdict — and **the part's own characteristics**, which are true of it regardless of this project. The split is the point: the first block is how you build this circuit, the second is how you substitute a part.

**Coverage was checked, not asserted.** The schematic's exported component list was compared against the BOM: **18 of 18 schematic parts present, no BOM line absent from the schematic.** PCB1 and the probe wire are the two deliberate exceptions — a perfboard and a length of wire are not schematic symbols. That check caught a real error: the draft header claimed "14 line items, 19 pieces" where the truth is **10 lines, 20 pieces**. A BOM that miscounts itself is not a small thing, and it was found by counting rather than by reading.

**What the document makes obvious that the prose did not.** Three parts — D1, Q4, BZ1 — share **34.4 mV**, and the other six limits have 4× to 85× margin. Laid out as a table it is immediately visible that this design is tight in exactly one place and comfortable everywhere else. The per-resistor worst-case dissipation is added as `V_BAT,max²/R` at the 3.3 V corner — a rigorous upper bound, since no node exceeds the rail — and the largest is **4.95 mW against a 250 mW rating, 50×**. The 1/4 W parts are there for handling and availability, not for dissipation, and now the document says so with a number.

**One finding, and it is a paperwork gap rather than a design one: there is no 2N3904 datasheet in the repository.** The 1N5817, 2N3906 and AI-3035 sheets are on file and cited page by page; the four 2N3904s — Q1, Q2, Q3, Q5 — have none, so **not one of their numbers is *Inspected***. Nothing depends on it: both of their limits (L-7, L-9) have ~10× margin and both are bench items regardless. But the pinout has to be confirmed from the onsemi sheet before the perfboard build — the 2N3906's C–B–E order explicitly does not transfer — and a perfboard build gives no second chance. Logged as open point 25.

**Kept honest.** Nothing in the document is *Measured*. Datasheet rows name the document, revision and page; limits are *Calculated* from the 360-run set; the five limits no datasheet can close are marked **BENCH** in the same visual language as the rest, so a reader cannot mistake an open item for a closed one.

### 2026-08-11 — The circuit-function guide, and it turns out to be the LR-003 script (Simulated + Calculated)

`docs/03-hardware/circuit-function-guide.html` → `circuit-function-guide.pdf`, 7 pages: six component groups, every part in each, and a copper-ruled block for each of the eight resistors giving **what its value sets, why that value, and what changes if you move it up or down**. No new analysis — every number is lifted from SIM-02, SIM-04, SIM-05 and SIM-08g with its status attached.

**It was written as a component-function document and came out as the LR-003 deliverable.** LR-003 is *"the viewer can state the role of every fixed resistor in the final schematic"*, with a dedicated video segment as its evidence. This is that segment in written form, and writing it surfaced the spine the segment should follow: **the quantity changes at every group boundary** — water becomes a resistance, the divider makes it a voltage, the Schmitt makes it a decision, the Darlington makes it a current, the high-side switch makes it a switched rail, the buzzer makes it sound. Six groups, six conversions. That framing is now the diagram on page 2.

**Three beats in it are worth the camera, and all three are already in the record rather than invented for the video:**

- **R1 was sized by the stage *after* the divider.** SIM-01 picked 620 kΩ on the divider's own merits; SIM-02 attached the Schmitt and found R1 also fixes the threshold voltage, which propagates to the output low level — 620 kΩ-class thresholds put V_OL near 1.3 V, which no ground-referenced driver reads as off. 180 kΩ costs 25 % of the voltage separation and buys a usable output.
- **R4 = 150 kΩ buys β-independence, not just an output level.** Saturating Q2 makes V_OL gain-independent, and *that* is what collapses the trigger point's β sensitivity from 10.4 % to 1.7 %. One resistor value bought a circuit that barely cares which transistor is soldered in.
- **R6 is the case where the rule of thumb is wrong.** "Small bleed resistor, drains leakage fast" assumes a driver with milliamps to spare; this one has microamps, so R6 is large and earns its keep as idle degeneration instead. The only way to find that out was to sweep it.

**One thing the document makes plain that the individual simulation write-ups did not:** in the dry state the standby current *is* the resistor budget — 16.7 µA through R4's branch, 3.3 µA through R2/R3, 0.3 µA through R1 — and in the alarm state the balance inverts and R7/R8 dominate. **A resistor's job here changes with the circuit's state**, which is the real reason every value was verified across 360 corner runs rather than at one operating point.

### 2026-08-11 — The circuit-function guide gets an Arabic edition, and the 2026-07-23 lesson is respected rather than repeated

`docs/03-hardware/circuit-function-guide-ar.html` → `circuit-function-guide-ar.pdf`, 7 pages, on the owner's request. Same content, same numbers, same structure as the English edition.

**It is a separate file, deliberately.** On 2026-07-23 the bilingual experiment was reverted because keeping EN+AR *inside one document* doubled every table and still read poorly. That failure was about interleaving, not about Arabic — so this is two complete documents rather than one bilingual one. **The cost is stated rather than hidden: the two files can now drift.** Whichever is edited, the other has to be edited with it, and there is no check that enforces it.

**Conventions applied, all pre-existing rather than invented here:** Arabic prose with **technical terms left in English and never transliterated** (brand rule 6 — they are the words that appear in the datasheet and in KiCad); IDs, values and units in Latin; **the signal-chain diagram left entirely in English**, because on-screen graphics follow the tools. The document says this about itself in a short note on page 1, so a reader does not mistake it for an inconsistency.

**Bidi handled with markup, not with invisible characters.** Every Latin run sits in a span with `direction: ltr; unicode-bidi: isolate`, which is what keeps `13 … 79 kΩ` from being reordered inside an RTL line. The prohibition on invisible bidi control characters (U+200E/200F/202A–202E/2066–2069) is checked and holds at zero.

**Three RTL defects were found by rendering and fixing, and they are worth knowing for the next Arabic document:** a numeric-column class forced `direction: ltr` onto a table header that was *Arabic*, which shredded its letter order; a cell mixing a number with Arabic was tagged numeric and reordered; and Arabic dual endings had been glued onto isolated Latin runs (`transistor` + `ان`), which cannot shape correctly across an isolation boundary — rewritten as `اثنان من الـ transistors`. **None of these is visible in the markup; all three are visible the moment the page is rendered.** Which is the same lesson the probe sessions taught: look at the output, not at the intention.

### 2026-08-11 — Arabic editions completed for the BOM and the schematic notes

`bom-detailed-ar.html` → `bom-detailed-ar.pdf` (8 pages) and `schematic-notes-ar.md`. With `circuit-function-guide-ar.pdf` that makes **three Arabic editions**, each a separate complete file beside its English original.

**Each document keeps its original's format rather than being forced into one.** The BOM was an HTML/PDF pair, so its Arabic edition is an HTML/PDF pair; the schematic notes are Markdown, so the Arabic edition is Markdown with `<div dir="rtl">`. "Same treatment" was read as *treat each document the way its own original is treated*, not *turn everything into a PDF*.

**The convention against invisible bidi control characters earned its keep twice today**, and both catches were mine rather than a reviewer's:

- The Arabic BOM acquired **one U+200F (RLM)** while being written — a single invisible character in a caption. Replaced with an isolate span, which does the same job visibly and survives copy-paste.
- The Arabic Markdown acquired **nineteen**, because in Markdown there is no CSS to isolate a Latin run and the reflex is to reach for a control character. The project rule already had the answer — *pure ID lists use Latin commas* — so the net table became a fully Latin data table (`BT1+, D1 anode`), which is what it always was.

**One self-inflicted bug worth recording, because it is the kind that hides:** the script that converted Arabic commas to Latin ones in pure-ID cells tested for "contains Arabic" with the range `[؀-ۿ]` — which **includes U+060C, the Arabic comma itself**. Every cell it was meant to fix therefore looked Arabic to it and was skipped. Re-testing on Arabic *letters only* fixed it. A character-class range that swallows the very character you are looking for is a good lesson for any bidi tooling.

**All three Arabic files verify at zero bidi control characters, and validation passes.** The standing caveat is unchanged and now applies six ways: **the pairs can drift**, and nothing enforces that an edit to one reaches the other.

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
| The buzzer's minimum operating voltage decides NFR-001's corner (SIM-07 finding 4) | The driver's ~0.97 V drop decides it (AI-3035 screen, 2026-08-03) | Literally true and practically useless: a 2.0 V-minimum THT piezo exists and still leaves only 50 mV at nominal supply, so the drop sets the corner, not the part |
| No candidate exists for a driver that both saturates and can be turned off by this Schmitt (open point 6, 2026-08-03) | A high-side PNP is that candidate, and it recovers 0.65…0.69 V (SIM-08, 2026-08-04) | SIM-07's rejection of the single NPN is an argument about a *ground-referenced* switch. It was read as an argument about switches |
| The Darlington floor is load-bearing after D-009 (SIM-08, architecture) | It may be 0.75 V wrong without consequence (L-7, 2026-08-05) | True that the floor sets Q4's drive; not true that the drive is scarce. Forced β at the corner is 6.7 against an h_FE minimum of ~80 |
| `Reb ≳ 5·Rb3` protects the off state (SIM-08c/08d prediction) | The frozen pair violates the rule and passes 360 runs (F-1, 2026-08-05) | The rule was derived at Rb3 = 1 kΩ and kept its constant when open point 7 moved Rb3 to 2.2 kΩ. The prediction was conservative, not wrong — but it was written as a constraint |

A recurring pattern, worth naming in the video: **six times, the constraint that was predicted to bind was not the one that did.** Each time the work was set up to measure the predicted constraint *and* report what actually bound, which is the only reason it was caught. The sixth is the sharpest: SIM-08 was set up expecting the buzzer voltage to be the binding constraint on the high-side switch, and what actually bound was its **off** state — a false alarm the low-side topology cannot produce.

A second pattern, visible only now that there are two instances: **an argument gets attached to the wrong noun.** SIM-07 proved something about *low-side* switches and it was filed as a fact about *switches*; the buzzer search proved something about *the nine parts screened* and it was heard as a fact about *the market*. Both cost a round. The tell is the same in both cases — a negative result stated without the qualifier that made it true.

A third pattern, and the first one that is not about reasoning at all: **a sentence outlives the number it was written about.** The ratio rule kept its constant after Rb3 changed (F-1); the Reb margin kept its operating point after the corner moved (F-2); the Darlington floor kept the word "load-bearing" after the topology that made it so was replaced (L-7). Each time the *design* was re-verified — SIM-08g ran 360 corner runs twice — and the prose describing it was not. The last two rows of the table above are both of this kind. It is the cheapest failure to fix and the easiest to miss, because nothing about it breaks: the circuit works, the simulation passes, and only the document is wrong. It reaches G3 anyway, because a gate is a reading of documents.

## Open points

Regrouped 2026-08-11 by D-012. **No row was deleted and no row text was rewritten by the regrouping itself** — the three headings below say what each item now costs, which is the thing the flat table stopped communicating once it reached twenty-four rows. Individual rows whose *status* changed under D-012 say so in their own text.

### Blocking — these decide a gate

| # | Open point | Blocks | Needs |
| - | ---------- | ------ | ----- |
| 13 | **The film false-alarm threshold is calculated, not tested** — the v2 geometry triggers on a uniform 3.5 µm layer at 500 µS/cm | FR-002, G3 | **The one bench test D-012 kept, written up as P-8** (`probe-measurement-protocol.md`). Kept while P-1…P-7 were dropped because it is the only remaining item that can still move a *threshold*, it is a real field failure mode for a leak detector, and it is **passive** — no depth control, no plateau, no immersion geometry, i.e. none of what defeated four sessions. It runs unattended while the schematic is drafted. Original text: a bench test no simulation covers: probe in a closed humid box for some hours, log resistance, see whether condensation reaches the trigger. MA-003 excludes electrode effects and there is no film model at all. Opened 2026-08-05. **Worse by 1.7× as of 2026-08-08:** the v3 build triggers on **7.9 µm** at 500 µS/cm against v2-as-built's 11.9 µm, and down to ≈ 2.8 µm if the outer-leg conductance of `probe-v3-geometry.md` §4 is real. Coverage was bought with exactly this |
| 4 | Buzzer is a resistor in every simulation (MA-002) | **G5, bring-up** (component selection closed 2026-08-11) | A real active piezo is a switching load with a minimum operating voltage. Nine candidates screened 2026-08-03 — six passive (need an external AC drive), one active but 5× over the current budget, one active and low-current but SMD with a 2.5 V minimum, one (AI-3035-TWT-3V-R) passing every categorical criterion and failing on 50 mV of headroom. Selection checklist, passive/active tells, the `AI-`/`AT-` prefix rule, the parametric-search shortcut and the V_min ceiling table are in the five entries of 2026-08-03. **The search itself is closed by SIM-08 if option 3 is chosen** — AI-3035 works on the high-side driver. The switching-load caveat is unchanged and now has a number against it: **the inrush eats into 34.4 mV of collective spare** (L-1), not into the 234 mV of raw headroom it looks like it has. No datasheet closes it; it is the bench item that matters most at bring-up |
| 21 | **L-1, L-2 and L-3 cannot be closed by datasheet inspection** *(and L-7 and L-9 join them 2026-08-11 — both trail items with ~10× margin, read at the same bench session)* — the three limits sharing the 34.4 mV budget. The 2N3906's only V_CE(sat) maxima are at 10 mA and 50 mA (design point 3.2 mA) and its low-current curve is a *typical*; the 1N5817's only V_F maxima are at 1.0 A and 3.1 A and its curve's axis stops at 10 mA, above the 3.6 mA design point | NFR-001's 2.5 V corner staying *Simulated* | Nothing at a distributor. **A bring-up measurement**: V_F across D1, V_CE across Q4 and V across BZ1 at one operating point, with the meters the project already has (`measurement-equipment`). Cheap, and now the only route. Opened 2026-08-09 |
| 9 | **The alarm may cancel itself under sustained DC** — polarisation lifting the apparent probe resistance past the 700 kΩ release threshold while the alarm sounds (≈ 9 µA, 5.8× headroom) | FR-003, FR-004, **G5** (was G3) | **Demoted 2026-08-11 (D-012) from a blocking bench test (P-2) to a bring-up observation.** The mechanism is real and no measurement at alarm current exists — nothing here claims it is excluded. What exists: observed drift over ~45 min of logging in three sessions is at most **2.3×**, against the **8.9×** needed to reach 700 kΩ from the worst wet reading of 79 kΩ. It moves rather than disappears: **FR-003 and FR-004 are bench Tests that sound the alarm on a wet probe by construction**, so a self-cancelling alarm surfaces there, with the real alarm current flowing, and no separate protocol is needed. MA-003 still excludes the mechanism by construction, so no LTspice run substitutes. Opened 2026-08-04 |

### Recorded — open, not blocking

Real questions with no gate behind them. They are written down so a later reader does not mistake a known limit for an oversight, and so v2 knows where to start.

| # | Open point | Blocks | Needs |
| - | ---------- | ------ | ----- |
| 5 | Darlington floor 0.698–0.740 V is a model figure | component selection | The real pair's V_BE and V_CE(sat), read at **~0.5 mA** — the current the collector actually carries on the high-side topology, not the ~2 mA of the low-side one. **Demoted 2026-08-05 (L-7):** the floor may sit **0.75 V above** the model before Q4 leaves saturation, so this is a trail item, not a risk. Read it after L-2, L-3 and L-4 |
| 14 | **v3's plateau prediction is a bracket, not a number** — 0.42…1.20 kΩ at 500 µS/cm, because the two-cylinder formula counts only the facing pair of the four conductors | — | Nothing, deliberately. Closing it needs a 4-conductor capacitance-matrix solve and P-7 reads the *shape* of the curve, not its height. Recorded so that a later reader does not mistake the bracket for sloppiness. Opened 2026-08-08 |
| 18 | **Two film-drift series exist and neither has been worked up** — 2026-08-07 fell 2.3×, 2026-08-08 rose 9 % | P-1 | Both were recorded by accident while trying to measure depth. Opposite signs in two wetting regimes is real evidence about `f_pol`, which `probe-v2-geometry.md` §9 treats as a single budget factor ≥ 1. Work it up when P-1 is run rather than starting P-1 from scratch. Opened 2026-08-08 |
| 23 | **H-1 — the owner's hypothesis: the probe cannot reach 0.4…12 kΩ; ~62 kΩ is the real answer** | **Nothing, from 2026-08-11 (D-012)** — v1 ships without knowing. Was: D-003, the P-7 verdict, possibly NFR-level (AC excitation); it is the first thing v2 should settle | **Not the geometry** — that needs σ ≈ 9.7 µS/cm or K ≈ 52× the built value, and misses by ~50×. **Very plausibly the interface**: `R = K/σ + R_interface` with `R_interface ≈ 60 kΩ` reproduces every reading across three geometries, two vessels and four sessions, and nothing in ~45 min of undisturbed data has ever gone below ~13 kΩ. **P-6 decides it and does not need P-7 first** — the dilution series separates slope (geometry) from intercept (interface) and needs no depth control, so it is the *easier* experiment. Not fatal if true: 62 kΩ still sits 7× under the 428 kΩ trigger. Silver-plated electrodes (see below) argue mildly against, since Ag/AgCl is a classically non-polarisable pair. Opened 2026-08-09 |
| 24 | **Electrode metal corrected: silver-plated copper, not tinned** — Conrad Components 607615, electrolytic copper, *versilbert*, unlacquered, 0.60 mm | the corrosion/electrolysis discussion, H-1 | Supersedes the 2026-08-05 photo inference. `probe-characterisation.md` and `probe-v2-geometry.md` §material updated. The 2026-08-05 conclusion that the wetted metal *is not copper* still holds — it is **silver**, so LR-001's electrolysis beat is about silver, and the Ag/AgCl couple is evidence in H-1. Plating is a few µm over copper, so wear-through exposes copper: relevant to any endurance test. Opened and applied 2026-08-09 |
| 25 | **No 2N3904 datasheet is in the repository** — Q1, Q2, Q3 and Q5, four of the five transistors, so none of their numbers is *Inspected*. The 1N5817, 2N3906 and AI-3035 sheets are on file and cited page by page | nothing — but it is a pre-build errand | **File the onsemi 2N3904 sheet next to the other three, and confirm the pinout from its own drawing before the perfboard build** — the 2N3906's C–B–E order does not transfer and a perfboard gives no second chance. Both limits that touch this part (L-7, L-9) have ~10× margin and are bench items regardless, which is why this is paperwork rather than risk. Opened 2026-08-11 by the detailed BOM |
| 16 | **P-7 run conditions — three of them, each of which has already cost a session** | ~~the P-7 verdict~~ — **moot under D-012 (P-7 descoped)** | **Kept, and not only for the trail: (c) and the step-0 pre-flight apply to P-8 and to every bring-up measurement on a wet probe.** This is the lessons-learned material of the whole phase. Original text: (a) **flat, not vertical** — held vertically the v3 probe wets more leg as it goes deeper, so R falls without limit and no plateau can exist; (b) **flat-bottomed, straight-sided container** — a round bowl pools water in the middle and the flat probe slides onto the slope, above the waterline (2026-08-08); (c) **hands off once the sweep starts** — skin across the electrodes reads 1…10 kΩ, the same band as the predicted plateau, so a grip reads as a pass. All three are now in `probe-measurement-protocol.md` and in the worksheet pre-flight. Opened 2026-08-08 |
| 17 | **The worksheet cannot tell a plateau from a steady hand** — the verdict logic sees three similar numbers and passes | ~~the P-7 verdict~~ — **moot under D-012 (P-7 descoped)** | No fix inside the spreadsheet is possible: 1.02 kΩ of skin and 1.2 kΩ of water are indistinguishable to it. It is caught by the pre-flight and by filming the run, and that is the only defence. Recorded so the pass criterion is never trusted on its own. Opened 2026-08-08 |

### Closed

| # | Open point | Blocks | Needs |
| - | ---------- | ------ | ----- |
| 1 | ~~NFR-001's lower corner~~ — **closed 2026-08-04 (D-009): amended to 2.5 V.** Original text kept for the trail | ~~phase exit, G3~~ | **No longer one datasheet number** (superseded 2026-08-03, AI-3035 entry). The best available THT active piezo reaches a 2.0 V minimum and still leaves only 50 mV at nominal supply, because the Darlington floor plus the D-007 Schottky take ~0.97 V. An owner decision on the architecture or the requirement — see open point 6. The V_min ceiling table in the ASI09N40MTRQ entry converts any candidate's figure into the resulting corner |
| 2 | ~~SIM-06 re-run with the selected piezo model~~ | — | **Closed 2026-08-04 (SIM-08e/08g):** the full bracket re-run at the selected part's 690 Ω equivalent on the final topology. Standby and alarm rows re-run; the band rows are carried over from SIM-06a by netlist identity, which is weaker evidence and is recorded as such |
| 3 | ~~A-002 and D-003 against the 2026-08-02 measurement~~ | ~~G3~~ | **Closed 2026-08-11 (D-012) as a binary result, not a derivation.** Wet: **≈ 13…79 kΩ** across four sessions, three geometries and two vessels — the worst reading is **2.5× below FR-001's 200 kΩ** and **5.4× below the 428 kΩ trigger**. Dry: **OL**, against FR-002's 2 MΩ. **D-003 is accepted for this probe in this water, not validated in general** — the cell constant, the test water's conductivity and A-001's soft-water case (this probe would read ≈ 1.2 MΩ there and not trigger) stay unmeasured and are carried as a stated v1 limitation. FR-001/FR-002 are verified at bring-up, which is what their verification method said all along. **Original text, kept for the trail:** **Partly answered 2026-08-04:** gap 10 mm, immersion 4 mm, probe photographed and characterised (`probe-characterisation.md`). A-002 is superseded on geometry. **Still needed, and now the binding items:** (a) the reading at t ≈ 1 s and t ≈ 60 s — initial vs settled; (b) the conductivity of the test water, from the utility's published analysis or an EC pen. Without them the 120 kΩ cannot be used to re-derive the band, because it is ~20× higher than the measured geometry predicts. **2026-08-07: not advanced.** The P-7 attempt ran on the multimeter's own grabber hooks instead of the v2 probe, so it yields no cell constant and no conductivity. P-7 has to be re-run with the v2 probe connected, cut off the polystyrene, and the depth held by a weight rather than by hand |
| 6 | ~~The ~0.97 V lost to the Darlington floor and the D-007 Schottky sets NFR-001's corner~~ | ~~phase exit, G3~~ → **G1/G2 re-approval** | **Decided 2026-08-04 as D-009: option 3, the high-side PNP switch.** Recovers 0.65…0.69 V and puts the corner at **2.5 V** with AI-3035-TWT-3V-R, against ≈ 3.0 V on the low-side driver. Price: a second transistor type, two resistors (Rb3 = 2.2 kΩ, Reb = 4.7 kΩ), alarm current 2.40 → 5.42 mA, endurance ≈ 38 d → ≈ 17 d, and a false-alarm failure mode that is designed out but permanent in the topology. Rejected with reasons: reclaim D-007's ~0.19 V (kept separable, still available *in addition*); accept ≈ 3.0 V and fresh cells only; reopen D-002 for a third cell. **What remains is not a design question but a gate question** — NFR-001 was amended, so G1 needs re-confirmation and G2 needs re-approval before G3. Opened 2026-08-03 by the AI-3035 screen, closed 2026-08-04 by SIM-08 |
| 7 | ~~Rb3 = 1 kΩ was chosen on an advantage below the corner the design will have~~ | — | **Closed 2026-08-04 (SIM-08g/h): Rb3 = 2.2 kΩ.** Same 2.5 V corner, same zero false alarms over 360 runs, same 5.75 ms FR-007 response, 13…15 % less alarm current (≈ 17 d stuck-wet against ≈ 14 d). The value is *proposed*; the freeze itself is at G3 |
| 8 | ~~FR-007 response time on the high-side topology~~ | — | **Closed 2026-08-04 (SIM-08f).** 5.75 ms worst case over 144 runs against the low-side design's 5.7 ms — 0.57 % of the 1 s bound; release 16.45 ms against 5 s. Simulated, so FR-007 keeps its bench Test |
| 10 | ~~**The stated Rb3/Reb ratio rule excludes the frozen values**~~ | ~~G3~~ | **Closed 2026-08-09.** Both documents now state the usable region as the SIM-08d plateau {Rb3 ≤ 2.2 kΩ} × {Reb 2.2…4.7 kΩ} with the frozen pair named; `Reb ≲ 5.4 kΩ` kept as the off-state bound; the `Reb ≳ 5·Rb3` prediction kept in `sim-08-results.md` §SIM-08c, marked as a prediction. **This closes G3 blocker (b)** |
| 11 | ~~**The "~5× headroom" on Reb is quoted without an operating point**~~ | — | **Closed 2026-08-09.** Recomputed from `sim-08-verify-2k2.csv`: worst dry-state V_EB 5.871 mV over the 180 runs at ≥ 2.5 V and 231.99 mV at 2.0 V, against a ~500 mV onset → **85× in range, 2.2× at 2.0 V**, both now quoted with their corner in both documents. The origin of the 5× could not be reconstructed |
| 12 | ~~**IF-001's wet range (≈ 0.3 kΩ … ∞) is superseded**~~ | — | **Closed 2026-08-09.** Restated as ≈ **0.08 kΩ … ∞** against the built v3 probe: 215 Ω fully covered at the TrinkwV cap (facing pair) and ≈ 76 Ω at the outer-leg bracket. No design change — Rpart = 180 kΩ dominates either way (≈ 15.6 µA both ways, 0.12 % of the divider). The requirements-level source of the old figure is now open point 19 |
| 15 | ~~`L_face` is a photo estimate~~ | — | **Closed 2026-08-08**, same day: owner supplied gap ≈ 5 mm, U width 20 mm, leg length 30 mm, wire 0.6 mm. `L_face` = 30 mm, the full leg, because the probe lies flat. Answering it also surfaced the orientation finding — see the entry |
| 19 | ~~**`requirements.md` §Derived sizing still computes the wet floor from A-002's assumed 1 cm² wetted area**~~ | — | **Opened and closed 2026-08-09**, on the owner's instruction. Re-derived from the built v3 probe: 215 Ω at the TrinkwV cap (facing pair), ≈ 76 Ω with the outer-leg bracket → **~0.08 kΩ**, recorded in §Post-G1 Changes. **G1 not reopened** — nothing is stated in terms of the number and Rpart = 180 kΩ swamps the difference. The *detection* side of A-002 (20 kΩ worst case, ×10 margin, FR-001's 200 kΩ) is deliberately untouched and still waits on P-7 — see open point 3 |
| 20 | ~~**NFR-004 fails, and the requirement is not testable as written**~~ | ~~component selection~~ → **G1 re-confirmation** | **Decided 2026-08-09 as D-011: option (a).** Full BOM priced at $12.81, 4.3× the old €3. NFR-004 amended to **"< $15.00 at a stated reference source"** — Digi-Key, quantity 1, single prototype, USD list on the date of the check — against which it is **met** with $2.19 spare. The reference, not the number, was the substantive fix: as written the requirement named neither quantity nor source and could not be verified at all. ~~**G1 needs re-confirmation** (Must-level requirement, changed number, unit and verification method)~~ — **withdrawn 2026-08-11 (D-012): NFR-004 is demoted to a stated target, so there is no Must-level change left to re-confirm.** The finding that a cost figure naming neither quantity nor source cannot be verified at all is kept; only the gate consequence is dropped |
| 22 | ~~**The dry board is not open circuit**~~ | — | **Closed 2026-08-09 (evening).** Owner confirms the dry board reads **OL** between the electrodes; the 64–69 kΩ measured in air that morning was **residual moisture from the previous day's session**, corroborated by the same recording showing it collapse to OL and then 23–25 MΩ at 430 s as the board finished drying. No built-in defect. The step-0 pre-flight stays — a board used yesterday reads 65 kΩ today, which is worth catching — but the film-reading interpretations are not undermined by a permanent path |
