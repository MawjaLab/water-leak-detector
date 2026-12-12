# Probe v1 — Characterisation (A-002 / D-003)

Status: **Inspected + Measured + Calculated.** This document reconciles the assumed probe geometry (A-002) against the physical probe the owner built, and against the resistance measured with it on 2026-08-02. ~~It is the input to the A-002 / D-003 reconciliation that blocks G3.~~ **The reconciliation was descoped on 2026-08-11 (D-012) and no longer blocks G3** — the detection band is accepted on binary evidence instead of re-derived from a measured cell constant. **This document is not withdrawn by that:** its geometry, its arithmetic and the self-cancelling-alarm mechanism in §4 all still stand, and §7 remains the probe-design input for a v2.

Sources: `docs/01-requirements/requirements.md` (A-001, A-002, D-003, FR-001, FR-002, LR-001), `docs/02-system-design/system-architecture.md` (IF-001), `docs/03-hardware/simulation-plan.md` (MA-003), `sim-02-results.md` (trigger 428 kΩ, release 700 kΩ).

| Item | Value |
| ---- | ----- |
| Photographs | `media/photos/probe-v1-front.jpg`, `probe-v1-back.jpg`, `probe-v1-scale.jpg` |
| Geometry | Measured by the owner, 2026-08-04 |
| Resistance | Measured by the owner, 2026-08-02 |

---

## 1. What was built (Inspected, from the photographs)

A hand-made probe on a **rigid expanded-polystyrene carrier**, roughly 60 × 60 mm and ~15 mm thick:

- **Two electrodes**, each a **flat coil of bare silvery wire** (several turns, roughly 10–12 mm across), sitting proud of the front face. They are **not** two straight parallel conductors.
- The wire tails pass **through** the carrier into a **milled recess on the back face** and are fixed with **hot-melt adhesive** where they emerge (visible as translucent beads on both faces).
- The tails run to two **lever-type terminal blocks** (WAGO-style, one black one grey), which take the **blue multimeter probe tips**. So the measurement was taken through two extra contact pairs.
- The carrier is annotated **"10 mm"** in blue pen next to the electrodes.

The construction is sound for a bench characterisation, and the foam carrier is a sensible choice — it floats and it keeps the electrodes off the surface being watched.

**One observation that matters more than it looks.** The electrodes are coils, so "wire gap" and "immersed length" do not mean what they mean for two straight parallel wires:

- The **gap** varies over the electrode. The closest approach between the two coils sets most of the field; turns further away contribute progressively less.
- The **immersed length** is not a length of wire. A flat coil dipped 4 mm into water is, for most of its turns, *fully* submerged — so the wetted wire length is the length of whatever fraction of the coil is under water, which is many times 4 mm.

Read against the ruler in `probe-v1-scale.jpg`, the two coil centres sit about **23–25 mm apart** with an edge-to-edge gap of roughly **12–15 mm**. That is not a contradiction of the stated 10 mm — the ruler is neither in the plane of the electrodes nor square to the camera, so this reading is worth ±5 mm at best — but it is not a confirmation of it either. **See open question 1.**

## 2. What was measured

| Quantity | Value | Term |
| -------- | ----- | ---- |
| Wire gap | **10 mm** | Measured (owner, 2026-08-04) |
| Immersed length | **4 mm** | Measured (owner, 2026-08-04) |
| Wire outer diameter | 0.60 mm | Measured (owner, 2026-08-02) |
| Wire material | **Silver-plated copper, unlacquered** — Conrad Components 607615, *Kupferdraht versilbert*, electrolytic copper with a silver-plated surface, 0.60 mm, 40 m, MPN 1516006/40 | Inspected (owner-supplied source, 2026-08-09). **Supersedes** the 2026-08-05 photo inference of "tinned copper"; the wetted metal is **silver**, not tin and not copper |
| Probe-path resistance, normal tap water | **120 kΩ ± 20 kΩ** | Measured (owner, 2026-08-02) |
| Initial or settled reading? | **not recorded** | — |
| Water conductivity | **not measured** | — |

## 3. What the geometry predicts, and the gap between that and the reading

For two parallel cylinders of radius *a*, centre-to-centre distance *d*, immersed length *L*, in a medium of conductivity σ:

    R = arccosh(d / 2a) / (π · σ · L)

With d = 10 mm, a = 0.30 mm, L = 4 mm the cell constant is **K = 279 m⁻¹ (2.8 cm⁻¹)** — about **3× larger** than A-002's assumed 1 cm⁻¹, which is the direction the 2026-08-02 measurement already suggested.

| Water | σ | Predicted R | |
| ----- | -: | ----------: | - |
| Typical German tap water | ≈ 500 µS/cm | **5.6 kΩ** | |
| A-001 worst case, "very soft" | 50 µS/cm | **55.8 kΩ** | |
| — measured — | ? | **120 kΩ** | ← |

**The measurement is not explained by the geometry.** Inverting the formula, a 120 kΩ reading on this probe implies a conductivity of **≈ 23 µS/cm** — below the floor A-001 sets for "very soft water", and close to demineralised water. Tap water is not that. Something other than bulk water conductivity is setting this reading.

Sensitivity check, in case the immersed length is the culprit (Calculated):

| Immersed length | K | R at 500 µS/cm | R at 50 µS/cm |
| --------------: | -: | -------------: | ------------: |
| 2 mm | 558 m⁻¹ | 11.2 kΩ | 111.6 kΩ |
| **4 mm** | **279 m⁻¹** | **5.6 kΩ** | **55.8 kΩ** |
| 8 mm | 139 m⁻¹ | 2.8 kΩ | 27.9 kΩ |

Even at half the stated immersion, typical tap water gives ~11 kΩ. The measured value is an order of magnitude away.

**Honest limit on this calculation.** The formula is a two-dimensional result and assumes L ≫ d. Here L = 4 mm and d = 10 mm, so it is being used outside its validity range and **understates** R — end effects around such short electrodes add spreading resistance the formula does not carry. The true cell constant could plausibly be several times 279 m⁻¹. That weakens the numbers but not the direction: to reach 120 kΩ in 500 µS/cm water the cell constant would have to be **~6000 m⁻¹, about 21× the two-dimensional value**, which end effects alone do not deliver for this geometry.

## 4. The most likely explanation, and why it matters more than the number

**Electrode polarisation on a DC ohmmeter.** A multimeter measures resistance by forcing DC. In an electrolyte that immediately builds a double layer at each electrode, adds a counter-EMF, and the meter reads a resistance that is high and climbing. The project anticipated exactly this — LR-001 says "the DC reading drifts (electrode polarization) — the drift is anticipated in the script and used to introduce the electrolysis limitation".

This makes the unrecorded **initial-vs-settled** detail the decisive one, not a bookkeeping detail: a settled DC reading can be an order of magnitude above the initial one, and the initial reading is the one closer to the bulk resistance.

Contributing candidates that would push the same way, none excluded:

1. **Surface film on the wire.** ~~The wire is bright and may be tinned or lacquered~~ — **answered 2026-08-09: the stock is Conrad 607615, silver-plated copper, explicitly unlacquered**, so an enamel skin is excluded and the wetted metal is silver. A silver-chloride layer forms in chloride-bearing tap water and still adds a series term, but **Ag/AgCl is the classic non-polarisable pair**, which argues for a *small* interface term rather than a large one. Relevant to H-1 (open point 23), where it is evidence against the interface being ~60 kΩ.
2. **Contact resistance in the measurement chain.** Two lever terminals and two probe tips sit between the meter and the electrodes.
3. **Wetting.** With 4 mm of immersion and a coil geometry, air trapped between turns reduces the wetted area well below the geometric estimate.

### The consequence for the circuit, which is not the same as the consequence for the number

The detector is DC-excited, so **the circuit sees the same polarising behaviour the multimeter does** — MA-003 models the probe as "a pure ohmic resistance, no capacitance, no electrode effects", and this is where that assumption is cashed.

Probe current in the wet state (Calculated, at rail = 2.8 V, R_part = 180 kΩ):

| Probe resistance | V_sense | Probe current |
| ---------------- | ------: | ------------: |
| 120 kΩ (measured wet) | 1.680 V | **9.33 µA** |
| 428 kΩ (SIM-02 trigger) | 0.829 V | 4.61 µA |
| 700 kΩ (SIM-02 release) | 0.573 V | 3.18 µA |

**~9 µA flows through the water continuously for as long as the alarm sounds.** If polarisation raises the apparent probe resistance from 120 kΩ past the **700 kΩ release threshold**, the Schmitt releases and **the alarm stops while the water is still there.** The available headroom is **5.8×**.

That is an **FR-003 risk** ("buzzer sounds continuously while the trigger condition holds") and an **FR-004 risk**, and it is distinct from the electrolysis limitation already accepted in v1 — that one is about probe corrosion and gassing over time, not about the alarm cancelling itself. **No simulation in this project can find it**, because MA-003 excludes the mechanism by construction. It is a bench test.

## 5. What this does to A-002 and D-003

**A-002 is superseded on geometry** (§2 above) and the assumed cell constant of 1 cm⁻¹ is wrong by at least 3×.

**D-003 is not yet reconcilable, and the reason has changed.** Before today the blocker was "we do not know the probe geometry". The geometry is now known and it is *not* what stops the reconciliation — what stops it is that **the one resistance measurement has two unknowns in it** (the water's conductivity and the probe's cell constant) and is, on the geometry, too high for either to explain alone.

What is safe to say now:

- With **this probe in this water**, the wet reading of 120 kΩ sits inside the FR-001 trigger band with **1.7× margin to the 200 kΩ requirement** and **3.6× to the 428 kΩ actual trigger point** — the alarm does fire. The ×10 margin D-003 was built on is gone, which the journal already recorded on 2026-08-02.
- In **softer water** the resistance scales inversely with conductivity. If the tested water is typical tap water and A-001's 50 µS/cm floor is real, the same probe would read roughly **10× higher — around 1.2 MΩ — which is above the 428 kΩ trigger point, and the detector would not fire at all.** This is the FR-001 failure mode the ×10 margin existed to prevent, and it is now a live risk rather than a theoretical one.

## 6. Open questions, in the order they should be answered

| # | Question | Why it blocks | Cheapest way to answer |
| - | -------- | ------------- | ---------------------- |
| 1 | Is the resistance reading **initial or settled**? | Decides whether 120 kΩ is near the bulk resistance or a polarisation artefact — and therefore whether D-003's band is being reconciled against a real number | Re-measure and write down the reading at t ≈ 1 s and at t ≈ 60 s. The ratio is the answer, and it is also LR-001's on-camera moment |
| 2 | What is the **conductivity of the test water**? | Removes one of the two unknowns and makes the cell constant computable from the measurement | German utilities publish "elektrische Leitfähigkeit" in their annual water analysis for the supply area — free and citable. A TDS/EC pen is ~€10 |
| 3 | Is the stated **10 mm** gap edge-to-edge or centre-to-centre? | Changes the cell constant; the photo suggests centres are 23–25 mm apart | One caliper reading, recorded with which dimension it is |
| 4 | Does the apparent resistance **rise past 700 kΩ** under sustained ~9 µA DC? | FR-003/FR-004 — the alarm may cancel itself | ~~Bench: leave the probe wetted, log resistance over 10–30 minutes at a comparable current. Do this before G3~~ — **moved to bring-up 2026-08-11 (D-012, open point 9).** FR-003 and FR-004 are bench Tests that sound the alarm on a wet probe by construction, so the mechanism surfaces there with the real alarm current flowing, and no separate protocol is needed. Not excluded and not measured: observed drift is ≤ 2.3× against the 8.9× needed to release from the worst wet reading |
| 5 | Does the coil geometry trap **air** at 4 mm immersion? | Explains part of the discrepancy and is a probe-design input for v2 | Inspect while immersed; compare a flattened electrode against the coil |

**Recommended order: 1, then 2.** Together they either validate the measurement or condemn it, and every other number here depends on which.

## 7. Probe design notes carried to the schematic phase

- **Straight parallel conductors beat coils** for this application, not because they perform better but because their cell constant is *calculable* — the design can then be sized from geometry rather than from one reading in one water. The coil buys wetted area at the cost of predictability.
- **A smaller gap is the cheap lever.** The cell constant goes as arccosh(d/2a), which is weakly (logarithmically) dependent on the gap, while wetted length divides it directly. Lengthening the electrodes is the stronger move: 4 mm → 15 mm cuts the cell constant by ~3.8×.
- **Reconsider the ×10 margin in D-003 explicitly**, rather than letting it erode. Either the band is re-derived from a characterised probe, or D-003 is restated with the smaller margin and the soft-water case is accepted in writing.
- The **foam carrier is worth keeping** for the video: it makes the probe visible, it floats, and it is the kind of thing a viewer can copy without a PCB.
