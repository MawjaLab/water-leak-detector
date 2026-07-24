# Licensing

**Status: decided (2026-07-24).** The license selection was made by the project owner. This closes the license precondition of gate G7 ("Content published").

This repository deliberately uses two licenses, depending on the type of artifact. Do not assume that one license automatically covers all project artifacts.

| Artifact type | Paths | License | Full text |
| ------------- | ----- | ------- | --------- |
| Hardware design files (simulation, KiCad sources, libraries, generated fabrication outputs) | `hardware/` | CERN-OHL-W-2.0 | [`LICENSES/CERN-OHL-W-2.0.txt`](LICENSES/CERN-OHL-W-2.0.txt) |
| Learning content (documentation, diagrams, images, video production material) | `docs/`, `media/`, top-level Markdown files | CC-BY-SA-4.0 | [`LICENSES/CC-BY-SA-4.0.txt`](LICENSES/CC-BY-SA-4.0.txt) |

- **Hardware:** CERN Open Hardware Licence Version 2 — Weakly Reciprocal (SPDX: `CERN-OHL-W-2.0`).
- **Learning content:** Creative Commons Attribution-ShareAlike 4.0 International (SPDX: `CC-BY-SA-4.0`).

## Exceptions and notes

- **Brand assets:** The MawjaLab name, logos and the brand assets under `media/brand/` identify the MawjaLab brand. They are **not** covered by the licenses above. They may be redistributed unmodified as part of this repository, but must not be used to brand modified or derived works.
- **Software:** Version 1 of this project contains no software (`software.enabled: false` in `project.yaml`). If software is added in a later version, its license will be selected and documented here at that time.
- **Published videos:** The published YouTube videos are governed by the channel's own publishing terms. Only the production material inside this repository (scripts, shot lists, chapters) is covered by CC-BY-SA-4.0.
