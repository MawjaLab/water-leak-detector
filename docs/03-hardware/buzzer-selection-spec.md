# Buzzer Selection Specification (BZ1)

Component specification for the alarm transducer, derived from the requirements, the architecture and the simulation results. It exists because nine candidates were screened on 2026-08-03 against criteria spread over four documents (`requirements.md`, `system-architecture.md`, `simulation-plan.md`, `decision-journal.md`), which made every screen a re-derivation. This document is the single reference for the next screen.

Verification wording follows the engineering-honesty terms: *Calculated*, *Simulated*, *Inspected*, *Measured*, *Validated*. Where a figure is a placeholder awaiting an owner decision it is marked **Planned**.

**Status (2026-08-04): part selected — AI-3035-TWT-3V-R (D-010).** Nine candidates were rejected against the low-side driver (§7). SIM-08 then showed that the blocking parameter — headroom, not the buzzer — was a property of the driver: the high-side PNP switch adopted as D-009 recovers 0.65…0.69 V and brings **AI-3035-TWT-3V-R inside every criterion in §2**, with 234 mV of headroom at the amended 2.5 V corner against BZ-06's 200 mV. This document keeps its full form because the criteria and the method in §4 are what a *re-*selection would need — at bring-up, at v2, or if the part goes end-of-life. Open against the selected part: BZ-12 (price, unchecked), BZ-13 (Ø30 × 20.1 mm is large), BZ-14 (15 mm pin pitch is off the 2.54 mm grid).

---

## 1. Where the buzzer sits

**After D-009 (2026-08-04):**

```
V_bat ──▶ D-007 Schottky ──▶ rail ──▶ Q4 PNP high-side switch ──▶ BUZZER ──▶ GND
          ≈ 0.19 V                    ≈ 0.05 V (49 mV worst corner)
```

**Before D-009**, for comparison — this is the chain the nine-candidate screen in §7 was run against:

```
V_bat ──▶ D-007 Schottky ──▶ rail ──▶ Darlington (2× 2N3904) ──▶ BUZZER ──▶ GND
          ≈ 0.19 V                    ≈ 0.74 V structural floor
```

The buzzer never sees the battery voltage. On the low-side driver the Schottky and the Darlington floor took **≈ 0.93 V** between them at ≈ 2.4 mA (Simulated, SIM-07c), rising to ≈ 0.97 V at ≈ 2.9 mA — which is why every criterion below reads tighter than it looks, and why eight of the nine candidates in §7 never had a chance. On the high-side switch the same chain costs **≈ 0.24 V**. The criteria did not change; the headroom did.

The driver output is a **static DC level**, not a waveform. This single fact rejects every passive transducer (§4.3) and is not negotiable inside the current architecture — D-004 permits discrete oscillators but adding one is a new architecture block, which reopens G2 (rejected 2026-08-03).

---

## 2. Hard criteria — a part failing any one of these is rejected

| ID | Parameter | Required | Source | Verification |
| -- | --------- | -------- | ------ | ------------ |
| BZ-01 | Drive type | **Active** — self-oscillating / internally driven, operating from a DC level with no external clock | FR-003, MA-002, D-008, SIM-07 finding 2 | Inspection |
| BZ-02 | Technology | **Piezo** | D-008 (magnetic types sit at 10–50 mA, piezo at 1–5 mA — confirmed across the nine datasheets in §7) | Inspection |
| BZ-03 | Sound output | Continuous tone while energised | FR-003 | Inspection |
| BZ-04 | Rated / nominal voltage | 3 VDC nominal; operating range must include 3.0 V | D-002, NFR-001 | Inspection |
| BZ-05 | **Minimum operating voltage** | **≤ the ceiling in §3**, with the margin of BZ-06 | NFR-001, SIM-07 finding 4 | Inspection |
| BZ-06 | Headroom margin at the chosen lower corner | ≥ **0.20 V** above the part's own V_min (**Planned** — see §3.3) | SIM-06 corner spread | Inspection, then Simulation (SIM-06 re-run) |
| BZ-07 | Current draw | ≤ **3 mA**, **evaluated at the voltage the buzzer actually sees**, not at its rated voltage (§4.1) | MA-002 (revised), NFR-003, D-008 | Inspection (typical curve), then Measurement at bring-up |
| BZ-08 | Sound pressure level | ≥ **80 dB @ 10 cm**, per datasheet, at the part's rated voltage | NFR-007 | Inspection only — no SPL meter available (NFR-007) |
| BZ-09 | Mounting technology | **THT**, no SMD | NFR-005, DEC-011 | Inspection |
| BZ-10 | Operating temperature | Range must cover **5–40 °C** | A-004 | Inspection |
| BZ-11 | Terminals | Two pins, polarity marked (active DC buzzers are polarised) | Assembly, silkscreen | Inspection |

### Notes on individual rows

**BZ-03.** FR-003 says "sounds continuously while the trigger condition holds". A self-pulsing or warbling part arguably satisfies the *intent* (audible for as long as the condition holds) and would lower the average current, but it changes the alarm-current model and the perceived loudness. Treated as a hard reject here to keep the model honest; if a strong pulsing candidate appears, that is an owner decision, not a silent substitution.

**BZ-07.** The ≤ 3 mA figure is MA-002's class definition, modelled at 1 kΩ ≈ 2.4 mA at the 3.3 V corner. Consequences at 3 mA: NFR-003 **10 %** used (3 mA of 30 mA), stuck-wet endurance **≈ 31 days** (2200 mAh / 3 mA, A-003) against the ≈ 3 days of the previously assumed 25 mA class.

**BZ-08.** The rating point matters as much as the number. A figure quoted at 1.0 W / 50 cm (a speaker rating) or at a voltage the circuit cannot deliver is not evidence for NFR-007. NFR-007 already accepts that loudness below the rated voltage is unquantified — that concession was written for a 3 V-nominal part run down toward 2.0 V, **not** for a 5 V part run at half its rating (rejection of ASI09N40MTRQ, §7).

**BZ-09.** Not only a brand rule: the breadboard-prototype phase cannot hold an SMD block, and the v1 deliverable is a soldered perfboard build.

---

## 3. The binding parameter: minimum operating voltage

### 3.1 What the buzzer actually sees — on the low-side driver (historical)

**This is the table the nine-candidate screen was run against, kept because it is what made eight of the nine impossible.** It is superseded for selection purposes by §3.2's ceiling table for the adopted high-side driver. At MA-002's 1 kΩ model load (Simulated, SIM-07c / `sim-07-driver.csv`; the 3.3 V row read from the 2.40 mA alarm current):

| Battery | Buzzer sees | ⇒ a part is usable at this battery voltage only if its V_min is ≤ |
| ------: | ----------: | ---------------------------------------------------------------: |
| 3.3 V (NFR-001 upper corner) | 2.400 V | 2.40 V |
| 3.0 V (nominal) | 2.067 V | 2.07 V |
| 2.8 V | 1.872 V | 1.87 V |
| 2.6 V | 1.677 V | 1.68 V |
| 2.4 V | 1.483 V | 1.48 V |
| 2.0 V (NFR-001 lower corner *as written until 2026-08-04*) | 1.094 V | 1.09 V |

Two thresholds followed directly, and both are why the screen failed:

- **V_min > 2.07 V ⇒ the part cannot alarm at nominal supply.** Reject without further reading.
- **V_min > 1.48 V ⇒ the detector goes silent above 2.4 V of battery.** 2×AA alkaline spends most of its usable life between 2.4 V and 3.0 V, so such a part yields a detector that alarms for the first weeks of cell life and then stops — the worst available failure mode for this product.

**Target at the time: V_min ≤ 1.5 V** — known to exist in the magnetic class (GMD0955YB, §7) and never found in a THT piezo. **It was the wrong target**: D-009 changed the chain instead, and the requirement became V_min ≤ 2.23 V, which AI-3035 meets with room to spare. Kept as written because the reasoning was correct for the circuit it was reasoning about.

### 3.2 Why this was not simply "find a lower V_min" — and what was decided instead

The best THT active piezo found reaches **V_min = 2.0 V** (AI-3035-TWT-3V-R) — equal to NFR-001's lower corner as then written, and effectively the floor of what the class offers. It still failed, by 50 mV, because the low-side driver chain spends ~0.97 V. **No buzzer datasheet fixes that.** The required V_min therefore depended on an architecture decision, which was open point 6 and is now **D-009: the high-side PNP switch** (row 3 below, adopted 2026-08-04):

| Open-point-6 option | Buzzer gains | Required V_min at a 2.4 V corner | Required V_min at a 2.0 V corner |
| ------------------- | -----------: | -------------------------------: | -------------------------------: |
| Low-side Darlington (as at 2026-08-03) | — | ≤ 1.48 V | ≤ 1.09 V |
| Reclaim D-007's Schottky | ≈ +0.19 V | ≤ 1.67 V | ≤ 1.28 V |
| **High-side PNP switch — ADOPTED as D-009, verified in SIM-08 (2026-08-04)** | **+0.647 V at 2.4 V; see note** | **≤ 2.13 V** | ≤ 0.91 V — *the gain does not reach here* |
| Accept a ≈ 3.0 V corner (fresh cells only) | — | n/a | n/a — requirement changes instead, to ≤ 2.07 V at nominal |
| Reopen D-002 (supply) | scales with the new supply | — | — |

Row 2 is a **Calculated** first-order estimate. Row 3 is **Simulated**: `sim-08-results.md`, 360 corner runs at the chosen **Rb3 = 2.2 kΩ / Reb = 4.7 kΩ** with the AI-3035 load, worst corner over supply × temperature × ±5 % tolerance × β. It replaces the earlier line in this table, which recorded the option as having no candidate on the strength of SIM-07's rejection of the single NPN — an argument that holds for low-side switches only, because a high-side PNP is referenced to the rail rather than to ground.

**Note on row 3's last column.** The recovery is not uniform across the supply range: below ≈ 2.2 V of battery the PNP leaves saturation and the high-side switch is *worse* than the low-side one (0.915 V to the buzzer at 2.0 V, against 1.094 V). That is why the 2.0 V column reads ≤ 0.91 V. It changes nothing in practice — the option's whole point is that it puts the corner at 2.5 V, so 2.0 V is outside the operating range either way — but the row would be misleading without it. The full worst-corner ceiling table for this configuration:

| Battery | Worst-corner buzzer voltage | ⇒ usable only if V_min ≤ |
| ------: | --------------------------: | -----------------------: |
| 3.3 V | 3.040 V | 3.04 V |
| 3.0 V | 2.740 V | 2.74 V |
| **2.5 V** (proposed corner) | **2.234 V** | **2.23 V** |
| 2.4 V | 2.130 V | 2.13 V |
| 2.2 V | 1.903 V | 1.90 V |
| 2.0 V | 0.915 V | 0.91 V |

**What row 3 did to this specification: BZ-05 is satisfied by a part already screened.** AI-3035-TWT-3V-R (V_min 2.0 V) clears the BZ-06 margin at a **2.5 V** battery on the high-side driver, against ≈ 2.97 V on the low-side one — 234 mV of headroom against the required 200 mV. The nine-candidate search in §7 never needed a tenth candidate; it needed a different question. Selected as **D-010**. The costs are a second transistor type, two resistors, alarm current 2.40 → 5.42 mA (endurance ≈ 38 d → ≈ 17 d), and a false-alarm failure mode that is designed out but permanent in the topology.

### 3.3 Margin (BZ-06)

A 50 mV margin was judged insufficient and is the reason AI-3035-TWT-3V-R was rejected: SIM-06 showed that ±5 % component tolerance, the 5–40 °C range and the β sweep each move the operating point by more than that on their own. The **≥ 0.20 V** figure in BZ-06 is **Planned**, not derived — SIM-06 was run with the 130 Ω buzzer, so the corner spread at the ≤ 3 mA class is not yet quantified. The SIM-06 re-run with the selected part's model replaces this placeholder with a simulated number.

---

## 4. Evaluation method — three rules that decide screens correctly

### 4.1 Read current at the operating voltage, not at the rated voltage

AI-3035-TWT-3V-R is specified at **9 mA max**, which reads as 3× over budget. That maximum is quoted at 3 V *applied to the buzzer*, which this circuit never delivers. Its typical curve gives ≈ 4.4 mA at 3 V and ≈ 2.9 mA at 2 V (graph read), so at the ≈ 2.05 V it would actually sit at, typical draw is **≈ 2.9 mA — inside BZ-07**. Read the headline and the part is rejected wrongly; read the curve at the real operating point and it passes.

**Rule: BZ-07 is evaluated from the datasheet's typical current-vs-voltage curve, at the voltage from the §3.1 table.** A part with no such curve can only be judged by its maximum, which is a conservative reject.

### 4.2 Check the rating point of the SPL figure

See BZ-08. Record the voltage and distance alongside the number, always.

### 4.3 Identifying active vs. passive — the tells, confirmed across nine datasheets

Product naming does **not** separate these. Six of nine candidates were passive; "SPEAKER", "Transducer", and even "GT MAGNETIC BUZZER" all appeared on passive parts, and the one active magnetic part was identified only by 有源 ("active") on a Chinese-language sheet.

| Passive — needs an external AC drive, **reject** | Active — internally driven, **candidate** |
| ------------------------------------------------ | ----------------------------------------- |
| Rated in **Vp-p / Vo-p / Vpk** | Rated in **VDC** |
| States the element's impedance — coil resistance (magnetic) or capacitance (piezo, 21–25 nF in the parts screened) | No element-impedance spec |
| States a **rated frequency** the drive must supply | Frequency quoted as an *output* property ("oscillation frequency") |
| Function generator or amplifier in the measurement setup | Battery and ammeter in the measurement setup |

Two naming signals that did hold: **"Transducer" in the part name was passive in all five cases** where it appeared, and **PUI Audio's prefix is the attribute — `AI-` = Audio Indicator (internally driven), `AT-` = Audio Transducer (externally driven)**. "Buzzer" is unreliable in both directions.

---

## 5. Should-level criteria

| ID | Parameter | Preferred | Reason |
| -- | --------- | --------- | ------ |
| BZ-12 | Unit price | ≤ **€1.50** (**Planned** allocation — NFR-004 is < €3 for the *whole* prototype and the buzzer is the most expensive single part; the split needs owner confirmation at BOM roll-up) | NFR-004 |
| BZ-13 | Body size / mass | ≤ ~20 mm diameter, ≤ ~5 g (**Planned**, from perfboard practicality — not derived from a requirement) | Ø30 × 20.1 mm / 8 g was flagged as large for this build |
| BZ-14 | Pin pitch | A multiple of **2.54 mm** | Perfboard grid; otherwise the leads must be bent, and a custom KiCad footprint is needed (NFR-006) |
| BZ-15 | KiCad footprint | Exists in the standard libraries, or is trivially derivable from the drawing | NFR-006, schematic phase |
| BZ-16 | Availability | Stocked at a distributor shipping to the maintainer, in single quantities | Not reel-only (ASI09N40MTRQ ships on 600-piece reels) |

---

## 6. How to search for it

The intersection none of the nine candidates occupied. Digi-Key and Mouser both carry the active/passive attribute directly, which is the filter that product names fail to provide:

- Category: **Buzzers / Audio Indicators**
- Type: **Indicator, Internally Driven** (Mouser: "Internally Driven"; Digi-Key: "Indicator")
- Technology: **Piezo**
- Voltage rating: **DC**, range including 3 V, and **lowest available minimum**
- Mounting: **Through Hole**
- Current: **≤ 5 mA** rated (then apply §4.1 to the curve — do not pre-filter at 3 mA, or AI-3035-class parts are excluded wrongly)
- Sort by minimum operating voltage ascending; V_min is the binding parameter, so screen it first.

---

## 7. Screening record — nine candidates, all rejected (Inspected, 2026-08-03)

Datasheets in `docs/03-hardware/`. Full reasoning per part in `docs/00-project-overview/decision-journal.md` (five entries dated 2026-08-03).

| Part | Technology | Active | THT | V_min | Current | SPL | Rejected on |
| ---- | ---------- | ------ | --- | ----- | ------- | --- | ----------- |
| CLS0271M-L152 | speaker, 8 Ω | no | leads | — | ~56 mA in-circuit | 89 dB @ 1 W / 50 cm | passive; 8 Ω vs. BZ-07; no V_min |
| AT-1220-TT-11-R | magnetic | no | yes | — | 10 mA max | 78 dBA | passive; SPL |
| GT-111P | magnetic | no | yes | — | 15 mA max | 80 dB | passive |
| GMD0955YB | magnetic | **yes** | yes | **1.5 V** | 50 mA max, ≈ 16 mA @ 3 V | 80 dB min | current — 5× over BZ-07 |
| PT-2707 | piezo | no | yes | — | 2 mA max | 80 dB | passive (3.0 Vp-p, 2 kHz) |
| AT-2440-TWT-R | piezo | no | yes | — | 1 mA max | 80 dBA | passive (3 Vp-p, 4 kHz) |
| AT-1740-TT-3-R | piezo | no | yes | — | 1 mA | 78 dBA | passive; SPL |
| ASI09N40MTRQ | not stated | **yes** | **no** | 2.5 V | 2 mA max @ 5 V | 80 dB @ 5 V | SMD; V_min; a 5 V part |
| **AI-3035-TWT-3V-R** | **piezo** | **yes** | **yes** | **2.0 V** | ≈ 2.9 mA @ 2 V | 100 dB @ 3 V | **headroom only — 50 mV of margin (BZ-06)** |

The last row is the informative one: it satisfies **every categorical criterion** — BZ-01 through BZ-04 and BZ-07 through BZ-11 — and fails only on §3.2. That is what moved the constraint off the buzzer and onto the driver.

---

## 8. What the selected part must feed back into the design

1. **MA-002** — replace the 1 kΩ resistive model with an equivalent resistance taken at the real operating point (V_buzzer / I_buzzer from the typical curve), and record the switching-load caveat below.
2. ~~**SIM-06 re-run** — mandatory before G3.~~ **Done 2026-08-04 (SIM-08e/08g).** The full SIM-06 bracket was re-run at the selected part's 690 Ω equivalent on the final topology, so the alarm and standby rows are re-run rather than carried over; **the detection-band rows are carried over from SIM-06a by netlist identity**, which is weaker evidence and is recorded as such.
3. **NFR-001** — the lower corner is fixed by the part's V_min together with the open-point-6 decision, and is written back into `requirements.md` with its justification.
4. **BOM / NFR-004** — unit price against BZ-12.
5. **Bring-up** — alarm current measured (NFR-003), audible check across the supply sweep. NFR-007 stays Inspection-only.

## 9. Open risks

| # | Risk | Effect |
| - | ---- | ------ |
| 1 | **An active buzzer is a switching load, not a resistor** (MA-002's standing caveat). Its internal oscillator draws current in pulses; the datasheet figure is an average. Peak current raises the Darlington's instantaneous drop above the modelled floor, which is exactly where the design is tight | May cost additional margin at the lower corner; may require a decoupling capacitor across the buzzer or the rail — an extra part against NFR-004 |
| 2 | The Darlington floor of 0.698–0.740 V is a **model** figure (`QNSIM`), not the real pair's V_BE + V_CE(sat) at ~2 mA | Every voltage in §3.1 shifts with it; now load-bearing for the architecture decision, not only for the alarm rows |
| 3 | A datasheet "minimum operating voltage" may be the *running* minimum rather than the voltage at which oscillation **starts** | A part could pass BZ-05 and still fail to start at the lower corner. Check the wording; confirm by Measurement at bring-up |
| 4 | SPL is Inspection-only throughout v1 (no meter) | NFR-007 cannot be validated in v1 — stated openly, per the honesty rules |
