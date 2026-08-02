#!/usr/bin/env python3
"""SIM-05 post-processing: parse the LTspice ASCII .raw of the alarm-stage run,
extract off-state leakage, response time and alarm current per supply corner,
export the result table (CSV) and the two evidence plots.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-05-alarm-stage.raw   stepped .tran, ASCII
  hardware/simulation/sim-05-alarm-stage.log   step order (.step vbat=.. bf=..)

Outputs:
  hardware/simulation/results/sim-05-results.csv
  hardware/simulation/results/sim-05-response.png
  hardware/simulation/results/sim-05-alarm-current.png
  summary table (Markdown) on stdout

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
BASE = "sim-05-alarm-stage"

# Stimulus timing, mirrored from the PWL source in the .asc
T_TRIGGER = 0.100  # dry -> 100 k (marginal trigger)
T_WET = 0.300  # 100 k -> 300 R (maximum wet)
T_RELEASE = 0.500  # 300 R -> dry
T_END = 0.700

NFR003 = 30e-3  # total battery current during alarm, at 3.3 V
FR007 = 1.0  # alarm starts <= 1 s after the probe is bridged
D006_DRIVER = 1e-6  # driver off-leakage allocation
V_WORST_CURRENT = 3.3  # worst case for alarm current
V_WORST_DRIVE = 2.0  # worst case for drive and saturation

SURFACE = "#FAFAF7"
INK = "#22262B"
MUTED = "#6E767E"
GRID = "#E5E3DE"
COPPER = "#B85C1F"
NEUTRAL = "#565D64"
LIGHT = "#9AA1A8"
PALE = "#C9CDD1"


def parse_raw(path):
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
    order = []
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\.step vbat=(\S+)\s+bf=(\S+)", line.strip(), re.IGNORECASE)
        if m:
            order.append((float(m.group(1)), float(m.group(2))))
    return order


def analyse(seq, col):
    t = [p[0] for p in seq]
    i_bat = [-p[col["i(v1)"]] for p in seq]
    i_buzz = [p[col["i(rbuzz)"]] for p in seq]
    v_buzz = [p[col["v(buzz)"]] for p in seq]
    v_rail = [p[col["v(rail)"]] for p in seq]
    v_out = [p[col["v(out)"]] for p in seq]

    def at(time):
        return min(range(len(t)), key=lambda k: abs(t[k] - time))

    def mean(key, t0, t1):
        vals = [key[i] for i in range(len(t)) if t0 <= t[i] <= t1]
        return sum(vals) / len(vals) if vals else float("nan")

    # settled values, sampled in the last quarter of each phase
    off = dict(
        i_bat=mean(i_bat, T_TRIGGER - 0.03, T_TRIGGER),
        i_buzz=mean(i_buzz, T_TRIGGER - 0.03, T_TRIGGER),
        v_out=mean(v_out, T_TRIGGER - 0.03, T_TRIGGER),
    )
    marginal = dict(
        i_bat=mean(i_bat, T_WET - 0.05, T_WET),
        i_buzz=mean(i_buzz, T_WET - 0.05, T_WET),
        v_ce=mean(v_buzz, T_WET - 0.05, T_WET),
        v_across=mean(v_rail, T_WET - 0.05, T_WET) - mean(v_buzz, T_WET - 0.05, T_WET),
    )
    wet = dict(
        i_bat=mean(i_bat, T_RELEASE - 0.05, T_RELEASE),
        i_buzz=mean(i_buzz, T_RELEASE - 0.05, T_RELEASE),
        v_ce=mean(v_buzz, T_RELEASE - 0.05, T_RELEASE),
        v_across=mean(v_rail, T_RELEASE - 0.05, T_RELEASE)
        - mean(v_buzz, T_RELEASE - 0.05, T_RELEASE),
    )

    # response: buzzer current reaching half of its settled value after the step
    half = off["i_buzz"] + 0.5 * (marginal["i_buzz"] - off["i_buzz"])
    t_resp = float("nan")
    for i in range(at(T_TRIGGER), at(T_WET)):
        if i_buzz[i] >= half:
            t_resp = t[i] - T_TRIGGER
            break
    # release: buzzer current falling back through the same level
    t_rel = float("nan")
    for i in range(at(T_RELEASE), len(t)):
        if i_buzz[i] <= half:
            t_rel = t[i] - T_RELEASE
            break

    return dict(off=off, marginal=marginal, wet=wet, t_response=t_resp,
                t_release=t_rel, t=t, i_buzz=i_buzz, i_bat=i_bat)


def main():
    names, points = parse_raw(SIMDIR / f"{BASE}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    runs = split_runs(points)
    order = step_order(SIMDIR / f"{BASE}.log")
    assert len(order) == len(runs), f"{len(order)} steps but {len(runs)} runs"

    res = {k: analyse(seq, col) for k, seq in zip(order, runs)}
    vbats = sorted({v for v, _ in order})
    bfs = sorted({b for _, b in order})

    OUTDIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTDIR / "sim-05-results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(
            "vbat_V bf i_standby_A i_leak_off_A v_out_off_V t_response_s "
            "t_release_s i_bat_100k_A i_buzz_100k_A v_ce_100k_V v_buzz_100k_V "
            "i_bat_300R_A i_buzz_300R_A v_ce_300R_V v_buzz_300R_V".split()
        )
        for v in vbats:
            for b in bfs:
                r = res[(v, b)]
                w.writerow(
                    [f"{v:g}", f"{b:g}",
                     f"{r['off']['i_bat']:.6g}", f"{r['off']['i_buzz']:.6g}",
                     f"{r['off']['v_out']:.6g}",
                     f"{r['t_response']:.6g}", f"{r['t_release']:.6g}",
                     f"{r['marginal']['i_bat']:.6g}", f"{r['marginal']['i_buzz']:.6g}",
                     f"{r['marginal']['v_ce']:.6g}", f"{r['marginal']['v_across']:.6g}",
                     f"{r['wet']['i_bat']:.6g}", f"{r['wet']['i_buzz']:.6g}",
                     f"{r['wet']['v_ce']:.6g}", f"{r['wet']['v_across']:.6g}"]
                )

    print("| V_BAT | β | Off: I_bat / buzzer leak | Response | Alarm @100 kΩ: "
          "I_bat / V across buzzer | Alarm @300 Ω: I_bat / V across buzzer | "
          "Darlington V_CE |")
    print("| ----- | - | ------------------------ | -------- | "
          "------------------------------------ | "
          "------------------------------------ | --------------- |")
    for v in vbats:
        for b in bfs:
            r = res[(v, b)]
            print(
                f"| {v:.1f} V | {b:.0f} "
                f"| {r['off']['i_bat'] * 1e6:.1f} µA / {r['off']['i_buzz'] * 1e9:.2f} nA "
                f"| {r['t_response'] * 1e3:.1f} ms "
                f"| {r['marginal']['i_bat'] * 1e3:.2f} mA / "
                f"{r['marginal']['v_across']:.2f} V "
                f"| {r['wet']['i_bat'] * 1e3:.2f} mA / {r['wet']['v_across']:.2f} V "
                f"| {r['wet']['v_ce']:.2f} V |"
            )

    worst = max(r["wet"]["i_bat"] for r in res.values())
    print(f"\nWorst alarm current across all runs: {worst * 1e3:.2f} mA "
          f"against the NFR-003 limit of {NFR003 * 1e3:.0f} mA "
          f"({worst / NFR003 * 100:.0f} %)")
    slowest = max(r["t_response"] for r in res.values())
    print(f"Slowest response: {slowest * 1e3:.1f} ms against the FR-007 bound of "
          f"{FR007:.0f} s ({slowest / FR007 * 100:.2f} %)")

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

    # Figure 1 - response to the probe being bridged
    fig, ax = plt.subplots(figsize=(9.6, 4.8), dpi=200)
    bf_show = min(bfs)
    for v, color, lw in zip(vbats, (LIGHT, NEUTRAL, COPPER), (1.8, 1.8, 2.2)):
        r = res[(v, bf_show)]
        win = [((tt - T_TRIGGER) * 1e3, ii * 1e3) for tt, ii in zip(r["t"], r["i_buzz"])
               if T_TRIGGER - 0.002 <= tt <= T_TRIGGER + 0.02]
        ax.plot([p[0] for p in win], [p[1] for p in win], color=color, linewidth=lw,
                solid_capstyle="round",
                label=f"V_BAT = {v:.1f} V  →  {r['t_response'] * 1e3:.1f} ms")
    ax.set_xlabel("time after the probe is bridged at 100 kΩ (ms)", fontsize=10)
    ax.set_ylabel("buzzer current (mA)", fontsize=10)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(loc="lower right", frameon=False, fontsize=9, labelcolor=INK,
              handlelength=1.8, title="response time", title_fontsize=9)
    ax.set_title(
        f"SIM-05 — Alarm assertion at the marginal trigger point (β = {bf_show:.0f}, "
        "the pessimistic case)",
        fontsize=11, fontweight="bold", color=INK, pad=12,
    )
    ax.annotate(f"FR-007 allows {FR007:.0f} s", (0.02, 0.92),
                xycoords="axes fraction", fontsize=8, color=MUTED)
    fig.text(0.99, 0.01, "Simulated · LTspice · mawjalab.com", ha="right",
             fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUTDIR / "sim-05-response.png")
    plt.close(fig)

    # Figure 2 - alarm current against NFR-003, and what the buzzer actually gets
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.6), dpi=200)
    width = 0.35
    xs = range(len(vbats))
    for ax, key, ylabel, scale, limit in (
        (axes[0], "i_bat", "total battery current in alarm (mA)", 1e3, NFR003 * 1e3),
        (axes[1], "v_across", "voltage across the buzzer (V)", 1.0, None),
    ):
        for j, b in enumerate(bfs):
            vals = [res[(v, b)]["wet"][key] * scale for v in vbats]
            ax.bar([x + (j - 0.5) * width for x in xs], vals, width=width * 0.9,
                   color=COPPER if b == min(bfs) else NEUTRAL,
                   label=f"β = {b:.0f}")
            for x, val in zip(xs, vals):
                ax.annotate(f"{val:.1f}", (x + (j - 0.5) * width, val),
                            textcoords="offset points", xytext=(0, 3), ha="center",
                            fontsize=8, color=INK)
        if limit:
            ax.axhline(limit, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.0)
            ax.annotate(f"NFR-003 limit {limit:.0f} mA", (0.02, limit),
                        xycoords=("axes fraction", "data"),
                        textcoords="offset points", xytext=(0, 4), fontsize=7.5,
                        color=MUTED)
            ax.set_ylim(0, limit * 1.25)
        ax.set_xticks(list(xs))
        ax.set_xticklabels([f"{v:.1f} V" for v in vbats])
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontproperties(mono)
            lab.set_fontsize(9)
        ax.set_ylabel(ylabel, fontsize=9.5)
        ax.set_xlabel("battery voltage", fontsize=9.5)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.legend(loc="upper left", frameon=False, fontsize=8.5, labelcolor=INK,
                  handlelength=1.2)
    fig.suptitle(
        "SIM-05 — Alarm state at maximum wet (probe 300 Ω): current drawn and "
        "drive delivered to the buzzer",
        fontsize=11.5, fontweight="bold", color=INK,
    )
    fig.text(0.99, 0.01, "Simulated · LTspice · buzzer modelled as 130 Ω (MA-002) "
             "· mawjalab.com", ha="right", fontsize=7.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(OUTDIR / "sim-05-alarm-current.png")
    plt.close(fig)

    for p in (csv_path, OUTDIR / "sim-05-response.png",
              OUTDIR / "sim-05-alarm-current.png"):
        print(f"wrote: {p.relative_to(REPO)}", file=sys.stderr)


if __name__ == "__main__":
    main()
