#!/usr/bin/env bash
# Collect the results of one LibreLane run, stage by stage: a results table and layout pictures.
# Easiest: ./cn pictures lab09   (runs this inside the LibreLane container for you)
# By hand, inside the LibreLane container, from pd/work/<id>:
#     bash ../../capture_stages.sh lab09_m1_p10p0     (any folder name under runs/)
# Output: stage_capture_<tag>/ with results.txt (table for your lab sheet), stage_metrics.json and PNG pictures.
set -u
TAG="${1:-}"
[ -n "$TAG" ] || { echo "Usage: bash ../../capture_stages.sh <run-tag>   (a folder name under runs/, e.g. lab09_m1_p10p0)"; ls runs 2>/dev/null; exit 1; }
TOOLS="$(cd "$(dirname "$0")" && pwd)"
RUN="runs/$TAG"
[ -d "$RUN" ] || { echo "ERROR: no $RUN here. cd to pd/work/<id> first."; exit 1; }
PDKDIR=""
for d in "${PDK_ROOT:-}" "$HOME/.ciel" /root/.ciel; do
  [ -n "$d" ] && [ -d "$d" ] && PDKDIR="$(find -L "$d" -maxdepth 6 -type d -name sky130A 2>/dev/null | head -1)" && [ -n "$PDKDIR" ] && break
done
[ -n "$PDKDIR" ] || PDKDIR="$(find / -maxdepth 7 -type d -name sky130A -path '*ciel*' 2>/dev/null | head -1)"
echo "PDK: ${PDKDIR:-not found (pictures will have no cell outlines)}"
klayout -b -r "$TOOLS/capture_stages.py" -rd run="$RUN" -rd out="stage_capture_$TAG" -rd pdk="$PDKDIR"
ls -la "stage_capture_$TAG"
