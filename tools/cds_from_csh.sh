#!/usr/bin/env bash
# Turn a lab's Cadence csh setup file into a bash file, so ./cn (bash) sees the same tools.
# Usage:  bash tools/cds_from_csh.sh /path/to/cadence.cshrc
# Writes commercial/cadence/cadence_lab_env.sh (PATH, licence and every variable the cshrc sets),
# adds it to ~/.bashrc, then runs tools/cadence_find.sh. After that a new bash just works.
set -eu
CSHRC="${1:?give the Cadence cshrc path, e.g. bash tools/cds_from_csh.sh ~/cadence.cshrc}"
[ -f "$CSHRC" ] || { echo "Not found: $CSHRC"; exit 1; }
command -v csh >/dev/null || command -v tcsh >/dev/null || { echo "No csh/tcsh on this server"; exit 1; }
CSH=$(command -v tcsh || command -v csh)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$ROOT/commercial/cadence/cadence_lab_env.sh"
before=$(mktemp); after=$(mktemp)
env -i HOME="$HOME" USER="${USER:-$(id -un)}" PATH="/usr/bin:/bin" "$CSH" -f -c 'env' | sort > "$before"
env -i HOME="$HOME" USER="${USER:-$(id -un)}" PATH="/usr/bin:/bin" "$CSH" -f -c "source '$CSHRC' >& /dev/null; env" | sort > "$after"
{
  echo "# Written by tools/cds_from_csh.sh from $CSHRC on $(date '+%Y-%m-%d %H:%M')"
  comm -13 "$before" "$after" | grep -E '^[A-Za-z_][A-Za-z0-9_]*=' | grep -vE '^(PATH|PWD|SHLVL|_|OLDPWD|HOST|HOSTTYPE|VENDOR|OSTYPE|MACHTYPE|GROUP|LOGNAME|TERM)=' \
    | while IFS= read -r line; do k=${line%%=*}; v=${line#*=}; printf 'export %s=%q\n' "$k" "$v"; done
  P=$(grep '^PATH=' "$after" | cut -d= -f2-)
  extra=$(echo "$P" | tr ':' '\n' | grep -vxE '/usr/bin|/bin' | paste -sd: -)
  [ -n "$extra" ] && printf 'export PATH=%q:$PATH\n' "$extra"
} > "$OUT"
rm -f "$before" "$after"
echo "Wrote $OUT ($(grep -c '^export' "$OUT") settings)"
grep -q "$OUT" ~/.bashrc 2>/dev/null || echo ". $OUT" >> ~/.bashrc
. "$OUT"
for t in xrun genus innovus lec tempus pegasus; do printf '   %-8s %s\n' $t "$(command -v $t || echo not found)"; done
bash "$ROOT/tools/cadence_find.sh" || true
