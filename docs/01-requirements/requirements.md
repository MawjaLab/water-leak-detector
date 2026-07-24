# Requirements

Sources: `docs/00-project-overview/README.md` (§Project Goal, §Expected Result, §Constraints, §Open Questions & Risks). Downstream documents (architecture, simulation, test reports) must reference the IDs defined here.

Verification wording follows the engineering-honesty terms: *Calculation*, *Simulation*, *Inspection* (datasheet/BOM/DRC/review), *Measurement*, *Test* (pass/fail on the bench).

## Assumptions

| ID    | Assumption | Basis | Confirmation |
| ----- | ---------- | ----- | ------------ |
| A-001 | Tap-water conductivity at the probes is ≥ 50 µS/cm (worst case: very soft water) | Typical European drinking water lies well above this; the German drinking water ordinance (TrinkwV, Annex 3) caps conductivity at 2790 µS/cm @ 25 °C, so the critical case for detection is the low end, assumed conservatively | Measurement of real probe-path resistance in tap water, breadboard phase — must be done before G3 |
| A-002 | Probe geometry: two bare conductors, ~1 cm apart, ~1 cm² wetted area each (cell constant ~1 cm⁻¹) | Geometry estimate for a small PCB-edge / wire probe pair | Fixed at probe design (schematic phase) |
| A-003 | Usable AA alkaline capacity ≥ 2200 mAh at ≤ 1 mA average drain | Typical alkaline datasheet figure; the exact cell and its datasheet are cited at component selection | Component selection |
| A-004 | Indoor use, 5–40 °C; only the probes get wet | Use case per overview §Problem Statement | Defines scope, no confirmation needed |

**Derived sizing (Calculated):**

- Worst-case probe-path resistance (A-001, A-002): R = d / (σ · A) = 0.01 m / (5·10⁻³ S/m · 10⁻⁴ m²) = **20 kΩ**. With a ×10 margin for partial wetting, surface films and electrode effects → the circuit must trigger at ≤ **200 kΩ** (FR-001).
- Standby budget for ≥ 1 year (A-003): 2200 mAh / 8760 h ≈ **250 µA** (NFR-002).
- Minimum wet probe-path resistance: at the TrinkwV conductivity cap of 2790 µS/cm (A-001 source), the same geometry gives R = 0.01 m / (0.279 S/m · 10⁻⁴ m²) ≈ **360 Ω**; a larger wetted area lowers this further. Wet-state currents (sense path, electrolysis, alarm draw) are therefore sized for probe resistances down to **~0.3 kΩ** (architecture IF-001, SIM-01/SIM-05).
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
| NFR-001 | Supply voltage | 2×AA alkaline, 3.0 V nominal; functional from 2.0 V to 3.3 V (fresh cells sit near their ≈ 1.65 V/cell open-circuit voltage at µA loads; D-002) | Test (lab-supply sweep) | open |
| NFR-002 | Standby current | ≤ 250 µA (→ ≥ 1 year on 2×AA, see derived sizing) | Measurement | open |
| NFR-003 | Alarm current | ≤ 30 mA **total battery current** during alarm, over the full NFR-001 supply range (worst case 3.3 V) | Measurement | open |
| NFR-004 | Parts cost per prototype | < €3 (components + perfboard; excl. battery and tools) | Calculation (BOM) | open |
| NFR-005 | Assembly technology | THT only (brand decision DEC-011, phase 1) | Inspection (BOM/schematic) | open |
| NFR-006 | PCB design | 2 layers, standard low-cost fab design rules, IPC-2221 as guideline | Inspection (DRC + design review) | open |
| NFR-007 | Alarm loudness | Buzzer rated ≥ 80 dB @ 10 cm per its datasheet; the rating applies at the buzzer's nominal voltage — loudness below nominal (down to 2.0 V) is unquantified and accepted (architecture risk table). No SPL meter available — datasheet value only, not measured | Inspection (datasheet) | open |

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
| D-002 | Supply is 2×AA (3.0 V nominal) | 1×AA (1.5 V) is below the operating window of common switching elements and 3 V buzzers; >2 cells adds cost and size without benefit; 3 V keeps everything safely SELV | NFR-001; component selection restricted to parts functional at 2.0 V |
| D-003 | Detection band: must trigger ≤ 200 kΩ, must not trigger ≥ 2 MΩ | Derived from A-001/A-002 with ×10 margin (see derived sizing); the gap between the two limits leaves room for tolerances and a release threshold | FR-001, FR-002; band is re-checked against the measured water resistance before G3 and may be revised there with documented justification |

## Constraints

- Budget, timeframe, tools, no-fabrication scope and IPC-2221 guideline: inherited unchanged from overview §Constraints.
- THT components only (brand decision DEC-011).
- Safety: battery-powered SELV only, no mains connection anywhere in the project.
- Probe electrolysis under DC excitation is an accepted v1 limitation (overview §Open Questions & Risks); it must be mentioned honestly in the video.
- Test equipment: the multimeter bought before the breadboard phase must provide a µA current range with low burden voltage (needed for NFR-002). The FR-005 sweep must reach the 2 MΩ region — a standard 1 MΩ potentiometer needs a series resistor, or use a resistor decade.

## Open Points

- A-001/A-002 (water conductivity, probe geometry) are **assumptions** until the breadboard-phase measurement; FR-001/FR-002 limits are provisional until then.
- Release threshold and hysteresis (FR-004/FR-005) are architecture topics — defined at G2, verified against these requirements.

## Post-G1 Changes

G1 was approved on 2026-07-22 against the previous revision of this document. Changes on 2026-07-23 (project review findings; **G1 re-confirmed 2026-07-25** against this revision):

- NFR-001: upper supply corner raised 3.2 V → 3.3 V (fresh-cell open-circuit voltage at µA loads).
- NFR-003: defined as *total battery current* at the worst-case supply corner (was ambiguous between buzzer branch and battery draw).
- NFR-007: rating point clarified — datasheet rating applies at nominal voltage; low-voltage loudness accepted as unquantified.
- Derived sizing: minimum wet probe-path resistance (~0.3 kΩ) added; justifications for the NFR-003 and NFR-007 targets documented.
- LR-001: DMM drift (electrode polarization) anticipated; §Constraints: test-equipment requirements (µA range, 2 MΩ sweep reach) added.
