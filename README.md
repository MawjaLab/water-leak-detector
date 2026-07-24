# Water Leak Detector

> Analog water leak detector from idea to fab-ready PCB design: LTspice simulation, soldered perfboard prototype, KiCad schematic and 2-layer layout presented as a 3D render — no fabrication in v1.

## Project Goal

This repository documents the complete development process from the initial idea to a validated soldered-perfboard prototype and a fab-ready KiCad PCB design (inspected via DRC and design review; no board is fabricated in v1).

## Project Type

`hardware`

## Learning Objectives

- Define requirements methodically
- Develop a system architecture
- Simulate the analog circuit in LTspice
- Select components based on technical criteria
- Build and test a breadboard prototype
- Create and review schematics
- Develop a PCB layout
- Generate manufacturing data
- Bring up hardware
- Measure and validate results
- Document technical decisions traceably

## Development Process

The canonical phase list and gate status live in [PROJECT.md](PROJECT.md); this is the condensed overview.

1. Idea & market check
2. Requirements
3. System architecture
4. Simulation
5. Component selection
6. Breadboard prototype
7. Schematic
8. PCB layout
9. Design release (fab-ready outputs; no fabrication in v1)
10. Assembly (soldered perfboard)
11. Bring-up
12. Test and validation
13. Lessons learned
14. YouTube release

## Repository Structure

| Directory    | Contents                                 |
| ------------ | ---------------------------------------- |
| `docs`       | Development and learning documentation       |
| `hardware`   | Simulation, schematic, PCB and manufacturing data |
| `media`      | Images, diagrams and video content       |
| `tools`      | Project, validation and release scripts  |

## Project Status

See [PROJECT.md](PROJECT.md).

## License

- Hardware design files (`hardware/`): [CERN-OHL-W-2.0](LICENSES/CERN-OHL-W-2.0.txt)
- Learning content (`docs/`, `media/`): [CC-BY-SA-4.0](LICENSES/CC-BY-SA-4.0.txt)

Details and exceptions (brand assets, videos): [LICENSE.md](LICENSE.md).
