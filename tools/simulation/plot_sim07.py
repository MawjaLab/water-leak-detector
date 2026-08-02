#!/usr/bin/env python3
"""SIM-07 post-processing: parse the three LTspice ASCII .raw files of the
driver study, export the result tables (CSV) and the evidence plots to
hardware/simulation/results/.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-07-rescale-study.raw          stepped .tran, ASCII
  hardware/simulation/sim-07b-supply-scan.raw           stepped .tran, ASCII
  hardware/simulation/sim-07c-darlington-lowcurrent.raw stepped .tran, ASCII
  the matching .asc files (candidate value tables) and .log files (step coords)

Outputs:
  hardware/simulation/results/sim-07-screen.csv    72 runs, 12 candidate sets
  hardware/simulation/results/sim-07-supply.csv    84 runs, supply scan
  hardware/simulation/results/sim-07-driver.csv    56 runs, buzzer comparison
  hardware/simulation/results/sim-07-screen.png
  hardware/simulation/results/sim-07-supply.png
  hardware/simulation/results/sim-07-driver.png
  summary tables (Markdown) on stdout

The question SIM-07 answers is whether the single-NPN driver of the original
D-008 framing can be turned off by the emitter-coupled Schmitt stage. It cannot
(SIM-07/07b), and SIM-07c measures what the surviving half of that decision --
the low-current buzzer -- is worth on the existing Darlington.

Unlike SIM-06, the step coordinates are read from the solver .log, which records
all three nested .step levels for these runs. The tag sources present in the
schematics (V(ncase), V(ntemp)) are used as a cross-check on that reading, so a
netlist that does not match its .asc still shows up.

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
BASE_SCREEN = "sim-07-rescale-study"
BASE_SUPPLY = "sim-07b-supply-scan"
BASE_DRIVER = "sim-07c-darlington-lowcurrent"

# Budgets under test (docs/01-requirements, docs/03-hardware/simulation-plan.md)
NFR002 = 250e-6          # standby current limit
NFR003 = 30e-3           # total battery current during alarm
D006_DRIVER = 1e-6       # driver off-leakage row
D006_TOTAL = 200e-6      # planned standby total
SWING_MIN = 0.300        # screening guideline: driver actually switched
V_BUZZER_MIN = 1.8       # what a 3 V active piezo roughly needs to sound

# Stimulus: Vlogr PWL(0 7 1 5 2 7) -> log10(R_probe) is linear in time.
T_DRY, T_WET = 0.10, 1.00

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


def param_table(asc_path, name):
    """One '!.param <name>=table(<arg>, k,v, k,v, ...)' line, as {key: value}."""
    text = asc_path.read_text(encoding="utf-8", errors="replace")
    m = re.search(rf"!\.param {name}=table\(\s*\w+\s*,([^)]*)\)", text, re.IGNORECASE)
    if not m:
        raise SystemExit(f"no table() for {name} in {asc_path.name}")
    nums = [float(x) for x in m.group(1).replace(" ", "").split(",") if x]
    return dict(zip([int(k) for k in nums[0::2]], nums[1::2]))


def at_time(seq, t):
    return min(seq, key=lambda p: abs(p[0] - t))


def r_at(t):
    """R_probe at time t, from the PWL ramp in the schematics."""
    return 10 ** (7 - 2 * t if t <= 1 else 5 + 2 * (t - 1))


def metrics(seq, col):
    """Dry-state and wet-state figures of one ramp run."""
    dry, wet = at_time(seq, T_DRY), at_time(seq, T_WET)
    v_ol, v_oh = dry[col["v(out)"]], wet[col["v(out)"]]
    return dict(
        v_ol=v_ol,
        v_oh=v_oh,
        swing=v_oh - v_ol,
        leak=abs(dry[col["i(rbuzz)"]]),
        standby=-dry[col["i(v1)"]],
        ibuzz=abs(wet[col["i(rbuzz)"]]),
        vbuzz=wet[col["v(rail)"]] - wet[col["v(buzz)"]],
        vdrop=wet[col["v(buzz)"]],
        ialarm=-wet[col["i(v1)"]],
        rail=dry[col["v(rail)"]],
        r_trigger=crossing(seq, col, v_ol, v_oh, 0.0, 1.0),
        r_release=crossing(seq, col, v_ol, v_oh, 1.0, 2.0),
    )


def crossing(seq, col, lo, hi, t0, t1):
    """R_probe where V(out) crosses the midpoint of its swing within [t0, t1]."""
    mid = 0.5 * (lo + hi)
    prev = None
    for p in seq:
        if not (t0 <= p[0] <= t1):
            continue
        v = p[col["v(out)"]]
        if prev is not None and (prev[1] - mid) * (v - mid) <= 0 and prev[1] != v:
            f = (mid - prev[1]) / (v - prev[1])
            return r_at(prev[0] + f * (p[0] - prev[0]))
        prev = (p[0], v)
    return None


def snap(value, nominals, what):
    """Snap a value onto the nominal it belongs to (and check that it is one)."""
    best = min(nominals, key=lambda n: abs(value - n))
    assert abs(value - best) < 0.05 * max(abs(best), 1.0), (
        f"{what} = {value:.4g} matches no stepped value {nominals}"
    )
    return best


# --------------------------------------------------------------------------
# SIM-07 - candidate screen
# --------------------------------------------------------------------------


def load_screen():
    names, points = parse_raw(SIMDIR / f"{BASE_SCREEN}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    asc = SIMDIR / f"{BASE_SCREEN}.asc"
    steps = read_steps(SIMDIR / f"{BASE_SCREEN}.log")
    dmap, bfmap = param_table(asc, "D"), param_table(asc, "BF")
    vals = {k: param_table(asc, k) for k in ("Rpart", "Rc1", "Rb", "Re", "Rc2")}

    runs = split_runs(points)
    assert len(runs) == len(steps) == 72, f"{len(runs)} runs / {len(steps)} steps"
    rows = []
    for seq, st in zip(runs, steps):
        case = int(st["case"])
        # Cross-check the log against the tag source carried in the data.
        tag = round(at_time(seq, 0.5)[col["v(ncase)"]])
        assert tag == case, f"CASE tag {tag} != log {case}"
        d = int(dmap[case])
        row = dict(case=case, d=d, bf=int(bfmap[case]),
                   vbat=snap(st["vbat"], [2.0, 3.0, 3.3], "V_BAT"))
        row.update({k.lower(): vals[k][d] for k in vals})
        row.update(metrics(seq, col))
        rows.append(row)
    return rows


# --------------------------------------------------------------------------
# SIM-07b - supply scan of the best candidate
# --------------------------------------------------------------------------


def load_supply():
    names, points = parse_raw(SIMDIR / f"{BASE_SUPPLY}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    steps = read_steps(SIMDIR / f"{BASE_SUPPLY}.log")
    runs = split_runs(points)
    assert len(runs) == len(steps) == 84, f"{len(runs)} runs / {len(steps)} steps"
    rows = []
    for seq, st in zip(runs, steps):
        tag = at_time(seq, 0.5)[col["v(ntemp)"]]
        assert abs(tag - st["temp"]) < 0.5, f"temp tag {tag} != log {st['temp']}"
        row = dict(vbat=round(st["vbat"], 1), bf=int(st["bf"]), temp=int(st["temp"]))
        row.update(metrics(seq, col))
        rows.append(row)
    return rows


# --------------------------------------------------------------------------
# SIM-07c - Darlington with a low-current buzzer
# --------------------------------------------------------------------------


def load_driver():
    names, points = parse_raw(SIMDIR / f"{BASE_DRIVER}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    steps = read_steps(SIMDIR / f"{BASE_DRIVER}.log")
    runs = split_runs(points)
    assert len(runs) == len(steps) == 56, f"{len(runs)} runs / {len(steps)} steps"
    rows = []
    for seq, st in zip(runs, steps):
        row = dict(vbat=round(st["vbat"], 1), rbz=st["rbz"])
        row.update(metrics(seq, col))
        # The buzzer model is ohmic, so V/I must reproduce the stepped value.
        implied = row["vbuzz"] / row["ibuzz"]
        assert abs(implied - row["rbz"]) / row["rbz"] < 0.02, (
            f"buzzer V/I = {implied:.0f} does not match Rbz = {row['rbz']:.0f}"
        )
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


def plot_screen(rows):
    """Why no value set works: the off-leak is exponential in the output low level."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.4), dpi=200)

    ax = axes[0]
    for bf, color, marker in ((40, COPPER, "o"), (300, NEUTRAL, "s")):
        sel = [r for r in rows if r["bf"] == bf]
        ax.scatter([r["v_ol"] * 1e3 for r in sel], [max(r["leak"], 1e-12) * 1e6 for r in sel],
                   s=26, c=color, marker=marker, alpha=0.85, edgecolors="none",
                   label=f"β = {bf}")
    ax.axhline(D006_DRIVER * 1e6, color=INK, lw=1.1, ls="--")
    ax.text(0.02, D006_DRIVER * 1e6 * 1.3, "D-006 driver row ≤ 1 µA",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.set_yscale("log")
    ax.set_xlabel("Schmitt output low level V_OL  (mV)")
    ax.set_ylabel("driver off-state current  (µA)")
    ax.set_title("The off-state is exponential in a node that wanders",
                 fontsize=11, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=9)

    ax = axes[1]
    ds = sorted({r["d"] for r in rows})
    worst = [max(r["leak"] for r in rows if r["d"] == d) * 1e6 for d in ds]
    bars = ax.bar([str(int(d)) for d in ds], worst, color=PALE, edgecolor=NEUTRAL, lw=0.7)
    for b, w in zip(bars, worst):
        if w == min(worst):
            b.set_color(COPPER)
    ax.axhline(D006_DRIVER * 1e6, color=INK, lw=1.1, ls="--")
    ax.set_yscale("log")
    ax.set_xlabel("candidate value set")
    ax.set_ylabel("worst driver off-state current  (µA)")
    ax.set_title("All 12 candidate sets miss the budget", fontsize=11, color=INK, loc="left")

    fig.suptitle("SIM-07 — single-NPN driver: candidate screen",
                 fontsize=13, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "72 runs · 12 sets × β × supply · 5 °C")
    fig.savefig(OUTDIR / "sim-07-screen.png")
    plt.close(fig)


def plot_supply(rows):
    """No supply in the NFR-001 range works, and the leak has a minimum inside it."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)
    supplies = sorted({r["vbat"] for r in rows})

    ax = axes[0]
    worst_leak = [max(r["leak"] for r in rows if r["vbat"] == v) * 1e6 for v in supplies]
    ax.plot(supplies, worst_leak, color=COPPER, lw=2.0, marker="o", ms=4)
    ax.axhline(D006_DRIVER * 1e6, color=INK, lw=1.1, ls="--")
    ax.text(0.02, D006_DRIVER * 1e6 * 1.4, "D-006 driver row ≤ 1 µA",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    best = min(range(len(supplies)), key=lambda i: worst_leak[i])
    ax.annotate(f"best point\n{supplies[best]:.1f} V · {worst_leak[best]:.2f} µA",
                xy=(supplies[best], worst_leak[best]),
                xytext=(supplies[best] + 0.25, worst_leak[best] * 8),
                fontsize=8.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.8))
    ax.set_yscale("log")
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("worst driver off-state current  (µA)")
    ax.set_title("Off-state misses at every supply", fontsize=11, color=INK, loc="left")

    ax = axes[1]
    worst_swing = [min(r["swing"] for r in rows if r["vbat"] == v) * 1e3 for v in supplies]
    ax.plot(supplies, worst_swing, color=NEUTRAL, lw=2.0, marker="s", ms=4)
    ax.axhline(SWING_MIN * 1e3, color=INK, lw=1.1, ls="--")
    ax.text(0.02, SWING_MIN * 1e3 * 1.04, "screening guideline ≥ 300 mV",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.set_ylim(0, SWING_MIN * 1e3 * 1.35)
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("worst output swing  (mV)")
    ax.set_title("The driver is modulated, never switched", fontsize=11, color=INK, loc="left")

    fig.suptitle("SIM-07b — single-NPN driver: supply scan of the best candidate set",
                 fontsize=13, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "84 runs · envelope over β and 5/25/40 °C")
    fig.savefig(OUTDIR / "sim-07-supply.png")
    plt.close(fig)


def plot_driver(rows):
    """What the low-current buzzer buys on the existing Darlington."""
    style()
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)
    rbzs = sorted({r["rbz"] for r in rows})
    colors = {130: LIGHT, 1000: COPPER, 1500: NEUTRAL, 3000: PALE}
    labels = {130: "130 Ω  (~25 mA class, MA-002 original)",
              1000: "1 kΩ  (~2.4 mA)", 1500: "1.5 kΩ  (~1.6 mA)",
              3000: "3 kΩ  (~0.8 mA)"}

    ax = axes[0]
    for rbz in rbzs:
        sel = sorted([r for r in rows if r["rbz"] == rbz], key=lambda r: r["vbat"])
        ax.plot([r["vbat"] for r in sel], [r["vbuzz"] for r in sel],
                color=colors[rbz], lw=2.0 if rbz == 1000 else 1.4,
                marker="o" if rbz == 1000 else None, ms=3.5, label=labels[rbz])
    ax.axhline(V_BUZZER_MIN, color=INK, lw=1.1, ls="--")
    ax.text(0.02, V_BUZZER_MIN * 1.02, "≈ what a 3 V active piezo needs",
            transform=ax.get_yaxis_transform(), fontsize=8.5, color=INK)
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("voltage across the buzzer  (V)")
    ax.set_title("Lightly loaded, the Darlington gives the buzzer its voltage back",
                 fontsize=11, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")

    ax = axes[1]
    for rbz in rbzs:
        sel = sorted([r for r in rows if r["rbz"] == rbz], key=lambda r: r["vbat"])
        ax.plot([r["vbat"] for r in sel], [r["vdrop"] for r in sel],
                color=colors[rbz], lw=2.0 if rbz == 1000 else 1.4,
                marker="o" if rbz == 1000 else None, ms=3.5, label=labels[rbz])
    ax.set_xlabel("battery voltage  (V)")
    ax.set_ylabel("Darlington saturation drop  (V)")
    ax.set_title("1.31 V at 25 mA falls to ~0.73 V at a few mA",
                 fontsize=11, color=INK, loc="left")

    fig.suptitle("SIM-07c — the surviving half of D-008: low-current buzzer on the existing Darlington",
                 fontsize=13, color=INK, x=0.055, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    footer(fig, "56 runs · β = 40, 5 °C (worst case for the drop)")
    fig.savefig(OUTDIR / "sim-07-driver.png")
    plt.close(fig)


# --------------------------------------------------------------------------


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    screen, supply, driver = load_screen(), load_supply(), load_driver()

    write_csv(OUTDIR / "sim-07-screen.csv", screen,
              ["case", "d", "bf", "vbat", "rpart", "rc1", "rb", "re", "rc2",
               "v_ol", "v_oh", "swing", "leak", "standby", "ibuzz", "vbuzz",
               "r_trigger", "r_release"])
    write_csv(OUTDIR / "sim-07-supply.csv", supply,
              ["vbat", "bf", "temp", "v_ol", "v_oh", "swing", "leak", "standby",
               "ibuzz", "vbuzz", "r_trigger", "r_release"])
    write_csv(OUTDIR / "sim-07-driver.csv", driver,
              ["vbat", "rbz", "rail", "vbuzz", "ibuzz", "vdrop", "ialarm",
               "leak", "standby"])

    plot_screen(screen)
    plot_supply(supply)
    plot_driver(driver)

    # ---- stdout summary ---------------------------------------------------
    print("## SIM-07 — candidate screen (worst over β and supply, 5 °C)\n")
    print("| Set | R_part / Rc1 / Rb / Re / Rc2 | worst leak | worst swing | verdict |")
    print("| --- | ---------------------------- | ---------: | ----------: | ------- |")
    for d in sorted({r["d"] for r in screen}):
        sel = [r for r in screen if r["d"] == d]
        s = sel[0]
        vals = (f"{s['rpart']/1e3:.0f}k / {s['rc1']/1e3:.0f}k / {s['rb']/1e3:.0f}k / "
                f"{s['re']/1e3:g}k / {s['rc2']/1e3:.0f}k")
        leak = max(r["leak"] for r in sel)
        swing = min(r["swing"] for r in sel)
        print(f"| {d} | {vals} | {leak*1e6:.2f} µA | {swing*1e3:.0f} mV | "
              f"{'pass' if leak <= D006_DRIVER else '**fail**'} |")

    print("\n## SIM-07b — supply scan (envelope over β and 5/25/40 °C)\n")
    print("| V_BAT | worst V_OL | worst swing | worst leak | worst standby | verdict |")
    print("| ----- | ---------: | ----------: | ---------: | ------------: | ------- |")
    for v in sorted({r["vbat"] for r in supply}):
        sel = [r for r in supply if r["vbat"] == v]
        leak = max(r["leak"] for r in sel)
        sb = max(r["standby"] for r in sel)
        sw = min(r["swing"] for r in sel)
        ok = leak <= D006_DRIVER and sb <= D006_TOTAL and sw >= SWING_MIN
        print(f"| {v:.1f} V | {max(r['v_ol'] for r in sel)*1e3:.0f} mV | {sw*1e3:.0f} mV | "
              f"{leak*1e6:.2f} µA | {sb*1e6:.1f} µA | {'pass' if ok else '**fail**'} |")

    print("\n## SIM-07c — Darlington with a low-current buzzer (β = 40, 5 °C)\n")
    print("| Buzzer | Darlington drop | V_buzzer @ 2.0 V | V_buzzer @ 3.0 V | "
          "alarm @ 3.3 V | of NFR-003 |")
    print("| ------ | --------------: | ---------------: | ---------------: | "
          "------------: | ---------: |")
    for rbz in sorted({r["rbz"] for r in driver}):
        sel = {r["vbat"]: r for r in driver if r["rbz"] == rbz}
        drop = sel[3.0]["vdrop"]
        ia = sel[3.3]["ialarm"]
        print(f"| {rbz:.0f} Ω | {drop:.3f} V | {sel[2.0]['vbuzz']:.3f} V | "
              f"{sel[3.0]['vbuzz']:.3f} V | {ia*1e3:.2f} mA | {ia/NFR003*100:.0f} % |")


if __name__ == "__main__":
    main()
