#!/usr/bin/env bash
# Run one LTspice simulation from its .asc schematic, headless, reproducibly.
#
# Usage:
#   LTSPICE_EXE="/path/to/LTspice.exe" [WINEPREFIX=...] \
#     tools/simulation/run-sim.sh hardware/simulation/sim-01-sense-divider.asc
#
# LTspice runs under Wine (LTspice for Windows). LTSPICE_EXE must point to
# LTspice.exe inside the Wine prefix; WINEPREFIX selects the prefix if it is
# not the default one.
#
# What this script does, and why:
#   1. Netlists the .asc  (LTspice -netlist).
#   2. Strips auto-added ".lib <absolute path>" lines that do not point into
#      LTspice's shipped component library (lib\cmp). LTspice inserts .lib
#      lines for every library it knows on the local machine, including
#      personal user libraries. Sims in this repository must not depend on
#      machine-local libraries: every non-shipped model is embedded in the
#      .asc as a local .model directive (see MA-005 in
#      docs/03-hardware/simulation-plan.md). Stripping enforces that rule.
#   3. Runs the filtered netlist in batch mode with ASCII .raw output
#      (LTspice -b -ascii) -> <name>.raw + <name>.log.
#   4. Rewrites absolute Wine paths (Z:\..., C:\...) in the .log so the log
#      can be committed as simulation evidence (repository rule: no absolute
#      local paths in committed files).
#
# The .asc stays the editable source of record; .net and .raw are generated
# artifacts and are gitignored.

set -euo pipefail

if [ $# -ne 1 ] || [ "${1##*.}" != "asc" ]; then
    echo "usage: $0 <schematic.asc>" >&2
    exit 2
fi
if [ -z "${LTSPICE_EXE:-}" ] || [ ! -f "$LTSPICE_EXE" ]; then
    echo "error: set LTSPICE_EXE to the path of LTspice.exe (inside its Wine prefix)" >&2
    exit 2
fi

asc=$(realpath "$1")
dir=$(dirname "$asc")
base=$(basename "$asc" .asc)
cd "$dir"

# 1. Netlist. LTspice may exit non-zero while scanning broken machine-local
#    libraries, so judge success by the produced file, not the exit code.
rm -f "$base.net" "$base.raw" "$base.log"
wine "$LTSPICE_EXE" -netlist "$base.asc" >/dev/null 2>&1 || true
if [ ! -s "$base.net" ]; then
    echo "error: netlist generation failed for $base.asc" >&2
    exit 1
fi

# 2. Keep only .lib lines that point into LTspice's shipped lib\cmp.
awk '{ if ($0 ~ /^\.lib [A-Za-z]:\\/ && $0 !~ /\\lib\\cmp\\/) next; print }' \
    "$base.net" > "$base.net.tmp" && mv "$base.net.tmp" "$base.net"

# 3. Batch run with ASCII waveform output.
wine "$LTSPICE_EXE" -b -ascii "$base.net" >/dev/null 2>&1 || true
if [ ! -s "$base.raw" ]; then
    echo "error: simulation produced no data; see $base.log" >&2
    exit 1
fi

# 4. Sanitize absolute Wine paths in the committable log.
winrepo="Z:$(pwd -P | tr '/' '\\')"
sed -i \
    -e "s|$(printf '%s' "$winrepo" | sed 's/[\\]/\\\\/g')\\\\||g" \
    -e 's|[A-Za-z]:\\\\users\\\\[^\\ ]*\\\\AppData\\\\Local\\\\LTspice|<LTspice>|g' \
    -e 's|[A-Za-z]:\\[^ ]*\\lib\\cmp\\|<LTspice>\\lib\\cmp\\|g' \
    "$base.log"

echo "ok: $dir/$base.raw"
