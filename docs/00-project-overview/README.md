# Project Overview

## Problem Statement

Undetected water leaks behind washing machines or under kitchen sinks can cause significant damage before anyone notices. This is a common enough problem that dedicated commercial leak alarms (e.g. Flood Buzz, SABRE) already exist for exactly this function — an indicator of a real, everyday need. Rather than buying a sealed commercial unit, this project builds the same core function — conductivity-based water detection with an audible buzzer alarm — from individual components, so learners understand the electronics behind it.

**Method background.** [`leak-detection-methods.md`](leak-detection-methods.md) surveys fourteen physical principles used in practical leak sensors, and §10 places this project on that map: A1 builds row 1 — conductive/resistive point electrodes — which the survey rates difficulty 1–2 / 5 and calls the baseline solution for compact sensors. It is a **survey document, not a project result**, and it carries no A1 measurement. Rendered editions: `leak-detection-methods.pdf` (English) and `leak-detection-methods-ar.pdf` (Arabic).

## Project Goal

Design and build a simple analog circuit that detects water via two conductive probes and sounds a buzzer, replicating the core function of commercial leak alarms. The project demonstrates the complete development flow of an electronic device — LTspice simulation, breadboard and soldered perfboard prototype, KiCad schematic and PCB layout up to a fab-ready design presented as a 3D render. As in every MawjaLab project, one focus topic is taught in depth — here: resistors and resistive (conductive) behavior — while all other stages are explained only as far as needed to follow the circuit.

## Learning Objective

After this project, the viewer should understand how resistance and conductivity behave in a real circuit: water itself acting as a conductor, the water/probe path forming a variable sensing resistance, and the fixed resistors around it — above all the divider partner that turns that variable resistance into a usable voltage, plus resistors that set defined currents and default states elsewhere in the circuit. The exact resistor line-up depends on the chosen topology and is confirmed at the schematic phase — it is deliberately not fixed here. The remaining stages (the switching element, the buzzer drive) are introduced with a brief functional explanation but not covered in depth — each of them can become the focus topic of another project. One exception is deliberate: the threshold stage cannot be fully black-boxed, so its hysteresis (two different switching thresholds) is demonstrated empirically on camera before its resistors are named — the feedback theory behind it stays out of scope. The throughline of this episode is: resistance and conductive behavior, and what each resistor in this circuit does.

## Target Audience

- [x] Electronics learners
- [x] Students
- [x] Makers
- [ ] Embedded developers
- [ ] Hardware developers

## Project Type

- [x] Hardware
- [ ] Software
- [ ] Hardware and software

## Expected Result

The working principle is shown in three forms:

1. **LTspice simulation** — the detection and alarm behavior, *simulated*.
2. **Physical prototype** — built on a breadboard, then as a soldered perfboard version: powered from 2×AA cells (3.0 V nominal; decision D-002 in the requirements), two exposed probes, one buzzer. The buzzer sounds as soon as water bridges the probes and stops once they dry out; auto-reset only, no latching variant and no manual reset switch in v1 (decision D-001 in the requirements). All measurements and the final validation happen on this prototype (*measured*, *validated*).
3. **KiCad design** — schematic and 2-layer PCB layout, DRC-clean and fab-ready, presented as a 3D render. No PCB is fabricated in v1: the board design is *inspected* (design review, DRC) but not physically validated. Fabrication is a candidate for a v2.

No enclosure, no microcontroller, no connectivity.

## Constraints

- **Budget**: < €3 in parts per prototype (components + perfboard, excluding battery and tools). No PCB fabrication in v1, therefore no fab or shipping costs.
- **Timeframe**: 2 weeks — feasible because no fabrication/shipping turnaround is in scope; the project ends at the fab-ready design and 3D render.
- **Available tools**: lab power supply and soldering iron on hand. A multimeter is required from the breadboard phase onward and is purchased before that phase starts (blocking); an oscilloscope will be purchased in the same window but is not blocking for this project.
- **Manufacturing options**: no fabrication in v1. The layout still targets standard low-cost 2-layer fab capabilities so it could be ordered unchanged in a v2; vendor selection is deferred until then.
- **Relevant standards**: no product standard mandated; IPC-2221 (generic printed board design) is used as the guideline for the PCB layout.

## Decision History

Every design decision and every change to one is recorded chronologically in [`decision-journal.md`](decision-journal.md), including the decisions that were later overturned and what overturned them. The working documents show the current state of a decision; the journal shows how it got there. It is the source for the development-journey narrative (LR-004).

## Open Questions & Risks

- **Detection threshold**: the maximum probe resistance that must still trigger the alarm is undefined (tap water and distilled water differ by orders of magnitude in conductivity) — to be defined in the requirements phase.
- **Standby battery life**: no target yet; standby current drives the divider values and the choice of switching element more than anything else — to be defined in the requirements phase.
- **Reset behavior**: pure auto-reset vs. latching alarm with manual reset — decided at requirements/architecture, because it changes the circuit topology, not just schematic details.
- **Probe corrosion**: DC excitation causes electrolysis at the probes over time — a known limitation of conductivity sensing; accepted for v1 (bench demonstration), to be revisited for a v2.
- **Tool availability**: the multimeter must arrive before the breadboard phase; a late purchase blocks all measurements.
