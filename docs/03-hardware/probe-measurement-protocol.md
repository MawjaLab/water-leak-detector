# Probe Measurement Protocol (P-1 … P-8)

> **Scope status, 2026-08-11 (D-012): P-1 … P-7 are descoped for v1. P-8 is the only test still live.**
>
> The detection band is accepted on binary evidence instead of re-derived from a measured cell constant — see the decision journal entry of 2026-08-11 and requirements §Post-G1 Changes. The consequence for this document: **nothing below the Equipment section needs to be run.** It is kept in full, and not out of sentiment — the reasoning in it is sound, four failed attempts at P-7 are a lessons-learned chapter of their own, and P-1/P-6 are exactly where a v2 that wants to settle H-1 should start. **Do not read a descoped test as a discredited one.**
>
> What survives, and why: **P-8** (§ below), the condensation/film false alarm. It is the only remaining item that can still move a threshold, it is a real field failure mode, and it is passive — no depth control, no plateau, no immersion geometry, i.e. none of what defeated four sessions. It also inherits the step-0 pre-flight and the hands-off rule from open point 16, which apply to any wet-probe measurement.

Status: **Planned.** This document is a procedure, not a result. It contains no measured values — those are entered in the recording tables and the result is written up in `probe-characterisation.md` and the decision journal.

**Why it exists.** The 2026-08-02 reading of 120 kΩ ± 20 kΩ is currently unusable, and not because the meter was wrong: the reading was taken without recording whether it was the *initial* or the *settled* value, and a settled DC reading in an electrolyte can sit an order of magnitude above the initial one. One missing line in a notebook cost the whole measurement. This protocol exists so that does not happen twice.

Sources: `probe-characterisation.md` §6 (open questions 1–5), `docs/00-project-overview/decision-journal.md` (open points 3 and 9), `docs/01-requirements/requirements.md` (A-001, A-002, D-003, FR-001…FR-004, LR-001), `sim-02-results.md` (trigger 428 kΩ, release 700 kΩ), `sim-08-results.md` (rail and probe current).

**What these tests unblock**

| Test | Closes | Blocks |
| ---- | ------ | ------ |
| P-1 | Open question 1 — initial vs settled | G3, via the A-002/D-003 reconciliation |
| P-2 | Open question 4 / **open point 9** — does the alarm cancel itself | G3, FR-003, FR-004 |
| P-3 | Open question 2 — conductivity of the test water | G3, via D-003 |
| P-4 | Open question 3 — is the 10 mm gap edge-to-edge or centre-to-centre | The cell constant |
| P-5 | Open question 5 — trapped air between the coil turns | Probe design for v2 |
| P-6 | The 33–44× discrepancy — separates water from interface, and yields a *measured* cell constant | G3, via D-003 |
| P-7 | Whether the electrodes were ever immersed at all — the film hypothesis | Everything above it: if it passes, P-1/P-6 change from rescue to refinement |
| **P-8** | **Open point 13 — does condensation on a dry probe reach the trigger** | **G3, FR-002. The only row in this table that is still live (D-012)** |

**Priority, revised 2026-08-09 (evening) after the fourth failed P-7 and the owner's H-1 hypothesis: run P-6 first, then P-7, then P-2.**

The reason is not that P-7 stopped mattering. It is that **P-6 answers a bigger question and is a much easier experiment.** H-1 (decision journal, open point 23) proposes that the ~62 kΩ seen in every session is not an artefact but a real **interface** term, with the geometry a small correction on top. P-6's dilution series separates exactly that — **slope = geometry, intercept = interface** — and it needs the probe dipped consistently into five cups. It needs **no depth control, no plateau, and no immersion geometry**, which is the one thing that has now defeated four consecutive sessions. If H-1 is right, P-6 says so directly and P-7's plateau criterion has to be re-read against a large offset before it means anything.

**Earlier priority, kept for the trail: P-7 first — five minutes, and it may make most of the rest unnecessary.** Then P-6, then P-2. That ordering was written when the 60–80 kΩ readings were all believed to be setup artefacts.

**Earlier revision, kept for the trail: P-6, then P-2.** The v2 measurement (59–79 kΩ against a 1.8 kΩ prediction) already showed that the discrepancy is not geometric, which is what P-1 was mainly there to probe. P-6 separates the water from the interface and yields a *measured* cell constant; P-2 finds the failure no simulation can.

**A correction to what P-1 can deliver.** The double-layer time constant of this probe is **≈ 3–14 ms** (0.38 cm² of wetted wire, 10–40 µF/cm², against ~1.8 kΩ of bulk resistance). A multimeter's first displayed reading is ~300 ms — already 20 to 100 time constants in. **The ohmmeter is structurally incapable of showing the un-polarised value**, so P-1's t = 1 s reading is not "close to bulk"; it is the settled value, and the drift P-1 looks for is only the slow tail. Run P-1 anyway — the drift, the polarity asymmetry and the on-camera moment are all still worth having — but do not expect it to recover a bulk resistance.

---

## Equipment and its one real requirement

| Item | Requirement | Note |
| ---- | ----------- | ---- |
| Multimeter | **≥ 10 MΩ input impedance on DC volts** — check the spec sheet of the one you pick | P-2 measures a voltage across a node that reaches ~1 MΩ. A 10 MΩ meter loads a 700 kΩ probe by ~7 %; a 1 MΩ meter loads it by 41 % and makes the test meaningless |
| Second multimeter | optional, for P-2 | Lets you watch the rail and the probe node at once instead of switching |
| Timer | phone stopwatch | P-1 and P-2 are both time series — the clock is part of the measurement |
| Container | non-metallic, holds the probe at a fixed depth | A metal container is a third electrode |
| 180 kΩ resistor + 2×AA holder + cells | for P-2 | This is the `Rpart` divider from the design, used as the excitation source |
| Thermometer | optional but useful | Conductivity moves roughly 2 %/K — a 5 K difference between two sessions is a 10 % difference in resistance |
| Caliper | for P-4 | One reading, recorded with *which* dimension it is |

**Set the meter to a manual range** covering 100 kΩ … 2 MΩ. Autorange switching mid-series changes the excitation and puts a step in your own data.

---

## P-8 — Condensation false alarm (open point 13) — **the only live test**

**The question.** A leak detector that screams at humidity is worse than no detector. `probe-v3-geometry.md` calculates that a uniform film of **7.9 µm** at 500 µS/cm bridges the built probe to the trigger point, and possibly **2.8 µm** if the outer-leg conductance is real. Those are *Calculated* numbers from a model with no film physics in it (MA-003 excludes electrode and surface effects entirely). **No simulation can close this and no datasheet contains it.** FR-002 promises no alarm at ≥ 2 MΩ; this test asks whether condensation on a dry probe gets under that.

**Why it survived the cut.** It is the last item that can still move a *threshold*, so the schematic should not freeze ahead of it — and it is passive. The probe hangs in air above water and is left alone for hours, which is the one configuration that four failed P-7 sessions proved this project can reliably achieve.

### Setup

1. **Step-0 pre-flight (non-negotiable).** With the probe dry and in open air, read across the electrodes. **It must read OL.** A probe used in water within the last day reads 60–70 kΩ from residual moisture (2026-08-09) and would make the whole run meaningless. If it is not OL, dry it and wait.
2. Sealed transparent container — a jar or a food box with a lid. Transparent matters: you have to *see* the condensation.
3. **50–60 °C tap water, 2–3 cm deep, in the bottom.** The probe is mounted **above the waterline and must not touch the water** — the opposite of P-7's requirement, and here it is the point.
4. Probe leads out through the lid seam to the meter, manual range covering **100 kΩ … 20 MΩ**. Autorange puts steps in your own data.
5. Room at normal ambient. The temperature difference is what drives condensation onto the probe; if the box and the room equalise, nothing forms. Chilling the probe in the fridge for 20 min beforehand is the reliable version.
6. **Hands off for the whole run.** Skin across the electrodes reads 1…10 kΩ and would read as a catastrophic failure.

### Run

Log at t = 0, 15, 30, 60 min, then hourly for **≥ 4 h** (overnight is better). Record ambient temperature once. **Photograph the electrodes at the end, before opening the box.**

| t | R (probe) | Visible condensation on the electrodes? | Note |
| - | --------- | -------------------------------------- | ---- |
| 0 min | | no (expected) | must be OL — step 0 |
| 15 min | | | |
| 30 min | | | |
| 60 min | | | |
| 2 h | | | |
| 3 h | | | |
| 4 h | | | |
| end | | **photograph** | |

### The check that decides whether the test ran at all

**There must be visible condensation on the electrodes at the end.** This is P-8's version of the ten-second "the reading must drop" rule. A dry probe at the end of four hours means the box never worked, and **an OL result from a dry probe is not a pass** — it is a non-run, exactly like the four P-7 attempts. Photograph first, then open.

### Verdict

| Lowest reading over the run | Verdict | Consequence |
| --------------------------- | ------- | ----------- |
| **≥ 2 MΩ** | **Pass** | FR-002 holds against the real mechanism, not just against a substituted resistor. Open point 13 closes. |
| **700 kΩ … 2 MΩ** | **Marginal** | Above the 428 kΩ trigger and above the 700 kΩ release, but inside the band FR-002 promises to stay out of. No design change; record as a measured limitation and state it in the video. |
| **≤ 428 kΩ** | **Fail** | Condensation alone can raise the alarm. This blocks the schematic freeze (G3) and the fix is a design change: raise Rpart / move the threshold, widen the electrode gap, or break the film path between the electrodes. Re-derive, re-simulate, re-test. |

**What this test does not cover.** It is the probe alone with a meter, not the assembled circuit — the meter's excitation is not the divider's. That is deliberate: it can be run now, it isolates the probe, and the circuit-level repeat belongs at bring-up with FR-002. And it says nothing about *flux residue*, the other path FR-002 names; that one is an assembly-quality item and is checked by inspection after soldering.

---

## P-1 — Initial vs settled resistance (open question 1)

**What it decides.** Whether 120 kΩ is close to the bulk water resistance, or an artefact of the meter's own DC polarising the electrodes. Every number downstream — the cell constant, the detection band, the ×10 margin in D-003 — depends on which.

**Procedure**

1. Draw water from **the same tap as on 2026-08-02**. Record the tap, the time, and the water temperature. Let it stand a few minutes so it is at room temperature rather than mains temperature.
2. Wipe the electrodes dry. **Note any visible film, tarnish or green discolouration** — a surface film is one of three candidate explanations for the unexplained reading.
3. Mark the intended immersion depth on the probe so the 4 mm is repeatable, then immerse.
4. Start the stopwatch as the electrodes touch the water. **Do not lift or move the probe until the series is finished.**
5. Read and write down the resistance at each of these times:

| t | R (kΩ) | Meter lead polarity | Notes |
| --- | --- | --- | --- |
| 1 s | | | |
| 5 s | | | |
| 10 s | | | |
| 30 s | | | |
| 60 s | | | |
| 120 s | | | |
| 300 s | | | |

6. Lift the probe, rinse, dry, and **rest it for at least 5 minutes** so the double layer discharges.
7. **Reverse the meter leads** and repeat the whole series from a fresh immersion into fresh water.

| t | R (kΩ), reversed polarity | Notes |
| --- | --- | --- |
| 1 s | | |
| 5 s | | |
| 10 s | | |
| 30 s | | |
| 60 s | | |
| 120 s | | |
| 300 s | | |

**How to read the result**

| What you see | What it means | What follows |
| ------------ | ------------- | ------------ |
| R(300 s) within ~20 % of R(1 s) | The reading is close to a real resistance, and polarisation is *not* what makes it high | Then the geometry is what is wrong: the cell constant really is ~20× the two-dimensional estimate, and the wetting/film explanations move to the front |
| R rises by more than ~2× | The reading is polarisation-dominated | **R(1 s) is the number to use** for the band. The 2026-08-02 figure is retired rather than corrected |
| The two polarities settle at clearly different values | Confirms polarisation directly — a pure resistance does not care which way the current flows | Same as above, and it is the cleanest evidence of the three |

**What this test cannot tell you.** Nothing about the *water*, only about the probe-plus-water combination. Separating the two needs P-3.

**P-1 also decides the v2 probe geometry.** The ratio `f_pol = R(settled)/R(initial)` is a budget factor in `probe-v2-geometry.md` §9, which has 8.9× to spend: at f_pol ≤ 3 the proposed geometry is built as recommended; at 3…6 it needs L_min raised to 20 mm or the gap dropped to 2 mm; **above 9 the conclusion is that DC excitation itself is the problem** and AC probe excitation stops being a v2 idea. Write the two readings down even if nothing else gets done tonight.

---

## P-2 — Sustained-DC polarisation (open question 4 / open point 9)

**What it decides.** Whether the alarm cancels itself while the water is still there. In the wet state the circuit pushes ≈ 9 µA through the probe continuously for as long as the buzzer sounds. If polarisation lifts the apparent probe resistance from 120 kΩ past the **700 kΩ release threshold**, the Schmitt releases and the device goes quiet with the leak still running. Available headroom: **5.8×**.

**This is the test no simulation in this project can replace.** MA-003 defines the probe as a pure ohmic resistance with no capacitance and no electrode effects, so LTspice excludes the mechanism by construction.

**Why not just use the ohmmeter again.** Because the ohmmeter's excitation is not the circuit's excitation. This arrangement reproduces the real one — same resistor, same rail, same current — so the answer transfers to the product rather than to the meter.

**Setup**

```
  2×AA (3.0 V) ──┬── 180 kΩ (Rpart) ──┬── PROBE ── GND
                 │                    │
                 │                  [ V ]  DMM, DC volts, ≥ 10 MΩ input
                 └──────────────────────────── GND
```

Measure **V_probe** — the voltage across the probe — and convert:

    R_probe = 180 kΩ × V_probe / (V_rail − V_probe)

Measure and record **V_rail** once at the start (it is the battery, not 3.000 V).

**Procedure**

1. Assemble the divider on a breadboard or with twisted leads. Nothing here is precise enough to need soldering.
2. Immerse the probe to the same marked 4 mm depth, in fresh water at a recorded temperature.
3. Start the stopwatch. Record V_probe at each interval below **without interrupting the current** — the whole point is uninterrupted DC.
4. At each reading, also glance at the electrodes: **bubbles, discolouration, cloudiness**. That is electrolysis becoming visible, and it is LR-001's on-camera moment.

| t (min) | V_probe (V) | R_probe (kΩ, calculated) | Bubbles / colour | Notes |
| --- | --- | --- | --- | --- |
| 0 | | | | |
| 1 | | | | |
| 2 | | | | |
| 5 | | | | |
| 10 | | | | |
| 15 | | | | |
| 20 | | | | |
| 30 | | | | |

V_rail measured at start: ________ V. Water temperature: ________ °C.

**Stop criteria**

- **FAIL** — R_probe reaches **700 kΩ** at any point. Record the time it took. The alarm would have stopped at that moment with water still present.
- **PASS (bounded)** — 30 minutes elapse without crossing 700 kΩ. Record the highest value reached and the elapsed time. This is a *bounded* pass: it says the mechanism does not bite within 30 minutes, not that it never does.

**Either way the result is Measured**, and either way it is written into the decision journal — a pass here retires open point 9, a fail is a design input and probably an argument for AC excitation moving from v2 into v1.

---

## P-3 — Conductivity of the test water (open question 2)

**Not a bench test.** German water utilities publish *elektrische Leitfähigkeit* in the annual water analysis for each supply area — free, citable, and more trustworthy than a €10 pen.

1. Find the utility for the supply address and its current *Trinkwasseranalyse* / *Wasserhärte* publication.
2. Record: utility name, document title, year, supply area, and the value in **µS/cm at 25 °C** (some publish mS/m — 1 mS/m = 10 µS/cm).
3. If a TDS/EC pen is available, measure the actual test water as well and record **both**. They will not match exactly; the sample is what P-1 measured, the publication is the supply average.

| Field | Value |
| ----- | ----- |
| Utility | |
| Document and year | |
| Supply area | |
| Published conductivity (µS/cm @ 25 °C) | |
| Measured with EC pen, if available (µS/cm) | |
| Water temperature at measurement (°C) | |

**Why this is the other half of the answer.** One resistance reading contains two unknowns — the water's conductivity and the probe's cell constant. P-3 removes one of them, which makes the other computable from the P-1 result. Neither test settles D-003 alone.

---

## P-7 — Immersion depth sweep (added 2026-08-05 — **do this before anything else**)

**Why it was added.** The photographs of the v2 probe (`media/photos/probe-v2-*.jpg`) show the perfboard glued to the **polystyrene carrier from v1 — which floats.** A floating probe does not sit *in* the water; it sits *at the surface*, covered by whatever film wets the board. That is the thin-layer regime of `probe-v2-geometry.md` §3, not the deep-water regime the 1.8 kΩ prediction was made for.

Inverting the measurement through the thin-layer model `R = d/(σ·h·L)` at 500 µS/cm:

| measured | implied water layer |
| -------- | ------------------: |
| 59 kΩ | **86 µm** |
| 79 kΩ | **64 µm** |

A 60–90 µm film on a horizontal board is exactly what a meniscus leaves. **The 59–79 kΩ range then reads as the film thinning by ~20 µm between readings** — draining, evaporating, or the foam bobbing — which explains the spread as well as the value. **If this is right, nothing is wrong with the probe, the water or the model.** The electrodes were simply never immersed.

**Retargeted 2026-08-08 to the v3 probe.** The paragraphs above are the v2 reasoning that created P-7 and are kept because the hypothesis they state is still the one being tested. What changed is the object: the probe is now the v3 two-hairpin build (`probe-v3-geometry.md`), there is no polystyrene carrier, and the predictions below are v3's. The **crossover is unchanged at h\* = 2.82 mm**, because it depends only on the gap and the wire radius and both are the same as v2 — so the depth rows did not need rescaling.

**Procedure — five minutes**

0. **Dry-board pre-flight — two touches, both required, before any water is in the room.** Added 2026-08-09 after the third attempt found the board conducting with nothing wet near it.
   - **Along each electrode:** wire-to-wire touch on the *same* electrode must read **~0 Ω**. Catches a broken leg or a cold joint.
   - **Between the electrodes:** dry and apart, the probe must read **OL**. On 2026-08-09 it read **64–69 kΩ** hanging in air over an empty bowl — residual moisture in the perfboard and around the joints, still there a day after the previous session. **If it is not OL, dry or clean the board and wait.** A parallel path of tens of kΩ barely moves the plateau, but it sits directly on top of every film reading and makes them uninterpretable.

   The first check was in the protocol from the start; the second was not, and it is the one that failed. **A pre-flight check only catches the failure it was written for** — conduction *along* a wire and conduction *between* wires are different faults and need different touches.

1. Fill a container deep enough to submerge the probe by ≥ 20 mm.
2. **Check the clips are clear.** The v3 leads are long and the grabber hooks sit well above the electrodes — keep it that way. A hook that dips in becomes a *parallel* conduction path beside the probe, which reads low and still looks plausible. This is the failure that made 2026-08-07 uninterpretable, in its subtler form.
3. Read R with the probe held at the surface, wetted but not immersed. Record it as the film reference.
4. **Lower the probe under, hairpins flat and horizontal**, held down by a weight or a clamp rather than by hand. Hand pressure was what made the last attempt's readings bounce between 13 and 35 kΩ.

   **You do not need to measure depth at all.** The verdict is whether R *stops falling* as the water gets deeper, which needs depth to **increase**, not to be **known**. Pour a splash so the wires are just covered, read; pour more, read; pour more, read; fill the container, read. If the last three readings agree, that is the plateau. The only rule is that water only ever goes *in* — never pour any back out, so that polarisation accumulates against the falling trend rather than with it.

   **The container must be flat-bottomed and straight-sided** — a food box or a baking tray, not a round bowl. This is not about measuring anything. **In a curved bowl the pool collects in the middle and a flat probe slides onto the slope, above the waterline**, where it reads OL or a film value while the bowl plainly contains water. That is exactly what happened on 2026-08-08 and it cost the session.

   **Watch the reading as the water arrives.** It must *drop* when the pool reaches the wires. If it stays at OL, the electrodes are not in the water — ten seconds of attention that would have caught 2026-08-08 before the rest of the run was wasted.

   *Optional, only if you want the depths as numbers:* stand the container on a kitchen scale and tare it. For water 1 g = 1 mL, so `depth [mm] = 10 × grams / area [cm²]`, and on a 20 × 15 cm box a 1 g step is 0.03 mm. Skip it and the test is unaffected.

   **Flat is not a preference, it is the test.** Lying flat, the wetted facing length is fixed at 30 mm as soon as the water covers the wire, so deeper water changes nothing and the curve flattens — which is the signature this whole procedure exists to find. Held **vertically**, as in `media/photos/probe-v3-vertical-holding-position.jpg`, pushing deeper wets *more leg*: `L` grows, `K` falls as 1/L, and **R keeps falling for as long as there is dry wire left.** A vertical run cannot produce a plateau, and its falling curve reads on the outcome table as "not the deep-water regime at all" — a model failure that would really be a mis-run test. See `probe-v3-geometry.md` §5.
5. Tap or wiggle once on first immersion to shake air off the wires, then read R at increasing depth following the dwell rule below.

### The dwell rule — 10 s at every step, and the *same* 10 s

This test is a comparison **between depths**, not an absolute reading. Any drift common to every step cancels out of it. Waiting "until it looks settled" waits a *different* time at each depth, which mixes the time axis into the depth axis — the one error that could fake a plateau or hide a real one.

Two clocks run during the sweep and only one of them is short:

- **Wetting and trapped air** — seconds. When the probe first goes under, **tap or wiggle it once**: a flat perfboard between two wires holds air the same way P-5 describes for the v1 coil.
- **Polarisation** — tens of seconds to minutes, and its time constant is unknown until P-1 runs. Do not wait for it. A longer wait does not give a truer number, it gives a more polarised one.

1. Start the stopwatch at each depth change and **read at t = 10 s**.
2. Use the **same** dwell at every step. If the display is still visibly moving at 10 s, switch to 30 s — at *every* step, and record which was used.
3. **Keep the probe in the water for the whole sweep**, going monotonically deeper, never lifting between steps. Polarisation then accumulates in one direction only, pushing R **up** as the sweep proceeds — that is, *against* the falling trend the test looks for. A plateau found under that bias is stronger evidence, not weaker.
4. **Record the meter range on every row.** The sweep spans ~79 kΩ down to ~1.8 kΩ, which no single manual range covers on a typical DMM, so the manual-range instruction in §Equipment ("100 kΩ … 2 MΩ") cannot be met here. Range switching is acceptable **if it is recorded**, because then the step sits in the data as a known event instead of an unexplained one.
5. Do not spend time hitting 0.3 mm or 0.6 mm accurately — those rows are texture. **The decisive comparison is 3 mm vs 10 mm vs 20 mm**, where the model says the curve must already be flat.

**What decides it: the plateau.** Below **h\* = 2.82 mm** the resistance must stop falling and hold, however much deeper you go. That flattening is the signature of the deep-water regime, and it cannot be produced by polarisation, flux, tin oxide or soft water — **none of those care how deep the probe is.** That is the entire verdict, and it is a statement about the *shape* of the curve.

| Outcome | Meaning |
| ------- | ------- |
| R falls and plateaus anywhere in **0.4 … 12 kΩ** | **The geometric model is correct and the 22× / 33× "discrepancy" was never real** — the earlier probes were measured at the surface. D-003 can be reconciled, and P-6 becomes a refinement rather than a rescue |
| R falls but plateaus **far above 12 kΩ** | Part film, part interface — **but read the caveat below first.** Above the band, the excess is a real interface term only once σ is known. Go on to P-6 |
| R keeps falling past 20 mm with no flattening | Not the deep-water regime at all. Something else is depth-dependent — the probe is still not fully under, or air is trapped along the wires |
| R barely moves with depth | The film hypothesis is wrong; it is an interface or a material effect. P-6 becomes the priority again |

**Caveat on the plateau's *value*, as opposed to its existence — and for v3 there are now two brackets on it, not one.**

1. **Conductivity.** The 1.2 kΩ figure assumes 500 µS/cm, A-001's upper end, never measured for this tap. At the 50 µS/cm floor the same geometry predicts **12.0 kΩ**. Factor of 10.
2. **The outer legs.** v3's two hairpins put four conductors in the water, and the two-cylinder formula counts only the facing pair. The others can only *lower* R, by up to 2.84× (`probe-v3-geometry.md` §4).

Together they put the legitimate plateau anywhere in **0.4 … 12 kΩ**, which is why the outcome table is banded rather than pointed. **This does not weaken the test, because the test was never the value.** The existence of the flattening tests the geometry; only P-3 or P-6 can turn its height into a cell constant. Do not read a high plateau as evidence of an interface until σ is known.

### Control C-1 — drift at constant depth

At the deepest point (~20 mm), **stay there** and keep reading. Nothing about the geometry changes now, so whatever moves is the *time* clock, isolated from the depth clock. This is also a first estimate of `f_pol` before P-1 is run at all, at no extra cost.

### Control C-2 — reversibility

After C-1, lift the probe back to the surface and read it; then lower it to ~20 mm again and read it. **If the surface reading returns to its step-1 value and the deep reading returns to its C-1 value, the effect is reversible and depth-driven** — the film hypothesis stands and the sweep is trustworthy. If the readings do not come back, something changed *during* the sweep (film disturbed, oxide broken, trapped air freed) and the sweep has to be repeated before any of it is used.

**This is also the best piece of video in the project so far.** A number changing by 30× as you push a probe half a millimetre deeper is exactly the lesson the episode is about — that "the resistance of water" is not a property of water but of a geometry.

---

### P-7 recording sheet

**A spreadsheet version of everything below is in `p7-immersion-sweep-worksheet.xlsx`** — three tabs (Test plan · Data · Verdict), the predictions pre-filled, and the plateau test computed from the entered values. Use whichever is easier at the bench; the tables are identical.

Fill in only the empty cells. Everything else is prediction or setup and is already entered. Raw values first — no conclusions in this sheet.

**Session** (fill once, before the first reading)

| Field | Value |
| ----- | ----- |
| Date | 08.08.2026|
| Start time | 20:|
| Water source | Tap |
| Same tap as 2026-08-02? | yes |
| Water temperature (°C) | 27°C |
| Container (material, size) | |
| Probe configuration | foam attached / foam weighted down / board cut off foam |
| Meter (make, model) | |
| Dwell used at every step | 10 s / 30 s |
| Electrodes wiped dry before start? | yes / no |
| Visible film, tarnish or residue before start | |

**Sweep** — monotonically deeper, probe never lifted, stopwatch restarted at each depth change.

**Only the measured column is required.** The rest is optional conversion. Grams shown are cumulative for a 20 × 15 cm box (300 cm²); for any other container, `g = depth[mm] × area[cm²] / 10`.

| # | What to do | **R measured (kΩ)** | **Meter range** | **Drifting?** | *nominal depth* | *pour to (g)* | *predicted @500 µS/cm* |
| - | ---------- | ------------------- | --------------- | ------------- | --------------: | ------------: | ---------------------: |
| 1 | damp only, no standing water | | | y / n | film | 0 | tens of kΩ |
| 2 | just covered | | | y / n | ~0.3 mm | 9 | 11.3 kΩ |
| 3 | a little more | | | y / n | ~0.6 mm | 18 | 5.6 kΩ |
| 4 | more again | | | y / n | ~1.2 mm | 36 | 2.8 kΩ |
| 5 | **clearly deep** | | | y / n | ~3 mm | 90 | 1.2 kΩ |
| 6 | **deeper** | | | y / n | ~10 mm | 300 | 1.2 kΩ |
| 7 | **deepest — fill it up** | | | y / n | ~20 mm | 600 | 1.2 kΩ |

Rows 5–7 are the decisive ones — that is where the curve must already be flat. Rows 2–4 are texture; approximate depths are fine.

The predicted column is the **inner-pair, 500 µS/cm** reference from `probe-v3-geometry.md` §3. Do not treat a mismatch in *height* as a failure: the legitimate band is 0.4 … 12 kΩ once the outer legs and the unmeasured σ are allowed for. **What must match is the shape** — falling through rows 2–4, flat across rows 5–7.

**Geometry actually built** (fill before starting — `L_face` enters K linearly and is currently a photo estimate):

| Field | Value |
| ----- | ----- |
| Electrode gap, nearest opposing legs (caliper) | ________ mm |
| U width, centre to centre | ________ mm |
| Leg length, total | ________ mm |
| Wetted leg length at ~20 mm depth | ________ mm |
| Wire diameter | ________ mm |
| Dry wire-to-wire touch reads ~0 Ω? | yes / no |

**C-1 — drift at constant depth (~20 mm, probe not moved).** t = 0 is row 7 above, copied here.

| t | **R measured (kΩ)** | **Meter range** | **Bubbles / colour / cloudiness** |
| --- | ------------------- | --------------- | --------------------------------- |
| 0 (= row 7) | | | |
| 30 s | | | |
| 1 min | | | |
| 2 min | | | |
| 5 min | | | |

**C-2 — reversibility.** Read each at the same dwell as the sweep.

| Step | Compare against | **R measured (kΩ)** | **Meter range** |
| ---- | --------------- | ------------------- | --------------- |
| Lift back to floating | row 1 | | |
| Push under to ~20 mm again | C-1 at 5 min | | |

**Free observations** (anything the tables have no column for — how the water wetted the board, whether the foam was cut off mid-test, a reading that jumped, an interruption):

>

## P-6 — Dilution series (added 2026-08-05, and it supersedes P-3 in importance)

**Why it was added.** The v2 probe was built (0.6 mm copper, 5 mm gap, 20 mm long) and measured **59–79 kΩ** in water against a prediction of 1.8 kΩ — **33–44× high**. v1's discrepancy was 22×. **The discrepancy survived a complete change of geometry**, so it is not a geometry error, and no further geometry work can address it. What is needed is a measurement that separates the water from the interface.

**The idea.** Any real probe reads

    R_measured = K/σ  +  R_interface

The first term scales with the water; the second does not. Dilute the water by a known factor *n* and σ falls by ≈ *n* (true for dilute solutions), so

    R(n) = (K/σ_tap) · n  +  R_interface

Plot R against n: **the slope is K/σ_tap and the intercept is R_interface.** The two unknowns separate without needing an absolute conductivity figure at all — which is why this is worth more than P-3.

**Equipment:** tap water, a bottle of supermarket *destilliertes Wasser* (~€1/l, the kind sold for steam irons), a measuring jug, four clean non-metallic cups.

**Procedure**

1. Mix, using the same tap water throughout: **n = 1** (tap, undiluted), **n = 2** (1 part tap : 1 part distilled), **n = 4** (1 : 3), **n = 8** (1 : 7).
2. Measure the **distilled water alone** first as a control. It should read very high; if it reads anywhere near the tap value, the bottle is contaminated or the probe is not clean.
3. For each cup: immerse the probe the same way, rinse and dry between cups, and record the reading at a fixed time after immersion — **10 s, consistently**. Consistency matters more than which time you choose, because the interface term depends on how long the DC has been flowing.
4. Work from **most dilute to least** so carry-over pushes readings in the safe direction.

| n | mix | R (kΩ) at t = 10 s | notes |
| - | --- | --- | --- |
| — | distilled only (control) | | |
| 1 | tap | | |
| 2 | 1 : 1 | | |
| 4 | 1 : 3 | | |
| 8 | 1 : 7 | | |

**How to read it**

| What the plot does | What it means | Consequence |
| ------------------ | ------------- | ----------- |
| Straight line through the **origin** | Bulk-dominated: the water really is that resistive, the geometric model is wrong by ~35× and the reason is still unknown | The soft-water FR-001 failure is real — R scales with conductivity, and A-001's floor gives ~600–800 kΩ, above the trigger point |
| Straight line with a **large intercept** | Interface-dominated: most of the 59–79 kΩ is the copper/water boundary, not the water | **The soft-water failure largely evaporates** — a fixed series term does not scale. Predicted 75–95 kΩ at 50 µS/cm instead of 590–790 kΩ |
| Not straight | Something is current- or time-dependent (charge transfer, oxide, contamination) | The interface is non-linear; AC excitation becomes the answer rather than a v2 nicety |

**The slope also gives the cell constant of a real, built probe** — measured rather than calculated. That is the number D-003 has been waiting for since 2026-08-02, and it does not need the water utility, an EC pen, or the geometry formula to be trusted.

**Do P-6 before P-3.** P-3 removes one unknown by looking it up; P-6 removes both by measuring them.

## P-4 — Geometry cross-check (open question 3)

The probe is annotated "10 mm", the photographs suggest the coil centres are 23–25 mm apart, and the two readings are not the same measurement. The cell constant depends on which.

| Quantity | Value | **Edge-to-edge or centre-to-centre?** |
| -------- | ----- | ------------------------------------- |
| Coil gap | | |
| Coil outer diameter | | — |
| Wire diameter | | — |
| Immersion depth at the mark | | — |

State the dimension explicitly next to the number. "10 mm" on its own is what caused this open question.

---

## P-5 — Trapped air (open question 5)

While the probe is immersed for P-2, look along the electrode surface.

- Are there bubbles held **between the turns** of the coil at the start, before any electrolysis begins?
- Does the water wet the wire, or bead off it? (Beading suggests a film — see P-1 step 2.)
- Optional comparison: flatten one spare electrode into a straight run of wire, immerse it to the same depth, and note whether the reading differs in the same direction.

Record what you see in a sentence. This one is a probe-design input for v2, not a blocker.

---

## What not to conclude from any of this

Stated in advance, because these are the three claims that would be easy to make and wrong:

1. **An ohmmeter reading is not a bulk water resistance.** It is the resistance of the whole chain — contacts, terminals, wire surface, double layer, water — under the meter's own excitation. P-2 is closer to the truth than P-1 for that reason.
2. **One water is not the range.** A-001 spans 50…500 µS/cm. Measuring one tap tells you where that tap sits, not whether the design covers the range. The soft-water case — where this probe would read ≈ 1.2 MΩ and **not trigger at all** — is not tested by anything here.
3. **A 30-minute pass in P-2 is not "no polarisation".** It is "not within 30 minutes at this current in this water". Say it that way in the write-up.

## After the measurements

1. Enter the raw numbers into this document's tables (or a copy of it) — raw first, conclusions second.
2. Update `probe-characterisation.md` §2 and §6 with the values and mark the open questions closed.
3. Write the outcome into `decision-journal.md`, including whether the 2026-08-02 figure survives.
4. Then, and only then, revisit A-002 and D-003 — with the cell constant computed from P-1 + P-3 rather than assumed.
