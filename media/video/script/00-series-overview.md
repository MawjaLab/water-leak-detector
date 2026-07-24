# Water Leak Detector – YouTube Series

## Series Goal

The viewer should be able to follow the complete development process from the initial idea to the validated result.

## Episode Plan

| Episode | Topic                      | Status  |
| ------- | -------------------------- | ------- |
| 1       | Idea and problem statement | planned |
| 2       | Requirements               | planned |
| 3       | System architecture        | planned |
| 4       | LTspice simulation         | planned |
| 5       | Component selection        | planned |
| 6       | Breadboard prototype       | planned |
| 7       | Schematic                  | planned |
| 8       | PCB layout                 | planned |
| 9       | Design release (3D render) and perfboard assembly | planned |
| 10      | Bring-up                   | planned |
| 11      | Test and lessons learned   | planned |

Episode numbers in this table are internal planning references only. Published titles never contain episode numbers and must work as standalone search queries (brand content rules). Episodes 2 and 3 in particular need question-shaped hooks (e.g. "how do you know 200 kΩ is the right threshold?") — "Requirements" and "System architecture" are phase names, not searches.

## Didactic Notes

- **Hysteresis is shown first, named second:** the Schmitt trigger's two thresholds are demonstrated empirically (potentiometer sweep on camera) before any resistor roles are explained. The feedback-theory derivation stays out of scope — a candidate focus topic for a future project.
- **Water resistance drifts on a DMM:** DC ohmmeter readings on water do not settle (electrode polarization). The script anticipates the drift and uses it to introduce the electrolysis limitation — it must not look like a failed measurement (LR-001).

## Content Guidelines

- Justify decisions technically
- Document mistakes transparently
- Distinguish assumptions from measurements
- Cite datasheet references
- Never fabricate measurement results
- Show the development process, not just the final result
