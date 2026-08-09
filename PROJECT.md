# Water Leak Detector – Project Status

## Metadata

| Field        | Value        |
| ------------ | ------------ |
| Project ID   | A1           |
| Project type | hardware |
| Status       | Component selection |
| Version      | 0.1.0        |
| Language     | Arabic       |

## Brand Setup (MawjaLab)

Complete once after initialization. Details: brand rules in the ancestor `mawjalab/` workspace (`brand/BRAND-CORE.md`, `brand/content-rules.md`).

- [x] Brand assets present in `media/brand/` (the init script copies them automatically when run inside the brand workspace)
- [ ] KiCad title block: Title "MawjaLab — A1 Water Leak Detector", Company "MawjaLab — mawjalab.com"
- [ ] PCB silkscreen reminder: single-color trace logo ≥ 8 mm + `mawjalab.com`, in a free corner
- [ ] Titles and thumbnails follow the content rules: no episode numbers, thumbnail title max 4 words / 2 lines
- [ ] No absolute local paths in committed files (checked by `tools/validation/validate-template.sh`)

## Phases

- [x] Idea
- [x] Requirements
- [x] System architecture
- [x] Simulation — exit criteria met 2026-08-04; band results stay **provisional** against the pending A-002 reconciliation, which may reopen SIM-02/SIM-06
- [ ] Component selection — buzzer done (D-010); acceptance limits L-1…L-9 derived (`component-acceptance-limits.md`) and the worksheet prepared (`component-selection-worksheet.xlsx`). **Started 2026-08-09** (`component-selection-results.md`), reference distributor **Digi-Key**. **L-4, L-5, L-6 and L-8 pass by inspection**, all with 11×…85× margin. **L-1, L-2 and L-3 cannot be closed by inspection at all** — the three that share the 34.4 mV budget — because the 2N3906 and 1N5817 specify maxima only at 3× and 278× the design currents; they become bring-up measurements (open point 21). **BOM fully priced: $12.81** at Digi-Key quantity 1, 4.3× the old < €3 budget — **NFR-004 amended (D-011) to "< $15.00 at a stated reference source"** and met with $2.19 spare; **G1 re-confirmation pending**. Still open: L-7, L-9
- [ ] Breadboard prototype
- [ ] Schematic
- [ ] PCB layout
- [ ] PCB review
- [ ] Design release (fab-ready outputs + 3D render; no fabrication in v1)
- [ ] Assembly (soldered perfboard prototype)
- [ ] Bring-up
- [ ] System test
- [ ] Validation
- [ ] Lessons learned
- [ ] Video produced
- [ ] Project published

## Development Gates

| Gate | Definition                     | Status |
| ---- | ------------------------------ | ------ |
| G0   | Project idea approved          | approved (2026-07-22) |
| G1   | Requirements approved          | approved (2026-07-22); re-confirmed (2026-07-25); re-confirmed (2026-08-04) against the NFR-001 amendment 2.0 → 2.5 V (D-009). **Re-confirmation pending (2026-08-09)** against the NFR-004 amendment "< €3" → "< $15.00 at a stated reference source" (D-011) |
| G2   | Architecture approved          | approved (2026-07-25); **re-approved (2026-08-04)** with the high-side switch block, its failure mode, and the buzzer fixed by D-010 |
| G3   | Schematic approved             | open — **one blocker left:** (a) A-001/A-002, the 2026-08-02 probe measurement is not yet written into A-002/D-003; measurement protocol P-1…P-7 prepared 2026-08-05; **P-7 attempted twice and not validly run** — 2026-08-07 (the meter's own grabber hooks were the electrodes) and 2026-08-08 (water present, but the probe sat above the waterline on the slope of a round bowl). See the decision journal. ~~(b) the Rb3/Reb ratio rule~~ — **closed 2026-08-09** with open points 10, 11 and 12 |
| G4   | PCB design released (fab-ready; fabrication deferred to v2) | open   |
| G5   | Bring-up completed             | open   |
| G6   | Requirements validated         | open   |
| G7   | Content published (license selected 2026-07-24, see `LICENSE.md`) | open   |

## Resume here — state at 2026-08-09

**Next action: run P-6, not P-7** — re-prioritised 2026-08-09 (evening). The probe measurement is still the only thing between the project and G3, but **four P-7 attempts have failed on setup** (2026-08-07, 08-08, and twice on 08-09) and a better question is now on the table.

**H-1, the owner's hypothesis (open point 23):** the probe cannot reach the predicted 0.4…12 kΩ, and the ~62 kΩ seen in every session is the real answer. **Not the geometry** — that misses by ~50× — but very plausibly a fixed **interface** term, `R = K/σ + R_interface` with `R_interface ≈ 60 kΩ`, which would explain why three geometries in two vessels across four sessions all landed in the same band and nothing has ever read below ~13 kΩ. **P-6's dilution series decides it — slope is geometry, intercept is interface — and it needs no depth control, no plateau and no immersion geometry**, i.e. none of what keeps failing. Not fatal if true: 62 kΩ still sits 7× under the 428 kΩ trigger.

**Two things closed on 2026-08-09 (evening).** The dry board reads **OL** — the 64–69 kΩ in open air was residual moisture from the previous day, not a defect (open point 22 closed; the step-0 pre-flight stays). And the electrode metal is corrected to **silver-plated copper** (Conrad 607615, unlacquered), not tinned — which also makes Ag/AgCl, a non-polarisable pair, mild evidence *against* H-1 (open point 24).

- **Probe:** v3 is built and modelled — `docs/03-hardware/probe-v3-geometry.md`. Two hairpins side by side, gap 5.08 mm, 0.6 mm wire, facing length 30 mm, K = 60 m⁻¹, crossover h\* = 2.82 mm, plateau predicted 1.2 kΩ at 500 µS/cm with a legitimate band of **0.4…12 kΩ**.
- **Test sheet:** `docs/03-hardware/p7-immersion-sweep-worksheet.xlsx` — four tabs. Type seven resistances into the yellow column on *Data*; *Verdict* writes the conclusion itself. The *2026-08-08 attempt* tab holds the failed run and what the video showed.
- **Four conditions, each of which has already cost a session** (open point 16): probe **flat**, not vertical; **flat-bottomed straight-sided** container, not a round bowl; **hands off** once the sweep starts; and — new on 2026-08-09 — the probe must **lie on the floor of the dish, not hang above it**. The last attempt had the container and the hands-off right and still failed, because the board was suspended from a wooden block with the electrodes in air above a shallow layer. **Nothing should hang from anything: lay the probe flat on the bottom and weight it with a coin.**
- **The ten-second check that catches all of them:** watch the reading as the water arrives. It must **drop**. If it stays at OL — or climbs, as it did on 2026-08-09 — the electrodes are not in the water. Stop and reposition.
- **Component selection** is largely done — `docs/03-hardware/component-selection-results.md`. L-4, L-5, L-6, L-8 pass by inspection; **L-1, L-2, L-3 cannot be closed by any datasheet** and become bring-up measurements (open point 21); BOM priced at $12.81. Open: L-7, L-9, both trail items.

**Order, as revised this evening: P-6 → P-7 → P-2.** P-6 (dilution series) now runs *first* — it decides H-1 and yields a measured cell constant, and it needs none of the immersion geometry that has defeated four sessions. P-7 follows and its plateau criterion must be re-read against whatever intercept P-6 finds. P-2 (sustained-DC polarisation, open point 9) last. Together they close open point 3 and unblock G3 blocker (a).

**For P-6 you need**: tap water, a bottle of supermarket *destilliertes Wasser*, a measuring jug and four clean non-metallic cups. Mix n = 1 / 2 / 4 / 8, measure distilled alone as a control, read each at a fixed **10 s** after immersion, and work from most dilute to least. Full procedure: `probe-measurement-protocol.md` §P-6.

**Two decisions waiting for you**, both flagged during the day and neither actioned by me:
- **G1 re-confirmation** for **D-011** — NFR-004 amended from "< €3" to "< $15.00 at a stated reference source" (Digi-Key, qty 1). Changes a Must-level requirement's number, unit and verification method. Measured BOM: $12.81.
- **Veto window** on the edits to G1/G2-approved documents made today (open points 10, 11, 12, 19). All are documentation corrections; none changes a value or a simulation.

**Closed 2026-08-09 — open points 10, 11 and 12**, three stale sentences in `system-architecture.md` and `sim-08-results.md`: the Rb3/Reb rule now names the verified plateau instead of a superseded prediction, the Reb margin is quoted with its operating point (85× in range, 2.2× at 2.0 V), and IF-001's wet range is restated against the built probe. No design change and no re-simulation. **Open point 19 closed the same day** on your instruction: `requirements.md` §Derived sizing no longer computes the wet floor from A-002's superseded geometry — ~0.3 kΩ → **~0.08 kΩ**, logged as the third post-G1 change. **G1 is not reopened by it** (nothing is stated in terms of the number; Rpart = 180 kΩ swamps the difference), and the *detection* side of A-002 — the 20 kΩ worst case and FR-001's 200 kΩ — is deliberately untouched, because that is exactly what P-7 and D-003 have to settle.

**These edit documents approved at G1 and G2 and are subject to the evening review** — see the 2026-08-09 journal entry.

**Not committed.** All work since 61c3afd is in the working tree for review.
