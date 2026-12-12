# Component Selection — Results

Status: **Inspected** for every value read from a datasheet, **Calculated** where a value is derived from one. Nothing here is measured. Each entry names the document, its revision and the page the number came from, per the project's honesty rules.

**What this document is.** `component-selection-worksheet.xlsx` says which numbers to look up and `component-acceptance-limits.md` says what each is allowed to be. This one records what the datasheets actually said and what the verdict is. It is appended to as parts are checked.

**Reading order** follows `component-acceptance-limits.md` §What this changes about the reading order: Q4 V_CE(sat) (L-2), BZ1 V_min (L-4), D1 V_F (L-3), then everything with ≥ 4× margin.

---

## BZ1 — AI-3035-TWT-3V-R (PUI Audio) — L-4, L-8, NFR-007

**Source:** `docs/03-hardware/AI-3035-TWT-3V-R.pdf`, **Revision F, 2024-07-23** (p. 5 revision table). All page references are to that document.

### L-4 — minimum operating voltage: **PASS**

| | |
| --- | --- |
| **Hard limit** | ≤ 2.034 V |
| **Datasheet** | **2.0 V** — "Operating Voltage Range 2 ~ 5 VDC", p. 1 Specifications table |
| **Spare** | 34 mV |
| **Verdict** | **Pass.** The 2.5 V corner holds with BZ-06's 200 mV margin intact |

This was item 2 in the fill order and it is the number the whole NFR-001 corner rests on: `V_BAT,min = V_min(BZ1) + 0.200 V + V_F(D1) + V_CE(sat)(Q4)`. It is now **Inspected** against Revision F rather than carried from the 2026-08-03 screen. BZ-04's "confirm on the datasheet page, not from the search listing" is satisfied.

### L-8 — steady operating current: **PASS on the datasheet maximum**

| | |
| --- | --- |
| **Hard limit** | ≤ 29.3 mA at 3.04 V |
| **Datasheet** | **9 mA max** at the rated 3 VDC — "Current Draw at Rated Voltage 9 (Max.)", p. 1 |
| **Verdict** | **Pass.** 9 mA + the 0.743 mA of non-buzzer branches = 9.74 mA, **32 % of NFR-003's 30 mA** |

Worth stating in this form because it needs no graph reading and no operating-point argument: even if the real part draws its full specified maximum at a voltage it never sees, NFR-003 holds with 3× to spare. **L-8 cannot be broken by this part's steady current.**

### The finding: there is no specified maximum at the operating point

The 9 mA is a **maximum at 3 VDC**. Everything else the datasheet says about current comes from the p. 2 graph, which is captioned **"Typical SPL vs Input Voltage"** — typical, not maximum, and the current trace shares that caption.

Graph reads from p. 2 (right-hand axis, ±0.3 mA):

| Supply to the buzzer | Typical current |
| -------------------- | --------------: |
| 2.0 V | ≈ 2.85 mA |
| 2.23 V (**the 2.5 V corner**) | ≈ 3.05 mA |
| 2.5 V | ≈ 3.3 mA |
| 3.0 V (rated) | ≈ 3.9 mA |
| 4.5 V | ≈ 5.9 mA |

The typical curve agrees well with MA-002: at the corner the model puts 3.238 mA through the 690 Ω equivalent, against ≈ 3.05 mA read off the sheet. **MA-002 is a good model of the typical part.** What it is not calibrated against is the spread, because the ratio of specified maximum to typical at the one voltage where both exist is `9 / 3.9 ≈ 2.3×` (Calculated, and the numerator is a hard spec while the denominator is a graph read).

Two readings of that are possible and the datasheet settles neither: the maximum may scale with the curve, putting the worst part near **7 mA at the corner**; or the 9 mA may be a flat lot-spread ceiling that does not scale down. **What is certain is that no maximum is specified anywhere except at 3 VDC.**

**Where it lands, and it is not on L-8.** A buzzer current above the modelled 3.2 mA acts on **L-2**, because Q4's V_CE(sat) is specified there at `I_C = 3.2 mA` and saturation voltage rises with collector current. That is the 34.4 mV collective budget, so this is the mechanism the project already met once — on 2026-08-03 the GMD0955YB was rejected because *"the buzzer current sets the Darlington's saturation drop"*, and the same coupling now applies to Q4. It is a smaller effect here (3.2 → 7 mA, not 2.4 → 16 mA) but it is the same one, and it means **L-2 must be read at up to ~7 mA, not only at 3.2 mA.**

Second consequence, arithmetic: stuck-wet endurance at the full 9.74 mA is `2200 mAh / 9.74 mA ≈ 9.4 days`, against the ≈ 17 days quoted from the model. Not a requirement — NFR-003 is a current bound, not an endurance one — but the endurance figure appears in the D-009 trade-off and should not be quoted as 17 days without saying it is the typical part.

**This is a bench item, and a cheap one:** one ammeter reading at the real operating voltage at bring-up settles which reading of the 9 mA is right. Added to the bring-up list rather than resolved here.

### NFR-007 — the "unquantified at the low corner" concession can be partly discharged

`system-architecture.md` records loudness at the 2.5 V corner as *unquantified* (NFR-007's concession, no SPL meter). That is true of measurement and **too pessimistic as a statement about what is known**: p. 2 plots SPL against supply voltage from 2 V to 4.5 V, so the drop from the rated point to the corner is available by inspection.

Graph reads (±1 dB): ≈ 95.5 dB at 2.0 V, ≈ 97 dB at 2.23 V, ≈ 100 dB at 3.0 V.

**The robust statement is the relative one: ≈ 3 dB down at the corner, ≈ 4.5 dB down at 2.0 V.** A part meeting its own "Minimum SPL @ 10 cm: 100 dBA" (p. 1) therefore delivers ≈ **97 dB at the 2.5 V corner** — about **17 dB above NFR-007's 80 dB**.

**Why the relative form and not the absolute one.** The graph's y-axis is labelled **"Sound Pressure Level(dB/30cm)"**, while the specifications table and the p. 1 test fixture both state **10 cm**. Those cannot both be right; 30 cm would sit ~9.5 dB below 10 cm, and the curve reads ≈ 100 dB at 3 V, which matches the 10 cm spec. So the axis label looks like the error — but *the difference between two points on one curve does not depend on which distance the axis means*. The relative figure survives the contradiction; an absolute one read off that axis would not.

NFR-007 stays verified by Inspection only, as it was. What changes is that the corner is no longer a blank: **the concession now has a bound instead of a shrug**, and the 17 dB of headroom means an SPL meter is not worth buying for this project.

### The active/passive tell table gets its first false positive

D-010 rests on this part being **active** (internally driven). It is, and the evidence is overwhelming: the `AI-` prefix (PUI's Audio **Indicator**, against `AT-` for Audio **Transducer**), a **VDC** rating and a VDC operating range, "Tone or Pulse Rate: **Continuous**", p. 2's x-axis labelled "**Power Source Voltage (V)**", and no capacitance or coil-impedance spec anywhere in the document.

**But the p. 1 measurement fixture diagram shows a "Functional Singal Generator" [sic] feeding an INPUT**, next to the DC power supply and the current meter. A function generator in the measurement setup is precisely the project's own **passive** tell, from the table built on 2026-08-03 after seven candidates. Here it is on an unambiguously active part — most likely a shared fixture drawing reused across PUI's `AI-` and `AT-` lines.

**The tell table is not wrong, but it now has a documented false positive, and the failure mode is worth naming**: four of its five signals are *specifications*, which a manufacturer states about the part, while this one is an *illustration*, which a manufacturer draws once and reuses. **Specifications are per-part; artwork is per-template.** Weight them accordingly — and note that the tell that actually decided this part, the `AI-`/`AT-` prefix, is the one that costs no reading at all.

Practically this changes nothing and closes with the cheapest bench check in the project: put 3 V across the pins. If it sounds on DC alone, it is active. On the bring-up list.

### Mechanical, thermal and build notes (p. 1 and p. 3)

| Item | Datasheet | Note |
| ---- | --------- | ---- |
| Body | **Ø30 × 20.1 mm** overall (19.3 mm body), p. 3 | Confirms BZ-13. Large for a perfboard leak detector; unchanged concern |
| Pins | **2 × Ø0.8 ± 0.05 mm at 15 mm pitch**, ≈ 4.5 mm long, p. 3 | Confirms BZ-14. 15 mm = 5.906 × 2.54 — **off the perfboard grid**. Ø0.8 pins pass through standard 1.0 mm holes, so the pitch is the whole problem |
| Polarity | **"+" mark only**; Rev D (2011) removed the negative mark and recessed the positive one, p. 3 and p. 5 | It is polarised and only one pin is marked. On the high-side topology the "+" pin goes to Q4's collector. A reversed active indicator generally stays silent — a plausible bring-up red herring, so mark it before soldering |
| Operating temperature | **−30 … +70 °C**, p. 1 | Covers A-004's 5–40 °C with room to spare |
| Housing / terminals | PBT / Sn-plated copper, p. 1 | — |
| Weight | 8 g, p. 1 | Perfboard mounting will need mechanical support, not just the two pins |
| Soldering | Hand solder and wave solder allowed; wash allowed with the masking label fitted, p. 1 and p. 3 | Hand-solderable, as NFR-005 needs |

**Build proposal for the off-grid pitch (not a datasheet fact).** 15 mm → 15.24 mm is 6 × 2.54, so splaying each pin outward by 0.12 mm puts the part on the grid. On Ø0.8 mm pins 4.5 mm long that is a trivial bend. The alternative is two short wire tails. Decide at the perfboard build; recorded here so BZ-14 does not have to be rediscovered at the bench.

### Still open on this part

- **BZ-12 — unit price at 1 and at 10, never checked.** The one hard criterion in `buzzer-selection-spec.md` §2 that was left open when D-010 was taken, and it acts directly on NFR-004's < €3 for the whole prototype.
- **Stock and lead time at an EU distributor.** A selected part that cannot be bought is not selected.
- **Turn-on inrush**, not specified — as expected. MA-002 models a resistor; a piezo indicator is a capacitive load behind an internal oscillator. This remains the assumption SIM-08's risk table flags as biting hardest, and it acts on L-2's 34.4 mV. Bench item at bring-up.

---

## Q4 — 2N3906 (TO-92 PNP) — L-2, L-5, L-6

**Source:** `docs/03-hardware/2N3906-fairchild.pdf` — Fairchild Semiconductor, *2N3906 / MMBT3906 / PZT3906 PNP General Purpose Amplifier*, © 1997, 6 pages.

**A lineage note that matters at order time.** This is the Fairchild document; Digi-Key stocks the **onsemi 2N3906BU**, and onsemi acquired Fairchild, so the numbers below are the same Process-66 figures the part has carried for decades. Confirm against the onsemi-branded sheet before ordering — the values should be identical but the figure numbering may differ, and L-2 depends on a figure.

### Specification table (p. 2)

| Parameter | Test conditions | Min | Max |
| --------- | --------------- | --: | --: |
| V_CE(sat) | I_C = 10 mA, I_B = 1.0 mA | | **0.25 V** |
| V_CE(sat) | I_C = 50 mA, I_B = 5.0 mA | | 0.4 V |
| V_BE(sat) | I_C = 10 mA, I_B = 1.0 mA | 0.65 V | 0.85 V |
| V_BE(sat) | I_C = 50 mA, I_B = 5.0 mA | | 0.95 V |
| h_FE | I_C = 0.1 mA, V_CE = 1.0 V | 60 | |
| h_FE | I_C = 1.0 mA, V_CE = 1.0 V | **80** | |
| h_FE | I_C = 10 mA, V_CE = 1.0 V | 100 | 300 |
| h_FE | I_C = 50 mA, V_CE = 1.0 V | 60 | |
| h_FE | I_C = 100 mA, V_CE = 1.0 V | 30 | |
| I_CEX (collector cutoff) | V_CE = 30 V, V_BE = 3.0 V | | **50 nA** |
| I_BL (base cutoff) | V_CE = 30 V, V_BE = 3.0 V | | 50 nA |

Absolute maxima (p. 1): V_CEO 40 V, V_CBO 40 V, **V_EBO 5.0 V**, I_C 200 mA continuous, P_D 625 mW.

### L-2 — V_CE(sat): **CANNOT BE CLOSED BY INSPECTION**

| | |
| --- | --- |
| **Hard limit** | ≤ 89.5 mV at I_C = 3.2 mA, I_B = 380 µA |
| **Lowest specified maximum** | **250 mV at I_C = 10 mA, I_B = 1.0 mA** (forced β = 10) |
| **Verdict** | **Open.** The only guaranteed number is **2.8× over the limit**, at **3.1× the design current** |

L-2 anticipated this much: *"Typical 2N3906 specs sit at 250 mV max at 10 mA / I_B = 1 mA, which does not clear the limit as a bound. Then read the V_CE(sat)-vs-I_C curve and cite the figure number."*

**The curve exists and it does not close the limit either.** p. 3 carries *"Collector-Emitter Saturation Voltage vs Collector Current"* — x-axis logarithmic, **1 mA to 200 mA**, y-axis 0 to 0.3 V. The design point at 3.2 mA is comfortably on the plot. But the figure sits under the heading **"Typical Characteristics"**, so what it yields is a typical value, not a bound. **A typical cannot discharge an acceptance limit**, which is a statement about the worst part that may arrive.

What is left is a **bench measurement**: V_CE across Q4 at the real operating point, at bring-up.

### L-5 — h_FE: **PASS**

| | |
| --- | --- |
| **Hard limit** | h_FE(min) ≥ 7 at I_C = 3.2 mA |
| **Datasheet** | **80 min at 1.0 mA**, 100 min at 10 mA — the design point lies between them, so ≥ 80 |
| **Margin** | **≥ 11×** |
| **Verdict** | **Pass, closed by inspection.** As L-5 predicted: β is not a risk for Q4 |

### L-6 — off-state leakage: **PASS on the transistor's contribution**

| | |
| --- | --- |
| **Hard limit** | I_off ≤ 106 µA (0.5 V onset ÷ Reb = 4.7 kΩ) |
| **Datasheet** | **I_CEX ≤ 50 nA** at 25 °C |
| **At 40 °C** | ≈ 0.14 µA, doubling per 10 K (Calculated) |
| **Margin** | **0.13 % of the limit** |
| **Verdict** | **Pass.** Confirms L-6's prediction that the transistor is not the leakage risk |

Supporting: V_BE(sat) has a **0.65 V minimum** at 10 mA, so the ~0.5 V turn-on onset used throughout the L-6 derivation is conservative. What is *not* closed is surface leakage on a damp board in a water detector, which no datasheet covers and which stays a dry-state bring-up measurement.

### Incidental closures

- **V_EBO = 5.0 V** against the 3 V a reversed battery would apply. Reverse insertion (D-007, D-005) cannot break down Q4's emitter–base junction. Small, and it was never written down.
- **Absolute maxima are trivially met**: 3.3 V against 40 V, 5.4 mA against 200 mA, ~13 mW against 625 mW.
- **Pinout: this datasheet's TO-92 outline labels the pins C–B–E** (p. 1). **Do not carry that across to the 2N3904** — check its own drawing. The worksheet already warns that the two are not universally the same order, and a perfboard build gives no second chance.

---

## D1 — 1N5817 (DO-41 Schottky) — L-3, and D-007's leakage claim

**Source:** `docs/03-hardware/1N5817-vishay-88525.pdf` — Vishay General Semiconductor, *1N5817/1N5818/1N5819 Schottky Barrier Plastic Rectifier*, Document 88525, **Revision 01-Jul-2020**.

### Specification table (p. 1)

| Parameter | Test conditions | 1N5817 |
| --------- | --------------- | -----: |
| V_F max | I_F = **1.0 A** | **0.450 V** |
| V_F max | I_F = 3.1 A | 0.750 V |
| I_R max, at rated V_DC blocking | T_A = 25 °C | **1.0 mA** |
| I_R max, at rated V_DC blocking | T_A = 100 °C | 10 mA |
| C_J typ | 4.0 V, 1.0 MHz | 125 pF |
| Package | | **DO-41 (DO-204AL)** ✓ |

V_F rows are a pulse test, 300 µs at 1 % duty — so they exclude self-heating, which is irrelevant at our current and mildly favourable.

### L-3 — V_F: **CANNOT BE CLOSED BY INSPECTION, and this one is worse than L-2**

| | |
| --- | --- |
| **Hard limit** | ≤ 244.9 mV at I_F = 3.6 mA |
| **Lowest specified maximum** | **450 mV at I_F = 1.0 A** |
| **Verdict** | **Open.** The only guaranteed number is 1.8× over the limit, at **278× the design current** |

**And unlike L-2, the curve does not even reach the operating point.** Fig. 3, *"Typical Instantaneous Forward Characteristics"* (p. 2), plots forward current **logarithmically from 0.01 A to 100 A** against forward voltage. **The bottom of the axis is 10 mA. The design point is 3.6 mA — off the bottom of the plot.**

At the lowest plotted point (10 mA, T_J = 25 °C) the curve reads ≈ **0.20 V** — a graph read at the very edge of an axis, ±0.03 V, and quoted only because it is *consistent with* MA-005's modelled 210.5 mV at 3.6 mA, where a lower current should give a slightly lower drop. **The model is not contradicted. It is also not confirmed**, and reading 3.6 mA off this figure would mean extrapolating below the plotted range.

L-3 predicted the shape of this: *"3.6 mA is far below a 1 A Schottky's specified test current. Read it off the forward-characteristic curve and record the figure number — this is exactly the case the honesty rules exist for."* The curve turns out not to go that low, so the honest record is that **it is a bench measurement, not an inspection.**

### D-007's reverse-leakage claim now has numbers on both sides

`system-architecture.md` IF-002 says that on reverse insertion "the circuit then sees only diode reverse leakage" — with no figure attached. Two are now available and they are far apart:

- **Specified bound: 1.0 mA at 25 °C** — but *at the rated 20 V blocking voltage*, whereas a reversed 2×AA applies **3 V, i.e. 15 % of rated**.
- **Typical at the real condition:** Fig. 4, *"Typical Reverse Characteristics"* (p. 2), plots reverse current against percent of rated peak reverse voltage. At 15 % and T_J = 25 °C it reads ≈ **0.004 mA ≈ 4 µA** (graph read).

**Both are worth carrying, because they answer different questions.** 4 µA is what a reversed battery will actually drain — negligible against the 25.5 µA the circuit draws anyway. 1 mA is what the datasheet *guarantees* it will not exceed, and at 1 mA a reversed cell pair flattens in ≈ 92 days. Neither is dangerous: with V_EBO = 5.0 V on Q4 against 3 V reverse, nothing breaks down. **D-007 does what it was chosen to do, and the leakage is a slow drain rather than a fault.**

---

## The pattern, and it is the headline result of this session

**Every part in the 34.4 mV budget specifies its maxima only at currents this design never uses.**

| Part | Design point | Lowest specified maximum | Current ratio | Over its limit by |
| ---- | -----------: | ------------------------ | ------------: | ----------------: |
| Q4 — 2N3906 V_CE(sat) | 3.2 mA | 250 mV @ 10 mA | 3.1× | 2.8× |
| D1 — 1N5817 V_F | 3.6 mA | 450 mV @ 1.0 A | **278×** | 1.8× |
| BZ1 — AI-3035 current | 2.23 V | 9 mA @ 3.0 VDC | — | passes anyway |

**So L-1, L-2 and L-3 cannot be closed by datasheet inspection — and therefore neither can the 2.5 V corner.** L-4 is the single exception, and the reason it is an exception is instructive: a **minimum operating voltage is a stated row**, while a saturation voltage and a forward drop are *curves*, and curves are published as typicals across the range the manufacturer expects you to use.

**Why this design falls outside that range.** It runs two to three orders of magnitude below where general-purpose parts are characterised: 3.2 mA in a 200 mA transistor, 3.6 mA in a 1 A rectifier. Guaranteed numbers live at the top of a part's range, where the drops are large and a maximum is cheap to promise. Nobody specifies a 1 A Schottky at 3.6 mA — **except that the part was chosen precisely for its low drop, which is the property that goes unspecified at its own operating point.**

**What follows, stated plainly: D-009's headline claim — NFR-001's lower corner is 2.5 V — is *Simulated*, and component selection cannot raise it to *Inspected*.** It becomes a bring-up measurement, and a cheap one: three voltages at one operating point (V_F across D1, V_CE across Q4, V across BZ1) with a meter the project already owns. That measurement was always on the list; what has changed is that it is now the *only* route, not a confirmation of a datasheet argument.

---

## Prices — Digi-Key, checked 2026-08-09

Reference distributor: **Digi-Key** (owner's choice, 2026-08-09). Prices in **USD** as listed; no currency conversion is applied, and none is needed for the conclusion below.

| Ref | Qty | Part | @1 | Line @1 | @10 | Stock |
| --- | --: | ---- | --: | ------: | --: | ----: |
| BZ1 | 1 | AI-3035-TWT-3V-R (PUI Audio), DK 668-1204-ND | **$4.29** | **$4.29** | $3.278 | 5,117 |
| PCB1 | 1 | DKS-SOLDERBREAD-02 (Digi-Key), 81.3 × 50.8 mm, 2.54 mm, double-sided | **$3.49** | **$3.49** | $3.19 | 8,409 |
| BT1 | 1 | Keystone **2462**, 2×AA, PC pin, **no switch** (D-005), DK 36-2462-ND | $1.40 | $1.40 | $1.162 | 48,462 |
| Q1, Q2, Q3a, Q3b | 4 | 2N3904BU (onsemi, TO-92) | $0.28 | $1.12 | — | 180,186 |
| J1 | 1 | OSTVN02A150 (On Shore), 2-position, **2.54 mm pitch** | $0.94 | $0.94 | — | — |
| R1…R8 | 8 | CF14JT-series (Stackpole), carbon film 1/4 W ±5 % — priced on the 150 kΩ line | $0.10 | $0.80 | $0.027 | 85,519 |
| Csense | 1 | K104K10X7RF5UH5 (Vishay BC), 100 nF ±10 % 50 V X7R, radial, 5.00 mm | $0.28 | $0.28 | $0.163 | 224,189 |
| Q4 | 1 | 2N3906BU (onsemi, TO-92) | $0.27 | $0.27 | — | 34,258 |
| D1 | 1 | 1N5817-T (Diodes Inc., DO-41) | $0.22 | $0.22 | — | 54,086 |
| | | **TOTAL, quantity 1** | | **$12.81** | | |

**Excluded**, per NFR-004's scope: the two AA cells, hookup wire and solder. **One in-scope line is unpriced:** the probe electrode wire (E1/E2), which the worksheet keeps inside the budget. It is a few centimetres of 0.6 mm bare wire off a spool — a consumable-scale purchase whose per-prototype cost is not meaningfully separable. Recorded rather than estimated.

**Two notes from the listings.** The buzzer carries a **25-week factory lead time** — 5,117 in stock so it ships today, which is all a one-off needs, but it would matter to anyone reproducing the build later. And the terminal block found at this price is **2.54 mm pitch**, where the worksheet asked for 5.08 mm; fine electrically and on the grid, but confirm it takes the probe lead gauge before ordering.

### Where the money actually is

| | Line cost @1 | Share |
| --- | ---: | ---: |
| BZ1 buzzer | $4.29 | 33 % |
| PCB1 perfboard | $3.49 | 27 % |
| BT1 holder | $1.40 | 11 % |
| Five transistors + diode | $1.61 | 13 % |
| J1 terminal block | $0.94 | 7 % |
| **Eight resistors** | **$0.80** | **6 %** |
| Csense | $0.28 | 2 % |

**The buzzer and the perfboard are 61 % of the BOM, and each one alone exceeds the old €3 budget.** The eight resistors — the focus topic of the entire episode (LR-003) — are 6 %. **The parts the project is about are nearly free; the cost is in the transducer and the substrate.** That is worth saying on camera, and it was not visible until the BOM was priced.

### NFR-004 — amended, and now met

**As it stood** — *< €3 (components + perfboard; excl. battery and tools)* — the requirement **failed by 4.3×**, and the buzzer alone exceeded it. But the deeper problem is that it named **neither a quantity nor a source**, so it was never testable: the same BOM costs very different amounts at quantity 1 versus 10, and at a broadline distributor versus a hobby shop. Every other NFR in the document names its condition; this was the only cost requirement and the only unverifiable one.

**Amended 2026-08-09 (owner decision) to "< $15.00 at a stated reference source"**, the reference being Digi-Key, quantity 1, single prototype, list price in USD on the date of the BOM check. **Measured: $12.81 — met, with $2.19 of headroom.**

**What the reference costs in honesty:** quantity 1 at a broadline distributor is close to the most expensive way to buy these parts, and the priced lines fall 20–73 % at quantity 10. So $15.00 is a *verifiable ceiling*, not a claim about what the circuit is worth. It should never be quoted as "this project costs $15" without its condition attached.

~~**G1 needs re-confirmation** — the amendment changes a Must-level requirement's number, its unit and its verification method.~~ **Withdrawn 2026-08-11 (D-012): NFR-004 is demoted to a stated target, not a Must-level requirement, because nothing here is manufactured — so there is no Must-level change left to re-confirm.** The finding that a cost figure naming neither quantity nor source cannot be verified at all is kept; only the gate consequence is dropped. See `requirements.md` §Post-G1 Changes and the decision journal.

---

## Summary of verdicts so far

| Limit | Part | Status | Value | Verdict |
| ----- | ---- | ------ | ----- | ------- |
| L-1 | D1 + Q4 | **bench** | — | cannot close — depends on L-2 and L-3, both of which are bench items |
| L-2 | Q4 (2N3906) | **bench** | 250 mV max @ 10 mA | **Cannot close by inspection.** 2.8× over the limit at 3.1× the current; the curve that reaches 3.2 mA is a *typical* |
| L-3 | D1 (1N5817) | **bench** | 450 mV max @ 1.0 A | **Cannot close by inspection.** 1.8× over the limit at 278× the current; the curve stops at 10 mA, above the operating point |
| **L-4** | **BZ1 (AI-3035)** | **Inspected** | **2.0 V** | **PASS**, 34 mV spare |
| **L-5** | **Q4 (2N3906)** | **Inspected** | **h_FE ≥ 80 @ 1 mA** | **PASS**, ≥ 11× |
| **L-6** | **Q4 (2N3906)** | **Inspected** | **I_CEX ≤ 50 nA** | **PASS** on the transistor's share — 0.13 % of the limit at 40 °C. Board surface leakage stays a bench item |
| L-7 | Q3a/Q3b (2N3904) | **bench** | — | not load-bearing for saturation (demoted 2026-08-05); **moved to the bring-up session 2026-08-11 (D-012)** — it rides along with L-1/L-2/L-3 at no extra cost |
| **L-8** | **BZ1 (AI-3035)** | **Inspected** | **9 mA max @ 3 V** | **PASS**, 32 % of NFR-003 at the datasheet maximum |
| L-9 | Q1, Q2 (2N3904) | **bench** | — | ~10× margin; β at 10–20 µA is below most datasheets' range; **moved to the bring-up session 2026-08-11 (D-012)** — no datasheet covers β at 10–20 µA, so inspection was never going to close it |

**Four of nine limits closed by inspection (L-4, L-5, L-6, L-8), all comfortably. Three cannot be closed by inspection at all (L-1, L-2, L-3) — and they are the three that share the 34.4 mV budget the 2.5 V corner rests on.** The design is verifiable exactly where it has margin and unverifiable exactly where it is tight, which is the opposite of convenient and is a real result rather than a gap in the work.

**Phase closed 2026-08-11 (D-012).** The remaining two limits, L-7 and L-9, are moved to the bring-up bench session rather than held open: neither is load-bearing, both have ~10× margin, and **neither can be closed by any datasheet** — L-9 asks for β at 10–20 µA, below the range manufacturers characterise. Five of nine limits therefore land on one bench session (L-1, L-2, L-3, L-7, L-9), which is one meter, one board and one afternoon. **Component selection is complete for v1; the BOM is frozen.**

**NFR-004 roll-up: complete. $12.81** at Digi-Key quantity 1 against the old €3.00 ceiling — **4.3× over**. The requirement was **amended the same day** to "< $15.00 at a stated reference source" (owner decision), against which it is **met with $2.19 of headroom**. ~~G1 re-confirmation pending~~ — **withdrawn 2026-08-11 (D-012): NFR-004 is now a stated target, not a Must-level requirement, because nothing here is manufactured.** See §Prices.
