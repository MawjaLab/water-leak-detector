# Water Leak Detector – Project Status

## Metadata

| Field        | Value        |
| ------------ | ------------ |
| Project ID   | A1           |
| Project type | hardware |
| Status       | Simulation |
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
- [ ] Simulation
- [ ] Component selection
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
| G1   | Requirements approved          | approved (2026-07-22); re-confirmed (2026-07-25) |
| G2   | Architecture approved          | approved (2026-07-25) |
| G3   | Schematic approved             | open   |
| G4   | PCB design released (fab-ready; fabrication deferred to v2) | open   |
| G5   | Bring-up completed             | open   |
| G6   | Requirements validated         | open   |
| G7   | Content published (license selected 2026-07-24, see `LICENSE.md`) | open   |
