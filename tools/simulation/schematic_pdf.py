#!/usr/bin/env python3
"""Render every LTspice schematic in hardware/simulation/ onto one PDF page.

LTspice has no headless export, so the .asc sources are drawn directly: wires,
symbol geometry taken from LTspice's own .asy library, net labels, ground
flags, component names and values.

Usage:
  LTSPICE_SYM="<wine prefix>/drive_c/users/<user>/AppData/Local/LTspice/lib/sym" \
    python tools/simulation/schematic_pdf.py [-o docs/images/simulation-schematics.pdf]

LTSPICE_SYM must point at LTspice's symbol directory. It is passed in rather
than hard-coded for the same reason run-sim.sh takes LTSPICE_EXE: no absolute
local path may appear in a committed file of this public repository.

What is drawn and what is not: the sheet shows the circuits and the analysis
directives (.op/.tran/.dc/.step). The long explanatory comments, the .param
tables and the .model cards are deliberately left out - at eight schematics per
page they would be unreadable, and they belong to the .asc sources, which stay
the editable record. Nothing here replaces those sources.

Plot styling follows the MawjaLab document style (light surface): neutrals plus
the single copper accent; IBM Plex fonts, Plex Mono for every schematic label.
"""

import argparse
import os
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse

REPO = Path(__file__).resolve().parents[2]
SIMDIR = REPO / "hardware" / "simulation"
DEFAULT_OUT = REPO / "docs" / "images" / "simulation-schematics.pdf"

SURFACE = "#FAFAF7"
INK = "#22262B"
MUTED = "#6E767E"
GRID = "#E5E3DE"
COPPER = "#B85C1F"
NEUTRAL = "#565D64"

# LTspice schematic units. One grid square is 16 units; symbol bodies are ~64
# units tall. Text is drawn at a fixed size in schematic units so that every
# panel keeps the same visual weight no matter how far it had to be scaled.
# Smaller than LTspice's own size-2 text: eight schematics share one sheet, and
# the dense stages put component labels close together.
TEXT_UNITS = 13.0
WIRE_LW = 1.0
DOT_R = 3.2

# Symbol placement transforms. Only R0 occurs in this project, but a schematic
# edited later may not be, and a silently wrong rotation would be a wrong
# circuit rather than a cosmetic defect.
TRANSFORMS = {
    "R0": lambda x, y: (x, y),
    "R90": lambda x, y: (-y, x),
    "R180": lambda x, y: (-x, -y),
    "R270": lambda x, y: (y, -x),
    "M0": lambda x, y: (-x, y),
    "M90": lambda x, y: (y, x),
    "M180": lambda x, y: (x, -y),
    "M270": lambda x, y: (-y, -x),
}

# The analysis directive is short and belongs on the sheet. Sweep lists,
# .param tables, .model cards and .save lines are setup detail: some of them
# run to hundreds of characters and would swamp the page, so .step is reduced
# to a count and the rest stays in the source.
ANALYSIS_RE = re.compile(r"^\.(op|tran|dc|ac|noise)\b", re.I)
STEP_RE = re.compile(r"^\.step\b", re.I)


def parse_asy(path):
    """Symbol geometry: line segments, circles, label windows and pins."""
    sym = dict(lines=[], circles=[], windows={}, pins=[])
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        f = raw.split()
        if not f:
            continue
        kind = f[0].upper()
        if kind == "LINE" and len(f) >= 6:
            sym["lines"].append(tuple(int(v) for v in f[2:6]))
        elif kind == "RECTANGLE" and len(f) >= 6:
            x1, y1, x2, y2 = (int(v) for v in f[2:6])
            sym["lines"] += [(x1, y1, x2, y1), (x2, y1, x2, y2),
                             (x2, y2, x1, y2), (x1, y2, x1, y1)]
        elif kind in ("CIRCLE", "ARC") and len(f) >= 6:
            # An arc is drawn as its full ellipse: the two extra point pairs
            # that bound it are omitted, which is visible only on symbols this
            # project does not use.
            sym["circles"].append(tuple(int(v) for v in f[2:6]))
        elif kind == "WINDOW" and len(f) >= 5:
            sym["windows"][int(f[1])] = (int(f[2]), int(f[3]), f[4])
        elif kind == "PIN" and len(f) >= 3:
            sym["pins"].append((int(f[1]), int(f[2])))
    return sym


def parse_asc(path):
    """One schematic: wires, flags, placed symbols, text and the title line."""
    asc = dict(wires=[], flags=[], symbols=[], analysis=[], nsteps=0, title=None)
    cur = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        f = raw.split()
        if not f:
            continue
        kind = f[0].upper()
        if kind == "WIRE" and len(f) >= 5:
            asc["wires"].append(tuple(int(v) for v in f[1:5]))
        elif kind == "FLAG" and len(f) >= 4:
            asc["flags"].append((int(f[1]), int(f[2]), f[3]))
        elif kind == "SYMBOL" and len(f) >= 5:
            cur = dict(name=f[1], x=int(f[2]), y=int(f[3]), rot=f[4], attrs={})
            asc["symbols"].append(cur)
        elif kind == "SYMATTR" and cur is not None and len(f) >= 3:
            cur["attrs"][f[1]] = " ".join(f[2:])
        elif kind == "TEXT" and len(f) >= 6:
            # TEXT <x> <y> <justification> <size> <body>; the body starts after
            # five whitespace-separated fields and may itself contain spaces.
            body = raw.split(None, 5)[5]
            if body.startswith("!"):
                for line in body[1:].split("\\n"):
                    line = line.strip()
                    if ANALYSIS_RE.match(line):
                        asc["analysis"].append(line)
                    elif STEP_RE.match(line):
                        asc["nsteps"] += 1
            elif body.startswith(";") and asc["title"] is None:
                asc["title"] = body[1:].strip()
    return asc


def placed_geometry(sym, symbol):
    """Symbol geometry moved and rotated into schematic coordinates."""
    tf = TRANSFORMS.get(symbol["rot"].upper())
    if tf is None:  # e.g. a mirrored rotation LTspice writes as "M90"
        raise SystemExit(f"unknown symbol rotation {symbol['rot']!r}")
    ox, oy = symbol["x"], symbol["y"]

    def place(x, y):
        dx, dy = tf(x, y)
        return ox + dx, oy + dy

    lines = [place(x1, y1) + place(x2, y2) for x1, y1, x2, y2 in sym["lines"]]
    circles = [place(x1, y1) + place(x2, y2) for x1, y1, x2, y2 in sym["circles"]]
    pins = [place(x, y) for x, y in sym["pins"]]
    windows = {n: place(x, y) + (just,) for n, (x, y, just) in sym["windows"].items()}
    return lines, circles, pins, windows


def collect(asc, symbols):
    """Everything to draw for one schematic, in schematic coordinates."""
    art = dict(lines=[], circles=[], labels=[], flags=[], dots=[])
    degree = {}

    def bump(p):
        degree[p] = degree.get(p, 0) + 1

    for x1, y1, x2, y2 in asc["wires"]:
        art["lines"].append((x1, y1, x2, y2))
        bump((x1, y1))
        bump((x2, y2))

    for symbol in asc["symbols"]:
        sym = symbols[symbol["name"]]
        lines, circles, pins, windows = placed_geometry(sym, symbol)
        art["lines"] += lines
        art["circles"] += circles
        for p in pins:
            bump(p)
        # WINDOW 0 is the instance name, WINDOW 3 the value. If a symbol
        # carries no window for one of them, LTspice places it next to the
        # body; the same fallback is used here.
        for wid, key in ((0, "InstName"), (3, "Value")):
            text = symbol["attrs"].get(key)
            if not text:
                continue
            if wid in windows:
                x, y, just = windows[wid]
            else:
                x, y, just = symbol["x"] + 40, symbol["y"] + 20 + 20 * wid, "Left"
            art["labels"].append((x, y, text, just, wid == 0))

    for x, y, name in asc["flags"]:
        art["flags"].append((x, y, name))
        bump((x, y))

    # A junction dot belongs where three or more segments meet; two segments
    # are a corner or a pin connection and LTspice draws no dot there either.
    art["dots"] = [p for p, n in degree.items() if n >= 3]
    return art


def bbox(art):
    xs, ys = [], []
    for x1, y1, x2, y2 in art["lines"] + art["circles"]:
        xs += [x1, x2]
        ys += [y1, y2]
    for x, y, *_ in art["labels"] + art["flags"]:
        xs.append(x)
        ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def draw_ground(ax, x, y, lw):
    """LTspice ground flag: a stub and three shortening bars."""
    ax.add_line(Line2D([x, x], [-y, -(y + 6)], color=INK, lw=lw,
                       solid_capstyle="round"))
    for dy, half in ((6, 12), (10, 7), (14, 3)):
        ax.add_line(Line2D([x - half, x + half], [-(y + dy)] * 2, color=INK,
                           lw=lw, solid_capstyle="round"))


def render(ax, asc, symbols, mono, panel_pt_per_unit):
    """Draw one schematic into one axes."""
    art = collect(asc, symbols)
    lw = WIRE_LW
    for x1, y1, x2, y2 in art["lines"]:
        ax.add_line(Line2D([x1, x2], [-y1, -y2], color=INK, lw=lw,
                           solid_capstyle="round"))
    for x1, y1, x2, y2 in art["circles"]:
        ax.add_patch(Ellipse((((x1 + x2) / 2), -((y1 + y2) / 2)),
                             abs(x2 - x1), abs(y2 - y1), fill=False,
                             edgecolor=INK, lw=lw))
    for x, y in art["dots"]:
        ax.add_patch(Ellipse((x, -y), DOT_R * 2, DOT_R * 2, color=INK, lw=0))

    fs = TEXT_UNITS * panel_pt_per_unit
    for x, y, text, just, is_name in art["labels"]:
        # Reference designators in ink, values in the neutral grey. Copper is
        # a rare accent in this identity, not a label colour - a sheet of eight
        # schematics would otherwise be almost entirely copper.
        # Long values - behavioural expressions, parameterised resistors - are
        # scaled down so they stay inside their component's own space instead
        # of running into the next designator.
        scale = 1.0 if is_name else min(1.0, 11 / max(len(text), 1))
        ax.text(x, -y, text, fontproperties=mono, fontsize=fs * max(scale, 0.62),
                color=INK if is_name else NEUTRAL,
                ha="right" if just == "Right" else "left", va="center")
    for x, y, name in art["flags"]:
        if name == "0":
            draw_ground(ax, x, y, lw)
        else:
            ax.text(x, -(y - 8), name, fontproperties=mono, fontsize=fs,
                    color=NEUTRAL, ha="center", va="bottom")

    x0, y0, x1_, y1_ = bbox(art)
    pad_x = 0.06 * (x1_ - x0) + 30
    pad_y = 0.10 * (y1_ - y0) + 30
    ax.set_xlim(x0 - pad_x, x1_ + pad_x)
    ax.set_ylim(-(y1_ + pad_y), -(y0 - pad_y))
    ax.set_aspect("equal")
    ax.axis("off")


def panel_scale(fig, ax, asc, symbols):
    """Points per schematic unit once the panel is fitted to the circuit.

    Text has to scale with the drawing, otherwise a schematic that needed more
    shrinking to fit would come out with proportionally larger labels.
    """
    art = collect(asc, symbols)
    x0, _, x1_, _ = bbox(art)
    width_units = (x1_ - x0) * 1.12 + 60
    width_pt = ax.get_window_extent().width / fig.dpi * 72
    return width_pt / width_units


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-o", "--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--symbols", type=Path,
                    default=Path(os.environ["LTSPICE_SYM"])
                    if os.environ.get("LTSPICE_SYM") else None)
    args = ap.parse_args()
    if args.symbols is None or not args.symbols.is_dir():
        sys.exit("error: set LTSPICE_SYM (or --symbols) to LTspice's lib/sym "
                 "directory inside its Wine prefix")

    ascs = sorted(SIMDIR.glob("*.asc"))
    if not ascs:
        sys.exit(f"error: no .asc files in {SIMDIR.relative_to(REPO)}")
    parsed = [(p, parse_asc(p)) for p in ascs]

    needed = {s["name"] for _, a in parsed for s in a["symbols"]}
    symbols = {}
    for name in sorted(needed):
        f = args.symbols / f"{name}.asy"
        if not f.is_file():
            sys.exit(f"error: symbol {name}.asy not found in {args.symbols}")
        symbols[name] = parse_asy(f)

    plt.rcParams.update({
        "font.family": "IBM Plex Sans",
        "text.color": INK,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "pdf.fonttype": 42,  # embed TrueType, so the PDF is not font-dependent
    })
    mono = font_manager.FontProperties(family=["IBM Plex Mono", "DejaVu Sans Mono"])

    # A3 portrait, 2 x 4. The cell aspect (~1.4:1) is close to the aspect of
    # the schematics themselves, so each drawing fills its cell instead of
    # shrinking to fit a mismatched one.
    ncols, nrows = 2, (len(parsed) + 1) // 2
    fig = plt.figure(figsize=(11.69, 16.54), dpi=200)
    gs = fig.add_gridspec(nrows, ncols, left=0.02, right=0.98,
                          top=0.912, bottom=0.03, wspace=0.05, hspace=0.16)

    axes = []
    for i, (path, asc) in enumerate(parsed):
        ax = fig.add_subplot(gs[i // ncols, i % ncols])
        ax.axis("off")
        axes.append((ax, path, asc))
    fig.canvas.draw()  # window extents are only valid after a draw

    for ax, path, asc in axes:
        render(ax, asc, symbols, mono, panel_scale(fig, ax, asc, symbols))
        # Title above the panel: the SIM ID and name from the schematic's own
        # first comment line, with the source-path suffix stripped.
        title = (asc["title"] or path.stem)
        title = re.sub(r"\s*\(docs/.*?\)\s*$", "", title)
        title = title.replace("MawjaLab -- A1 Water Leak Detector -- ", "")
        ax.set_title(title, fontsize=10.5, fontweight="bold", color=INK,
                     pad=17)
        # Source file and analysis on one centred line under the title, so
        # neither can collide with the other on a narrow panel.
        parts = [path.name] + asc["analysis"]
        if asc["nsteps"]:
            parts.append(f"{asc['nsteps']} nested .step")
        subtitle = "   ·   ".join(parts)
        ax.annotate(subtitle, (0.5, 1.0), xycoords="axes fraction",
                    textcoords="offset points", xytext=(0, 5), fontsize=6.5,
                    color=MUTED, ha="center", va="bottom",
                    fontproperties=mono)

    fig.suptitle("MawjaLab — A1 Water Leak Detector — LTspice simulation "
                 "schematics", fontsize=15, fontweight="bold", color=INK,
                 y=0.982)
    fig.text(0.5, 0.958,
             "Circuits and analysis directives as simulated. Explanatory "
             "annotations, .param tables and .model cards are omitted for "
             "legibility — the .asc files in hardware/simulation/ remain the "
             "editable source of record.",
             ha="center", fontsize=8, color=MUTED)
    fig.text(0.975, 0.018, "Simulated · LTspice · mawjalab.com", ha="right",
             fontsize=7.5, color=MUTED)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out, format="pdf")
    plt.close(fig)
    print(f"wrote: {args.out.relative_to(REPO)} "
          f"({len(parsed)} schematics on one page)", file=sys.stderr)


if __name__ == "__main__":
    main()
