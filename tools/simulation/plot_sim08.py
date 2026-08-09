#!/usr/bin/env python3
"""SIM-08 post-processing: parse the eight LTspice ASCII .raw files of the
high-side driver study, export the result tables (CSV) and the evidence plots
to hardware/simulation/results/.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-08a-highside-pnp.raw       56 runs  V_BAT x Rb3
  hardware/simulation/sim-08b-highside-corners.raw  252 runs  V_BAT x temp x CASE
  hardware/simulation/sim-08c-reb-sizing.raw         72 runs  V_BAT x Reb x CASE
  hardware/simulation/sim-08d-rb3-reb-space.raw      96 runs  V_BAT x Reb x Rb3
  hardware/simulation/sim-08e-verification.raw      360 runs  V_BAT x temp x CASE
  hardware/simulation/sim-08f-response.raw          144 runs  V_BAT x temp x CASE (step)
  hardware/simulation/sim-08g-rb3-2k2.raw           360 runs  SIM-08e at Rb3 = 2.2k
  hardware/simulation/sim-08h-response-2k2.raw      144 runs  SIM-08f at Rb3 = 2.2k
  the matching .log files (step coordinates)
  hardware/simulation/results/sim-07-driver.csv      the low-side baseline

Outputs:
  results/sim-08-{drive,corners,reb,space,verify,response}.csv
  results/sim-08-{verify,response}-2k2.csv
  results/sim-08-{recovery,space,verify,response,rb3}.png
  summary tables (Markdown) on stdout

SIM-08 asks whether moving the buzzer switch from the low side (Darlington
collector) to the high side (PNP emitter follower on the rail) recovers the
~0.74 V the Darlington floor costs -- the drop that the AI-3035 screen showed
to be the real constraint on NFR-001's lower corner, not the buzzer. SIM-08f
then re-checks FR-007 on the surviving topology with the SIM-05 stimulus.

Step coordinates are read from the solver .log, which records all three nested
.step levels for these runs. The tag sources carried in the schematics
(V(ncase), V(ntemp)) cross-check that reading wherever they exist, so a netlist
that does not match its .asc still shows up.

Plot styling follows the MawjaLab document style (light surface): neutrals plus
the single copper accent; IBM Plex fonts.
"""

import csv
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

REPO = Path(__file__).resolve().parents[2]
SIMDIR = REPO / "hardware" / "simulation"
OUTDIR = SIMDIR / "results"

# Budgets under test (docs/01-requirements, docs/03-hardware/simulation-plan.md)
NFR002 = 250e-6          # standby current limit
NFR003 = 30e-3           # total battery current during alarm
D006_TOTAL = 200e-6      # planned standby total
AI3035_VMIN = 2.00       # AI-3035-TWT-3V-R minimum operating voltage (datasheet)
BZ06_MARGIN = 0.20       # buzzer-spec headroom margin (Planned, docs/03-hardware/buzzer-selection-spec.md)
CAPACITY_MAH = 2200      # A-003 usable AA capacity

# Directed tolerance cases, extended by TC 5 for this topology (see sim-08b .asc)
TC_OF = {1: 0, 2: 0, 3: 1, 4: 1, 5: 2, 6: 2, 7: 3, 8: 3, 9: 4, 10: 4, 11: 5, 12: 5}
BF_OF = {c: (40 if c % 2 else 300) for c in range(1, 13)}

# Ramp stimulus (SIM-08a..08e): Vlogr PWL(0 7 1 5 2 7) -> log10(R_probe) linear in time.
T_DRY, T_WET = 0.10, 1.00
# Step stimulus (SIM-08f): the SIM-05 schedule, unchanged, so the response
# times are comparable with SIM-05 rather than merely similar.
T_TRIGGER, T_WET_STEP, T_RELEASE = 0.10, 0.30, 0.50
FR007 = 1.0      # assertion bound (s)
FR004 = 5.0      # release bound (s); covers drying physics, not only the circuit

SURFACE = "#FAFAF7"
INK = "#22262B"
MUTED = "#6E767E"
GRID = "#E5E3DE"
COPPER = "#B85C1F"
NEUTRAL = "#565D64"
LIGHT = "#9AA1A8"
PALE = "#C9CDD1"


# --------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------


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


def read_steps(log_path):
    """Step coordinates per run, read from the solver log ('.step a=1 b=2')."""
    steps = []
    for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.startswith(".step "):
            continue
        d = {}
        for key, val in re.findall(r"(\w+)=(-?[\d.eE+-]+)", line):
            d[key.lower()] = float(val)
        steps.append(d)
    return steps


def at_time(seq, t):
    return min(seq, key=lambda p: abs(p[0] - t))


def load(base, n_expected):
    """Common loader: one row per run, dry-state and wet-state figures."""
    names, points = parse_raw(SIMDIR / f"{base}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    steps = read_steps(SIMDIR / f"{base}.log")
    runs = split_runs(points)
    assert len(runs) == len(steps) == n_expected, (
        f"{base}: {len(runs)} runs / {len(steps)} steps, expected {n_expected}"
    )
    rows = []
    for seq, st in zip(runs, steps):
        dry, wet, mid = at_time(seq, T_DRY), at_time(seq, T_WET), at_time(seq, 0.5)
        # The supply is read from the data, never from the log, so a run always
        # identifies its own corner.
        vbat = round(dry[col["v(vbat)"]], 2)
        assert abs(vbat - st["vbat"]) < 0.02, f"{base}: V_BAT {vbat} != log {st['vbat']}"
        row = dict(
            vbat=round(vbat, 1),
            rail_dry=dry[col["v(rail)"]],
            rail_wet=wet[col["v(rail)"]],
            vbuzz=wet[col["v(buzz)"]],
            ibuzz=abs(wet[col["i(rbuzz)"]]),
            drop=wet[col["v(rail)"]] - wet[col["v(buzz)"]],
            ibase=abs(wet[col["i(rb3)"]]),
            ialarm=-wet[col["i(v1)"]],
            leak=abs(dry[col["i(rbuzz)"]]),
            standby=-dry[col["i(v1)"]],
            vout_dry=dry[col["v(out)"]],
            veb_dry=dry[col["v(rail)"]] - dry[col["v(pbase)"]],
        )
        # Tag sources carry CASE and temperature into the data. Where the same
        # coordinate is also a .step level, the log cross-checks the tag; where
        # CASE is a fixed .param (SIM-08d) the tag is the only record of it, which
        # is why the tag source exists.
        if "v(ncase)" in col:
            case = round(mid[col["v(ncase)"]])
            if "case" in st:
                assert case == int(st["case"]), f"{base}: CASE tag {case} != log {st['case']}"
            row.update(case=case, tc=TC_OF[case], bf=BF_OF[case])
        if "temp" in st:
            temp = round(mid[col["v(ntemp)"]])
            assert abs(temp - st["temp"]) < 0.5, f"{base}: temp tag != log"
            row.update(temp=temp)
        else:
            row.update(temp=5)
        for key in ("rbase", "rebv", "rb3v"):
            if key in st:
                row[key] = st[key]
        rows.append(row)
    return rows


# --------------------------------------------------------------------------
# CSV export
# --------------------------------------------------------------------------


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{r[k]:.6g}" if isinstance(r.get(k), float) else r.get(k))
                        for k in fields})


def load_response(base, n_expected):
    """SIM-08f: step response. Same stimulus and the same half-step definition
    plot_sim05.py uses, so the numbers are comparable with SIM-05 rather than
    merely similar."""
    names, points = parse_raw(SIMDIR / f"{base}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    steps = read_steps(SIMDIR / f"{base}.log")
    runs = split_runs(points)
    assert len(runs) == len(steps) == n_expected, (
        f"{base}: {len(runs)} runs / {len(steps)} steps, expected {n_expected}"
    )
    rows = []
    for seq, st in zip(runs, steps):
        t = [p[0] for p in seq]
        i_buzz = [abs(p[col["i(rbuzz)"]]) for p in seq]

        def idx(x):
            return min(range(len(t)), key=lambda k: abs(t[k] - x))

        def mean(t0, t1):
            v = [i_buzz[i] for i in range(len(t)) if t0 <= t[i] <= t1]
            return sum(v) / len(v) if v else float("nan")

        off = mean(T_TRIGGER - 0.03, T_TRIGGER)
        marginal = mean(T_WET_STEP - 0.05, T_WET_STEP)
        wet = mean(T_RELEASE - 0.05, T_RELEASE)
        half = off + 0.5 * (marginal - off)
        t_resp = next((t[i] - T_TRIGGER for i in range(idx(T_TRIGGER), idx(T_WET_STEP))
                       if i_buzz[i] >= half), float("nan"))
        t_rel = next((t[i] - T_RELEASE for i in range(idx(T_RELEASE), len(t))
                      if i_buzz[i] <= half), float("nan"))
        assert t_resp == t_resp, f"{base}: alarm never asserted in one run"
        case = round(seq[idx(0.2)][col["v(ncase)"]])
        assert case == int(st["case"]), f"{base}: CASE tag {case} != log {st['case']}"
        temp = round(seq[idx(0.2)][col["v(ntemp)"]])
        rows.append(dict(vbat=round(st["vbat"], 1), temp=temp, case=case,
                         tc=TC_OF[case], bf=BF_OF[case],
                         t_response=t_resp, t_release=t_rel,
                         i_off=off, i_marginal=marginal, i_wet=wet,
                         t=t, i_buzz=i_buzz))
    return rows


def plot_response(resp):
    """FR-007 on the high-side topology, against the low-side baseline."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)

    ax = axes[0]
    for v, color, ls in ((3.3, NEUTRAL, "-"), (2.5, COPPER, "-"), (2.0, LIGHT, "--")):
        run = max((r for r in resp if r["vbat"] == v), key=lambda r: r["t_response"])
        ms = [(x - T_TRIGGER) * 1e3 for x in run["t"]]
        ax.plot(ms, [i * 1e3 for i in run["i_buzz"]], color=color, ls=ls,
                lw=2.0 if v == 2.5 else 1.5,
                label=f"V_BAT = {v:.1f} V  →  {run['t_response']*1e3:.2f} ms")
    ax.set_xlim(-2, 30)
    ax.set_xlabel("time after the probes are bridged  (ms)")
    ax.set_ylabel("buzzer current  (mA)")
    ax.set_title("Step response at the marginal trigger (100 kΩ), worst corner per supply",
                 fontsize=10.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, title="response time", title_fontsize=9)

    ax = axes[1]
    supplies = sorted({r["vbat"] for r in resp})
    worst_r = [max(r["t_response"] for r in resp if r["vbat"] == v) * 1e3 for v in supplies]
    worst_l = [max(r["t_release"] for r in resp if r["vbat"] == v) * 1e3 for v in supplies]
    ax.plot(supplies, worst_r, color=COPPER, lw=2.0, marker="o", ms=4,
            label="assertion (FR-007, bound 1000 ms)")
    ax.plot(supplies, worst_l, color=NEUTRAL, lw=2.0, marker="s", ms=4,
            label="release (FR-004 circuit side, bound 5000 ms)")
    ax.axhline(5.1, color=INK, lw=1.0, ls=":")
    ax.text(0.02, 5.3, "SIM-05 low-side baseline: 5.1 ms",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.set_ylim(0, max(worst_l) * 1.25)
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("worst time over 36 corners  (ms)")
    ax.set_title("Both bounds cleared by more than two orders of magnitude",
                 fontsize=10.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="center right")

    fig.suptitle("SIM-08f — FR-007 response on the high-side driver (SIM-05 stimulus, unchanged)",
                 fontsize=12.5, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "144 runs · 4 supplies × 3 temperatures × 6 TC × 2 β · buzzer 690 Ω")
    fig.savefig(OUTDIR / "sim-08-response.png")
    plt.close(fig)


def plot_rb3(v1k, v2k2, r1k, r2k2):
    """Open point 7: is Rb3 = 1 kOhm or 2.2 kOhm the value to freeze at G3?"""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)
    supplies = sorted({r["vbat"] for r in v1k})
    thr = AI3035_VMIN + BZ06_MARGIN

    def worst(rows, key):
        return [min(r[key] for r in rows if r["vbat"] == v) for v in supplies]

    def peak(rows, key):
        return [max(r[key] for r in rows if r["vbat"] == v) for v in supplies]

    ax = axes[0]
    ax.plot(supplies, worst(v1k, "vbuzz"), color=NEUTRAL, lw=1.6, marker="s", ms=3.5,
            label="Rb3 = 1 kΩ")
    ax.plot(supplies, worst(v2k2, "vbuzz"), color=COPPER, lw=2.2, marker="o", ms=4,
            label="Rb3 = 2.2 kΩ")
    ax.axhline(thr, color=INK, lw=1.1, ls="--")
    ax.text(0.02, thr + 0.02, "AI-3035 minimum + BZ-06 margin = 2.20 V",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    corner = next((v for v in supplies
                   if min(r["vbuzz"] for r in v2k2 if r["vbat"] == v) >= thr), None)
    if corner:
        ax.axvline(corner, color=COPPER, lw=1.0, ls="-.")
        ax.annotate(f"same corner: {corner:.1f} V", xy=(corner, thr),
                    xytext=(corner + 0.08, thr - 0.55), fontsize=9, color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("worst-corner voltage across the buzzer  (V)")
    ax.set_title("Identical where it matters; 2.2 kΩ gives up only 11…26 mV above the corner",
                 fontsize=10, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")

    ax = axes[1]
    a1, a2 = peak(v1k, "ialarm"), peak(v2k2, "ialarm")
    ax.plot(supplies, [i * 1e3 for i in a1], color=NEUTRAL, lw=1.6, marker="s", ms=3.5,
            label="Rb3 = 1 kΩ")
    ax.plot(supplies, [i * 1e3 for i in a2], color=COPPER, lw=2.2, marker="o", ms=4,
            label="Rb3 = 2.2 kΩ")
    for v, x1, x2 in zip(supplies, a1, a2):
        if abs(v - 3.3) < 0.01:
            ax.annotate(f"−{(x1-x2)/x1*100:.0f} %  →  {CAPACITY_MAH/(x2*1e3)/24:.1f} d stuck-wet",
                        xy=(v, x2 * 1e3), xytext=(v - 0.62, x2 * 1e3 - 1.1),
                        fontsize=9, color=INK,
                        arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("worst-corner alarm current  (mA)")
    ax.set_title("What 2.2 kΩ buys: 13…15 % less alarm current",
                 fontsize=10.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")

    fig.suptitle("SIM-08g/h — open point 7: which Rb3 to freeze at G3",
                 fontsize=13, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "2 × 360 runs · full bracket · FR-007 identical at 5.75 ms (2 × 144 runs)")
    fig.savefig(OUTDIR / "sim-08-rb3.png")
    plt.close(fig)


def read_sim07_lowside():
    """The low-side Darlington baseline, from the committed SIM-07c table."""
    path = OUTDIR / "sim-07-driver.csv"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as fh:
        return [{k: float(v) for k, v in r.items()}
                for r in csv.DictReader(fh) if abs(float(r["rbz"]) - 1000) < 1]


# --------------------------------------------------------------------------
# plots
# --------------------------------------------------------------------------


def style():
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
    return font_manager.FontProperties(family=["IBM Plex Mono", "IBM Plex Sans"])


def footer(fig, note):
    fig.text(0.99, 0.01, f"Simulated · LTspice · {note} · mawjalab.com",
             ha="right", va="bottom", color=LIGHT, fontsize=7.5)


def plot_recovery(drive, lowside):
    """What the high-side switch recovers, and what Rb3 costs for it."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)
    rb3s = sorted({r["rbase"] for r in drive})
    colors = {2200: NEUTRAL, 4700: COPPER, 10000: LIGHT, 22000: PALE}

    ax = axes[0]
    for rb3 in rb3s:
        sel = sorted([r for r in drive if r["rbase"] == rb3], key=lambda r: r["vbat"])
        ax.plot([r["vbat"] for r in sel], [r["vbuzz"] for r in sel],
                color=colors[rb3], lw=2.0 if rb3 == 4700 else 1.4,
                marker="o" if rb3 == 4700 else None, ms=3.5,
                label=f"high side, Rb3 = {rb3/1e3:g} kΩ")
    if lowside:
        sel = sorted(lowside, key=lambda r: r["vbat"])
        ax.plot([r["vbat"] for r in sel], [r["vbuzz"] for r in sel],
                color=INK, lw=1.8, ls="--", label="low-side Darlington (SIM-07c)")
    ax.axhline(AI3035_VMIN, color=COPPER, lw=1.1, ls=":")
    ax.text(0.02, AI3035_VMIN * 1.01, "AI-3035 minimum operating voltage 2.0 V",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("voltage across the buzzer  (V)")
    ax.set_title("The switch, not the buzzer, was spending the battery",
                 fontsize=11, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")

    ax = axes[1]
    for rb3 in rb3s:
        sel = sorted([r for r in drive if r["rbase"] == rb3], key=lambda r: r["vbat"])
        ax.plot([r["vbat"] for r in sel], [r["ibase"] * 1e6 for r in sel],
                color=colors[rb3], lw=2.0 if rb3 == 4700 else 1.4,
                marker="o" if rb3 == 4700 else None, ms=3.5,
                label=f"Rb3 = {rb3/1e3:g} kΩ")
    ax.set_yscale("log")
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("PNP base drive during alarm  (µA)")
    ax.set_title("What that recovery is bought with", fontsize=11, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5)

    fig.suptitle("SIM-08a — high-side PNP switch versus the low-side Darlington",
                 fontsize=13, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "56 runs · β = 40, 5 °C · buzzer 1 kΩ (MA-002)")
    fig.savefig(OUTDIR / "sim-08-recovery.png")
    plt.close(fig)


def plot_space(space, reb):
    """Why sweeping Reb alone made the two requirements look incompatible."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)

    ax = axes[0]
    rb3s = sorted({r["rb3v"] for r in space})
    rebs = sorted({r["rebv"] for r in space})
    for i, rb3 in enumerate(rb3s):
        for j, rb in enumerate(rebs):
            grp = sorted([r for r in space if r["rb3v"] == rb3 and r["rebv"] == rb],
                         key=lambda r: r["vbat"])
            fa = grp[0]["leak"] > 1e-9
            usable = [r["vbat"] for r in grp if r["vbuzz"] >= AI3035_VMIN + BZ06_MARGIN]
            if fa:
                ax.scatter([j], [i], s=340, marker="X", c=COPPER, edgecolors="none")
            elif usable:
                ax.scatter([j], [i], s=340, marker="o", c=NEUTRAL, edgecolors="none")
                ax.text(j, i, f"{min(usable):.1f}", ha="center", va="center",
                        fontsize=8, color=SURFACE, fontweight="bold")
            else:
                ax.scatter([j], [i], s=340, marker="s", c=PALE, edgecolors="none")
    ax.set_xticks(range(len(rebs)), [f"{r/1e3:g}k" for r in rebs])
    ax.set_yticks(range(len(rb3s)), [f"{r/1e3:g}k" for r in rb3s])
    ax.set_xlabel("Reb  (base-emitter shunt)")
    ax.set_ylabel("Rb3  (base feed)")
    ax.set_title("cross = false alarm · square = never loud enough · "
                 "disc = usable, label = lower corner (V)",
                 fontsize=10, color=INK, loc="left")
    ax.grid(False)
    ax.set_xlim(-0.6, len(rebs) - 0.4)
    ax.set_ylim(len(rb3s) - 0.4, -0.6)

    ax = axes[1]
    for rb, color, lab in ((2.2e3, PALE, "Reb = 2.2 kΩ"), (4.7e3, COPPER, "Reb = 4.7 kΩ"),
                           (47e3, NEUTRAL, "Reb = 47 kΩ  (false-alarms at 2.0 V)")):
        sel = sorted([r for r in reb if abs(r["rebv"] - rb) < 1 and r["tc"] == 4],
                     key=lambda r: r["vbat"])
        if sel:
            ax.plot([r["vbat"] for r in sel], [r["vbuzz"] for r in sel],
                    color=color, lw=2.0 if rb == 4.7e3 else 1.5,
                    marker="o" if rb == 4.7e3 else None, ms=3.5, label=lab)
    ax.axhline(AI3035_VMIN, color=INK, lw=1.1, ls=":")
    ax.text(0.02, AI3035_VMIN * 1.01, "AI-3035 minimum 2.0 V",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("voltage across the buzzer  (V)")
    ax.set_title("Reb alone at Rb3 = 4.7 kΩ: every safe value kills the drive",
                 fontsize=10.5, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")

    fig.suptitle("SIM-08c/d — the false alarm and the drive are the same divider",
                 fontsize=13, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "96 + 72 runs · TC 5 / TC 4, β = 40, 5 °C · buzzer 690 Ω (AI-3035)")
    fig.savefig(OUTDIR / "sim-08-space.png")
    plt.close(fig)


def plot_verify(verify):
    """The corner bracket on the chosen combination: Rb3 = 1k, Reb = 4.7k."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)
    supplies = sorted({r["vbat"] for r in verify})

    ax = axes[0]
    worst = [min(r["vbuzz"] for r in verify if r["vbat"] == v) for v in supplies]
    best = [max(r["vbuzz"] for r in verify if r["vbat"] == v) for v in supplies]
    ax.fill_between(supplies, worst, best, color=PALE, alpha=0.55, lw=0)
    ax.plot(supplies, worst, color=COPPER, lw=2.2, marker="o", ms=4,
            label="worst corner (envelope over 36 corners per supply)")
    ax.axhline(AI3035_VMIN, color=INK, lw=1.1, ls=":")
    ax.axhline(AI3035_VMIN + BZ06_MARGIN, color=INK, lw=1.1, ls="--")
    ax.text(0.02, AI3035_VMIN + 0.01, "AI-3035 minimum 2.0 V",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.text(0.02, AI3035_VMIN + BZ06_MARGIN + 0.01, "+ BZ-06 margin 0.20 V",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    corner = next((v for v in supplies
                   if min(r["vbuzz"] for r in verify if r["vbat"] == v)
                   >= AI3035_VMIN + BZ06_MARGIN), None)
    if corner:
        ax.axvline(corner, color=COPPER, lw=1.0, ls="-.")
        ax.annotate(f"NFR-001 lower corner\n{corner:.1f} V", xy=(corner, AI3035_VMIN + BZ06_MARGIN),
                    xytext=(corner + 0.08, AI3035_VMIN - 0.32), fontsize=9, color=INK,
                    arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("voltage across the buzzer  (V)")
    ax.set_title("Where the corner lands, over the full bracket",
                 fontsize=11, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")

    ax = axes[1]
    sb = [max(r["standby"] for r in verify if r["vbat"] == v) * 1e6 for v in supplies]
    al = [max(r["ialarm"] for r in verify if r["vbat"] == v) * 1e3 for v in supplies]
    ax.plot(supplies, sb, color=NEUTRAL, lw=2.0, marker="s", ms=4, label="standby (µA)")
    ax.axhline(D006_TOTAL * 1e6, color=INK, lw=1.1, ls="--")
    ax.text(0.02, D006_TOTAL * 1e6 * 1.04, "D-006 planned standby total ≤ 200 µA",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.set_ylim(0, D006_TOTAL * 1e6 * 1.25)
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("worst standby current  (µA)")
    ax2 = ax.twinx()
    ax2.plot(supplies, al, color=COPPER, lw=2.0, marker="o", ms=4, label="alarm (mA)")
    ax2.set_ylabel("worst alarm current  (mA)", color=COPPER)
    ax2.set_ylim(0, NFR003 * 1e3 * 1.05)
    ax2.axhline(NFR003 * 1e3, color=COPPER, lw=1.1, ls="--")
    ax2.text(0.98, NFR003 * 1e3 * 0.955, "NFR-003 ≤ 30 mA", ha="right",
             transform=ax2.get_yaxis_transform(), fontsize=8.5, color=COPPER)
    ax2.grid(False)
    ax.set_title("Standby untouched; the alarm pays for the off-state defence",
                 fontsize=11, color=INK, loc="left")
    handles = ax.get_lines()[:1] + ax2.get_lines()[:1]
    ax.legend(handles, [h.get_label() for h in handles],
              frameon=False, fontsize=8.5, loc="center left")

    fig.suptitle("SIM-08e — verification of Rb3 = 1 kΩ / Reb = 4.7 kΩ over supply × temperature × tolerance",
                 fontsize=12.5, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "360 runs · 10 supplies × 3 temperatures × 6 TC × 2 β · buzzer 690 Ω")
    fig.savefig(OUTDIR / "sim-08-verify.png")
    plt.close(fig)


# --------------------------------------------------------------------------


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    drive = load("sim-08a-highside-pnp", 56)
    corners = load("sim-08b-highside-corners", 252)
    reb = load("sim-08c-reb-sizing", 72)
    space = load("sim-08d-rb3-reb-space", 96)
    verify = load("sim-08e-verification", 360)
    resp = load_response("sim-08f-response", 144)
    verify2 = load("sim-08g-rb3-2k2", 360)
    resp2 = load_response("sim-08h-response-2k2", 144)

    common = ["vbat", "rail_dry", "rail_wet", "vbuzz", "ibuzz", "drop", "ibase",
              "ialarm", "leak", "standby", "vout_dry", "veb_dry"]
    write_csv(OUTDIR / "sim-08-drive.csv", drive, ["rbase"] + common)
    write_csv(OUTDIR / "sim-08-corners.csv", corners, ["temp", "case", "tc", "bf"] + common)
    write_csv(OUTDIR / "sim-08-reb.csv", reb, ["rebv", "case", "tc", "bf"] + common)
    write_csv(OUTDIR / "sim-08-space.csv", space, ["rb3v", "rebv"] + common)
    write_csv(OUTDIR / "sim-08-verify.csv", verify, ["temp", "case", "tc", "bf"] + common)
    resp_fields = ["vbat", "temp", "case", "tc", "bf", "t_response", "t_release",
                   "i_off", "i_marginal", "i_wet"]
    write_csv(OUTDIR / "sim-08-response.csv", resp, resp_fields)
    write_csv(OUTDIR / "sim-08-verify-2k2.csv", verify2,
              ["temp", "case", "tc", "bf"] + common)
    write_csv(OUTDIR / "sim-08-response-2k2.csv", resp2, resp_fields)

    plot_recovery(drive, read_sim07_lowside())
    plot_space(space, reb)
    plot_verify(verify)
    plot_response(resp)
    plot_rb3(verify, verify2, resp, resp2)

    # ---- stdout summary ---------------------------------------------------
    low = {r["vbat"]: r for r in read_sim07_lowside()}
    print("## SIM-08a — what the high side recovers (β = 40, 5 °C, buzzer 1 kΩ)\n")
    print("| V_BAT | low-side Darlington | high-side PNP (Rb3 = 4.7 k) | recovered | PNP drop |")
    print("| ----- | ------------------: | --------------------------: | --------: | -------: |")
    for v in (2.0, 2.4, 3.0, 3.3):
        hi = next(r for r in drive if r["rbase"] == 4700 and abs(r["vbat"] - v) < 0.01)
        lo = low.get(v)
        base = f"{lo['vbuzz']:.3f} V" if lo else "—"
        gain = f"+{hi['vbuzz'] - lo['vbuzz']:.3f} V" if lo else "—"
        print(f"| {v:.1f} V | {base} | {hi['vbuzz']:.3f} V | {gain} | {hi['drop']*1e3:.0f} mV |")

    print("\n## SIM-08b — corner bracket at Rb3 = 4.7 k / Reb = 47 k (the first attempt)\n")
    print("| V_BAT | worst dry buzzer current | worst standby | verdict |")
    print("| ----- | -----------------------: | ------------: | ------- |")
    for v in sorted({r["vbat"] for r in corners}):
        sel = [r for r in corners if r["vbat"] == v]
        lk = max(r["leak"] for r in sel)
        sb = max(r["standby"] for r in sel)
        ok = lk < 1e-9 and sb <= D006_TOTAL
        print(f"| {v:.1f} V | {lk*1e6:.2f} µA | {sb*1e6:.1f} µA | "
              f"{'pass' if ok else '**false alarm**'} |")

    print("\n## SIM-08d — Rb3 × Reb design space (TC 5, β = 40, 5 °C, buzzer 690 Ω)\n")
    rb3s, rebs = sorted({r["rb3v"] for r in space}), sorted({r["rebv"] for r in space})
    print("| Rb3 \\ Reb | " + " | ".join(f"{r/1e3:g} kΩ" for r in rebs) + " |")
    print("| --------- | " + " | ".join("---:" for _ in rebs) + " |")
    for rb3 in rb3s:
        cells = []
        for rb in rebs:
            grp = sorted([r for r in space if r["rb3v"] == rb3 and r["rebv"] == rb],
                         key=lambda r: r["vbat"])
            if grp[0]["leak"] > 1e-9:
                cells.append("false alarm")
            else:
                usable = [r["vbat"] for r in grp if r["vbuzz"] >= AI3035_VMIN + BZ06_MARGIN]
                cells.append(f"{min(usable):.1f} V" if usable else "never loud")
        print(f"| {rb3/1e3:g} kΩ | " + " | ".join(cells) + " |")

    print("\n## SIM-08e — verification of Rb3 = 1 kΩ / Reb = 4.7 kΩ (360 runs)\n")
    print("| V_BAT | worst V_buzzer | dry buzzer current | worst standby | "
          "worst alarm | of NFR-003 | stuck-wet |")
    print("| ----- | -------------: | -----------------: | ------------: | "
          "----------: | ---------: | --------: |")
    for v in sorted({r["vbat"] for r in verify}):
        sel = [r for r in verify if r["vbat"] == v]
        ia = max(r["ialarm"] for r in sel)
        print(f"| {v:.1f} V | {min(r['vbuzz'] for r in sel):.3f} V | "
              f"{max(r['leak'] for r in sel)*1e6:.2f} µA | "
              f"{max(r['standby'] for r in sel)*1e6:.1f} µA | {ia*1e3:.2f} mA | "
              f"{ia/NFR003*100:.0f} % | {CAPACITY_MAH/(ia*1e3)/24:.1f} d |")

    worst_drop = max(r["drop"] for r in verify)
    any_fa = any(r["leak"] > 1e-9 for r in verify)
    corner_margin = next((v for v in sorted({r["vbat"] for r in verify})
                          if min(r["vbuzz"] for r in verify if r["vbat"] == v)
                          >= AI3035_VMIN + BZ06_MARGIN), None)
    corner_bare = next((v for v in sorted({r["vbat"] for r in verify})
                        if min(r["vbuzz"] for r in verify if r["vbat"] == v) >= AI3035_VMIN), None)
    print(f"\n- worst PNP saturation drop over all 360 runs: **{worst_drop*1e3:.0f} mV** "
          f"(low-side Darlington floor: 740 mV, SIM-07c)")
    print(f"- dry-state buzzer current anywhere: **{'YES' if any_fa else 'none'}**")
    print(f"- worst standby anywhere: **{max(r['standby'] for r in verify)*1e6:.2f} µA** "
          f"(D-006 planned 200 µA, NFR-002 250 µA)")
    print(f"- lowest supply meeting V_min + BZ-06 margin: **{corner_margin} V**; "
          f"bare V_min: **{corner_bare} V**")

    print("\n## SIM-08f — FR-007 response (SIM-05 stimulus, 144 runs)\n")
    print("| V_BAT | worst assertion | worst corner | worst release | of FR-007 |")
    print("| ----- | --------------: | ------------ | ------------: | --------: |")
    for v in sorted({r["vbat"] for r in resp}):
        sel = [r for r in resp if r["vbat"] == v]
        w = max(sel, key=lambda r: r["t_response"])
        print(f"| {v:.1f} V | {w['t_response']*1e3:.2f} ms | TC {w['tc']}, {w['temp']} °C, "
              f"β = {w['bf']} | {max(r['t_release'] for r in sel)*1e3:.2f} ms | "
              f"{w['t_response']/FR007*100:.2f} % |")
    wr = max(resp, key=lambda r: r["t_response"])
    print(f"\n- worst assertion anywhere: **{wr['t_response']*1e3:.2f} ms** "
          f"({wr['t_response']/FR007*100:.2f} % of the FR-007 bound), at "
          f"V_BAT = {wr['vbat']} V, TC {wr['tc']}, {wr['temp']} °C, β = {wr['bf']}")
    print(f"- worst release anywhere: **{max(r['t_release'] for r in resp)*1e3:.2f} ms** "
          f"({max(r['t_release'] for r in resp)/FR004*100:.2f} % of the FR-004 bound)")
    print("- low-side baseline (SIM-05 / SIM-06): 5.1 ms / 5.7 ms assertion, 9.4 ms release")

    print("\n## SIM-08g/h — open point 7: Rb3 = 1 kΩ against 2.2 kΩ, same bracket\n")
    thr = AI3035_VMIN + BZ06_MARGIN
    sup = sorted({r["vbat"] for r in verify})

    def corner(rows, t):
        return next((v for v in sup if min(r["vbuzz"] for r in rows if r["vbat"] == v) >= t), None)

    print("| Criterion | Rb3 = 1 kΩ | Rb3 = 2.2 kΩ |")
    print("| --------- | ---------: | -----------: |")
    print(f"| Lower corner (V_min + BZ-06 margin) | {corner(verify, thr)} V | {corner(verify2, thr)} V |")
    print(f"| Lower corner (bare V_min) | {corner(verify, AI3035_VMIN)} V | {corner(verify2, AI3035_VMIN)} V |")
    print(f"| False alarms, of 360 runs | {sum(1 for r in verify if r['leak'] > 1e-9)} | "
          f"{sum(1 for r in verify2 if r['leak'] > 1e-9)} |")
    print(f"| Worst standby | {max(r['standby'] for r in verify)*1e6:.2f} µA | "
          f"{max(r['standby'] for r in verify2)*1e6:.2f} µA |")
    for v in (2.5, 3.3):
        ia = max(r["ialarm"] for r in verify if r["vbat"] == v)
        ib = max(r["ialarm"] for r in verify2 if r["vbat"] == v)
        print(f"| Alarm current at {v:.1f} V | {ia*1e3:.2f} mA | {ib*1e3:.2f} mA "
              f"(−{(ia-ib)/ia*100:.0f} %) |")
    print(f"| Stuck-wet at 3.3 V | {CAPACITY_MAH/(max(r['ialarm'] for r in verify if r['vbat']==3.3)*1e3)/24:.1f} d | "
          f"{CAPACITY_MAH/(max(r['ialarm'] for r in verify2 if r['vbat']==3.3)*1e3)/24:.1f} d |")
    print(f"| FR-007 worst assertion | {max(r['t_response'] for r in resp)*1e3:.2f} ms | "
          f"{max(r['t_response'] for r in resp2)*1e3:.2f} ms |")
    print(f"| Worst release | {max(r['t_release'] for r in resp)*1e3:.2f} ms | "
          f"{max(r['t_release'] for r in resp2)*1e3:.2f} ms |")
    print(f"| Worst PNP drop at/above the corner | "
          f"{max(r['drop'] for r in verify if r['vbat'] >= 2.3)*1e3:.0f} mV | "
          f"{max(r['drop'] for r in verify2 if r['vbat'] >= 2.3)*1e3:.0f} mV |")
    print(f"| Worst PNP drop below the corner | "
          f"{max(r['drop'] for r in verify if r['vbat'] < 2.3)*1e3:.0f} mV | "
          f"{max(r['drop'] for r in verify2 if r['vbat'] < 2.3)*1e3:.0f} mV |")


if __name__ == "__main__":
    main()
