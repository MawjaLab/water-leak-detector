# Requirements

Sources: `docs/00-project-overview/README.md` (§Project Goal, §Expected Result, §Constraints, §Open Questions & Risks). Downstream documents (architecture, simulation, test reports) must reference the IDs defined here.

Verification wording follows the engineering-honesty terms: *Calculation*, *Simulation*, *Inspection* (datasheet/BOM/DRC/review), *Measurement*, *Test* (pass/fail on the bench).

## Assumptions

| ID    | Assumption | Basis | Confirmation |
| ----- | ---------- | ----- | ------------ |
| A-001 | Tap-water conductivity at the probes is ≥ 50 µS/cm (worst case: very soft water) | Typical European drinking water lies well above this; the German drinking water ordinance (TrinkwV, Annex 3) caps conductivity at 2790 µS/cm @ 25 °C, so the critical case for detection is the low end, assumed conservatively | ~~Measurement of real probe-path resistance in tap water, breadboard phase — must be done before G3~~ — **superseded 2026-08-11 (D-012): A-001 stays unmeasured in v1.** It is a stated limitation rather than an open task; see §Open Points. FR-001/FR-002 are verified at bring-up by resistor substitution and then tap water, as their verification method always specified |
| A-002 | Probe geometry: two bare conductors, ~1 cm apart, ~1 cm² wetted area each (cell constant ~1 cm⁻¹) | Geometry estimate for a small PCB-edge / wire probe pair | **Superseded on geometry, 2026-08-04.** The probe the owner built is two flat wire coils, 10 mm gap, 0.60 mm wire, 4 mm immersion — cell constant ≥ 2.8 cm⁻¹, i.e. at least 3× the assumed value. Full record, photographs and the open questions: `docs/03-hardware/probe-characterisation.md`. **A-002 is not yet re-written**, because the one resistance measurement carries two unknowns (water conductivity and cell constant) and is too high for either to explain — see D-003 |
| A-003 | Usable AA alkaline capacity ≥ 2200 mAh at ≤ 1 mA average drain | Typical alkaline datasheet figure; the exact cell and its datasheet are cited at component selection. **Re-read after D-009 (2026-08-04):** the figure is normally quoted to a 0.8–1.0 V/cell endpoint, and NFR-001's lower corner is now 1.25 V/cell, so less of it is usable. Not binding — see §Derived sizing | Component selection |
| A-004 | Indoor use, 5–40 °C; only the probes get wet | Use case per overview §Problem Statement | Defines scope, no confirmation needed |

**Derived sizing (Calculated):**

- Worst-case probe-path resistance (A-001, A-002): R = d / (σ · A) = 0.01 m / (5·10⁻³ S/m · 10⁻⁴ m²) = **20 kΩ**. With a ×10 margin for partial wetting, surface films and electrode effects → the circuit must trigger at ≤ **200 kΩ** (FR-001).
- Standby budget for ≥ 1 year (A-003): 2200 mAh / 8760 h ≈ **250 µA** (NFR-002).
- **Endpoint check after D-009 (Calculated, 2026-08-04).** Raising NFR-001's lower corner to 2.5 V means the device stops alarming at 1.25 V/cell rather than 1.0 V/cell, so only part of A-003's 2200 mAh is usable. It does not threaten NFR-002: the *simulated* worst-case standby is **54.80 µA (SIM-08g at the 2.0 V case, which is below the 2.5 V corner; inside the operating range the worst is 25.50 µA at 3.3 V)**, giving 2200 mAh / 54.80 µA ≈ 4.6 years to a full discharge on the conservative figure and ≈ 3 years even if only 70 % of the capacity lies above 1.25 V/cell *(corrected 2026-08-12: 54.89 µA is SIM-08**e**'s figure at Rb3 = 1 kΩ; SIM-08g, the frozen 2.2 kΩ design, is 54.80 µA. The operating point is now stated with it — a figure quoted without its corner is the F-2 defect this project already named once. Neither the arithmetic nor the conclusion changes)* — both far beyond the ≥ 1 year target, and beyond the point where alkaline self-discharge rather than load sets the limit. The 250 µA budget itself is unchanged. The usable fraction above 1.25 V/cell is an **assumption** until the cell datasheet is cited at component selection.
- **Minimum wet probe-path resistance — re-derived 2026-08-09 against the probe that was built (open point 19).** The original figure used A-002's assumed 1 cm² wetted area: at the TrinkwV conductivity cap of 2790 µS/cm (A-001 source), R = 0.01 m / (0.279 S/m · 10⁻⁴ m²) ≈ **360 Ω**, hence the ~0.3 kΩ carried since 2026-07-23. A-002 is superseded on geometry, so the figure now comes from the probe that exists (`docs/03-hardware/probe-v3-geometry.md` §3–§4): fully covered at the same 2790 µS/cm cap, K = 60.0 m⁻¹ gives **215 Ω** counting the facing leg pair alone, and ≈ **76 Ω** at the pessimistic end of the outer-leg bracket. Wet-state currents (sense path, electrolysis, alarm draw) are therefore sized for probe resistances down to **~0.08 kΩ** (architecture IF-001, SIM-01/SIM-05).
  - **No design consequence, and that is what makes the correction safe to apply now:** Rpart = 180 kΩ dominates the sense path at either value — 0.3 kΩ against 0.08 kΩ is 0.12 % of the divider, ≈ 15.6 µA either way. Nothing in the architecture or in any simulation reads this number as a constraint; it is a stated bound, and both the old and the new value are *Calculated* from a model that P-7 has yet to confirm.
  - **This deliberately does not touch the *detection* side of the same assumption.** The 20 kΩ worst case and the ×10 margin behind FR-001's 200 kΩ (first bullet above) rest on A-002 as well, and they are load-bearing — they set a Must-level threshold. They stay as written — and **as of 2026-08-11 (D-012) they stay as written permanently for v1**, because P-7 is descoped and nothing else will separate the water's conductivity from the probe's cell constant. **The wet floor could move on 2026-08-09 only because nothing depends on it; the trigger threshold cannot, because everything does** — so the 200 kΩ is now carried as an *accepted* threshold, justified by the binary measurement (D-003) rather than re-derived, with A-001's soft-water case as the stated exposure.
- Alarm current bound (NFR-003): 30 mA keeps a stuck-wet alarm running ≈ 3 days on the assumed capacity (2200 mAh / 30 mA ≈ 73 h) and sits in the typical rated range of 3 V active magnetic buzzers (≈ 20–30 mA) — confirmed against the real datasheet at component selection.
- Loudness target (NFR-007): 80 dB @ 10 cm is the common rating class of 3 V active buzzers; anything louder at 3 V needs a horn or boost stage — cost and complexity against NFR-004 with no learning value for the focus topic.

## Functional Requirements

| ID     | Requirement | Priority | Verification | Status |
| ------ | ----------- | --------:| ------------ | ------ |
| FR-001 | Alarm triggers when the probe-path resistance falls to ≤ 200 kΩ | Must | Test (resistor substitution, then tap water) | open |
| FR-002 | Alarm stays off for probe-path resistance ≥ 2 MΩ (false-alarm immunity, e.g. humidity/flux residue) | Must | Test (resistor substitution) | open |
| FR-003 | Buzzer sounds continuously while the trigger condition holds | Must | Test | open |
| FR-004 | Auto-reset: buzzer stops ≤ 5 s after the probe-path resistance rises back above the release threshold; no manual reset in v1 (D-001) | Must | Test | open |
| FR-005 | No audible chatter when the probe resistance moves slowly through the threshold region | Should | Test (potentiometer sweep) | open |
| FR-006 | Full function standalone on battery power (no lab supply, no external connection) | Must | Test | open |
| FR-007 | Alarm starts ≤ 1 s after water bridges the probes | Should | Test | open |

## Non-Functional Requirements

| ID      | Property | Target | Verification | Status |
| ------- | -------- | ------:| ------------ | ------ |
| NFR-001 | Supply voltage | 2×AA alkaline, 3.0 V nominal; **functional from 2.5 V to 3.3 V** (fresh cells sit near their ≈ 1.65 V/cell open-circuit voltage at µA loads; D-002). Lower corner raised from 2.0 V on 2026-08-04 — see D-009 and §Post-G1 Changes. **Detection (FR-001/FR-002) is unaffected and holds down to 2.0 V**; it is the *alarm* that cannot be delivered below 2.5 V | Test (lab-supply sweep) | open |
| NFR-002 | Standby current | ≤ 250 µA (→ ≥ 1 year on 2×AA, see derived sizing) | Measurement | open |
| NFR-003 | Alarm current | ≤ 30 mA **total battery current** during alarm, over the full NFR-001 supply range (worst case 3.3 V) | Measurement | open |
| NFR-004 | Parts cost per prototype — **target, not a requirement** (demoted 2026-08-11, D-012: nothing here is manufactured, so a per-unit cost budget has no addressee) | **< $15.00 at the reference source** (amended 2026-08-09 from "< €3"; see §Post-G1 Changes). **Reference source, without which the figure is not verifiable: Digi-Key, quantity 1, single prototype, list price in USD on the date of the BOM check.** Scope: components + perfboard; **excludes** cells, hookup wire and solder. Measured BOM 2026-08-09: **$12.81** | Calculation (BOM at the stated reference) — **informational; no gate depends on it** | **met** at the reference (2026-08-09) |
| NFR-005 | Assembly technology | THT only (brand decision DEC-011, phase 1) | Inspection (BOM/schematic) | open |
| NFR-006 | PCB design | 2 layers, standard low-cost fab design rules, IPC-2221 as guideline | Inspection (DRC + design review) | open |
| NFR-007 | Alarm loudness | Buzzer rated ≥ 80 dB @ 10 cm per its datasheet; the rating applies at the buzzer's nominal voltage — loudness below nominal (down to NFR-001's lower corner, 2.5 V after D-009) is unquantified and accepted (architecture risk table). No SPL meter available — datasheet value only, not measured | Inspection (datasheet) | open |

## Learning Requirements

| ID     | Learning objective | Evidence |
| ------ | ------------------ | -------- |
| LR-001 | Viewer understands that the water/probe path behaves as a variable resistance | Multimeter measurement of water resistance shown on camera; the DC reading drifts (electrode polarization) — the drift is anticipated in the script and used to introduce the electrolysis limitation (didactic notes in the series overview) |
| LR-002 | Viewer understands how a voltage divider turns a resistance change into a usable voltage | LTspice sweep + matching breadboard measurement shown side by side |
| LR-003 | Viewer can state the role of every fixed resistor in the final schematic | Dedicated video segment walking the schematic resistor by resistor |
| LR-004 | Viewer sees the complete development flow: simulation → breadboard → fab-ready KiCad design (3D render) → soldered perfboard; no fabrication in v1 | Video chapters follow the phase order in `PROJECT.md` |

## Decisions

| ID    | Decision | Justification | Consequence |
| ----- | -------- | ------------- | ----------- |
| D-001 | Auto-reset only; no latching alarm, no manual reset switch in v1 | Simplest topology keeps the episode focused on resistor roles (learning objective); a latching alarm is a candidate focus topic for another project | FR-004; one fewer switch and no feedback path in the architecture |
| D-002 | Supply is 2×AA (3.0 V nominal) | 1×AA (1.5 V) is below the operating window of common switching elements and 3 V buzzers; >2 cells adds cost and size without benefit; 3 V keeps everything safely SELV | NFR-001; component selection restricted to parts functional at the NFR-001 lower corner — 2.0 V as originally written, 2.5 V after D-009 |
| D-003 | Detection band: must trigger ≤ 200 kΩ, must not trigger ≥ 2 MΩ | Derived from A-001/A-002 with ×10 margin (see derived sizing); the gap between the two limits leaves room for tolerances and a release threshold | FR-001, FR-002; band is re-checked against the measured water resistance before G3 and may be revised there with documented justification. **Re-check attempted 2026-08-04 and not completed** — the probe geometry is now known but the 120 kΩ reading is ~20× higher than that geometry predicts in tap water, so it cannot yet be used to re-derive the band. Two measurements settle it (probe-characterisation §6). **The ×10 margin is already spent**: with this probe in this water the wet reading sits 1.7× under the FR-001 limit, and in A-001's worst-case soft water the same probe would read ≈ 1.2 MΩ and **not trigger at all**. **Resolved 2026-08-11 (D-012): the band is accepted as written for v1 and the re-derivation is descoped.** Both sides are answered by measurement for this probe in this water — wet ≈ 13…79 kΩ over four sessions (worst case 2.5× under FR-001's 200 kΩ, 5.4× under the 428 kΩ trigger), dry OL against FR-002's 2 MΩ. **This is acceptance for the measured water, not validation in general**: the cell constant and the water's conductivity stay unmeasured, and the soft-water exposure above stands as a documented v1 limitation |

## Constraints

- Budget, timeframe, tools, no-fabrication scope and IPC-2221 guideline: inherited unchanged from overview §Constraints.
- THT components only (brand decision DEC-011).
- Safety: battery-powered SELV only, no mains connection anywhere in the project.
- Probe electrolysis under DC excitation is an accepted v1 limitation (overview §Open Questions & Risks); it must be mentioned honestly in the video.
- Test equipment: the multimeter bought before the breadboard phase must provide a µA current range with low burden voltage (needed for NFR-002). The FR-005 sweep must reach the 2 MΩ region — a standard 1 MΩ potentiometer needs a series resistor, or use a resistor decade.

## Open Points

- A-001/A-002 (water conductivity, probe geometry) are **assumptions** until the breadboard-phase measurement; FR-001/FR-002 limits are provisional until then. **Status 2026-08-04:** the probe geometry is measured and photographed (`docs/03-hardware/probe-characterisation.md`); A-001 is still unmeasured, and it is now the binding unknown. **Status 2026-08-11 (D-012): A-001 stays unmeasured in v1 and this is now a stated limitation rather than an open task.** The detection band is accepted on the binary evidence (see D-003); FR-001 and FR-002 are verified at bring-up by resistor substitution and then tap water, as their verification method always specified.
- **New risk, opened 2026-08-04 — the alarm may cancel itself.** The probe carries ≈ 9 µA of DC for as long as the alarm sounds. If electrode polarisation raises the apparent probe resistance from the measured 120 kΩ past the 700 kΩ release threshold, the Schmitt releases while the water is still present (FR-003, FR-004). Headroom is 5.8×. **No simulation can find this** — MA-003 models the probe as pure ohmic with no electrode effects. ~~Bench test before G3.~~ **Moved 2026-08-11 (D-012) to bring-up:** FR-003 and FR-004 are bench Tests that sound the alarm on a wet probe by construction, so the mechanism shows up there with the real alarm current flowing. Not excluded, and not measured — observed drift to date is ≤ 2.3× against the 8.9× needed to release from the worst wet reading.
- **Condensation / film false alarm (decision-journal open point 13) — the one bench test still ahead of G3.** The calculated trigger film is 7.9 µm at 500 µS/cm on the built probe, and possibly 2.8 µm. Procedure: `probe-measurement-protocol.md` §P-8. Affects FR-002 and, if it fails, the detection threshold.
- Release threshold and hysteresis (FR-004/FR-005) are architecture topics — defined at G2, verified against these requirements.

## Post-G1 Changes

G1 was approved on 2026-07-22 against the previous revision of this document. Changes on 2026-07-23 (project review findings; **G1 re-confirmed 2026-07-25** against this revision):

- NFR-001: upper supply corner raised 3.2 V → 3.3 V (fresh-cell open-circuit voltage at µA loads).
- NFR-003: defined as *total battery current* at the worst-case supply corner (was ambiguous between buzzer branch and battery draw).
- NFR-007: rating point clarified — datasheet rating applies at nominal voltage; low-voltage loudness accepted as unquantified.
- Derived sizing: minimum wet probe-path resistance (~0.3 kΩ) added; justifications for the NFR-003 and NFR-007 targets documented. *(That figure was re-derived to ~0.08 kΩ on 2026-08-09 — see below.)*
- LR-001: DMM drift (electrode polarization) anticipated; §Constraints: test-equipment requirements (µA range, 2 MΩ sweep reach) added.

### 2026-08-04 — NFR-001 lower corner raised 2.0 V → 2.5 V (D-009)

**This is a second post-approval change to an approved requirement, and a larger one than the 2026-07-23 batch. G1 was re-confirmed against this revision by the owner on 2026-08-04.**

The 2.0 V lower corner was never met by any version of this design, and the simulation phase established why. It is not a component shortfall that a better part fixes:

- **SIM-06 (2026-07-28):** at a 2.0 V battery the circuit still *detects* correctly, but Q2 leaves saturation, the hysteresis collapses to 6 % of its 3.0 V value and the buzzer is left 0.456 V.
- **SIM-07 finding 4 (2026-08-03):** no driver in the architecture can alarm there. After the D-007 Schottky the rail is ≈ 1.79 V, and a Darlington floor of ~0.74 V leaves ~1.09 V. The corner fails on the *rail*, which no driver choice changes.
- **Buzzer screen, nine candidates (2026-08-03):** the best available THT active piezo, AI-3035-TWT-3V-R, has a 2.0 V minimum operating voltage — effectively the floor of what the class offers — and still had only 50 mV of headroom at *nominal* supply. No datasheet closes the gap.
- **SIM-08 (2026-08-04):** the high-side PNP switch of D-009 recovers 0.65 V of the drop and puts the worst-corner alarm at **2.5 V**, verified over 360 runs of supply × temperature × ±5 % tolerance × β.

**What the change costs the user, stated plainly:** the detector stops alarming at 1.25 V/cell instead of 1.0 V/cell. 2×AA alkaline spends most of its usable life above that, so the practical loss is the last stretch of the discharge curve — the same trade the architecture risk table anticipated on 2026-07-25 ("raising the battery cutoff from 2.0 V toward ≈ 2.2 V costs only the steep last stretch"). The realised figure is 2.5 V rather than 2.2 V.

**What does *not* change:** detection. FR-001 and FR-002 hold at every corner from 2.0 V (SIM-06a), so below 2.5 V the device still senses water and still fails safe in the sense that matters here — it goes quiet rather than silently mis-detecting. It does *not* announce that it has gone quiet; low-battery indication is out of scope for v1 (architecture §System Boundary), and that is now a more consequential exclusion than it was. Recorded as a risk, not resolved.

**Rejected alternatives** (full reasoning in `decision-journal.md`, open point 6): reclaim D-007's Schottky (worth ~0.19 V, reverses a deliberate safety decision, and 2.3 V still is not 2.0 V); accept a ≈ 3.0 V corner, i.e. fresh cells only — the worst option for the product; reopen D-002 for a third cell — costs a cell, a holder and re-verification of every corner, to buy a range the product does not need.

### 2026-08-09 — NFR-004 amended: "< €3" → "< $15.00 at a stated reference source" (open point 20)

**The fourth post-approval change, and the second with teeth.** NFR-004 asked for < €3 per prototype. The first BOM ever priced against it comes to **$12.81** at Digi-Key quantity 1 — **4.3× over** — and the buzzer alone is $4.29, more than the whole budget by itself.

**The amendment is not primarily about the number.** As written, NFR-004 named a figure and **neither a quantity nor a source**, so it was not a testable requirement at all: the same BOM costs wildly different amounts at quantity 1 versus quantity 10, and at a broadline distributor versus a hobby shop. Every other NFR here names its condition — NFR-003 says "worst case 3.3 V", NFR-002 says "≤ 250 µA", NFR-007 names its distance and rating point. NFR-004 was the one cost requirement in the document and the only one that could not be checked, and nobody noticed until something tried to check it. **The reference is the substantive change; the number follows from it.**

**What was chosen:** Digi-Key, quantity 1, single prototype, list price in USD on the date of the BOM check, components + perfboard, excluding cells, hookup wire and solder. Digi-Key because the owner set it as the BOM reference on 2026-08-09; quantity 1 because that is what "per prototype" means; USD because that is the currency actually checked, and converting invents a rate the requirement would then depend on.

**What the reference costs in honesty, stated plainly: quantity 1 at a broadline distributor is close to the most expensive way to buy these parts.** The priced lines already fall 20–73 % at quantity 10. So $15.00 is a *verifiable* ceiling, not a claim about what the circuit is worth, and it should not be quoted as "this project costs $15" without the condition attached. The figure a viewer reproducing the build would pay is lower and is not what this requirement measures.

**What the BOM says about where the money is, which was not visible before it was priced:** the buzzer ($4.29) and the perfboard ($3.49) are **61 % of the cost, and each one alone exceeds the old €3 budget**. The eight resistors — the focus topic of the entire episode (LR-003) — are **$0.80, about 6 %**. The parts the project is *about* are nearly free; the cost sits in the transducer and the substrate.

**Rejected alternatives** (full reasoning in `decision-journal.md`, open point 20): keep €3 and reopen the buzzer — the nine-candidate screen and SIM-08 make AI-3035 the part that reaches the 2.5 V corner, so this reopens D-010 and probably NFR-001; re-price the same BOM at a hobby distributor — likely to fit, but it changes the source rather than fixing the missing reference, and the reference is the actual defect; accept and record the overrun — leaves a Must-level requirement failed going into G3 with nothing learned.

~~**Gate status: G1 needs re-confirmation.** This amends a requirement, changes its unit and changes its verification method. Recorded with the evidence; **not re-approved here.**~~

**Superseded 2026-08-11 (D-012): the re-confirmation is withdrawn and NFR-004 is demoted to a stated target.** A per-unit cost budget is binding on something that gets manufactured; v1 is explicitly a no-fab learning build (LR-004). Everything above stays on the record — the missing-reference finding, the $12.81, and where the money actually sits — because that is the teachable part. What is dropped is the gate consequence.

### 2026-08-09 — Minimum wet probe-path resistance re-derived, ~0.3 kΩ → ~0.08 kΩ (open point 19)

**A third post-approval change, and much the smallest of the three.** §Derived sizing computed the wet floor from A-002's assumed 1 cm² wetted area, an assumption superseded on geometry since 2026-08-04. It is now computed from the built v3 probe: **215 Ω** at the TrinkwV conductivity cap counting the facing leg pair, ≈ **76 Ω** with the outer-leg bracket of `probe-v3-geometry.md` §4.

**Nothing depends on the number.** Rpart = 180 kΩ dominates the sense path at either value (0.12 % of the divider, ≈ 15.6 µA both ways), no simulation reads it as a constraint, and no requirement is stated in terms of it. It was corrected because it was the last live number still produced by the superseded geometry — a documentation defect of the same class as open points 10–12, not a design change. **No re-simulation, no gate consequence, and G1 is not reopened by it.**

**What it does not change, stated because the two look alike.** The 20 kΩ worst case and the ×10 margin behind FR-001's 200 kΩ rest on A-002 as well and are untouched. They set a Must-level threshold, so they wait for P-7 and the D-003 reconciliation rather than for arithmetic. The difference is not how well each is known — both are Calculated from the same unvalidated model — but what rests on them. *(P-7 was descoped on 2026-08-11 — see below. The thresholds still stand unchanged; what changed is that they are now accepted on measured behaviour rather than pending a re-derivation.)*

### 2026-08-11 — NFR-004 demoted to a target; the detection band accepted rather than re-derived (D-012)

**A scope decision, not an engineering finding, and it is recorded here because it changes what two requirements mean.** The owner's judgement is that the project had drifted from a learning project into a product programme: since 2026-08-05 the phase produced four failed measurement sessions and no number the design needed, while the schematic, KiCad and PCB phases the series exists to teach had not started. Full reasoning and the alternatives in `decision-journal.md`, entry 2026-08-11.

**NFR-004 becomes a target.** A parts-cost budget binds something that is manufactured; v1 is a no-fab build by scope (LR-004, 2026-07-21). The requirement's content is unchanged and still met at $12.81 — it simply no longer gates anything, and **the G1 re-confirmation that D-011 called for is withdrawn.** This is the fourth post-approval change to this document.

**D-003's band is accepted, not re-derived.** FR-001's 200 kΩ and FR-002's 2 MΩ keep their values. Their justification changes from *"×10 margin on A-002, pending re-derivation from a measured cell constant"* to *"×10 margin on A-002, and confirmed as a binary result on the built probe in the test water"* — wet ≈ 13…79 kΩ across four sessions, dry OL. **This is not validation.** The cell constant and the water's conductivity stay unmeasured; A-001's soft-water case, in which this probe reads ≈ 1.2 MΩ and does not trigger, is a documented v1 limitation and must be stated as such in the video. **G1 is not reopened:** no Must-level requirement changes its value, its unit or its verification method here.
