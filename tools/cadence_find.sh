#!/usr/bin/env bash
# Chip Niyama: find the Cadence tools on this server and write commercial/cadence/cadence_env.sh.
# Run on the Cadence server, as a normal user, from the repo folder:
#   bash tools/cadence_find.sh            # searches, writes the file, prints what it found
#   bash tools/cadence_find.sh /cad       # search only below /cad (faster on big file systems)
# If the lab already sets Cadence up (a 'source /cad/cshrc' line, or 'module load'), do that first:
# tools already on PATH are used as they are.
set -u
REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$REPO/commercial/cadence/cadence_env.sh"
ROOTS=("$@"); [ ${#ROOTS[@]} -eq 0 ] && ROOTS=(/cad /tools /eda /opt /apps /software /home/cadence /usr/local /cadence /EDA /Cadence)

declare -A WHAT=([xrun]="Xcelium: Labs 1, 4, 5, 6" [imc]="coverage report: Lab 5" [genus]="synthesis: Lab 7"
                 [lec]="Conformal LEC: Lab 7" [innovus]="place and route: Labs 8, 9" [tempus]="STA: Lab 9"
                 [pegasus]="DRC/LVS: Lab 9 (optional)" [quantus]="RC extraction (optional)")
declare -A BIN
for t in xrun imc genus lec innovus tempus pegasus quantus; do
  p="$(command -v $t 2>/dev/null || true)"
  if [ -z "$p" ]; then
    # newest install wins: sort by path, which carries the version number in Cadence layouts
    p=$(find "${ROOTS[@]}" -maxdepth 7 \( -path '*/tools/bin/'$t -o -path '*/bin/'$t \) -type f -perm -u+x 2>/dev/null \
        | grep -v -E '/(64bit|tools\.lnx86|lnx86)/' | sort -V | tail -1)
  fi
  # IMC must be the one from the Xcelium install: an older IMC (e.g. INCISIVE 15.2) can't read Xcelium coverage
  if [ "$t" = imc ] && [ -n "${BIN[xrun]:-}" ]; then
    for c in "$(dirname "${BIN[xrun]}")/imc" "$(dirname "$(readlink -f "${BIN[xrun]}")")/imc"; do [ -x "$c" ] && { p="$c"; break; }; done
  fi
  BIN[$t]="$p"
  printf '   %-8s %-48s %s\n' "$t" "${p:-NOT FOUND}" "${WHAT[$t]}"
done

LIC="${CDS_LIC_FILE:-${LM_LICENSE_FILE:-}}"
[ -z "$LIC" ] && LIC=$(grep -h -o -E '(CDS_LIC_FILE|LM_LICENSE_FILE)[ =]+[^ ;]+' ~/.bashrc ~/.cshrc ~/.tcshrc /etc/profile.d/* /etc/csh.cshrc 2>/dev/null | head -1 | sed -E 's/.*[ =]+//')
echo "   licence  ${LIC:-NOT FOUND: ask the admin for port@server, e.g. 5280@licserver}"

PDKREF=$(find -L "$HOME/.ciel" "$HOME/pdk" /cad/pdk /opt/pdk "${ROOTS[@]}" -maxdepth 6 -type d -path '*sky130A/libs.ref/sky130_fd_sc_hd' 2>/dev/null | head -1)
echo "   sky130   ${PDKREF:-NOT FOUND: untar sky130-ciel.tar.gz into ~ first}"

[ -f "$OUT" ] && cp "$OUT" "$OUT.bak.$(date +%H%M%S)"
{
  echo "# Written by tools/cadence_find.sh on $(hostname) $(date '+%Y-%m-%d %H:%M'). Edit freely."
  echo "# Use: source $OUT   (add that line to ~/.bashrc)"
  echo "export CDS_LIC_FILE=${LIC:-5280@CHANGE-ME}"
  for t in xrun imc genus lec innovus tempus pegasus quantus; do
    [ -n "${BIN[$t]}" ] && echo "export PATH=$(dirname "${BIN[$t]}"):\$PATH   # $t"
  done
  [ -n "$PDKREF" ] && echo "export CN_SKY130_REF=$PDKREF" && echo "export PDK_ROOT=${PDKREF%/sky130A/*}"
  echo "# Optional, from a SKY130 Cadence kit if the lab has one:"
  echo "# export CN_QRC_TECH=...   CN_STREAMOUT_MAP=...   CN_PEGASUS_DRC='...'   CN_PEGASUS_LVS='...'"
} > "$OUT"
echo
echo "Wrote $OUT. Next:"
echo "   source $OUT && ./cn flow cadence && ./cn lab01"
miss=""; for t in xrun genus innovus; do [ -z "${BIN[$t]}" ] && miss="$miss $t"; done
[ -n "$miss" ] && echo "   Missing:$miss. Ask the admin how Cadence is set up on this server (often a 'source .../cshrc' or 'module load')."
exit 0
