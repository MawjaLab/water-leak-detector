# Probe v3 — Geometry and Model

Status: **Calculated.** No measurement of resistance in this document; the dimensions are owner-supplied. Photographs: `media/photos/probe-v3-*.jpg`.

This document does **not** replace `probe-v2-geometry.md`. That document establishes the model, the two regimes, the three-lengths decomposition and the optimisation criterion, and all of it still applies. What follows is v3's geometry substituted into it, and the three places where v3 lands differently.

## 1. The build

| Parameter | Value | How it is known |
| --------- | ----- | --------------- |
| Deployment orientation | **flat on the floor** | Owner, 2026-08-08. The v2 use case is unchanged — a leak spreading across a floor. The vertical position in the photographs is a holding position, **not** the service position, and §5 shows it must not be the test position either |
| Topology | **two hairpins side by side, A-A ‖ B-B** | Owner, 2026-08-08. Each electrode is one U; the two U's face each other across a single gap |
| Electrode gap **d** | **5.08 mm** | Owner measures ~5 mm; the legs sit in perfboard holes, so the value is grid-locked to 2 × 2.54 mm. Taking 5.00 instead of 5.08 changes `arccosh` by 0.6 % and is ignored |
| U width | **20 mm** | Owner, 2026-08-08 |
| Leg length | **30 mm** | Owner, 2026-08-08 |
| Wire diameter | **0.6 mm** (a = 0.3 mm) | Owner, 2026-08-08. Same stock as v2 |
| Developed wire per electrode | 80 mm | 30 + 20 + 30 |

## 2. The length that enters the formula

The cylinder formula's `L` is **not** the wire length. It is the length over which the two electrodes run parallel at distance `d` — here the two **facing inner legs**. The outer legs are 20 mm further away and are treated separately in §4; the bottom bars run perpendicular to the gap and do not contribute a parallel path at all.

**Lying flat and fully covered, the facing legs are wetted over their whole length:**

    L_face = leg length = 30 mm

This supersedes the ≈ 70 mm "wetted developed length" answered on 2026-08-08. That figure was given under a vertical-dip framing; with the probe flat, all 80 mm of each electrode is wetted, and the 30 mm of *facing* leg is what the formula uses. The two answers are consistent — they measure different things.

## 3. K and R

Same model as v2 §3: two parallel cylinders at an insulating boundary, so the half-space image doubles every resistance.

    K = 2 · arccosh(d / 2a) / (π · L)        arccosh(5.08 / 0.6) = 2.826

    K = 2 × 2.826 / (π × 0.030 m) = **60.0 m⁻¹**

| σ | | R |
| - | - | -: |
| 50 µS/cm | A-001 floor, soft water | **12.0 kΩ** |
| 500 µS/cm | A-001 ceiling, typical tap | **1.20 kΩ** |
| 2790 µS/cm | TrinkwV cap | **215 Ω** |

Against v2 as built (K = 90 m⁻¹, 1.80 kΩ at 500 µS/cm), v3 reads **1.5× lower**, entirely because the facing length is 30 mm instead of 20 mm. `d` and `a` are unchanged, so nothing else moved.

## 4. The outer legs — why the prediction is a bracket

§3 counts only the facing pair. The outer legs are not open circuits: each sits at its own electrode's potential and carries current to the other electrode across a wider gap. Positions across the flat array:

| pair | separation | arccosh(d/2a) | relative conductance |
| ---- | ---------: | ------------: | -------------------: |
| A_in – B_in | 5.08 mm | 2.826 | 0.354 |
| A_in – B_out | 25.1 mm | 4.426 | 0.226 |
| A_out – B_in | 25.1 mm | 4.426 | 0.226 |
| A_out – B_out | 45.1 mm | 5.012 | 0.200 |

Summed naively as parallel paths, total conductance is **2.84×** the facing pair alone. That sum over-estimates — the four conductors share one potential field and the two-cylinder formula does not superpose — but the direction is certain: **the outer legs can only lower R, never raise it.**

    R(500 µS/cm, flat, fully covered)  =  0.42 … 1.20 kΩ

with the upper end (facing pair only) the conservative reference used throughout.

**Closing this bracket needs a 4-conductor capacitance-matrix solve, and it is not worth doing.** P-7's verdict is whether R *stops falling* with depth — a statement about the shape of a curve, not its height, and a plateau is a plateau wherever it sits. The protocol already makes this argument about the unmeasured conductivity; v3 supplies a second, independent instance of it.

## 5. Orientation is not cosmetic — vertical destroys the plateau

**This is the sharpest consequence of the v3 shape and it governs how P-7 must be run.**

Lying **flat**, the wetted facing length is fixed at 30 mm as soon as the water covers the wire. Raising the water level after that changes nothing about the geometry, so below the crossover the resistance flattens — which is exactly the signature P-7 looks for.

Held **vertically**, as in `probe-v3-vertical-holding-position.jpg`, pushing deeper wets *more leg*. `L_face` grows with immersion depth, `K` falls as 1/L, and **R keeps falling for as long as there is dry wire left.** There is no plateau to find.

So a vertical P-7 run would produce a monotonically falling curve, which the outcome table reads as *"not the deep-water regime at all"* — a model failure that is really a mis-run test. **Run P-7 flat.**

    h* = π · d / (2 · arccosh(d / 2a)) = **2.82 mm**

`h*` depends only on `d` and `a`, both unchanged from v2, so the crossover and the P-7 depth rows carry over untouched.

## 6. Sensitivity against FR-001 — unchanged, and that is the point

FR-001 asks for a trigger at ≤ 200 kΩ at the 50 µS/cm floor with only `L_min` bridged. `L_min` is a *specification*, not a build property, so it does not move when the probe gets longer:

| L_min bridged | K (m⁻¹) | R @ 50 µS/cm | margin to FR-001's 200 kΩ |
| ------------: | ------: | -----------: | ------------------------: |
| 5 mm | 360 | 72.0 kΩ | 2.8× |
| **10 mm** | **180** | **36.0 kΩ** | **5.6×** |
| 15 mm | 120 | 24.0 kΩ | 8.3× |
| 20 mm | 90 | 18.0 kΩ | 11.1× |

Identical to v2 §5 row for row, because `d` and `a` are identical. **v3 is neither more nor less sensitive than v2 to a small puddle.** Against the actual 428 kΩ trigger point from SIM-02, the 10 mm row carries 11.9×.

## 7. Film immunity against FR-002 — this is where v3 pays

The false-alarm case is a uniform film over the whole structure. Flat, the facing length is the same 30 mm the deep case uses, so one number serves both:

    h_trigger = d / (σ · R_trigger · L)

| | v2 as built (L = 20 mm) | **v3 (L = 30 mm)** |
| - | -: | -: |
| @ 500 µS/cm | 11.9 µm | **7.9 µm** |
| @ 50 µS/cm | 119 µm | **79 µm** |

**v3 false-alarms on a film 1.5× thinner than v2 does**, and thinner still if §4's outer-leg conductance is real — down to ≈ 2.8 µm at the pessimistic end. Soft water is the safer case here, not the harder one: lower σ needs a thicker film to trigger.

## 8. The trade v3 actually made

`probe-v2-geometry.md` §4 states it in advance: **L_total ↑ improves coverage linearly and hurts film immunity linearly, with no effect on sensitivity at all.** Reading §6 and §7 together, that is exactly what happened:

| axis | v2 → v3 | verdict |
| ---- | ------- | ------- |
| Sensitivity (`L_min`) | unchanged, 5.6× budget at 10 mm | never was the binding constraint |
| Coverage (`L_total`) | 20 → 30 mm of facing leg, 80 mm of wire per electrode | **bought**, 1.5×, and it is a real gain |
| Film immunity | 11.9 µm → 7.9 µm | **paid**, 1.5× |

The gain and the cost are both legitimate. What matters is that it is now a **decision with numbers on both sides** rather than a side effect of building something bigger. Open point 13 — the film threshold is calculated, never tested — gets 1.5× harder, and it was already the item with no simulation behind it.

## 9. What this does not settle

- **The outer-leg bracket** (§4) is a factor of 2.84 and is not closed analytically. It does not block P-7.
- **The film threshold remains Calculated**, as in v2. There is no film model in any simulation and MA-003 excludes electrode effects. Open point 13 is unchanged in kind and worse in degree.
- **Whether the wire is bare over the full wetted length.** The v2 build carried flux and hot-melt residue that would locally prevent wetting and read high. The same check applies to v3: a dry wire-to-wire touch must read ~0 Ω, and the wire should be clean before it goes in.
- **The dimensions are owner-supplied to the nearest millimetre.** ±1 mm on the leg length is ±3 % on every resistance here — immaterial to the verdict, and worth a caliper only if a number rather than a shape is ever needed.
