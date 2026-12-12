#!/usr/bin/env python3
"""Check the KiCad schematic against the SIM-08g LTspice netlist.

The schematic is only worth anything if it is the circuit that was simulated. This
reduces both to a partition of (device, terminal) pairs into nets and requires the
two partitions to be identical, then compares the component values.

Usage:
    kicad-cli sch export netlist --format kicadxml \\
        -o /tmp/a1-netlist.xml hardware/cad/water-leak-detector.kicad_sch
    python3 tools/validation/compare-schematic-netlist.py /tmp/a1-netlist.xml

Exit status 0 = match. Anything else is a real discrepancy: either the schematic
drifted from the simulation, or the simulation was re-run and the schematic was not
updated. Both are worth stopping for.
"""
import os
import re
import sys
import xml.etree.ElementTree as ET

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPICE = os.path.join(REPO, "hardware", "simulation", "sim-08g-rb3-2k2.net")

# KiCad reference designator -> device name used in the simulation and the documents
REF2SIM = {"R1": "Rpart", "R2": "Rc1", "R3": "Rb", "R4": "Rc2", "R5": "Re",
           "R6": "Rbe", "R7": "Rb3", "R8": "Reb", "C1": "Csense",
           "Q1": "Q1", "Q2": "Q2", "Q3": "Q3a", "Q5": "Q3b", "Q4": "Q4",
           "D1": "D1", "BZ1": "Rbuzz", "BT1": "V1", "J1": "Rprobe"}

TWO = {"1": "a", "2": "b"}
BJT = {"3": "C", "2": "B", "1": "E"}
DIODE = {"1": "K", "2": "A"}
KIND = {**{r: TWO for r in ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "C1",
                            "BZ1", "BT1", "J1"]},
        **{q: BJT for q in ["Q1", "Q2", "Q3", "Q4", "Q5"]}, "D1": DIODE}

# Two-terminal parts are symmetric, so which end is "1" carries no meaning across
# the two tools. Their terminals are compared as one.
SYMMETRIC = {"Rpart", "Rc1", "Rb", "Rc2", "Re", "Rbe", "Rb3", "Reb", "Csense",
             "Rbuzz", "Rprobe"}

VALUES = {"R1": "180k", "R2": "470k", "R3": "300k", "R4": "150k", "R5": "24k",
          "R6": "220k", "R7": "2.2k", "R8": "4.7k", "C1": "100n"}

SPICE_ORDER = {"R": ["a", "b"], "C": ["a", "b"], "Q": ["C", "B", "E"],
               "D": ["A", "K"], "V": ["a", "b"]}


def scale(v):
    v = (v or "").strip().lower().replace("ohm", "")
    m = re.match(r"^([\d.]+)(e[\d+-]+)?([kmun]?)$", v)
    if not m:
        return None
    x = float(m.group(1) + (m.group(2) or ""))
    return x * {"k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9, "": 1}[m.group(3)]


def read_spice(path):
    nets, vals = {}, {}
    wanted = set(REF2SIM.values())
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line[0] in "*.+":
            continue
        tok = line.split()
        dev = tok[0]
        if dev not in wanted or dev[0].upper() not in SPICE_ORDER:
            continue
        terms = SPICE_ORDER[dev[0].upper()]
        for t, node in zip(terms, tok[1:1 + len(terms)]):
            nets.setdefault(node.lower(), set()).add((dev, t))
        rest = tok[1 + len(terms):]
        if rest:
            vals[dev] = rest[0]
    return nets, vals


def read_kicad(path):
    root = ET.parse(path).getroot()
    nets, vals = {}, {}
    for net in root.find("nets"):
        members = {(REF2SIM[n.get("ref")], KIND[n.get("ref")][n.get("pin")])
                   for n in net.findall("node") if n.get("ref") in REF2SIM}
        if members:
            nets[net.get("name")] = members
    for c in root.find("components"):
        vals[c.get("ref")] = (c.find("value").text or "").split()[-1]
    return nets, vals


def norm(members):
    return tuple(sorted((d, "*" if d in SYMMETRIC else t) for d, t in members))


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    sim_nets, sim_vals = read_spice(SPICE)
    kic_nets, kic_vals = read_kicad(sys.argv[1])

    fails = []
    sim_sets = sorted(norm(v) for v in sim_nets.values())
    kic_sets = sorted(norm(v) for v in kic_nets.values())
    if sim_sets == kic_sets:
        print("NETS: identical -- %d nets, %d terminals"
              % (len(sim_sets), sum(len(s) for s in sim_sets)))
    else:
        for s in sim_sets:
            if s not in kic_sets:
                fails.append("only in the simulation: %s" % (s,))
        for s in kic_sets:
            if s not in sim_sets:
                fails.append("only in the schematic:  %s" % (s,))

    print()
    for ref in sorted(VALUES):
        dev = REF2SIM[ref]
        got, sim = kic_vals.get(ref), sim_vals.get(dev, "")
        if sim.startswith("{"):                  # {180e3*tp} -> the nominal factor
            m = re.search(r"\{([\d.]+(?:e[\d+-]+)?)", sim)
            b = float(m.group(1)) if m else None
        else:
            b = scale(sim)
        a = scale(got)
        ok = a is not None and b is not None and abs(a - b) / b < 1e-6
        print("%-4s %-8s schematic=%-8s simulation=%-14s %s"
              % (ref, dev, got, sim, "OK" if ok else "MISMATCH"))
        if not ok:
            fails.append("value %s (%s): schematic %s vs simulation %s"
                         % (ref, dev, got, sim))

    print()
    if fails:
        print("FAIL")
        for f in fails:
            print("  -", f)
        return 1
    print("PASS - schematic connectivity and values match sim-08g-rb3-2k2.net")
    return 0


if __name__ == "__main__":
    sys.exit(main())
