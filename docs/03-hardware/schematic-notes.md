# Schematic v0.1 — notes and verification

Status: **Drawn and checked against the simulation. Not approved** — G3 is open.

Source: `hardware/cad/water-leak-detector.kicad_sch` (KiCad 9, editable — this is the master).
Rendered: `hardware/cad/water-leak-detector-schematic.pdf` (a generated view; it does not replace the source).
ERC report: `hardware/cad/erc.rpt`.

The schematic draws the topology frozen at **SIM-08g** — the 360-corner-run verification of the high-side switch design (D-009) with Rb3 = 2.2 kΩ. Nothing here is a new design decision. Every value comes from a simulation that is already documented, and the one thing this document adds is **evidence that the drawing and the simulation are the same circuit**.

## 1. What was verified, and how

**The claim: the schematic is the circuit that was simulated.** That is checkable rather than assertable, so it was checked.

`tools/validation/compare-schematic-netlist.py` reduces both the KiCad schematic and `hardware/simulation/sim-08g-rb3-2k2.net` to a partition of (device, terminal) pairs into nets, and requires the two partitions to be **identical** — not similar, not equivalent-looking. Two-terminal passives are treated as symmetric, because which end a tool calls "pin 1" carries no circuit meaning. Component values are compared numerically against the netlist's nominal factors.

To reproduce:

```
kicad-cli sch export netlist --format kicadxml \
    -o /tmp/a1-netlist.xml hardware/cad/water-leak-detector.kicad_sch
python3 tools/validation/compare-schematic-netlist.py /tmp/a1-netlist.xml
```

**Result, 2026-08-11: PASS — 11 nets, 41 terminals, identical partitions; all 9 passive values match.**

| Net | Terminals |
| --- | --------- |
| VBAT | BT1+, D1 anode |
| RAIL | D1 cathode, J1.2 (probe), Q4 emitter, Rc1, Rc2, Reb |
| SENSE | J1.1 (probe), Rpart, Csense, Q1 base |
| B2 | Q1 collector, Q2 base, Rc1, Rb |
| VE | Q1 emitter, Q2 emitter, Re |
| OUT | Q2 collector, Q3a base, Rc2 |
| DCOL | Q3a collector, Q3b collector, Rb3 |
| DMID | Q3a emitter, Q3b base, Rbe |
| PBASE | Q4 base, Rb3, Reb |
| BUZZ | Q4 collector, BZ1+ |
| GND | BT1−, BZ1−, Q3b emitter, Rpart, Csense, Rb, Re, Rbe |

**This is Inspected, not Simulated and not Measured.** It says the drawing matches the netlist. It says nothing about whether the circuit works — that rests on SIM-02 … SIM-08 as before, and on the bench items still open.

## 2. Reference designators

KiCad annotation requires `<prefix><number>`, which the simulation names (`Rpart`, `Rc1`, `Q3a` …) are not. Rather than rename the circuit in every document, **the designator is KiCad-legal and the simulation name stays visible in the Value field** — the schematic reads `R1 / Rpart 180k`.

| Schematic | Simulation / documents | Value | Role |
| --------- | ---------------------- | ----- | ---- |
| R1 | Rpart | 180k | sense divider lower leg |
| R2 | Rc1 | 470k | Q1 collector load; upper half of the B2 divider |
| R3 | Rb | 300k | lower half of the B2 divider |
| R4 | Rc2 | 150k | Q2 collector load — the Schmitt output |
| R5 | Re | 24k | shared emitter resistor; sets the hysteresis |
| R6 | Rbe | 220k | Darlington base–emitter bleed |
| R7 | Rb3 | 2.2k | Q4 base drive (frozen by SIM-08g) |
| R8 | Reb | 4.7k | Q4 emitter–base hold-off (the false-alarm defence) |
| C1 | Csense | 100n | sense-node filter (SIM-04) |
| Q1, Q2 | Q1, Q2 | 2N3904 | emitter-coupled Schmitt trigger |
| **Q3** | **Q3a** | 2N3904 | Darlington pre-driver, input |
| **Q5** | **Q3b** | 2N3904 | Darlington pre-driver, output |
| Q4 | Q4 | 2N3906 | **high-side PNP switch (D-009)** |
| D1 | D1 | 1N5817 | reverse-battery protection (D-007) |
| BZ1 | (Rbuzz, 690 Ω model) | AI-3035-TWT-3V-R | buzzer (D-010) |
| BT1 | V1 | 2×AA | supply, 3.0 V nominal (D-002); no switch (D-005) |
| J1 | (Rprobe) | 2-pos terminal | probe electrodes E1 / E2 |

**Two designators had to move and it is worth being explicit about it:** the Darlington pair is `Q3a`/`Q3b` everywhere in the documents and becomes **Q3 and Q5** on the schematic, because `Q3a` is not an annotatable reference. **Q4 deliberately keeps its number** — it is named Q4 in D-009, in SIM-08 and in acceptance limits L-1, L-2, L-5 and L-6, and renumbering it to keep the Darlington contiguous would have broken far more than it tidied.

## 3. ERC

`kicad-cli sch erc --severity-all` — **5 violations, all of one kind and all understood:**

- **`lib_symbol_mismatch` ×5** (Q1, Q2, Q3, Q4, Q5). The 2N3904 and 2N3906 library symbols are *derived* symbols (`extends Q_NPN_EBC` / `Q_PNP_EBC`). The schematic's embedded cache holds them flattened, so KiCad reports that the cached copy is not literally the library copy. **No electrical meaning** — pins, numbers and graphics are the library's own. It clears itself on the first *Tools → Update Symbols from Library* in the GUI, and it will be cleared that way before G3.

Everything else is clean: no off-grid endpoints (all geometry is on the 1.27 mm connection grid), no unconnected pins, no undriven power pins. The `PWR_FLAG` on the battery return is there because a battery-powered board otherwise looks to ERC like a circuit with no power source.

## 4. What the schematic deliberately does not show

- **No probe geometry.** J1 is a 2-position terminal block; the electrodes E1/E2 are wire, described in `probe-v3-geometry.md`. The probe is not a schematic object.
- **No test points and no low-battery indication.** Both are out of scope for v1 (architecture §System Boundary). The missing low-battery indication is a *recorded* consequence of NFR-001's 2.5 V corner, not an oversight.
- **BZ1 is a symbol, not a model.** Every simulated current for the buzzer came from the 690 Ω resistive stand-in (MA-002). The real part is a switching load with an inrush, and that remains open point 4 — a bring-up measurement.

## 5. Open against this schematic

| # | Item | Where it is settled |
| - | ---- | ------------------- |
| 1 | **P-8, the condensation false alarm** (open point 13) — the only test still ahead of G3. If it fails, the detection threshold moves and this schematic changes with it | `probe-measurement-protocol.md` §P-8 |
| 2 | **L-1, L-2, L-3, L-7, L-9** — five acceptance limits no datasheet can close; the 2.5 V corner stays *Simulated* until they are measured | bring-up, open point 21 |
| 3 | **Buzzer inrush** against L-2's 34.4 mV of collective spare | bring-up, open point 4 |
| 4 | **Footprints are not assigned.** The BOM names the packages (TO-92, DO-41, 5.00 mm radial, 2.54 mm terminal block) but no symbol carries a footprint yet | PCB layout phase |
| 5 | **The `lib_symbol_mismatch` warnings** | one GUI action, before G3 |

## 6. Provenance

The first revision was generated programmatically from `sim-08g-rb3-2k2.net` so that the drawing could not silently disagree with the simulation, and then checked by the comparison above. **The generator is not kept in the repository on purpose:** `water-leak-detector.kicad_sch` is now the master and is edited in KiCad, and a script that could regenerate over hand edits would be a second source of truth. What *is* kept is the check — `tools/validation/compare-schematic-netlist.py` — which is what actually matters, because it stays useful after every future edit.
