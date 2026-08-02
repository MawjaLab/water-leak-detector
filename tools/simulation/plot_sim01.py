#!/usr/bin/env python3
"""SIM-01 post-processing: parse the LTspice ASCII .raw, export the result
table (CSV) and the two evidence plots to hardware/simulation/results/.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-01-sense-divider.raw   stepped .op, ASCII
  hardware/simulation/sim-01-sense-divider.log   outer-step order (.step rpart=...)

Outputs:
  hardware/simulation/results/sim-01-results.csv
  hardware/simulation/results/sim-01-transfer.png
  hardware/simulation/results/sim-01-current.png
  landmark table (Markdown) on stdout

Plot styling follows the MawjaLab document style (light surface): neutrals in
a lightness ramp ordered like R_part, plus the single copper accent on the
proposed value; IBM Plex fonts. Colors are brand tokens or interpolations
between them (brand/BRAND-CORE.md via media/brand/).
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
BASE = "sim-01-sense-divider"

# Landmarks from the requirements (docs/01-requirements/requirements.md)
R_TRIGGER = 200e3  # FR-001: must trigger at <= 200 k
R_RELEASE_MIN = 2e6  # FR-002: must not trigger at >= 2 M
R_WET_MIN = 300.0  # derived sizing: ~0.3 k minimum wet probe resistance
R_DRY_PROXY = 10e6  # MA-003 upper sweep end (dry-state proxy)

SURFACE = "#FAFAF7"  # Papierweiss
INK = "#22262B"  # Tinte
MUTED = "#6E767E"
GRID = "#E5E3DE"
SERIES = {  # ordered neutral ramp + copper accent on the proposed value
    220e3: ("220 kΩ", "#878E95"),
    470e3: ("470 kΩ", "#565D64"),
    620e3: ("620 kΩ (proposed)", "#B85C1F"),
    1e6: ("1 MΩ", "#22262B"),
}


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


def outer_steps(log_path):
    """R_part values in run order, from the sanitized LTspice log."""
    vals = []
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\.step rpart=([0-9.e+]+)", line.strip(), re.IGNORECASE)
        if m:
            vals.append(float(m.group(1)))
    return vals


def fmt_r(ohm):
    for div, suffix in ((1e6, "M"), (1e3, "k"), (1.0, "")):
        if ohm >= div:
            v = ohm / div
            return f"{v:g} {suffix}Ω"
    return f"{ohm:g} Ω"


def main():
    names, points = parse_raw(SIMDIR / f"{BASE}.raw")
    rparts = outer_steps(SIMDIR / f"{BASE}.log")
    col = {n.lower(): i for i, n in enumerate(names)}
    n_inner = len(points) // len(rparts)
    assert len(points) == n_inner * len(rparts), "step grid mismatch"

    # tidy rows: one per (rpart, rp)
    rows = []
    for k, rpart in enumerate(rparts):
        for p in points[k * n_inner : (k + 1) * n_inner]:
            i_hs, i_ls = -p[col["i(v1)"]], -p[col["i(v2)"]]
            rows.append(
                dict(
                    rpart=rpart,
                    rp=p[col["rp"]],
                    v_sense_hs=p[col["v(sense_hs)"]],
                    v_sense_ls=p[col["v(sense_ls)"]],
                    v_rail_hs=p[col["v(rail_hs)"]],
                    v_rail_ls=p[col["v(rail_ls)"]],
                    i_bat_hs=i_hs,
                    i_bat_ls=i_ls,
                )
            )

    # checks: orientation-independent current, monotonic transfer
    max_rel_di = max(
        abs(r["i_bat_hs"] - r["i_bat_ls"]) / r["i_bat_hs"] for r in rows
    )
    assert max_rel_di < 1e-9, "HS/LS battery currents differ - check netlist"
    for rpart in rparts:
        seq = [r for r in rows if r["rpart"] == rpart]
        assert all(
            a["v_sense_hs"] > b["v_sense_hs"] for a, b in zip(seq, seq[1:])
        ), f"V(sense_hs) not strictly monotonic for Rpart={rpart}"
        assert all(
            a["v_sense_ls"] < b["v_sense_ls"] for a, b in zip(seq, seq[1:])
        ), f"V(sense_ls) not strictly monotonic for Rpart={rpart}"

    OUTDIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTDIR / "sim-01-results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            "rpart_ohm rp_ohm v_sense_hs_V v_sense_ls_V v_rail_hs_V "
            "v_rail_ls_V i_bat_A".split()
        )
        for r in rows:
            w.writerow(
                [
                    f"{r['rpart']:g}",
                    f"{r['rp']:g}",
                    f"{r['v_sense_hs']:.6g}",
                    f"{r['v_sense_ls']:.6g}",
                    f"{r['v_rail_hs']:.6g}",
                    f"{r['v_rail_ls']:.6g}",
                    f"{r['i_bat_hs']:.6g}",
                ]
            )

    # landmark table (Markdown, for the results note)
    def at(rpart, rp, key):
        for r in rows:
            if r["rpart"] == rpart and abs(r["rp"] - rp) < 0.5:
                return r[key]
        raise KeyError((rpart, rp, key))

    print("| R_part | V_hs(200k) | V_hs(2M) | dV(200k-2M) | I_bat(300) | I_bat(10M) |")
    print("| ------ | ---------- | -------- | ----------- | ---------- | ---------- |")
    for rpart in rparts:
        v1 = at(rpart, R_TRIGGER, "v_sense_hs")
        v2 = at(rpart, R_RELEASE_MIN, "v_sense_hs")
        i_wet = at(rpart, R_WET_MIN, "i_bat_hs")
        i_dry = at(rpart, R_DRY_PROXY, "i_bat_hs")
        print(
            f"| {fmt_r(rpart)} | {v1:.3f} V | {v2:.3f} V | {v1 - v2:.3f} V "
            f"| {i_wet * 1e6:.2f} uA | {i_dry * 1e6:.3f} uA |"
        )

    # ---- plots ----
    # IBM Plex Mono has no Ω glyph; IBM Plex Sans does, so it carries the
    # fallback for the resistance tick labels (brand rule: values in Mono).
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

    def style_rp_axis(ax):
        ax.set_xscale("log")
        ax.set_xlim(R_WET_MIN, R_DRY_PROXY)
        ax.xaxis.set_major_locator(LogLocator(base=10.0))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt_r(v)))
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontproperties(mono)
            lab.set_fontsize(9)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)

    def landmark_lines(ax, y_text):
        for x, text in ((R_TRIGGER, "FR-001\ntrigger ≤ 200 kΩ"),
                        (R_RELEASE_MIN, "FR-002\noff ≥ 2 MΩ")):
            ax.axvline(x, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.0)
            ax.annotate(
                text, (x, y_text), textcoords="offset points", xytext=(4, 0),
                fontsize=7.5, color=MUTED, ha="left", va="top",
            )

    # Figure 1 - transfer curves, both orientations
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.2), sharey=True, dpi=200)
    for ax, key, title in (
        (axes[0], "v_sense_hs", "Probe high-side — V(sense_hs)"),
        (axes[1], "v_sense_ls", "Probe low-side — V(sense_ls)"),
    ):
        for rpart in rparts:
            label, color = SERIES[rpart]
            seq = [r for r in rows if r["rpart"] == rpart]
            ax.plot(
                [r["rp"] for r in seq], [r[key] for r in seq],
                color=color, linewidth=2.0, solid_capstyle="round",
                label=f"R_part = {label}",
            )
        style_rp_axis(ax)
        ax.set_ylim(0, 3.15)
        ax.set_title(title, fontsize=11, color=INK)
        ax.set_xlabel("R_probe", fontsize=10)
        landmark_lines(ax, 3.1)
    axes[0].set_ylabel("V_sense (V)", fontsize=10)
    # Curves converge at both ends, so identity comes from a legend in the
    # panel's free corner rather than from labels along the curves.
    axes[0].legend(
        loc="lower left", frameon=False, fontsize=9, labelcolor=INK,
        handlelength=1.6, borderaxespad=1.0,
    )
    fig.suptitle(
        "SIM-01 — Sense divider transfer · V_BAT = 3.0 V, "
        "1N5817 in series (MA-005)",
        fontsize=12.5, fontweight="bold", color=INK,
    )
    fig.text(
        0.99, 0.01, "Simulated · LTspice · mawjalab.com",
        ha="right", fontsize=7.5, color=MUTED,
    )
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(OUTDIR / "sim-01-transfer.png")
    plt.close(fig)

    # Figure 2 - battery current (identical for both orientations)
    fig, ax = plt.subplots(figsize=(8.2, 5.0), dpi=200)
    for rpart in rparts:
        label, color = SERIES[rpart]
        seq = [r for r in rows if r["rpart"] == rpart]
        ax.plot(
            [r["rp"] for r in seq], [r["i_bat_hs"] * 1e6 for r in seq],
            color=color, linewidth=2.0, solid_capstyle="round",
        )
        ax.annotate(
            label, (seq[0]["rp"], seq[0]["i_bat_hs"] * 1e6),
            textcoords="offset points", xytext=(6, 3),
            fontsize=8.5, color=color, fontweight="bold",
        )
    style_rp_axis(ax)
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    for lab in ax.get_yticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(9)
    ax.set_ylabel("I_battery (µA)", fontsize=10)
    ax.set_xlabel("R_probe", fontsize=10)
    landmark_lines(ax, ax.get_ylim()[1])
    ax.set_title(
        "SIM-01 — Battery current through the sense divider "
        "(identical for both orientations)",
        fontsize=11.5, fontweight="bold", color=INK, pad=12,
    )
    fig.text(
        0.99, 0.01, "Simulated · LTspice · mawjalab.com",
        ha="right", fontsize=7.5, color=MUTED,
    )
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(OUTDIR / "sim-01-current.png")
    plt.close(fig)

    print(f"\nwrote: {csv_path.relative_to(REPO)}", file=sys.stderr)
    print(f"wrote: {(OUTDIR / 'sim-01-transfer.png').relative_to(REPO)}", file=sys.stderr)
    print(f"wrote: {(OUTDIR / 'sim-01-current.png').relative_to(REPO)}", file=sys.stderr)


if __name__ == "__main__":
    main()
