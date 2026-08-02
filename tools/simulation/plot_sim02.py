#!/usr/bin/env python3
"""SIM-02 post-processing: parse the LTspice ASCII .raw of the Schmitt value
study, extract trigger/release thresholds per candidate, export the result
tables (CSV) and the two evidence plots to hardware/simulation/results/.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-02-schmitt-transfer.raw   stepped .tran, ASCII
  hardware/simulation/sim-02-schmitt-transfer.log   step order (.step d=.. bf=..)
  hardware/simulation/sim-02-schmitt-transfer.asc   candidate value tables

Outputs:
  hardware/simulation/results/sim-02-results.csv     one row per (candidate, BF)
  hardware/simulation/results/sim-02-transfer.csv    curve of the chosen set
  hardware/simulation/results/sim-02-hysteresis.png
  hardware/simulation/results/sim-02-value-study.png
  summary table (Markdown) on stdout

The candidate resistor sets are read back out of the .asc so the schematic
stays the single source of truth for them.

Plot styling follows the MawjaLab document style (light surface): neutrals plus
the single copper accent on the recommended set; IBM Plex fonts.
"""

import csv
import math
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
BASE = "sim-02-schmitt-transfer"

# Landmarks from the requirements (docs/01-requirements/requirements.md)
R_TRIGGER_MAX = 200e3  # FR-001: must trigger at <= 200 k
R_OFF_MIN = 2e6  # FR-002: must not trigger at >= 2 M
RECOMMENDED = 11  # candidate carried into SIM-03/SIM-05 (see sim-02-results.md)

# Screening guidelines (chosen here, stated as guidelines - not requirements)
HYST_RATIO_MIN = 1.5  # R_release / R_trigger, chatter margin for FR-005
SHIFT_MAX_PCT = 10.0  # sense-node loading guideline inherited from SIM-01
STANDBY_MAX = 150e-6  # D-006 allocation for the always-on branches

SURFACE = "#FAFAF7"  # Papierweiss
INK = "#22262B"  # Tinte
MUTED = "#6E767E"
GRID = "#E5E3DE"
COPPER = "#B85C1F"
NEUTRAL = "#565D64"
LIGHT = "#9AA1A8"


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


def split_runs(points):
    """Split the concatenated stepped .tran points into one list per run."""
    runs, cur = [], []
    for p in points:
        if cur and p[0] < cur[-1][0]:  # time restarts on the next step
            runs.append(cur)
            cur = []
        cur.append(p)
    runs.append(cur)
    return runs


def step_order(log_path):
    """(D, BF) pairs in run order, from the sanitized LTspice log."""
    order = []
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\.step d=(\S+)\s+bf=(\S+)", line.strip(), re.IGNORECASE)
        if m:
            order.append((int(float(m.group(1))), int(float(m.group(2)))))
    return order


def candidates(asc_path):
    """Candidate resistor sets, read back from the .param table() lines."""
    text = asc_path.read_text(encoding="utf-8", errors="replace")
    sets = {}
    for name in ("Rpart", "Rc1", "Rb", "Re", "Rc2"):
        m = re.search(rf"!\.param {name}=table\(D,([^)]*)\)", text)
        if not m:
            raise SystemExit(f"no table() for {name} in {asc_path.name}")
        nums = [float(x) for x in m.group(1).replace(" ", "").split(",") if x]
        for d, val in zip(nums[0::2], nums[1::2]):
            sets.setdefault(int(d), {})[name] = val
    return sets


def fmt_r(ohm):
    """Resistance with a unit prefix, 3 significant digits."""
    for div, suffix in ((1e6, "M"), (1e3, "k"), (1.0, "")):
        if ohm >= div:
            return f"{float(f'{ohm / div:.3g}'):g} {suffix}Ω"
    return f"{ohm:g} Ω"


def analyse(seq, col, rpart):
    """Thresholds and interface levels of one run.

    The sweep ramps R_probe down (wetting) and back up (drying), so the two
    switching points of the hysteresis loop come from one run.
    """
    t = [p[0] for p in seq]
    r = [10 ** p[col["v(logr)"]] for p in seq]
    out = [p[col["v(out)"]] for p in seq]
    sense = [p[col["v(sense)"]] for p in seq]
    rail = [p[col["v(rail)"]] for p in seq]
    ib = [p[col["ib(q1)"]] for p in seq]
    v_ol, v_oh = min(out), max(out)
    mid = (v_ol + v_oh) / 2
    turn = max(i for i, tt in enumerate(t) if tt <= 1.0)  # ramp reversal

    def crossing(i0, i1, rising):
        """Index and log-interpolated R_probe where V(out) crosses mid-swing."""
        for i in range(i0, i1):
            a, b = out[i], out[i + 1]
            if (rising and a < mid <= b) or (not rising and a > mid >= b):
                f = (mid - a) / (b - a)
                lr = math.log10(r[i]) + f * (math.log10(r[i + 1]) - math.log10(r[i]))
                return i, 10 ** lr
        return None, None

    i_tr, r_tr = crossing(0, turn, True)
    i_rl, r_rl = crossing(turn, len(out) - 2, False)
    if i_tr is None or i_rl is None:
        return None

    # Sense-node loading. Measured at the last quasi-static sample before
    # regeneration starts (V(out) still within 2 % of its low level) - during
    # the snap itself V(sense) collapses within one time step, so a sample
    # taken there would report the mid-transition state instead of the
    # threshold condition.
    i_pre = max(i for i in range(0, i_tr + 1)
                if out[i] <= v_ol + 0.02 * (v_oh - v_ol))
    v_th = sense[i_pre]
    # An unloaded divider would reach this voltage at R_ideal; the circuit
    # reaches it at R_trigger. The difference is Q1's base current pulling the
    # high-impedance sense node down.
    # Both sides of the comparison are taken from the same sample i_pre: R_ideal
    # is where an unloaded divider would produce the observed V(sense), against
    # the R_probe the circuit actually sits at. Mixing i_pre with the crossing
    # sample would compare two different points of the ramp.
    r_ideal = rpart * (rail[i_pre] / v_th - 1)
    v_ideal = rail[i_pre] * rpart / (r[i_pre] + rpart)
    return dict(
        loading_droop_mv=(v_ideal - v_th) * 1e3,
        r_trigger=r_tr,
        r_release=r_rl,
        hyst_ratio=r_rl / r_tr,
        v_threshold=v_th,
        v_release=sense[i_rl],
        hyst_mv=(sense[i_tr] - sense[i_rl]) * 1e3,
        r_ideal=r_ideal,
        shift_pct=(r[i_pre] - r_ideal) / r_ideal * 100.0,
        ib_at_trigger=ib[i_pre],
        v_ol=v_ol,
        v_oh=v_oh,
        i_standby=-seq[0][col["i(v1)"]],
        i_alarm=-seq[turn][col["i(v1)"]],
        curve=list(zip(t, r, sense, [p[col["v(b2)"]] for p in seq], out,
                       [-p[col["i(v1)"]] for p in seq], ib)),
    )


def screen(res):
    """Guideline check for one run; returns a list of failure reasons."""
    bad = []
    if res["r_trigger"] <= R_TRIGGER_MAX:
        bad.append("trigger below the FR-001 point")
    if res["r_release"] >= R_OFF_MIN:
        bad.append("release above the FR-002 point")
    if res["hyst_ratio"] < HYST_RATIO_MIN:
        bad.append(f"hysteresis ratio {res['hyst_ratio']:.2f}")
    if abs(res["shift_pct"]) > SHIFT_MAX_PCT:
        bad.append(f"loading shift {res['shift_pct']:+.1f} %")
    if res["i_standby"] > STANDBY_MAX:
        bad.append(f"standby {res['i_standby'] * 1e6:.0f} uA")
    return bad


def main():
    names, points = parse_raw(SIMDIR / f"{BASE}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    runs = split_runs(points)
    order = step_order(SIMDIR / f"{BASE}.log")
    sets = candidates(SIMDIR / f"{BASE}.asc")
    assert len(order) == len(runs), f"{len(order)} steps but {len(runs)} runs"

    results = {}
    for (d, bf), seq in zip(order, runs):
        res = analyse(seq, col, sets[d]["Rpart"])
        assert res is not None, f"candidate {d} at BF={bf} never switched"
        results[(d, bf)] = res
    bfs = sorted({bf for _, bf in order})
    ds = sorted({d for d, _ in order})

    OUTDIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTDIR / "sim-02-results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            "candidate bf rpart_ohm rc1_ohm rb_ohm re_ohm rc2_ohm r_trigger_ohm "
            "r_release_ohm hyst_ratio v_threshold_V hyst_mV r_ideal_ohm "
            "loading_droop_mV loading_shift_pct ib_at_trigger_A v_out_low_V v_out_high_V "
            "i_standby_A i_alarm_A".split()
        )
        for d in ds:
            for bf in bfs:
                r, s = results[(d, bf)], sets[d]
                w.writerow(
                    [d, bf]
                    + [f"{s[k]:g}" for k in ("Rpart", "Rc1", "Rb", "Re", "Rc2")]
                    + [
                        f"{r['r_trigger']:.6g}", f"{r['r_release']:.6g}",
                        f"{r['hyst_ratio']:.4g}", f"{r['v_threshold']:.6g}",
                        f"{r['hyst_mv']:.4g}", f"{r['r_ideal']:.6g}",
                        f"{r['loading_droop_mv']:.4g}",
                        f"{r['shift_pct']:.4g}", f"{r['ib_at_trigger']:.6g}",
                        f"{r['v_ol']:.6g}", f"{r['v_oh']:.6g}",
                        f"{r['i_standby']:.6g}", f"{r['i_alarm']:.6g}",
                    ]
                )

    # Full curve of the recommended set (decimated: the ramp is quasi-static,
    # every 5th sample keeps the shape and both switching edges).
    curve_path = OUTDIR / "sim-02-transfer.csv"
    with open(curve_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow("bf direction r_probe_ohm v_sense_V v_b2_V v_out_V "
                   "i_bat_A ib_q1_A".split())
        for bf in bfs:
            for t, r, vs, vb2, vo, ib_, ibq in results[(RECOMMENDED, bf)]["curve"][::5]:
                w.writerow([bf, "wetting" if t <= 1.0 else "drying",
                            f"{r:.6g}", f"{vs:.6g}", f"{vb2:.6g}", f"{vo:.6g}",
                            f"{ib_:.6g}", f"{ibq:.6g}"])

    # ---- summary table (Markdown, for the results note) ----
    print("| Cand | R_part | Rc1 / Rb | Re | Rc2 | BF | R_trigger | R_release "
          "| ratio | droop | shift | V_OL | I_standby | guidelines |")
    print("| ---- | ------ | -------- | -- | --- | -- | --------- | --------- "
          "| ----- | ----- | ----- | ---- | --------- | ---------- |")
    for d in ds:
        s = sets[d]
        for bf in bfs:
            r = results[(d, bf)]
            bad = screen(r)
            mark = "**recommended**" if d == RECOMMENDED else ""
            print(
                f"| {d}{'*' if d == RECOMMENDED else ''} | {fmt_r(s['Rpart'])} "
                f"| {fmt_r(s['Rc1'])} / {fmt_r(s['Rb'])} | {fmt_r(s['Re'])} "
                f"| {fmt_r(s['Rc2'])} | {bf} | {fmt_r(r['r_trigger'])} "
                f"| {fmt_r(r['r_release'])} | {r['hyst_ratio']:.2f} "
                f"| {r['loading_droop_mv']:.1f} mV | {r['shift_pct']:+.1f} % "
                f"| {r['v_ol']:.2f} V "
                f"| {r['i_standby'] * 1e6:.1f} µA "
                f"| {'; '.join(bad) if bad else 'all met'} {mark} |"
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

    def style_r_axis(ax, lo=1e5, hi=1e7):
        ax.set_xscale("log")
        ax.set_xlim(lo, hi)
        ax.xaxis.set_major_locator(LogLocator(base=10.0))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt_r(v)))
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontproperties(mono)
            lab.set_fontsize(9)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)

    def landmarks(ax, y):
        for x, text in ((R_TRIGGER_MAX, "FR-001\nmust trigger ≤ 200 kΩ"),
                        (R_OFF_MIN, "FR-002\nmust stay off ≥ 2 MΩ")):
            ax.axvline(x, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.0)
            ax.annotate(text, (x, y), textcoords="offset points", xytext=(5, 0),
                        fontsize=7.5, color=MUTED, ha="left", va="top")

    # Figure 1 - the hysteresis loop of the recommended set
    fig, ax = plt.subplots(figsize=(9.0, 5.4), dpi=200)
    s = sets[RECOMMENDED]
    for bf, color, lw in ((max(bfs), LIGHT, 1.8), (min(bfs), COPPER, 2.2)):
        r = results[(RECOMMENDED, bf)]
        wet = [(x[1], x[4]) for x in r["curve"] if x[0] <= 1.0]
        dry = [(x[1], x[4]) for x in r["curve"] if x[0] > 1.0]
        ax.plot([p[0] for p in wet], [p[1] for p in wet], color=color,
                linewidth=lw, solid_capstyle="round",
                label=f"β = {bf}  (wetting →)")
        ax.plot([p[0] for p in dry], [p[1] for p in dry], color=color,
                linewidth=lw, linestyle=(0, (5, 2)), solid_capstyle="round",
                label=f"β = {bf}  (drying ←)")
        for rr, lab in ((r["r_trigger"], "trigger"), (r["r_release"], "release")):
            ax.annotate(
                f"{lab}\n{fmt_r(rr)}", (rr, (r["v_ol"] + r["v_oh"]) / 2),
                textcoords="offset points",
                xytext=(-8 if lab == "trigger" else 8, -26 if bf == min(bfs) else 18),
                ha="right" if lab == "trigger" else "left", fontsize=8,
                color=color, fontweight="bold",
            )
    style_r_axis(ax)
    ax.set_ylim(0, 3.3)
    ax.set_ylabel("V(out) — Schmitt output (V)", fontsize=10)
    ax.set_xlabel("R_probe", fontsize=10)
    landmarks(ax, 3.25)
    ax.legend(loc="center left", frameon=False, fontsize=8.5, labelcolor=INK,
              handlelength=2.2, borderaxespad=1.2)
    ax.set_title(
        f"SIM-02 — Hysteresis loop, candidate {RECOMMENDED}: "
        f"R_part {fmt_r(s['Rpart'])}, Rc1 {fmt_r(s['Rc1'])}, Rb {fmt_r(s['Rb'])}, "
        f"Re {fmt_r(s['Re'])}, Rc2 {fmt_r(s['Rc2'])}",
        fontsize=11, fontweight="bold", color=INK, pad=12,
    )
    fig.text(0.99, 0.01, "Simulated · LTspice · V_BAT = 3.0 V · mawjalab.com",
             ha="right", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(OUTDIR / "sim-02-hysteresis.png")
    plt.close(fig)

    # Figure 2 - value study: the trigger..release window of every candidate
    fig, ax = plt.subplots(figsize=(11.0, 5.8), dpi=200)
    bf_worst = min(bfs)
    for row, d in enumerate(ds):
        r = results[(d, bf_worst)]
        y = len(ds) - row
        recommended = d == RECOMMENDED
        color = COPPER if recommended else NEUTRAL
        ax.plot([r["r_trigger"], r["r_release"]], [y, y], color=color,
                linewidth=6 if recommended else 4, solid_capstyle="butt",
                alpha=1.0 if recommended else 0.55)
        ax.plot([r["r_trigger"]], [y], marker="|", color=color, markersize=14,
                markeredgewidth=2)
        ax.plot([r["r_release"]], [y], marker="|", color=color, markersize=14,
                markeredgewidth=2)
        # metrics in a fixed column right of the FR-002 landmark, so the text
        # never lands on a bar or on a landmark line
        ax.annotate(
            f"×{r['hyst_ratio']:.2f}   V_OL {r['v_ol']:.2f} V   "
            f"{r['i_standby'] * 1e6:.0f} µA", (2.6e6, y),
            fontsize=8, color=color, va="center",
            fontweight="bold" if recommended else "normal",
        )
    style_r_axis(ax, 1e5, 3.5e7)
    ax.set_ylim(0.3, len(ds) + 0.9)
    ax.set_yticks(range(1, len(ds) + 1))
    ax.set_yticklabels(
        [f"{d}: {fmt_r(sets[d]['Rpart'])} / {fmt_r(sets[d]['Rc1'])} / "
         f"{fmt_r(sets[d]['Rb'])} / {fmt_r(sets[d]['Re'])} / {fmt_r(sets[d]['Rc2'])}"
         for d in reversed(ds)], fontsize=8,
    )
    for lab, d in zip(ax.get_yticklabels(), reversed(ds)):
        lab.set_color(INK if d == RECOMMENDED else MUTED)
        lab.set_fontweight("bold" if d == RECOMMENDED else "normal")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("R_probe — bar spans trigger (wetting) to release (drying)",
                  fontsize=10)
    landmarks(ax, len(ds) + 0.85)
    ax.set_title(
        f"SIM-02 — Value study: every candidate holds the FR-001/FR-002 band "
        f"(β = {bf_worst} sensitivity case)",
        fontsize=11, fontweight="bold", color=INK, pad=12,
    )
    fig.text(0.99, 0.01, "Simulated · LTspice · V_BAT = 3.0 V · mawjalab.com",
             ha="right", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(OUTDIR / "sim-02-value-study.png")
    plt.close(fig)

    for p in (csv_path, curve_path, OUTDIR / "sim-02-hysteresis.png",
              OUTDIR / "sim-02-value-study.png"):
        print(f"wrote: {p.relative_to(REPO)}", file=sys.stderr)


if __name__ == "__main__":
    main()
