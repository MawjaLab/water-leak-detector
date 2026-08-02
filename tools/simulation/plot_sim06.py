#!/usr/bin/env python3
"""SIM-06 post-processing: parse the three LTspice ASCII .raw files of the
corner run, extract the detection band, the standby split and the alarm
behaviour per corner, export the result tables (CSV) and the three evidence
plots to hardware/simulation/results/.

Input files (produced by tools/simulation/run-sim.sh):
  hardware/simulation/sim-06a-band.raw      stepped .tran, ASCII
  hardware/simulation/sim-06b-standby.raw   stepped .op,   ASCII
  hardware/simulation/sim-06c-alarm.raw     stepped .tran, ASCII
  the matching .asc files (tolerance case tables)

Outputs:
  hardware/simulation/results/sim-06-band.csv
  hardware/simulation/results/sim-06-standby.csv
  hardware/simulation/results/sim-06-alarm.csv
  hardware/simulation/results/sim-06-band.png
  hardware/simulation/results/sim-06-standby.png
  hardware/simulation/results/sim-06-alarm.png
  summary tables (Markdown) on stdout

Each run carries its own corner coordinates in the data: V(vbat) is the supply,
V(ntemp) comes from a behavioural tag source set to the simulation temperature,
and V(ncase) from a tag source set to the CASE index. LTspice logs only two of
three nested .step levels, so reading the coordinates from the data is both
necessary and self-checking - a run whose tags do not snap onto a nominal value
means the netlist is not the one the .asc describes.

Plot styling follows the MawjaLab document style (light surface): neutrals plus
the single copper accent; IBM Plex fonts.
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
from matplotlib.ticker import FuncFormatter, LogLocator, NullFormatter

REPO = Path(__file__).resolve().parents[2]
SIMDIR = REPO / "hardware" / "simulation"
OUTDIR = SIMDIR / "results"
BASE_A, BASE_B, BASE_C = "sim-06a-band", "sim-06b-standby", "sim-06c-alarm"

# Requirement landmarks (docs/01-requirements/requirements.md)
R_TRIGGER_MAX = 200e3  # FR-001: must trigger at <= 200 k
R_OFF_MIN = 2e6  # FR-002: must stay off at >= 2 M
NFR002 = 250e-6  # standby current limit
NFR003 = 30e-3  # total battery current during alarm
FR007 = 1.0  # alarm starts <= 1 s after the probe is bridged

# D-006 allocation under test (docs/03-hardware/simulation-plan.md)
D006_CHAIN, D006_SENSE, D006_DRIVER, D006_TOTAL = 150e-6, 10e-6, 1e-6, 200e-6

# Reference values from the earlier simulations, used as cross-checks
SIM02_TRIGGER, SIM02_RELEASE, SIM02_HYST_MV = 428e3, 700e3, 165.0
SIM03_TOTAL_33 = 23.48e-6
SIM05_ALARM_33, SIM05_RESP_20, SIM05_VBUZZ_20 = 18.92e-3, 5.1e-3, 1.06

# Stimulus timing of SIM-06c, mirrored from the PWL source in the .asc
T_TRIGGER, T_WET, T_RELEASE, T_END = 0.100, 0.300, 0.500, 0.700
T_TURN = 4.0  # SIM-06a: ramp reversal (wetting -> drying)

V_NOMINAL = [2.0, 3.0, 3.3]
T_NOMINAL = [5.0, 25.0, 40.0]
V_WORST_CURRENT, V_WORST_DRIVE = 3.3, 2.0

# A real active buzzer needs roughly this much across it to run at all. Not a
# requirement and not a datasheet figure - a marker for the open question
# SIM-05 handed to component selection (finding 1 there).
V_BUZZER_CONCERN = 1.5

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


def param_table(asc_path, name):
    """One '!.param <name>=table(<arg>, k,v, k,v, ...)' line, as {key: value}."""
    text = asc_path.read_text(encoding="utf-8", errors="replace")
    m = re.search(rf"!\.param {name}=table\(\s*\w+\s*,([^)]*)\)", text, re.IGNORECASE)
    if not m:
        raise SystemExit(f"no table() for {name} in {asc_path.name}")
    nums = [float(x) for x in m.group(1).replace(" ", "").split(",") if x]
    return dict(zip([int(k) for k in nums[0::2]], nums[1::2]))


def case_map(asc_path):
    """CASE index -> what that case is: tolerance case, beta, driver state."""
    tc = param_table(asc_path, "TC")
    bf = param_table(asc_path, "BF")
    text = asc_path.read_text(encoding="utf-8", errors="replace")
    rdrv = param_table(asc_path, "Rdrv") if "!.param Rdrv=table" in text else None
    tol = {k: param_table(asc_path, k)
           for k in ("tp", "tc1", "tb", "tre", "tc2", "tbe")}
    out = {}
    for case in tc:
        out[case] = dict(
            tc=int(tc[case]),
            bf=int(bf[case]),
            attached=None if rdrv is None else rdrv[case] < 1.0,
            tol={k: v[int(tc[case])] for k, v in tol.items()},
        )
    return out


def snap(value, nominals, what):
    """Snap a tag value onto the nominal it belongs to (and check it is one)."""
    best = min(nominals, key=lambda n: abs(value - n))
    assert abs(value - best) < 0.05 * max(abs(best), 1.0), (
        f"{what} = {value:.4g} matches no stepped value {nominals}"
    )
    return best


def coords(seq_or_point, col):
    """(V_BAT, temperature, CASE) of one run, read from its tag sources."""
    p = seq_or_point[0] if isinstance(seq_or_point[0], list) else seq_or_point
    return (
        snap(p[col["v(vbat)"]], V_NOMINAL, "V_BAT"),
        snap(p[col["v(ntemp)"]], T_NOMINAL, "temperature"),
        int(round(p[col["v(ncase)"]])),
    )


def fmt_r(ohm):
    """Resistance with a unit prefix, 3 significant digits."""
    for div, suffix in ((1e6, "M"), (1e3, "k"), (1.0, "")):
        if ohm >= div:
            return f"{float(f'{ohm / div:.3g}'):g} {suffix}Ω"
    return f"{ohm:g} Ω"


def corner_label(v, t):
    return f"{v:.1f} V / {t:.0f} °C"


# --------------------------------------------------------------------------
# SIM-06a - detection band
# --------------------------------------------------------------------------


def analyse_band(seq, col):
    """Thresholds, hysteresis and the two requirement landmarks of one ramp."""
    t = [p[0] for p in seq]
    r = [10 ** p[col["v(logr)"]] for p in seq]
    out = [p[col["v(out)"]] for p in seq]
    sense = [p[col["v(sense)"]] for p in seq]
    rail = [p[col["v(rail)"]] for p in seq]
    buzz = [p[col["v(buzz)"]] for p in seq]
    v_ol, v_oh = min(out), max(out)
    mid = (v_ol + v_oh) / 2
    turn = max(i for i, tt in enumerate(t) if tt <= T_TURN)

    def cross(i0, i1, rising):
        """Index and log-interpolated R_probe where V(out) crosses mid-swing."""
        for i in range(i0, i1):
            a, b = out[i], out[i + 1]
            if (rising and a < mid <= b) or (not rising and a > mid >= b):
                f = (mid - a) / (b - a)
                lr = math.log10(r[i]) + f * (math.log10(r[i + 1]) - math.log10(r[i]))
                return i, 10 ** lr
        return None, None

    def transitions(i0, i1):
        """Output transitions, counted with a Schmitt-style detector.

        Bare mid-crossing counting would report ringing that never leaves the
        transition region as extra transitions; requiring the signal to reach
        both quarter levels counts only completed transitions (same rule as
        SIM-04).
        """
        lo_gate, hi_gate = v_ol + 0.25 * (v_oh - v_ol), v_ol + 0.75 * (v_oh - v_ol)
        state = out[i0] > mid
        n = 0
        for i in range(i0, i1):
            if not state and out[i] >= hi_gate:
                state, n = True, n + 1
            elif state and out[i] <= lo_gate:
                state, n = False, n + 1
        return n

    i_tr, r_tr = cross(0, turn, True)
    i_rl, r_rl = cross(turn, len(out) - 2, False)
    if i_tr is None or i_rl is None:
        return None

    # How abrupt is the transition? A Schmitt trigger snaps: the output crosses
    # its whole swing within a negligible change of R_probe. If instead the
    # output creeps across, the stage has stopped regenerating and is working
    # as a low-gain amplifier - and then "trigger" and "release" are two points
    # on one continuous curve rather than two states. The width is measured on
    # the wetting ramp between the 25 % and 75 % output levels, in decades of
    # R_probe, so it can be compared directly against the hysteresis width.
    def level_cross(level):
        for i in range(0, turn):
            a, b = out[i], out[i + 1]
            if a < level <= b:
                f = (level - a) / (b - a)
                return math.log10(r[i]) + f * (math.log10(r[i + 1])
                                               - math.log10(r[i]))
        return None

    lo_dec = level_cross(v_ol + 0.25 * (v_oh - v_ol))
    hi_dec = level_cross(v_ol + 0.75 * (v_oh - v_ol))
    snap_dec = abs(lo_dec - hi_dec) if (lo_dec and hi_dec) else float("nan")
    hyst_dec = math.log10(r_rl / r_tr)

    # Requirement landmarks, read directly off the ramp instead of inferred
    # from the thresholds: the ramp starts at the FR-002 point and passes the
    # FR-001 point, so both can be sampled.
    i_2m = 0  # ramp starts at R_probe = 2 M
    i_200k = min(range(turn), key=lambda i: abs(r[i] - R_TRIGGER_MAX))
    on_at_2m = out[i_2m] > mid
    on_at_200k = out[i_200k] > mid

    return dict(
        r_trigger=r_tr,
        r_release=r_rl,
        hyst_ratio=r_rl / r_tr,
        v_threshold=sense[i_tr],
        v_release=sense[i_rl],
        hyst_mv=(sense[i_tr] - sense[i_rl]) * 1e3,
        snap_dec=snap_dec,
        hyst_dec=hyst_dec,
        # A hysteresis narrower than the transition itself is not a state
        # separation the circuit can hold against a disturbance.
        usable_hysteresis=hyst_dec > snap_dec,
        v_swing=v_oh - v_ol,
        v_ol=v_ol,
        v_oh=v_oh,
        v_rail=rail[0],
        # Voltage the buzzer stand-in sees at the FR-001 landmark. At 2 M the
        # stage is off, so the interesting sample is the wet one.
        v_buzzer_at_200k=rail[i_200k] - buzz[i_200k],
        on_at_2m=on_at_2m,
        on_at_200k=on_at_200k,
        n_wetting=transitions(0, turn),
        n_drying=transitions(turn, len(out) - 1),
        curve=[(r[i], out[i], sense[i]) for i in range(0, len(seq), 4)],
    )


def load_band():
    names, points = parse_raw(SIMDIR / f"{BASE_A}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    cases = case_map(SIMDIR / f"{BASE_A}.asc")
    rows = {}
    for seq in split_runs(points):
        v, t, case = coords(seq, col)
        res = analyse_band(seq, col)
        assert res is not None, f"no switching at {corner_label(v, t)}, case {case}"
        res.update(vbat=v, temp=t, case=case, **cases[case])
        rows[(v, t, case)] = res
    assert len(rows) == 9 * len(cases), f"{len(rows)} runs, expected {9 * len(cases)}"
    return rows, cases


# --------------------------------------------------------------------------
# SIM-06b - standby
# --------------------------------------------------------------------------


def load_standby():
    names, points = parse_raw(SIMDIR / f"{BASE_B}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    cases = case_map(SIMDIR / f"{BASE_B}.asc")
    rows = {}
    for p in points:
        v, t, case = coords(p, col)
        i_sense, i_chain = p[col["i(rprobe)"]], p[col["i(rc1)"]]
        i_q2, i_driver = p[col["i(rc2)"]], p[col["i(rbuzz)"]]
        total = -p[col["i(v1)"]]
        # Every branch off the rail must add up to the battery current.
        assert abs(i_sense + i_chain + i_q2 + i_driver - total) < 1e-12, (
            f"branch currents do not sum at {corner_label(v, t)} case {case}"
        )
        # Every point in this sweep must really be a dry state.
        assert p[col["ic(q1)"]] < 1e-9, f"Q1 conducting at {corner_label(v, t)}"
        rows[(v, t, case)] = dict(
            vbat=v, temp=t, case=case, **cases[case],
            i_total=total, i_sense=i_sense, i_chain=i_chain, i_q2=i_q2,
            i_driver=i_driver, v_rail=p[col["v(rail)"]],
            v_diode=p[col["v(vbat)"]] - p[col["v(rail)"]],
            v_sense=p[col["v(sense)"]], v_b2=p[col["v(b2)"]], v_ve=p[col["v(ve)"]],
            v_out=p[col["v(out)"]], v_dmid=p[col["v(dmid)"]],
            v_buzzer=p[col["v(rail)"]] - p[col["v(buzz)"]],
        )
    assert len(rows) == 9 * len(cases), f"{len(rows)} points"
    return rows, cases


# --------------------------------------------------------------------------
# SIM-06c - alarm
# --------------------------------------------------------------------------


def analyse_alarm(seq, col):
    """Off-state, alarm currents, buzzer drive and timing of one run.

    Metric definitions are taken over unchanged from SIM-05 so the corner
    numbers can be compared against it directly.
    """
    t = [p[0] for p in seq]
    i_bat = [-p[col["i(v1)"]] for p in seq]
    i_buzz = [p[col["i(rbuzz)"]] for p in seq]
    v_buzz = [p[col["v(buzz)"]] for p in seq]
    v_rail = [p[col["v(rail)"]] for p in seq]
    v_vbat = [p[col["v(vbat)"]] for p in seq]
    v_out = [p[col["v(out)"]] for p in seq]

    def at(time):
        return min(range(len(t)), key=lambda k: abs(t[k] - time))

    def mean(series, t0, t1):
        vals = [series[i] for i in range(len(t)) if t0 <= t[i] <= t1]
        return sum(vals) / len(vals) if vals else float("nan")

    def phase(t_end, window):
        t0 = t_end - window
        return dict(
            i_bat=mean(i_bat, t0, t_end),
            i_buzz=mean(i_buzz, t0, t_end),
            v_out=mean(v_out, t0, t_end),
            # Where the battery voltage goes: the protection diode (D-007),
            # the Darlington's saturation, and what is left for the buzzer.
            v_diode=mean(v_vbat, t0, t_end) - mean(v_rail, t0, t_end),
            v_ce=mean(v_buzz, t0, t_end),
            v_across=mean(v_rail, t0, t_end) - mean(v_buzz, t0, t_end),
        )

    off = phase(T_TRIGGER, 0.03)
    marginal = phase(T_WET, 0.05)
    wet = phase(T_RELEASE, 0.05)

    # response: buzzer current reaching half of its settled value after the step
    half = off["i_buzz"] + 0.5 * (marginal["i_buzz"] - off["i_buzz"])
    t_resp = t_rel = float("nan")
    for i in range(at(T_TRIGGER), at(T_WET)):
        if i_buzz[i] >= half:
            t_resp = t[i] - T_TRIGGER
            break
    for i in range(at(T_RELEASE), len(t)):
        if i_buzz[i] <= half:
            t_rel = t[i] - T_RELEASE
            break
    return dict(off=off, marginal=marginal, wet=wet,
                t_response=t_resp, t_release=t_rel,
                curve=[(t[i], i_bat[i], i_buzz[i], v_rail[i] - v_buzz[i])
                       for i in range(0, len(seq), 4)])


def load_alarm():
    names, points = parse_raw(SIMDIR / f"{BASE_C}.raw")
    col = {n.lower(): i for i, n in enumerate(names)}
    cases = case_map(SIMDIR / f"{BASE_C}.asc")
    rows = {}
    for seq in split_runs(points):
        v, t, case = coords(seq, col)
        res = analyse_alarm(seq, col)
        res.update(vbat=v, temp=t, case=case, **cases[case])
        rows[(v, t, case)] = res
    assert len(rows) == 9 * len(cases), f"{len(rows)} runs"
    return rows, cases


# --------------------------------------------------------------------------
# CSV export
# --------------------------------------------------------------------------


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    return path


def export_band(rows):
    out = []
    for (v, t, case), r in sorted(rows.items()):
        out.append(
            [f"{v:g}", f"{t:g}", case, r["tc"], r["bf"],
             "attached" if r["attached"] else "detached"]
            + [f"{r[k]:.6g}" for k in
               ("r_trigger", "r_release", "hyst_ratio", "v_threshold",
                "v_release", "hyst_mv", "hyst_dec", "snap_dec", "v_swing",
                "v_ol", "v_oh", "v_rail", "v_buzzer_at_200k")]
            + [int(r["usable_hysteresis"]), int(r["on_at_2m"]),
               int(r["on_at_200k"]), r["n_wetting"], r["n_drying"]]
        )
    return write_csv(
        OUTDIR / "sim-06-band.csv",
        "vbat_V temp_C case tolerance_case bf driver r_trigger_ohm r_release_ohm "
        "hyst_ratio v_threshold_V v_release_V hyst_mV hyst_decades "
        "transition_decades v_swing_V v_out_low_V v_out_high_V "
        "v_rail_V v_buzzer_at_200k_V usable_hysteresis alarm_on_at_2M "
        "alarm_on_at_200k transitions_wetting transitions_drying".split(),
        out,
    )


def export_standby(rows):
    out = []
    for (v, t, case), r in sorted(rows.items()):
        out.append(
            [f"{v:g}", f"{t:g}", case, r["tc"], r["bf"]]
            + [f"{r[k]:.6g}" for k in
               ("i_total", "i_sense", "i_chain", "i_q2", "i_driver", "v_rail",
                "v_diode", "v_sense", "v_b2", "v_ve", "v_out", "v_dmid",
                "v_buzzer")]
        )
    return write_csv(
        OUTDIR / "sim-06-standby.csv",
        "vbat_V temp_C case tolerance_case bf i_total_A i_sense_A i_chain_A "
        "i_q2_A i_driver_A v_rail_V v_diode_V v_sense_V v_b2_V v_ve_V v_out_V "
        "v_dmid_V v_buzzer_V".split(),
        out,
    )


def export_alarm(rows):
    out = []
    for (v, t, case), r in sorted(rows.items()):
        out.append(
            [f"{v:g}", f"{t:g}", case, r["tc"], r["bf"]]
            + [f"{r[ph][k]:.6g}" for ph in ("off", "marginal", "wet")
               for k in ("i_bat", "i_buzz", "v_across", "v_out", "v_diode",
                         "v_ce")]
            + [f"{r['t_response']:.6g}", f"{r['t_release']:.6g}"]
        )
    return write_csv(
        OUTDIR / "sim-06-alarm.csv",
        "vbat_V temp_C case tolerance_case bf "
        "off_i_bat_A off_i_buzz_A off_v_across_V off_v_out_V off_v_diode_V "
        "off_v_ce_V marg_i_bat_A marg_i_buzz_A marg_v_across_V marg_v_out_V "
        "marg_v_diode_V marg_v_ce_V wet_i_bat_A wet_i_buzz_A wet_v_across_V "
        "wet_v_out_V wet_v_diode_V wet_v_ce_V t_response_s t_release_s".split(),
        out,
    )


# --------------------------------------------------------------------------
# Plots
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
             ha="right", fontsize=7.5, color=MUTED)


def plot_band(rows, mono):
    """Corner envelope of the detection band, and the hysteresis collapse."""
    attached = {k: r for k, r in rows.items() if r["attached"]}
    corners = [(v, t) for v in V_NOMINAL for t in T_NOMINAL]

    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.4), dpi=200,
                             gridspec_kw=dict(width_ratios=[1.25, 1.0]))

    # Panel A - trigger..release envelope over the tolerance cases
    ax = axes[0]
    for row, (v, t) in enumerate(corners):
        y = len(corners) - row
        band = [r for (vv, tt, _), r in attached.items() if vv == v and tt == t]
        lo = min(b["r_trigger"] for b in band)
        hi = max(b["r_release"] for b in band)
        worst = v == V_WORST_DRIVE and t == min(T_NOMINAL)
        color = COPPER if worst else NEUTRAL
        ax.plot([lo, hi], [y, y], color=color, linewidth=7 if worst else 5,
                solid_capstyle="butt", alpha=1.0 if worst else 0.55)
        for x in (lo, hi):
            ax.plot([x], [y], marker="|", color=color, markersize=13,
                    markeredgewidth=2)
        ax.annotate(f"×{hi / lo:.2f}", (2.35e6, y), fontsize=8, va="center",
                    color=color, fontweight="bold" if worst else "normal")
    for x, text in ((R_TRIGGER_MAX, "FR-001\nmust trigger ≤ 200 kΩ"),
                    (R_OFF_MIN, "FR-002\nmust stay off ≥ 2 MΩ")):
        ax.axvline(x, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.0)
        ax.annotate(text, (x, len(corners) + 0.85), textcoords="offset points",
                    xytext=(5, 0), fontsize=7.5, color=MUTED, ha="left", va="top")
    ax.set_xscale("log")
    ax.set_xlim(1.2e5, 6e6)
    ax.xaxis.set_major_locator(LogLocator(base=10.0, subs=(1.0, 2.0, 5.0)))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: fmt_r(x)))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_ylim(0.3, len(corners) + 0.95)
    ax.set_yticks(range(1, len(corners) + 1))
    ax.set_yticklabels([corner_label(v, t) for v, t in reversed(corners)],
                       fontsize=8.5)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for lab in ax.get_xticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(8.5)
    ax.set_xlabel("R_probe — bar spans the worst trigger to the worst release "
                  "over all tolerance cases", fontsize=9.5)
    ax.set_title("Detection band holds at every corner "
                 "(bar = envelope over ±5 % tolerance and β)",
                 fontsize=10.5, fontweight="bold", color=INK, pad=10)

    # Panel B - hysteresis at the sense node, the metric that does not hold
    ax = axes[1]
    for temp, color, lw in ((5.0, COPPER, 2.2), (25.0, NEUTRAL, 1.8),
                            (40.0, LIGHT, 1.8)):
        for att, ls, mark in ((True, "-", "o"), (False, (0, (4, 2)), "s")):
            ys = []
            for v in V_NOMINAL:
                sel = [r for (vv, tt, _), r in rows.items()
                       if vv == v and tt == temp and r["attached"] == att]
                ys.append(min(s["hyst_mv"] for s in sel))
            ax.plot(V_NOMINAL, ys, color=color, linewidth=lw, linestyle=ls,
                    marker=mark, markersize=4.5, solid_capstyle="round",
                    label=f"{temp:.0f} °C, driver "
                          f"{'attached' if att else 'detached'}")
    # Reference is SIM-06a's own supply corner, not SIM-02's 165 mV: this
    # sweep has Csense fitted, which holds the sense node up during the snap
    # and inflates the sampled figure. Within this sweep the metric is
    # consistent, so the corner-to-corner comparison is the meaningful one.
    ref = min(r["hyst_mv"] for (v, t, _), r in rows.items()
              if v == 3.0 and t == 25.0 and r["attached"])
    ax.axhline(ref, color=MUTED, linestyle=(0, (1, 2)), linewidth=1.0)
    ax.annotate(f"SIM-06a reference: {ref:.0f} mV at the 3.0 V / 25 °C corner\n"
                "FR-005 immunity scales with this (SIM-04 finding 2)",
                (3.38, ref), textcoords="offset points", xytext=(0, -6),
                fontsize=7.5, color=MUTED, ha="right", va="top")
    ax.set_xticks(V_NOMINAL)
    ax.set_xlim(1.9, 3.4)
    ax.set_ylim(0, 380)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(8.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("V_BAT", fontsize=9.5)
    ax.set_ylabel("Hysteresis at the sense node (mV), worst tolerance case",
                  fontsize=9.5)
    ax.legend(loc="upper left", frameon=False, fontsize=7.5, labelcolor=INK,
              handlelength=2.2, borderaxespad=0.8, ncol=1)
    ax.set_title("…but the hysteresis does not: it collapses at the 2.0 V corner",
                 fontsize=10.5, fontweight="bold", color=INK, pad=10)

    fig.suptitle("SIM-06a — Detection band and hysteresis over supply, "
                 "temperature and ±5 % resistor tolerance",
                 fontsize=11.5, fontweight="bold", color=INK)
    footer(fig, "R_probe ramped 2 MΩ → 150 kΩ → 2 MΩ")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(OUTDIR / "sim-06-band.png")
    plt.close(fig)


def plot_standby(rows, mono):
    """Standby current per branch at every corner, against the D-006 budget."""
    corners = [(v, t) for v in V_NOMINAL for t in T_NOMINAL]
    fig, ax = plt.subplots(figsize=(10.4, 5.4), dpi=200)
    for row, (v, t) in enumerate(corners):
        y = len(corners) - row
        sel = [r for (vv, tt, _), r in rows.items() if vv == v and tt == t]
        worst = max(sel, key=lambda r: r["i_total"])
        ax.barh(y, D006_TOTAL * 1e6, height=0.6, color=GRID, edgecolor="none",
                zorder=1)
        left = 0.0
        for key, color, label in (
            ("i_q2", COPPER, "Q2 branch (conducting)"),
            ("i_chain", NEUTRAL, "Rc1/Rb reference chain"),
            ("i_sense", LIGHT, "sense path"),
            ("i_driver", PALE, "driver stage"),
        ):
            val = worst[key] * 1e6
            ax.barh(y, val, left=left, height=0.6, color=color, edgecolor="none",
                    zorder=3, label=label if row == 0 else None)
            left += val
        ax.annotate(f"{worst['i_total'] * 1e6:.1f} µA", (left + 3, y),
                    va="center", fontsize=8.5, color=INK, fontweight="bold",
                    zorder=4)
    for x, text in ((D006_TOTAL * 1e6, "D-006 planned total\n200 µA"),
                    (NFR002 * 1e6, "NFR-002 limit\n250 µA")):
        ax.axvline(x, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.0)
        ax.annotate(text, (x, 0.995), xycoords=("data", "axes fraction"),
                    textcoords="offset points", xytext=(5, -2), fontsize=7.5,
                    color=MUTED, ha="left", va="top")
    ax.set_xlim(0, NFR002 * 1e6 * 1.12)
    ax.set_yticks(range(1, len(corners) + 1))
    ax.set_yticklabels([corner_label(v, t) for v, t in reversed(corners)],
                       fontsize=8.5)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    for lab in ax.get_xticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(8.5)
    ax.set_xlabel("Battery current in the dry state (µA), worst tolerance case "
                  "per corner", fontsize=9.5)
    ax.legend(loc="center right", frameon=False, fontsize=8, labelcolor=INK,
              handlelength=1.4, borderaxespad=1.0)
    ax.set_title("SIM-06b — Standby current at every corner, split per branch: "
                 "the planned total holds everywhere, but at 2.0 V / 5 °C the "
                 "driver stage takes over the budget",
                 fontsize=10.5, fontweight="bold", color=INK, pad=12)
    footer(fig, "dry state, R_probe = 10 MΩ")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUTDIR / "sim-06-standby.png")
    plt.close(fig)


def plot_alarm(rows, mono):
    """Alarm current against NFR-003, and buzzer drive against the open risk."""
    corners = [(v, t) for v in V_NOMINAL for t in T_NOMINAL]
    fig, axes = plt.subplots(1, 2, figsize=(12.6, 5.0), dpi=200)

    # Panel A - total battery current during alarm
    ax = axes[0]
    for row, (v, t) in enumerate(corners):
        y = len(corners) - row
        sel = [r for (vv, tt, _), r in rows.items() if vv == v and tt == t]
        worst = max(sel, key=lambda r: r["wet"]["i_bat"])
        color = COPPER if v == V_WORST_CURRENT else NEUTRAL
        ax.barh(y, worst["wet"]["i_bat"] * 1e3, height=0.6, color=color,
                edgecolor="none", alpha=1.0 if v == V_WORST_CURRENT else 0.55,
                zorder=3)
        ax.annotate(f"{worst['wet']['i_bat'] * 1e3:.2f} mA",
                    (worst["wet"]["i_bat"] * 1e3 + 0.4, y), va="center",
                    fontsize=8.5, color=INK, zorder=4)
    ax.axvline(NFR003 * 1e3, color=MUTED, linestyle=(0, (4, 3)), linewidth=1.0)
    ax.annotate("NFR-003 limit\n30 mA", (NFR003 * 1e3, 0.995),
                xycoords=("data", "axes fraction"), textcoords="offset points",
                xytext=(5, -2), fontsize=7.5, color=MUTED, ha="left", va="top")
    ax.set_xlim(0, NFR003 * 1e3 * 1.2)
    ax.set_ylim(0.3, len(corners) + 0.8)
    ax.set_yticks(range(1, len(corners) + 1))
    ax.set_yticklabels([corner_label(v, t) for v, t in reversed(corners)],
                       fontsize=8.5)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    for lab in ax.get_xticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(8.5)
    ax.set_xlabel("Total battery current during alarm (mA), worst tolerance case",
                  fontsize=9.5)
    ax.set_title("Alarm current stays inside NFR-003 at every corner",
                 fontsize=10.5, fontweight="bold", color=INK, pad=10)

    # Panel B - voltage across the buzzer stand-in
    ax = axes[1]
    ax.axhspan(0, V_BUZZER_CONCERN, color=GRID, zorder=1)
    ax.annotate("most active buzzers do not run below ≈ 1.5 V\n"
                "(marker for component selection, not a requirement)",
                (1.93, V_BUZZER_CONCERN), textcoords="offset points",
                xytext=(0, -6), fontsize=7.5, color=MUTED, ha="left", va="top")
    for temp, color, lw in ((5.0, COPPER, 2.2), (25.0, NEUTRAL, 1.8),
                            (40.0, LIGHT, 1.8)):
        ys = []
        for v in V_NOMINAL:
            sel = [r for (vv, tt, _), r in rows.items()
                   if vv == v and tt == temp]
            ys.append(min(s["wet"]["v_across"] for s in sel))
        ax.plot(V_NOMINAL, ys, color=color, linewidth=lw, marker="o",
                markersize=4.5, solid_capstyle="round", zorder=3,
                label=f"{temp:.0f} °C")
        # Only the 2.0 V column is labelled: it is the one in question, and the
        # three temperature curves converge too closely elsewhere to label.
        ax.annotate(f"{ys[0]:.2f} V", (V_NOMINAL[0], ys[0]),
                    textcoords="offset points", xytext=(8, -3), fontsize=8,
                    color=color, ha="left", va="center")
    ax.set_xticks(V_NOMINAL)
    ax.set_xlim(1.9, 3.4)
    ax.set_ylim(0, 3.0)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(mono)
        lab.set_fontsize(8.5)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_xlabel("V_BAT", fontsize=9.5)
    ax.set_ylabel("Voltage across the buzzer stand-in during alarm (V)",
                  fontsize=9.5)
    ax.legend(loc="lower right", frameon=False, fontsize=8, labelcolor=INK,
              handlelength=1.8, borderaxespad=1.0)
    ax.set_title("…but the buzzer drive at 2.0 V does not improve at any corner",
                 fontsize=10.5, fontweight="bold", color=INK, pad=10)

    fig.suptitle("SIM-06c — Alarm stage over supply, temperature and "
                 "±5 % resistor tolerance", fontsize=11.5, fontweight="bold",
                 color=INK)
    footer(fig, "R_probe = 300 Ω (maximum wet), buzzer = 130 Ω per MA-002")
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(OUTDIR / "sim-06-alarm.png")
    plt.close(fig)


# --------------------------------------------------------------------------
# Reporting
# --------------------------------------------------------------------------


def report_band(rows, cases):
    print("\n### SIM-06a — detection band\n")
    print("Worst case over all corners and tolerance cases (driver attached):\n")
    att = {k: r for k, r in rows.items() if r["attached"]}
    worst_tr = min(att.values(), key=lambda r: r["r_trigger"])
    worst_rl = max(att.values(), key=lambda r: r["r_release"])
    worst_hy = min(att.values(), key=lambda r: r["hyst_mv"])
    print(f"- lowest trigger  : {fmt_r(worst_tr['r_trigger'])} at "
          f"{corner_label(worst_tr['vbat'], worst_tr['temp'])}, TC {worst_tr['tc']}, "
          f"β = {worst_tr['bf']} — FR-001 landmark is {fmt_r(R_TRIGGER_MAX)} "
          f"({worst_tr['r_trigger'] / R_TRIGGER_MAX:.2f}× margin)")
    print(f"- highest release : {fmt_r(worst_rl['r_release'])} at "
          f"{corner_label(worst_rl['vbat'], worst_rl['temp'])}, TC {worst_rl['tc']}, "
          f"β = {worst_rl['bf']} — FR-002 landmark is {fmt_r(R_OFF_MIN)} "
          f"({R_OFF_MIN / worst_rl['r_release']:.2f}× margin)")
    # Reference for the hysteresis is this sweep's own supply corner. SIM-02's
    # 165 mV was measured without Csense, which changes what the sense node
    # does during the snap, so the two figures are not the same measurement.
    ref = min(r["hyst_mv"] for (v, t, _), r in att.items()
              if v == 3.0 and t == 25.0)
    print(f"- narrowest hyst. : {worst_hy['hyst_mv']:.1f} mV "
          f"(ratio ×{worst_hy['hyst_ratio']:.3f}) at "
          f"{corner_label(worst_hy['vbat'], worst_hy['temp'])}, "
          f"TC {worst_hy['tc']}, β = {worst_hy['bf']} — "
          f"{worst_hy['hyst_mv'] / ref * 100:.0f} % of the {ref:.0f} mV this "
          f"sweep measures at its own 3.0 V / 25 °C corner")
    bad_2m = [r for r in att.values() if r["on_at_2m"]]
    bad_200k = [r for r in att.values() if not r["on_at_200k"]]
    print(f"- FR-002 read at the ramp start (2 MΩ): "
          f"{'FAIL in ' + str(len(bad_2m)) + ' runs' if bad_2m else 'off in all '
             + str(len(att)) + ' runs'}")
    print(f"- FR-001 read at the 200 kΩ landmark : "
          f"{'FAIL in ' + str(len(bad_200k)) + ' runs' if bad_200k else 'on in all '
             + str(len(att)) + ' runs'}")
    multi = [r for r in att.values() if r["n_wetting"] != 1 or r["n_drying"] != 1]
    print(f"- transitions per crossing           : "
          f"{'not 1 in ' + str(len(multi)) + ' runs' if multi else 'exactly 1 in all '
             + str(len(att)) + ' runs'}")

    unusable = [r for r in att.values() if not r["usable_hysteresis"]]
    print(f"- hysteresis usable (wider than the transition itself): "
          f"{len(att) - len(unusable)} of {len(att)} runs; the "
          f"{len(unusable)} that fail are all at "
          f"{sorted({r['vbat'] for r in unusable})} V")

    print("\nPer corner. Threshold columns are the envelope over all tolerance "
          "cases; the remaining columns come from the single worst run in that "
          "corner:\n")
    print("| Corner | R_trigger | R_release | Hysteresis | Transition width "
          "| Output swing | Hysteresis usable |")
    print("| ------ | --------: | --------: | ---------: | ---------------: "
          "| -----------: | ----------------- |")
    for v in V_NOMINAL:
        for t in T_NOMINAL:
            sel = [r for (vv, tt, _), r in att.items() if vv == v and tt == t]
            lo = min(s["r_trigger"] for s in sel)
            hi = max(s["r_release"] for s in sel)
            hy = min(sel, key=lambda r: r["hyst_mv"])
            sw = min(sel, key=lambda r: r["v_swing"])
            ok = all(s["usable_hysteresis"] for s in sel)
            print(f"| {corner_label(v, t)} | {fmt_r(lo)} | {fmt_r(hi)} "
                  f"| {hy['hyst_mv']:.0f} mV (×{hy['hyst_ratio']:.2f}) "
                  f"| {hy['snap_dec']:.3f} dec vs {hy['hyst_dec']:.3f} dec "
                  f"| {sw['v_swing'] * 1e3:.0f} mV "
                  f"| {'yes' if ok else '**no**'} |")

    print("\nDriver load: what attaching the Darlington costs "
          "(nominal tolerance, β = 40):\n")
    print("| Corner | R_trigger att/det | R_release att/det | Hysteresis att/det "
          "| V_OH att/det |")
    print("| ------ | ----------------- | ----------------- | ------------------ "
          "| ------------ |")
    for v in V_NOMINAL:
        for t in T_NOMINAL:
            a = [r for (vv, tt, _), r in rows.items()
                 if vv == v and tt == t and r["attached"] and r["tc"] == 0
                 and r["bf"] == 40][0]
            d = [r for (vv, tt, _), r in rows.items()
                 if vv == v and tt == t and not r["attached"] and r["tc"] == 0
                 and r["bf"] == 40][0]
            print(f"| {corner_label(v, t)} "
                  f"| {fmt_r(a['r_trigger'])} / {fmt_r(d['r_trigger'])} "
                  f"| {fmt_r(a['r_release'])} / {fmt_r(d['r_release'])} "
                  f"| {a['hyst_mv']:.0f} / {d['hyst_mv']:.0f} mV "
                  f"| {a['v_oh']:.2f} / {d['v_oh']:.2f} V |")

    nom = [r for (v, t, _), r in rows.items()
           if v == 3.0 and t == 25.0 and not r["attached"] and r["tc"] == 0
           and r["bf"] == 40][0]
    print(f"\nCross-check against SIM-02 (3.0 V, 25 °C, nominal, β = 40, "
          f"driver detached): trigger {fmt_r(nom['r_trigger'])} vs "
          f"{fmt_r(SIM02_TRIGGER)} ({(nom['r_trigger'] / SIM02_TRIGGER - 1) * 100:+.1f} %), "
          f"release {fmt_r(nom['r_release'])} vs {fmt_r(SIM02_RELEASE)} "
          f"({(nom['r_release'] / SIM02_RELEASE - 1) * 100:+.1f} %)")


def report_standby(rows):
    print("\n### SIM-06b — standby current\n")
    worst = max(rows.values(), key=lambda r: r["i_total"])
    print(f"Worst corner: **{worst['i_total'] * 1e6:.2f} µA** at "
          f"{corner_label(worst['vbat'], worst['temp'])}, TC {worst['tc']}, "
          f"β = {worst['bf']} — {worst['i_total'] / NFR002 * 100:.1f} % of the "
          f"NFR-002 limit, {worst['i_total'] / D006_TOTAL * 100:.1f} % of the "
          f"D-006 planned total\n")
    print("| Corner | Sense | Chain | Q2 branch | Driver | **Total** | of NFR-002 |")
    print("| ------ | ----: | ----: | --------: | -----: | --------: | ---------: |")
    for v in V_NOMINAL:
        for t in T_NOMINAL:
            sel = [r for (vv, tt, _), r in rows.items() if vv == v and tt == t]
            w = max(sel, key=lambda r: r["i_total"])
            print(f"| {corner_label(v, t)} | {w['i_sense'] * 1e6:.2f} µA "
                  f"| {w['i_chain'] * 1e6:.2f} µA | {w['i_q2'] * 1e6:.2f} µA "
                  f"| {w['i_driver'] * 1e6:.2f} µA "
                  f"| **{w['i_total'] * 1e6:.2f} µA** "
                  f"| {w['i_total'] / NFR002 * 100:.1f} % |")

    print("\nD-006 rows at the worst corner "
          f"({corner_label(worst['vbat'], worst['temp'])}, TC {worst['tc']}, "
          f"β = {worst['bf']}):\n")
    print("| Branch | Budget | Simulated | Verdict |")
    print("| ------ | -----: | --------: | ------- |")
    chain = worst["i_chain"] + worst["i_q2"]
    for label, budget, value in (
        ("Schmitt bias chain", D006_CHAIN, chain),
        ("Sense path, dry state", D006_SENSE, worst["i_sense"]),
        ("Driver stage off-leakage", D006_DRIVER, worst["i_driver"]),
        ("**Planned total**", D006_TOTAL, worst["i_total"]),
    ):
        verdict = (f"**{budget / value:.1f}× under**" if value <= budget
                   else f"**exceeded by {value / budget:.2f}×**")
        print(f"| {label} | ≤ {budget * 1e6:.0f} µA | {value * 1e6:.2f} µA "
              f"| {verdict} |")

    worst_drv = max(rows.values(), key=lambda r: r["i_driver"])
    print(f"\nWorst driver off-leakage anywhere in the sweep: "
          f"{worst_drv['i_driver'] * 1e6:.2f} µA at "
          f"{corner_label(worst_drv['vbat'], worst_drv['temp'])}, "
          f"TC {worst_drv['tc']}, β = {worst_drv['bf']} "
          f"(D-006 row: ≤ {D006_DRIVER * 1e6:.0f} µA)")
    at_33 = [r for r in rows.values()
             if r["vbat"] == 3.3 and r["temp"] == 25.0 and r["tc"] == 0
             and r["bf"] == 40][0]
    print(f"Cross-check against SIM-03 (3.3 V, 25 °C, nominal, β = 40): "
          f"{at_33['i_total'] * 1e6:.2f} µA vs {SIM03_TOTAL_33 * 1e6:.2f} µA "
          f"({(at_33['i_total'] / SIM03_TOTAL_33 - 1) * 100:+.1f} %, "
          f"the difference is the driver stage SIM-03 did not have)")


def report_alarm(rows):
    print("\n### SIM-06c — alarm stage\n")
    worst_i = max(rows.values(), key=lambda r: r["wet"]["i_bat"])
    worst_t = max(rows.values(), key=lambda r: r["t_response"])
    worst_v = min(rows.values(), key=lambda r: r["wet"]["v_across"])
    worst_off = max(rows.values(), key=lambda r: r["off"]["i_buzz"])
    print(f"- highest alarm current : {worst_i['wet']['i_bat'] * 1e3:.2f} mA at "
          f"{corner_label(worst_i['vbat'], worst_i['temp'])}, TC {worst_i['tc']}, "
          f"β = {worst_i['bf']} — NFR-003 limit is {NFR003 * 1e3:.0f} mA "
          f"({worst_i['wet']['i_bat'] / NFR003 * 100:.0f} % used)")
    print(f"- slowest response      : {worst_t['t_response'] * 1e3:.1f} ms at "
          f"{corner_label(worst_t['vbat'], worst_t['temp'])}, TC {worst_t['tc']}, "
          f"β = {worst_t['bf']} — FR-007 bound is {FR007:.0f} s "
          f"({worst_t['t_response'] / FR007 * 100:.2f} % used)")
    print(f"- lowest buzzer voltage : {worst_v['wet']['v_across']:.3f} V at "
          f"{corner_label(worst_v['vbat'], worst_v['temp'])}, TC {worst_v['tc']}, "
          f"β = {worst_v['bf']}")
    print(f"- worst off-state leak  : {worst_off['off']['i_buzz'] * 1e6:.2f} µA at "
          f"{corner_label(worst_off['vbat'], worst_off['temp'])}, "
          f"TC {worst_off['tc']}, β = {worst_off['bf']} "
          f"(D-006 row: ≤ {D006_DRIVER * 1e6:.0f} µA)")

    print("\nPer corner, worst tolerance case:\n")
    print("| Corner | Alarm current | Buzzer voltage | Response | Release "
          "| Off-state leak |")
    print("| ------ | ------------: | -------------: | -------: | ------: "
          "| -------------: |")
    for v in V_NOMINAL:
        for t in T_NOMINAL:
            sel = [r for (vv, tt, _), r in rows.items() if vv == v and tt == t]
            i_w = max(sel, key=lambda r: r["wet"]["i_bat"])
            v_w = min(sel, key=lambda r: r["wet"]["v_across"])
            t_w = max(sel, key=lambda r: r["t_response"])
            r_w = max(sel, key=lambda r: r["t_release"])
            o_w = max(sel, key=lambda r: r["off"]["i_buzz"])
            print(f"| {corner_label(v, t)} | {i_w['wet']['i_bat'] * 1e3:.2f} mA "
                  f"| {v_w['wet']['v_across']:.3f} V "
                  f"| {t_w['t_response'] * 1e3:.1f} ms "
                  f"| {r_w['t_release'] * 1e3:.1f} ms "
                  f"| {o_w['off']['i_buzz'] * 1e6:.2f} µA |")

    print("\nWhere the battery voltage goes during alarm "
          "(worst tolerance case per corner, maximum wet):\n")
    print("| Corner | V_BAT | Protection diode | Darlington V_CE | Buzzer |")
    print("| ------ | ----: | ---------------: | --------------: | -----: |")
    for v in V_NOMINAL:
        for t in T_NOMINAL:
            sel = [r for (vv, tt, _), r in rows.items() if vv == v and tt == t]
            w = min(sel, key=lambda r: r["wet"]["v_across"])
            print(f"| {corner_label(v, t)} | {v:.1f} V "
                  f"| {w['wet']['v_diode']:.3f} V | {w['wet']['v_ce']:.3f} V "
                  f"| {w['wet']['v_across']:.3f} V |")

    # SIM-05's headline figures are all from its β = 300 column, so the
    # cross-check has to use the same one.
    nom = [r for r in rows.values()
           if r["vbat"] == 3.3 and r["temp"] == 25.0 and r["tc"] == 0
           and r["bf"] == 300][0]
    nom20 = [r for r in rows.values()
             if r["vbat"] == 2.0 and r["temp"] == 25.0 and r["tc"] == 0
             and r["bf"] == 300][0]
    print(f"\nCross-check against SIM-05 (nominal, β = 300): alarm current at "
          f"3.3 V {nom['wet']['i_bat'] * 1e3:.2f} mA vs "
          f"{SIM05_ALARM_33 * 1e3:.2f} mA; buzzer voltage at 2.0 V "
          f"{nom20['wet']['v_across']:.3f} V vs {SIM05_VBUZZ_20:.2f} V; "
          f"response at 2.0 V {nom20['t_response'] * 1e3:.1f} ms vs "
          f"{SIM05_RESP_20 * 1e3:.1f} ms")


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    band, band_cases = load_band()
    standby, _ = load_standby()
    alarm, _ = load_alarm()

    paths = [export_band(band), export_standby(standby), export_alarm(alarm)]

    report_band(band, band_cases)
    report_standby(standby)
    report_alarm(alarm)

    mono = style()
    plot_band(band, mono)
    plot_standby(standby, mono)
    plot_alarm(alarm, mono)
    paths += [OUTDIR / "sim-06-band.png", OUTDIR / "sim-06-standby.png",
              OUTDIR / "sim-06-alarm.png"]

    for p in paths:
        print(f"wrote: {p.relative_to(REPO)}", file=sys.stderr)


if __name__ == "__main__":
    main()
