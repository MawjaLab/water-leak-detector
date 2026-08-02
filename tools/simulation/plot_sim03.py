#!/usr/bin/env python3
"""SIM-03 post-processing: parse the LTspice ASCII .raw of the standby
operating-point sweep, split the dry-state battery current per branch, export
the result table (CSV) and the two evidence plots to hardware/simulation/results/.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-03-standby.raw   stepped .op, ASCII
  hardware/simulation/sim-03-standby.asc   value set and budget annotations

Outputs:
  hardware/simulation/results/sim-03-results.csv
  hardware/simulation/results/sim-03-standby.png
  hardware/simulation/results/sim-03-driver-load.png
  branch table (Markdown) on stdout

The three stepped parameters are recovered from the data itself rather than
from the log: LTspice lists only the two inner .step levels in the log, and
deriving R_probe and R_load from Ohm's law also double-checks the netlist.

Plot styling follows the MawjaLab document style (light surface): neutrals plus
the single copper accent; IBM Plex fonts.
"""

import csv
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter, LogLocator

REPO = Path(__file__).resolve().parents[2]
SIMDIR = REPO / "hardware" / "simulation"
OUTDIR = SIMDIR / "results"
BASE = "sim-03-standby"

# D-006 allocation under test (docs/03-hardware/simulation-plan.md)
BUDGET_CHAIN = 150e-6  # Schmitt bias chain (conducting branch + base network)
BUDGET_SENSE = 10e-6  # sense path, dry state
BUDGET_DRIVER = 1e-6  # driver stage off-leakage
BUDGET_TOTAL = 200e-6  # planned total
NFR002 = 250e-6  # requirement limit

R_DRY_PROXY = 10e6  # MA-003 dry proxy; the 1 T step stands in for an open probe
V_WORST = 3.3  # NFR-001 upper corner: worst case for standby current

SURFACE = "#FAFAF7"
INK = "#22262B"
MUTED = "#6E767E"
GRID = "#E5E3DE"
COPPER = "#B85C1F"
NEUTRAL = "#565D64"
LIGHT = "#9AA1A8"
PALE = "#C9CDD1"


def parse_raw(path):
    """Parse an LTspice ASCII .raw file into (variable names, list of points)."""
    names, points, n_vars = [], [], None
    with open(path, encoding="utf-8", errors="replace") as fh:
        lines = iter(fh)
        for line in lines:
            if line.startswith("No. Variables:"):
                n_vars = int(line.split(":")[1])
            elif line.startswith("Variables:"):
                for _ in range(n_vars):
                    idx, name, _kind = next(lines).split()
                    assert int(idx) == len(names)
                    names.append(name)
            elif line.startswith("Values:"):
                break
        point = []
        for line in lines:
            parts = line.split()
            if len(parts) == 2:  # "<point-index> <value>" starts a new point
                if point:
                    points.append(point)
                point = [float(parts[1])]
            elif len(parts) == 1:
                point.append(float(parts[0]))
        if point:
            points.append(point)
    for p in points:
        assert len(p) == n_vars, "malformed point in raw file"
    return names, points


def fmt_r(ohm):
    for div, suffix in ((1e12, "T"), (1e9, "G"), (1e6, "M"), (1e3, "k"), (1.0, "")):
        if ohm >= div:
            return f"{float(f'{ohm / div:.3g}'):g} {suffix}Ω"
    return f"{ohm:g} Ω"


SUFFIX = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6}


def spice_value(token):
    """Number with an optional LTspice suffix ('10Meg', '470k', '1T')."""
    token = token.strip().lower()
    for suf in ("meg", "t", "g", "k", "m", "u"):  # 'meg' before 'm'
        if token.endswith(suf):
            return float(token[: -len(suf)]) * SUFFIX[suf]
    return float(token)


def step_values(asc_path, name):
    """Nominal values of one '.step param <name> list ...' line in the .asc."""
    for line in asc_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(rf"!\.step param {name} list (.+)$", line, re.IGNORECASE)
        if m:
            return [spice_value(t) for t in m.group(1).split()]
    raise SystemExit(f"no '.step param {name} list' in {asc_path.name}")


def snap(value, nominals, what):
    """Snap a value derived from the data to the nominal it belongs to.

    The step values are recovered from the simulation output, so they carry
    solver noise; snapping keeps the grouping exact. The tolerance check is
    also a netlist check - a value that is not within 1 % of any nominal means
    the circuit is not the one the .asc describes.
    """
    best = min(nominals, key=lambda n: abs(value / n - 1.0))
    assert abs(value / best - 1.0) < 0.01, (
        f"derived {what} = {value:.4g} matches no stepped value {nominals}"
    )
    return best


def main():
    names, points = parse_raw(SIMDIR / f"{BASE}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    asc = SIMDIR / f"{BASE}.asc"
    nom_vbat = step_values(asc, "Vbat")
    nom_rp = step_values(asc, "Rp")
    nom_rload = step_values(asc, "Rload")

    rows = []
    for p in points:
        i_sense = p[col["i(rprobe)"]]
        i_chain = p[col["i(rc1)"]]
        i_q2 = p[col["i(rc2)"]]
        i_load = p[col["i(rload)"]]
        total = -p[col["i(v1)"]]
        v_rail, v_sense, v_out = p[col["v(rail)"]], p[col["v(sense)"]], p[col["v(out)"]]
        # Step values recovered from the data (see module docstring).
        r_probe = snap((v_rail - v_sense) / i_sense, nom_rp, "R_probe")
        r_load = snap(v_out / i_load, nom_rload, "R_load")
        rows.append(
            dict(
                vbat=snap(p[0], nom_vbat, "V_BAT"),
                r_probe=r_probe,
                r_load=r_load,
                i_sense=i_sense,
                i_chain=i_chain,
                i_q2=i_q2,
                i_load=i_load,
                i_total=total,
                v_rail=v_rail,
                v_diode=p[col["v(vbat)"]] - v_rail,
                v_sense=v_sense,
                v_b2=p[col["v(b2)"]],
                v_ve=p[col["v(ve)"]],
                v_out=v_out,
                ic_q2=p[col["ic(q2)"]],
                ib_q2=p[col["ib(q2)"]],
                ic_q1=p[col["ic(q1)"]],
            )
        )

    # Every rail branch must add up to the battery current.
    for r in rows:
        assert abs(r["i_sense"] + r["i_chain"] + r["i_q2"] - r["i_total"]) < 1e-12, (
            "branch currents do not sum to the battery current - check the netlist"
        )
    # The Schmitt must be in its dry (alarm-off) state everywhere in this sweep.
    for r in rows:
        assert r["ic_q1"] < 1e-9, f"Q1 conducting at V_BAT={r['vbat']} - not a dry state"

    index = {(r["vbat"], r["r_probe"], r["r_load"]): r for r in rows}
    assert len(index) == len(rows), "duplicate operating points after snapping"

    def pick(vbat, r_load, r_probe=R_DRY_PROXY):
        return index[(vbat, r_probe, r_load)]

    vbats = sorted({r["vbat"] for r in rows})
    r_loads = sorted({r["r_load"] for r in rows})
    unloaded = max(r_loads)  # 1 G stand-in for "no driver attached"

    OUTDIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTDIR / "sim-03-results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            "vbat_V r_probe_ohm r_load_ohm i_total_A i_sense_A i_chain_A i_q2_A "
            "i_load_A v_rail_V v_diode_V v_sense_V v_b2_V v_ve_V v_out_V "
            "ic_q2_A ib_q2_A".split()
        )
        for r in sorted(rows, key=lambda r: (r["vbat"], -r["r_probe"], -r["r_load"])):
            w.writerow(
                [f"{r['vbat']:g}", f"{r['r_probe']:.6g}", f"{r['r_load']:.6g}"]
                + [f"{r[k]:.6g}" for k in
                   ("i_total", "i_sense", "i_chain", "i_q2", "i_load", "v_rail",
                    "v_diode", "v_sense", "v_b2", "v_ve", "v_out", "ic_q2", "ib_q2")]
            )

    # ---- branch table ----
    print("Dry state, R_probe = 10 MΩ, no driver attached (R_load = 1 GΩ)\n")
    print("| V_BAT | Rail | Sense path | Reference chain | Q2 branch | "
          "Bias chain total | Battery total | of NFR-002 |")
    print("| ----- | ---- | ---------- | --------------- | --------- | "
          "---------------- | ------------- | ---------- |")
    for v in vbats:
        r = pick(v, unloaded)
        bias = r["i_chain"] + r["i_q2"]
        print(
            f"| {v:.1f} V | {r['v_rail']:.3f} V | {r['i_sense'] * 1e6:.2f} µA "
            f"| {r['i_chain'] * 1e6:.2f} µA | {r['i_q2'] * 1e6:.2f} µA "
            f"| {bias * 1e6:.2f} µA | **{r['i_total'] * 1e6:.2f} µA** "
            f"| {r['i_total'] / NFR002 * 100:.1f} % |"
        )

    r_open = pick(V_WORST, unloaded, r_probe=max(nom_rp))
    r_proxy = pick(V_WORST, unloaded)
    print(f"\nOpen probe vs 10 MΩ proxy at {V_WORST} V: "
          f"{r_open['i_total'] * 1e6:.2f} µA vs {r_proxy['i_total'] * 1e6:.2f} µA "
          f"(sense path {r_open['i_sense'] * 1e9:.2f} nA vs "
          f"{r_proxy['i_sense'] * 1e6:.2f} µA)")

    print(f"\nDriver-network bound at {V_WORST} V (R_load on V(out)):\n")
    print("| R_load | I_load | Battery total | Increase vs unloaded | V(out) |")
    print("| ------ | ------ | ------------- | -------------------- | ------ |")
    base_total = pick(V_WORST, unloaded)["i_total"]
    for rl in sorted(r_loads, reverse=True):
        r = pick(V_WORST, rl)
        print(
            f"| {fmt_r(rl)} | {r['i_load'] * 1e6:.2f} µA "
            f"| {r['i_total'] * 1e6:.2f} µA "
            f"| +{(r['i_total'] - base_total) * 1e6:.2f} µA | {r['v_out']:.3f} V |"
        )

    # ---- plots ----
    mono = font_manager.FontProperties(family=["IBM Plex Mono", "IBM Plex Sans"])
    plt.rcParams.update(
        {
            "font.family": "IBM Plex Sans",
            "text.color": INK,
            "axes.edgecolor": MUTED,
            "axes.labelcolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.grid": True,
            "grid.color": GRID,
            "grid.linewidth": 0.7,
            "axes.axisbelow": True,
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
        }
    )

    # Figure 1 - branch split against the D-006 budget
    fig, ax = plt.subplots(figsize=(9.6, 4.6), dpi=200)
    ys = range(len(vbats))
    for y, v in zip(ys, vbats):
        r = pick(v, unloaded)
        ax.barh(y, BUDGET_TOTAL * 1e6, height=0.62, color=GRID,
                edgecolor="none", zorder=1)
        left = 0.0
        for key, color, label in (
            ("i_q2", COPPER, "Q2 branch (conducting)"),
            ("i_chain", NEUTRAL, "Rc1/Rb reference chain"),
            ("i_sense", LIGHT, "sense path"),
        ):
            val = r[key] * 1e6
            ax.barh(y, val, left=left, height=0.62, color=color, edgecolor="none",
                    zorder=3, label=label if y == 0 else None)
            left += val
        ax.annotate(f"{r['i_total'] * 1e6:.1f} µA", (left + 3, y), va="center",
                    fontsize=9, color=INK, fontweight="bold", zorder=4)
    ax.axvline(BUDGET_TOTAL * 1e6, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.0)
    ax.annotate("D-006 planned total\n200 µA", (BUDGET_TOTAL * 1e6, 0.98),
                xycoords=("data", "axes fraction"), textcoords="offset points",
                xytext=(5, -2), fontsize=7.5, color=MUTED, ha="left", va="top")
    ax.axvline(NFR002 * 1e6, color=MUTED, linestyle=(0, (1, 2)), linewidth=1.0)
    ax.annotate("NFR-002 limit\n250 µA", (NFR002 * 1e6, 0.98),
                xycoords=("data", "axes fraction"), textcoords="offset points",
                xytext=(5, -2), fontsize=7.5, color=MUTED, ha="left", va="top")
    ax.set_yticks(list(ys))
    ax.set_yticklabels([f"V_BAT = {v:.1f} V" for v in vbats], fontsize=9)
    for lab in ax.get_yticklabels() + ax.get_xticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(9)
    ax.set_xlabel("Battery current in the dry state (µA)", fontsize=10)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.legend(loc="center right", frameon=False, fontsize=8.5, labelcolor=INK,
              handlelength=1.4, borderaxespad=1.0)
    ax.set_title(
        "SIM-03 — Standby current per branch against the D-006 budget "
        "(R_probe = 10 MΩ, no driver attached)",
        fontsize=11, fontweight="bold", color=INK, pad=12,
    )
    fig.text(0.99, 0.01, "Simulated · LTspice · mawjalab.com", ha="right",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUTDIR / "sim-03-standby.png")
    plt.close(fig)

    # Figure 2 - what a driver base network on V(out) costs in standby
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4), dpi=200)
    loads = sorted(rl for rl in r_loads if rl < 1e8)
    for ax, key, ylabel, scale in (
        (axes[0], "i_total", "Battery current, dry state (µA)", 1e6),
        (axes[1], "v_out", "V(out), idle level (V)", 1.0),
    ):
        for v, color, lw in ((V_WORST, COPPER, 2.2), (3.0, NEUTRAL, 1.6),
                             (2.0, LIGHT, 1.6)):
            vals = [pick(v, rl)[key] * scale for rl in loads]
            ax.plot(loads, vals, color=color, linewidth=lw, marker="o",
                    markersize=4, solid_capstyle="round", label=f"V_BAT = {v:.1f} V")
        ax.set_xscale("log")
        ax.xaxis.set_major_locator(LogLocator(base=10.0))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: fmt_r(x)))
        ax.set_xlabel("R_load on V(out) — stand-in for the driver base network",
                      fontsize=9.5)
        ax.set_ylabel(ylabel, fontsize=9.5)
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontproperties(mono)
            lab.set_fontsize(8.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    # The D-006 total (200 µA) is an order of magnitude above these curves, so
    # drawing it here would flatten them; it is stated instead.
    axes[0].set_ylim(0, max(pick(V_WORST, rl)["i_total"] for rl in loads) * 1e6 * 1.35)
    axes[0].annotate(
        "D-006 planned total is 200 µA — off the top of this scale.\n"
        "The output branch is fed through Rc2, so any base network\n"
        "hung on V(out) is current-limited by construction.",
        (0.02, 0.97), xycoords="axes fraction", fontsize=7.5, color=MUTED,
        ha="left", va="top",
    )
    axes[0].legend(loc="lower left", frameon=False, fontsize=8.5, labelcolor=INK,
                   handlelength=1.6, borderaxespad=1.0)
    fig.suptitle(
        "SIM-03 — Standby cost of whatever the SIM-05 driver hangs on the output",
        fontsize=11.5, fontweight="bold", color=INK,
    )
    fig.text(0.99, 0.01, "Simulated · LTspice · mawjalab.com", ha="right",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(OUTDIR / "sim-03-driver-load.png")
    plt.close(fig)

    for p in (csv_path, OUTDIR / "sim-03-standby.png",
              OUTDIR / "sim-03-driver-load.png"):
        print(f"wrote: {p.relative_to(REPO)}", file=sys.stderr)


if __name__ == "__main__":
    main()
