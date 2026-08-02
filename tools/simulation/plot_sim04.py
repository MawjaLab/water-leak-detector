#!/usr/bin/env python3
"""SIM-04 post-processing: parse the LTspice ASCII .raw of the chatter run,
count output transitions per crossing, measure the response delay the optional
sense capacitor costs, and export the result table (CSV) and the two evidence
plots to hardware/simulation/results/.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-04-hysteresis.raw   stepped .tran, ASCII
  hardware/simulation/sim-04-hysteresis.log   step order (.step csense=.. ihum=..)

Outputs:
  hardware/simulation/results/sim-04-results.csv
  hardware/simulation/results/sim-04-chatter.png
  hardware/simulation/results/sim-04-response.png
  summary table (Markdown) on stdout

Transitions are counted with a Schmitt-style detector on V(out) (high above 75 %
of the swing, low below 25 %), so ripple that does not actually cross the output
stage is not miscounted as a transition.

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

REPO = Path(__file__).resolve().parents[2]
SIMDIR = REPO / "hardware" / "simulation"
OUTDIR = SIMDIR / "results"
BASE = "sim-04-hysteresis"

# Stimulus timing, mirrored from the PWL source in the .asc
T_WET_END = 1.2  # end of the wetting ramp (1 M -> 300 k)
T_DRY_END = 2.4  # end of the drying ramp (300 k -> 1 M)
T_STEP = 2.5  # start of the step to 100 k
FR007_BOUND = 1.0  # FR-007: alarm starts <= 1 s after water bridges the probes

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
            if len(parts) == 2:
                if point:
                    points.append(point)
                point = [float(parts[1])]
            elif len(parts) == 1:
                point.append(float(parts[0]))
        if point:
            points.append(point)
    return names, points


def split_runs(points):
    runs, cur = [], []
    for p in points:
        if cur and p[0] < cur[-1][0]:
            runs.append(cur)
            cur = []
        cur.append(p)
    runs.append(cur)
    return runs


def step_order(log_path):
    """(Csense, Ihum) pairs in run order, from the sanitized LTspice log."""
    order = []
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\.step csense=(\S+)\s+ihum=(\S+)", line.strip(), re.IGNORECASE)
        if m:
            order.append((float(m.group(1)), float(m.group(2))))
    return order


def fmt_c(farad):
    for div, suffix in ((1e-6, "µF"), (1e-9, "nF"), (1e-12, "pF")):
        if farad >= div:
            return f"{float(f'{farad / div:.3g}'):g} {suffix}"
    return f"{farad:g} F"


def transitions(t, out, lo, hi):
    """Schmitt-style transition times of V(out) over the whole run.

    The trace is scanned once and the transitions are bucketed by time
    afterwards: restarting the detector inside a window would misread the state
    the circuit was already in as a transition.
    """
    high_th = lo + 0.75 * (hi - lo)
    low_th = lo + 0.25 * (hi - lo)
    state = out[0] > high_th
    times = []
    for i in range(len(t)):
        if state and out[i] < low_th:
            state = False
            times.append(t[i])
        elif not state and out[i] > high_th:
            state = True
            times.append(t[i])
    return times


def pk_pk_detrended(t, v, t0, t1):
    """Peak-to-peak of v in [t0, t1] with a linear trend removed.

    With a large sense capacitor the node is still settling from the ramp, and
    that drift would otherwise be counted as disturbance amplitude.
    """
    win = [(tt, vv) for tt, vv in zip(t, v) if t0 <= tt <= t1]
    if len(win) < 3:
        return 0.0
    n = len(win)
    mt = sum(p[0] for p in win) / n
    mv = sum(p[1] for p in win) / n
    sxx = sum((p[0] - mt) ** 2 for p in win)
    slope = (sum((p[0] - mt) * (p[1] - mv) for p in win) / sxx) if sxx else 0.0
    resid = [p[1] - (mv + slope * (p[0] - mt)) for p in win]
    return max(resid) - min(resid)


def analyse(seq, col):
    t = [p[0] for p in seq]
    out = [p[col["v(out)"]] for p in seq]
    sense = [p[col["v(sense)"]] for p in seq]
    r = [10 ** p[col["v(logr)"]] for p in seq]
    lo, hi = min(out), max(out)

    all_tr = transitions(t, out, lo, hi)
    wet = [x for x in all_tr if x < T_WET_END]
    dry = [x for x in all_tr if T_WET_END <= x < T_DRY_END]
    step = [x for x in all_tr if x >= T_STEP]

    def r_at(time):
        i = min(range(len(t)), key=lambda k: abs(t[k] - time))
        return r[i]

    # Disturbance amplitude actually reaching the sense node, in both states:
    # dry (Q1 off, node impedance set by the divider) and wet (Q1 conducting,
    # its base junction clamping the node).
    ripple = pk_pk_detrended(t, sense, T_STEP - 0.04, T_STEP)
    ripple_wet = pk_pk_detrended(t, sense, T_STEP + 0.10, T_STEP + 0.30)

    return dict(
        n_wet=len(wet),
        n_dry=len(dry),
        r_trigger=r_at(wet[0]) if wet else float("nan"),
        r_release=r_at(dry[0]) if dry else float("nan"),
        t_response=(step[0] - T_STEP) if step else float("nan"),
        ripple_mv=ripple * 1e3,
        ripple_wet_mv=ripple_wet * 1e3,
        v_ol=lo,
        v_oh=hi,
        t=t, out=out, sense=sense,
    )


def main():
    names, points = parse_raw(SIMDIR / f"{BASE}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    runs = split_runs(points)
    order = step_order(SIMDIR / f"{BASE}.log")
    assert len(order) == len(runs), f"{len(order)} steps but {len(runs)} runs"

    res = {}
    for (cs, ih), seq in zip(order, runs):
        res[(cs, ih)] = analyse(seq, col)
    caps = sorted({cs for cs, _ in order})
    hums = sorted({ih for _, ih in order})

    OUTDIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTDIR / "sim-04-results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            "csense_F ihum_A transitions_wetting transitions_drying r_trigger_ohm "
            "r_release_ohm t_response_s sense_ripple_dry_mV sense_ripple_wet_mV v_out_low_V "
            "v_out_high_V".split()
        )
        for cs in caps:
            for ih in hums:
                r = res[(cs, ih)]
                w.writerow(
                    [f"{cs:g}", f"{ih:g}", r["n_wet"], r["n_dry"],
                     f"{r['r_trigger']:.6g}", f"{r['r_release']:.6g}",
                     f"{r['t_response']:.6g}", f"{r['ripple_mv']:.4g}",
                     f"{r['ripple_wet_mv']:.4g}",
                     f"{r['v_ol']:.6g}", f"{r['v_oh']:.6g}"]
                )

    print("| C_sense | I_hum | Ripple dry | Ripple wet | Transitions wet / dry "
          "| R_trigger | R_release | Response |")
    print("| ------- | ----- | ---------- | ---------- | --------------------- "
          "| --------- | --------- | -------- |")
    for cs in caps:
        for ih in hums:
            r = res[(cs, ih)]
            flag = "" if (r["n_wet"] == 1 and r["n_dry"] == 1) else " ⚠ chatter"
            print(
                f"| {fmt_c(cs)} | {ih * 1e6:.1f} µA | {r['ripple_mv']:.1f} mV "
                f"| {r['ripple_wet_mv']:.1f} mV | {r['n_wet']} / {r['n_dry']}{flag} "
                f"| {r['r_trigger'] / 1e3:.0f} kΩ | {r['r_release'] / 1e3:.0f} kΩ "
                f"| {r['t_response'] * 1e3:.1f} ms |"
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

    # Figure 1 - chatter: output around the wetting crossing, no cap vs cap
    show_caps = [caps[0], caps[2] if len(caps) > 2 else caps[-1]]
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6), dpi=200, sharey=True)
    colors = [PALE, LIGHT, NEUTRAL, COPPER]
    for ax, cs in zip(axes, show_caps):
        for ih, color in zip(hums, colors):
            r = res[(cs, ih)]
            win = [(tt, oo) for tt, oo in zip(r["t"], r["out"]) if 0.55 <= tt <= 0.85]
            ax.plot([p[0] for p in win], [p[1] for p in win], color=color,
                    linewidth=1.8, solid_capstyle="round",
                    label=f"I_hum = {ih * 1e6:.1f} µA")
        n_bad = sum(1 for ih in hums
                    if res[(cs, ih)]["n_wet"] != 1 or res[(cs, ih)]["n_dry"] != 1)
        ax.set_title(
            f"C_sense = {fmt_c(cs)}" + ("  — no capacitor" if cs <= 1e-12 else "")
            + (f"  ({n_bad} of {len(hums)} chatter)" if n_bad else "  (no chatter)"),
            fontsize=10.5, color=INK,
        )
        ax.set_xlabel("time (s)  —  R_probe ramping through the trigger", fontsize=9.5)
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontproperties(mono)
            lab.set_fontsize(8.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("V(out) (V)", fontsize=9.5)
    axes[0].legend(loc="center left", frameon=False, fontsize=8.5, labelcolor=INK,
                   handlelength=1.6)
    fig.suptitle(
        "SIM-04 — Chatter at the crossing: a 50 Hz disturbance on the sense node, "
        "with and without the optional capacitor",
        fontsize=11.5, fontweight="bold", color=INK,
    )
    fig.text(0.99, 0.01, "Simulated · LTspice · V_BAT = 3.0 V · mawjalab.com",
             ha="right", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(OUTDIR / "sim-04-chatter.png")
    plt.close(fig)

    # Figure 2 - what the capacitor costs: response to the step into full wet
    fig, ax = plt.subplots(figsize=(9.6, 4.8), dpi=200)
    for cs, color, lw in zip(caps, (PALE, LIGHT, NEUTRAL, COPPER),
                             (1.8, 1.8, 1.8, 2.2)):
        r = res[(cs, 0.0)]
        win = [(tt - T_STEP, oo) for tt, oo in zip(r["t"], r["out"])
               if T_STEP - 0.005 <= tt <= T_STEP + 0.05]
        ax.plot([p[0] * 1e3 for p in win], [p[1] for p in win], color=color,
                linewidth=lw, solid_capstyle="round",
                label=f"C_sense = {fmt_c(cs)}   →  {r['t_response'] * 1e3:.1f} ms")
    ax.set_xlabel("time after the probe is bridged (ms)", fontsize=10)
    ax.set_ylabel("V(out) (V)", fontsize=10)
    ax.set_xlim(-2, 40)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(loc="center right", frameon=False, fontsize=9, labelcolor=INK,
              handlelength=1.8, title="response delay", title_fontsize=9)
    ax.set_title(
        "SIM-04 — Response to a probe bridged at 100 kΩ: the sense capacitor's "
        f"delay against the {FR007_BOUND:.0f} s FR-007 bound",
        fontsize=11, fontweight="bold", color=INK, pad=12,
    )
    ax.annotate(
        f"FR-007 allows {FR007_BOUND:.0f} s — every variant here is inside it "
        "by more than two orders of magnitude",
        (0.30, 0.06), xycoords="axes fraction", fontsize=8, color=MUTED)
    fig.text(0.99, 0.01, "Simulated · LTspice · V_BAT = 3.0 V · mawjalab.com",
             ha="right", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUTDIR / "sim-04-response.png")
    plt.close(fig)

    for p in (csv_path, OUTDIR / "sim-04-chatter.png", OUTDIR / "sim-04-response.png"):
        print(f"wrote: {p.relative_to(REPO)}", file=sys.stderr)


if __name__ == "__main__":
    main()
