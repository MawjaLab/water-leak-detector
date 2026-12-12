# Water Leak Detector – Project Status

## Metadata

| Field        | Value        |
| ------------ | ------------ |
| Project ID   | A1           |
| Project type | hardware |
| Status       | Breadboard prototype |
| Version      | 0.1.0        |
| Language     | Arabic       |

## Brand Setup (MawjaLab)

Complete once after initialization. Details: brand rules in the ancestor `mawjalab/` workspace (`brand/BRAND-CORE.md`, `brand/content-rules.md`).

- [x] Brand assets present in `media/brand/` (the init script copies them automatically when run inside the brand workspace)
- [x] KiCad title block: Title "MawjaLab — A1 Water Leak Detector", Company "MawjaLab — mawjalab.com" (set 2026-08-11 in `water-leak-detector.kicad_sch`)
- [ ] PCB silkscreen reminder: single-color trace logo ≥ 8 mm + `mawjalab.com`, in a free corner
- [ ] Titles and thumbnails follow the content rules: no episode numbers, thumbnail title max 4 words / 2 lines
- [ ] No absolute local paths in committed files (checked by `tools/validation/validate-template.sh`)

## Phases

- [x] Idea
- [x] Requirements
- [x] System architecture
- [x] Simulation — exit criteria met 2026-08-04; band results were provisional against the A-002 reconciliation, **which was descoped 2026-08-11 (D-012): the band is accepted as measured, SIM-02/SIM-06 are not reopened**
- [x] Component selection — **closed 2026-08-11 (D-012)**. Buzzer D-010; acceptance limits L-1…L-9 derived (`component-acceptance-limits.md`); results in `component-selection-results.md`, reference distributor **Digi-Key**. **L-4, L-5, L-6, L-8 pass by inspection** with 11×…85× margin. **L-1, L-2, L-3 cannot be closed by any datasheet** (2N3906 and 1N5817 specify maxima only at 3× and 278× the design currents) and **L-7, L-9 join them** — five limits, one bench session (open point 21). **BOM frozen and priced: $12.81** at Digi-Key qty 1; NFR-004 amended by D-011 and **demoted to a target by D-012**, so no gate depends on it
- [ ] Breadboard prototype — **next.** Also the first chance to take the five bench limits (L-1, L-2, L-3, L-7, L-9); they are formally recorded at bring-up
- [ ] Schematic — **v0.1 drawn 2026-08-11** (`hardware/cad/water-leak-detector.kicad_sch`, PDF alongside; notes in `docs/03-hardware/schematic-notes.md`). Checked against `sim-08g-rb3-2k2.net` by `tools/validation/compare-schematic-netlist.py`: **11 nets, 41 terminals, identical partitions, all values match**. Notes also in Arabic: `schematic-notes-ar.md`. ERC clean except 5 cosmetic `lib_symbol_mismatch`. **Not approved** — footprints unassigned and P-8 still ahead of the freeze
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
| G1   | Requirements approved          | approved (2026-07-22); re-confirmed (2026-07-25); re-confirmed (2026-08-04) against the NFR-001 amendment 2.0 → 2.5 V (D-009). ~~Re-confirmation pending (2026-08-09) against D-011~~ — **withdrawn 2026-08-11 (D-012): NFR-004 is a target, not a Must-level requirement.** From here G1 and G2 reopen **only** for a change to a functional Must-level requirement |
| G2   | Architecture approved          | approved (2026-07-25); **re-approved (2026-08-04)** with the high-side switch block, its failure mode, and the buzzer fixed by D-010 |
| G3   | Schematic approved             | open — **schematic v0.1 drawn 2026-08-11 and verified against SIM-08g; remaining before approval: P-8, footprint assignment, and the 5 ERC symbol-cache warnings.** ~~(a) the A-001/A-002 reconciliation~~ — **descoped 2026-08-11 (D-012):** the detection band is accepted on binary evidence (wet ≈ 13…79 kΩ over four sessions, dry OL) instead of re-derived from a measured cell constant; P-1…P-7 are dropped after four failed attempts. ~~(b) the Rb3/Reb ratio rule~~ — closed 2026-08-09. **One test still runs before the freeze: P-8, the condensation false alarm** (open point 13) — passive, unattended, can run while the schematic is drawn |
| G4   | PCB design released (fab-ready; fabrication deferred to v2) | open   |
| G5   | Bring-up completed             | open   |
| G6   | Requirements validated         | open   |
| G7   | Content published (license selected 2026-07-24, see `LICENSE.md`) | open   |

## Resume here — state at 2026-08-11

**Scope reset (D-012).** The project was descoped on 2026-08-11 by owner decision: it is a *learning* project on a board that will never be fabricated in v1, and the probe characterisation programme had grown into product-programme work. Full reasoning, and what it costs, in the decision journal entry of 2026-08-11.

**Next action: build the breadboard prototype.** The BOM is frozen, the topology is settled over 360 corner runs, and nothing is waiting on a measurement.

**Circuit-function guide, 2026-08-11** — `docs/03-hardware/circuit-function-guide.pdf` (English) and **`circuit-function-guide-ar.pdf` (Arabic)**, sources alongside as `.html`, 7 pages each. Six component groups, every part in each, and one block per resistor: what its value sets, why that value, what changes if you move it. It is effectively the **LR-003 deliverable** in written form — the resistor-by-resistor video segment — and its spine is that the quantity changes at every group boundary: resistance → voltage → decision → current → switched rail → sound. The Arabic edition follows brand rule 6: Arabic prose, technical terms left in English, IDs and values in Latin, diagram in English. **Two separate files, not one bilingual one** (the 2026-07-23 lesson) — which means they can drift, and an edit to one must be made to the other.

**Detailed BOM, 2026-08-11** — `docs/03-hardware/bom-detailed.pdf` (English, 7 pages) and **`bom-detailed-ar.pdf` (Arabic, 8 pages)**, sources alongside as `.html`. Each part is split into *characteristics this project depends on* (operating point, acceptance limit, datasheet figure, verdict) and *the part's own characteristics*. Coverage checked against the schematic: **18 of 18 parts, no extra lines**. New: open point 25 — **no 2N3904 datasheet is on file**, a pre-build errand rather than a risk.

**Schematic v0.1 exists as of 2026-08-11** — `hardware/cad/water-leak-detector.kicad_sch`, plotted to `water-leak-detector-schematic.pdf`, notes in `docs/03-hardware/schematic-notes.md`. It was **checked, not eyeballed**: `tools/validation/compare-schematic-netlist.py` requires the schematic's net partition to be identical to `sim-08g-rb3-2k2.net`, and it is — 11 nets, 41 terminals, all nine passive values matching. It is *Inspected against the simulation*, which is not approval and not validation.

**In parallel, unattended: run P-8** (`probe-measurement-protocol.md` §P-8) — the condensation false alarm, the one bench test that survived the cut. A dry probe hangs above warm water in a sealed jar for four hours while you do something else. It is the last thing that can still move a threshold, so it should land before the schematic freezes. Pass = never below 2 MΩ. **A probe that is dry at the end is a non-run, not a pass.**

**What was descoped, and it is worth being clear that this is not the same as "answered":**

- **P-1 … P-7 are dropped.** The cell constant, the test water's conductivity, and H-1 (open point 23 — whether the ~62 kΩ is a fixed interface term rather than geometry) stay **unknown**. H-1 is the first thing a v2 should settle.
- **D-003's band is accepted, not validated.** Wet ≈ 13…79 kΩ across four sessions, three geometries and two vessels — worst case 2.5× under FR-001's 200 kΩ and 5.4× under the 428 kΩ trigger. Dry: OL. That answers the design question *for this probe in this water*.
- **The soft-water exposure is real and stays on the record.** In A-001's worst case this probe reads ≈ 1.2 MΩ and does not trigger. It is the largest known limitation of v1 and must be said out loud in the video.
- **Open point 9** (the alarm cancelling itself under sustained DC) moves from a blocking bench test to bring-up, where FR-003 and FR-004 sound the alarm on a wet probe anyway.
- **NFR-004** is a stated target, not a Must-level requirement. The G1 re-confirmation is withdrawn — **nothing is waiting for your approval.**

**Open points, regrouped** in the decision journal: **4 blocking** (13 → P-8 at G3; 4, 21, 9 at bring-up), **8 recorded-but-not-blocking, 13 closed** — 25 in total. It was a flat table of 24 before the detailed BOM opened point 25.

**Why the phase took so long — for the lessons-learned chapter, not for the design.** Four of the five lost sessions failed on lab technique, not on rigour: the meter's own grabber hooks used as electrodes, a round bowl that let the probe slide above the waterline, a probe left hanging in air over an empty dish. The two defences that came out of it are worth keeping and both stay in P-8: the **step-0 pre-flight** (a dry probe must read OL) and the **ten-second check** (the reading must *drop* when the water arrives, or the electrodes are not in it).

**Not committed.** Working tree state is for the owner to review and commit.
