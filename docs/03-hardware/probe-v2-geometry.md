# Probe v2 — Geometry Design

Status: **Calculated.** A proposed geometry and the model behind it. Nothing here is measured, and no requirement is closed. The point of the design is not that it performs better than v1 — it is that its cell constant can be **computed before it is built**, so the detection band can be sized from geometry instead of from one reading in one water.

Sources: `probe-characterisation.md` (v1, the 22× discrepancy, §7 design notes), `docs/01-requirements/requirements.md` (A-001, A-002, D-003, FR-001, FR-002), `docs/02-system-design/system-architecture.md` (IF-001), `sim-02-results.md` (trigger 428 kΩ, release 700 kΩ), `docs/00-project-overview/README.md` (§Problem Statement — the use case this geometry serves).

---

## 1. What v1 established, in one paragraph

The v1 probe's *geometric* cell constant is 279 m⁻¹. Its *effective* cell constant, back-calculated from the one measurement, is ≈ 6000 m⁻¹ — **22× apart**. Until those two numbers agree, no measurement on that probe can size a detection band, because the band would be sized against an effect nobody has identified. v2 exists to close that gap, and every choice below is made for calculability first and performance second.

## 2. The use case decides the model

The problem statement is a leak **behind a washing machine or under a kitchen sink** — water spreading across a floor. That is not a dip test. It means:

- The electrodes **lie flat in a shallow layer**, they do not hang vertically in a body of water.
- The wetted length is set by **how far the puddle has spread**, not by how deep the probe is pushed in.
- The conducting medium is bounded by an insulating floor below and air above.

v1's foam carrier was designed for the other case — floating in a tray. It is a good demonstration prop and a poor floor probe, and that mismatch is part of why its numbers did not reconcile.

## 3. The model, and its two regimes

For two parallel cylinders of radius *a*, centre distance *d*, bridged length *L*, in a medium of conductivity σ:

**Deep water (layer depth h ≳ d):**

    R = K / σ        with   K = 2 · arccosh(d / 2a) / (π · L)

The factor **2** is the half-space correction. The wires sit at an insulating boundary, so by the method of images the current is confined to the half-space above it and the resistance doubles relative to the textbook full-space formula. Getting this factor wrong is a 2× error in every number downstream, and it does not appear in the formula as usually quoted.

**Thin layer (h ≲ d):**

    R = d / (σ · h · L)

Sheet conduction through a layer of thickness *h*. The two expressions agree at

    h* = π · d / (2 · arccosh(d / 2a))

| d | 2 mm | 3 mm | 5 mm | 8 mm | 10 mm |
| - | ---- | ---- | ---- | ---- | ----- |
| **h\*** | 2.39 mm | 2.67 mm | 3.43 mm | 4.54 mm | 5.25 mm |

which is the honest version of the "h ≳ d" rule of thumb.

### The consequence that shapes the whole design

**A condensation film and a shallow leak are the same object.** Both are a thin conductive layer of thickness *h* across the electrodes, and both obey `R = d/(σ h L)`. There is no geometric feature that distinguishes them — a probe that detects a 5 µm leak film will alarm on a 5 µm condensation film, because electrically they are indistinguishable.

So FR-002's false-alarm immunity is **not** a geometry problem that can be solved. It is a *threshold* problem: the trigger point sets a layer-thickness boundary, and geometry only decides where that boundary falls. Stating this plainly is worth more than any of the numbers below, because it closes off a design direction that looks promising and is not.

### Where the model is still weak

- **L ≫ d.** The deep-water formula is two-dimensional and understates R when the bridged length is comparable to the gap. At the sensitivity-critical case below, L/d = 3.3 — inside the region where end effects matter and **not** conservative. An explicit allowance is carried for it in §5 rather than being hidden.
- **Electrode effects are excluded**, exactly as MA-003 excludes them in the simulations. Polarisation is carried as a budget factor, not modelled.
- **The floor is assumed insulating.** A metal drip tray under a washing machine is not, and would short the probe. Worth one line in the build instructions.

## 4. The decomposition that makes the design tractable

Three different lengths do three different jobs, and conflating them is what made v1 hard to reason about:

| Quantity | What it sets | Design consequence |
| -------- | ------------ | ------------------ |
| **L_min** — the shortest bridged length that must trigger | **Sensitivity.** This is the real detection spec | Pick it, then size everything against it |
| **L_total** — the full electrode length | **Coverage** (how likely the probe is to meet the spreading water) *and* **film exposure** (a film covers all of it) | Longer finds water sooner and false-alarms sooner |
| **h** — layer depth | Which regime applies | Below h\* the thin-layer formula governs |

**L_min sets sensitivity; L_total sets coverage.** Making the probe longer does not make it more sensitive to a small puddle — it makes it more likely to *find* one, and more vulnerable to a film.

## 5. Sizing against FR-001

The requirement: trigger at ≤ 200 kΩ (FR-001), at A-001's soft-water floor of 50 µS/cm, with only L_min bridged.

    K_max = 200 kΩ · σ_min / (f_pol · f_end)

where `f_pol` is the polarisation factor (**the number P-1 measures this evening**) and `f_end` is the end-effect allowance from §3. Both are ≥ 1 and both eat the same budget.

With 1.0 mm wire (a = 0.5 mm), half-space:

| d | L_min | K (m⁻¹) | R @ 50 µS/cm | R @ 500 | R @ 2790 | **f_pol × f_end allowed** |
| -: | -: | -: | -: | -: | -: | -: |
| 2 mm | 5 mm | 168 | 33.5 kΩ | 3.4 kΩ | 601 Ω | 6.0 |
| 2 mm | **10 mm** | 84 | 16.8 kΩ | 1.7 kΩ | 301 Ω | **11.9** |
| 2 mm | 20 mm | 42 | 8.4 kΩ | 0.8 kΩ | 150 Ω | 23.9 |
| 3 mm | 5 mm | 224 | 44.9 kΩ | 4.5 kΩ | 804 Ω | 4.5 |
| **3 mm** | **10 mm** | **112** | **22.4 kΩ** | **2.2 kΩ** | **402 Ω** | **8.9** |
| 3 mm | 20 mm | 56 | 11.2 kΩ | 1.1 kΩ | 201 Ω | 17.8 |
| 5 mm | 10 mm | 146 | 29.2 kΩ | 2.9 kΩ | 523 Ω | 6.9 |
| 8 mm | 10 mm | 176 | 35.3 kΩ | 3.5 kΩ | 632 Ω | 5.7 |

With **0.6 mm wire (a = 0.3 mm)** — the stock on hand, and the basis of the recommendation in §8:

| d | L_min | K (m⁻¹) | R @ 50 µS/cm | R @ 500 | R @ 2790 | **f_pol × f_end allowed** |
| -: | -: | -: | -: | -: | -: | -: |
| 3 mm | 10 mm | 146 | 29.2 kΩ | 2.92 kΩ | 523 Ω | 6.9 |
| 3 mm | 15 mm | 97 | 19.5 kΩ | 1.95 kΩ | 349 Ω | 10.3 |
| 3 mm | 20 mm | 73 | 14.6 kΩ | 1.46 kΩ | 262 Ω | 13.7 |
| 5.08 mm | 10 mm | 180 | 36.0 kΩ | 3.60 kΩ | 645 Ω | 5.6 |
| **5.08 mm** | **15 mm** | **120** | **24.0 kΩ** | **2.40 kΩ** | **430 Ω** | **8.3** |
| 5.08 mm | 20 mm | 90 | 18.0 kΩ | 1.80 kΩ | 322 Ω | 11.1 |
| 8 mm | 15 mm | 139 | 27.9 kΩ | 2.79 kΩ | 499 Ω | 7.2 |
| 8 mm | 20 mm | 104 | 20.9 kΩ | 2.09 kΩ | 374 Ω | 9.6 |

Thinner wire costs ~23–30 % in K against 1.0 mm — an arccosh term, and not a reason to wait for stock.

## 6. Sizing against FR-002 — and why it pulls the other way

The false-alarm case is a **uniform film over the full electrode length**, which is the lowest resistance a non-leak can produce. Layer thickness that reaches the 428 kΩ trigger point, at 500 µS/cm:

| d \ L_total | 40 mm | 60 mm | 80 mm | 120 mm |
| ----------: | ----: | ----: | ----: | -----: |
| 2 mm | 2.3 µm | 1.6 µm | 1.2 µm | 0.8 µm |
| **3 mm** | **3.5 µm** | 2.3 µm | 1.8 µm | 1.2 µm |
| 5 mm | 5.8 µm | 3.9 µm | 2.9 µm | 1.9 µm |
| 8 mm | 9.3 µm | 6.2 µm | 4.7 µm | 3.1 µm |

Shorter probes are not in this table because §5's first pass never considered them; at **L_total = 20 mm** the same formula gives **11.7 µm at d = 5.08 mm** and 7.0 µm at d = 3 mm, which is where the recommendation in §8 ends up.

**The wire diameter does not appear in the thin-layer formula at all**, so film immunity is identical for 0.6 mm and 1.0 mm wire. This table serves both.

Bigger is safer. Reading §5 and §6 together:

- **d ↓** improves sensitivity weakly (arccosh, logarithmic) and hurts film immunity strongly (linear).
- **L_total ↑** improves coverage linearly and hurts film immunity linearly, with **no effect on sensitivity at all**.
- **L_min ↑** improves sensitivity linearly, but it is a *specification*, not a construction parameter — raising it means admitting the probe needs more water before it responds.

The one clean lever: **scale d and L_total together.** Film immunity depends on d/L_total, which stays constant, while K falls with L. It costs physical size, and d is capped by the puddle depth the product must work in.

## 7. The optimisation criterion — lower resistance is *not* better

The first pass of this document sized the probe for the lowest cell constant that was practical, on the unexamined assumption that a lower probe resistance is always better for the circuit. **It is not, and the circuit says so directly.**

`V_sense = rail · Rpart/(R_probe + Rpart)` with Rpart = 180 kΩ. At a 3.3 V battery (rail 3.077 V):

| R_probe | V_sense | % of rail | gained over the row above |
| ------: | ------: | --------: | ------------------------: |
| 428 kΩ | 0.911 V | 29.6 % | — (this is the trigger point) |
| 200 kΩ | 1.458 V | 47.4 % | +547 mV |
| 100 kΩ | 1.978 V | 64.3 % | +521 mV |
| 50 kΩ | 2.408 V | 78.3 % | +430 mV |
| 22 kΩ | 2.742 V | 89.1 % | +334 mV |
| 10 kΩ | 2.915 V | 94.7 % | +173 mV |
| 2 kΩ | 3.044 V | 98.9 % | +128 mV |
| 100 Ω | 3.076 V | 99.9 % | **+32 mV** |

Below ~20 kΩ the stage is already saturated and the returns collapse — the last factor of 20 in probe resistance buys **32 mV** on a node that switches at ~0.9 V. Meanwhile every step down that ladder is bought with a proportional loss of film immunity, because the same geometry change that lowers K also lowers the layer thickness at which a non-leak trips the trigger.

**So the ideal probe resistance is the highest one that still satisfies FR-001, not the lowest one achievable.** Excess sensitivity is not free margin; it is film immunity spent on a voltage the circuit cannot use.

**The design rule that follows:** maximise the gap and minimise the total length, subject to the worst credible wet case landing at FR-001's 200 kΩ. Rearranged into a sizing formula:

    L_min = arccosh(d / 2a) · f / (500 · π)      [metres, with f = f_pol × f_end]

with the gap capped by the shallowest puddle the product must work in (h\* from §3).

## 8. Recommendation

Sized for **0.6 mm wire**, the stock on hand.

| Parameter | Value | Why |
| --------- | ----- | --- |
| Electrode gap **d** | **5.08 mm** — *two perfboard pitches* | h\* = 2.8 mm, so the deep-water model still holds in a shallow floor puddle. Landing the gap on 2 × 2.54 mm makes it repeatable by construction rather than by measurement, and buildable on the same grid as the rest of the project |
| Wire diameter | **0.6 mm** (a = 0.3 mm) | What is available. Costs ~30 % in K against 1.0 mm wire — a logarithmic term, not worth waiting for stock |
| **L_total** | **20 mm** (≈ 8 pitches) | Short, because L_total is the film-exposure length and contributes nothing to sensitivity |
| **L_min** (spec, not construction) | **15 mm** | The detection guarantee: *the alarm sounds once at least 15 mm of the pair is bridged*. On a 20 mm probe, water that reaches it bridges most of it |

**Resulting numbers**

| | 15 mm bridged (L_min) | 20 mm bridged (full) |
| --- | ---: | ---: |
| K | 120 m⁻¹ | 89.4 m⁻¹ |
| R at 50 µS/cm | 24.0 kΩ | 17.9 kΩ |
| R at 500 µS/cm | 2.40 kΩ | 1.79 kΩ |
| R at 2790 µS/cm | 430 Ω | 320 Ω |

- **Against FR-001's 200 kΩ:** 8.4× of budget for `f_pol × f_end`.
- **Against the actual 428 kΩ trigger point:** 17.8×.
- **Film trigger threshold: 11.7 µm** in typical tap water (117 µm in soft water, 2.1 µm at the TrinkwV cap).

**Compared with the first pass** (1.0 mm wire, d = 3 mm, L_total = 40 mm): the same FR-001 budget — 8.4× against 8.9× — for **3.3× better film immunity**, 11.7 µm against 3.5 µm, on a smaller probe made from wire that is already in the drawer. The gain came entirely from applying the criterion in §7 instead of minimising K.

**Prediction worth testing.** In ordinary tap water (~500 µS/cm) this probe should read **1.8–2.4 kΩ** on a meter, before polarisation. That is a falsifiable number: if a built probe reads tens of kΩ, the model is wrong or the wire is not bare, and it is better to find that out on a probe whose geometry is known than on one whose geometry is not.

**The gap tolerance is generous, and that changes what to be careful about when building it.** K depends on the gap only through arccosh:

| built gap | 2.0 mm | 2.5 mm | 3.0 mm | 3.5 mm | 4.0 mm |
| --------- | -----: | -----: | -----: | -----: | -----: |
| K vs nominal | −25 % | −11 % | 0 % | +9 % | +17 % |

±0.5 mm on the gap costs ~10 %. The bridged length enters **linearly**, and it is set by the water rather than by the builder. So construction effort belongs on *keeping the electrodes straight, parallel and coplanar over their full length* — not on hitting 3.00 mm.

## 9. What this replaces in D-003

D-003 carries a blanket **×10 margin** for "partial wetting, surface films and electrode effects". This design replaces one lumped factor with an itemised budget:

| Was | Becomes |
| --- | ------- |
| ×10, unattributed | **f_wet**: eliminated — folded into the L_min specification, which states the wetting case rather than guessing at it |
| | **f_pol**: measured by P-1 this evening |
| | **f_end**: an allowance for L_min/d = 3.3, unquantified, direction known (non-conservative) |
| | Available budget for the two remaining factors together: **8.4×** |

That is the substantive difference between v1 and v2, and it is not about the probe at all — it is about knowing which factor each part of the margin was spent on.

## 10. The decision this evening's P-1 makes

P-1 returns `f_pol = R(settled)/R(initial)`. The recommendation holds while `f_pol × f_end ≤ 8.4`:

| P-1 result | What to do |
| ---------- | ---------- |
| **f_pol ≤ 3** | Recommendation stands with ~2.8× left for end effects. Build it |
| **f_pol 3…6** | Stands, but the end-effect allowance is thin. Cheapest fix: raise **L_min to 20 mm** — the probe's full length — which lifts the budget to **11.1×** and costs nothing but a stricter detection guarantee (the water must bridge the whole probe). Only if that is unacceptable, lengthen the probe and pay in film immunity |
| **f_pol > 8** | Geometry alone cannot recover it. The conclusion is not a bigger probe — it is that **DC excitation is the problem**, and AC probe excitation moves from a v2 idea into a v1 requirement. That is a G1/G2 question, not a probe question |

**A large f_pol is not a bad result.** It would be the measurement that finally explains v1's 22× discrepancy, and it would redirect the design at the one place where the effort actually pays.

## 11. Material and construction

- **Interim: 0.6 mm silver-plated copper**, the stock on hand, and fine for the bench probe, the P-1/P-2 measurements and the breadboard. **Identified 2026-08-09: Conrad Components 607615**, *Kupferdraht versilbert* — electrolytic copper, silver-plated surface, **explicitly unlacquered**, 40 m, MPN 1516006/40. This supersedes the earlier reading of the photographs as tinned copper.
  - **(1) The enamel caution is now closed by the datasheet rather than by scraping.** The stock is sold unlacquered, so a partly-stripped magnet wire is excluded as an explanation for v1's 120 kΩ. **Still do the dry wire-to-wire touch (~0 Ω), and now also the between-electrodes touch (must read OL)** — see the protocol's step 0.
  - **(2) The electrolysis beat is about silver, not copper.** The wetted metal is silver over copper. In chloride-bearing tap water the anode forms a silver-chloride layer; **Ag/AgCl is the classic non-polarisable reference pair**, so the interface impedance should be *low* and stable at the µA currents here — which is why this material fact is evidence in H-1 (decision journal, open point 23). Two caveats: a fresh silver surface in low-chloride water polarises like any other, and the plating is only a few µm, so **wear-through in a long endurance run exposes copper** and the copper cautions return.
- **For the perfboard build and any endurance test: stainless steel 316/316L.** The anode is the electrode that suffers; copper corrodes and contaminates, plated copper (silver or tin) loses its coating and then behaves as copper, bare steel rusts. **1.0 mm 316L TIG filler rod** is the practical form — sold straight, in 1 m lengths, for a few euros, available anywhere. It also closes the "is the wire lacquered?" question by construction, because filler rod is bare by definition. Note that changing wire diameter from 0.6 to 1.0 mm lowers K by ~23 % (an arccosh term), which spends into margin rather than out of it — no re-sizing needed.
- **Stainless does not solder with normal flux.** Terminate mechanically — screw or lever terminals, or bend the rod ends 90° and clamp them. This is a build detail worth showing on camera rather than hiding.
- **Carrier:** an FR4 or plastic strip holding the two rods parallel, with the rods standing ~1 mm proud of the underside so the layer being measured is the floor's, not the carrier's. Keep the carrier narrow — a wide flat carrier holds its own film between the electrodes.
- **The floor must be insulating.** A metal drip tray under a washing machine shorts the probe. One line in the instructions; also a genuine product limitation worth stating rather than discovering.
- Probe leads short (mains-hum pickup on a high-impedance node is a listed chatter risk).

## 12. What this does not settle

1. **Nothing is measured.** Every number is Calculated from a model with a known weak spot at L_min/d = 3.3.
2. **The film threshold needs a bench test**, not a formula: probe in a closed humid box for some hours, log resistance, see whether condensation reaches the trigger. This is the FR-002 case and no simulation covers it — MA-003 excludes electrode effects and there is no film model at all.
3. **The band is not re-derived here.** That waits on P-1 and P-3. What this document provides is a probe whose cell constant *can* be put into the derivation once those two numbers exist.
4. ~~**IF-001's stated wet range (≈ 0.3 kΩ … ∞) is superseded by this geometry**~~ — with 40 mm bridged at the TrinkwV conductivity cap the probe reaches **≈ 100 Ω**. The circuit does not care (Rpart = 180 kΩ dominates the sense current either way, ~15.6 µA at both values), so this is a documentation correction and not a design change. **Applied 2026-08-09** (open point 12), against the v3 build rather than this one: IF-001 and the Building Blocks row now read ≈ 0.08 kΩ … ∞. The requirements-level source of the old figure is open point 19.
5. **v1 is not thrown away.** It stays the on-camera demonstration probe: it floats, it is visible, and the story of why its numbers did not reconcile is the most instructive thing in this phase.
