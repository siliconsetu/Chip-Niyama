#!/usr/bin/env bash
# UVM lab: build and run the CPU8-X UVM bench.
#   bash labs/lab_uvm/run.sh                    random test on your own RTL
#   bash labs/lab_uvm/run.sh corner             your sequence on your own RTL
#   bash labs/lab_uvm/run.sh random suspect     random test on the suspect core
#   bash labs/lab_uvm/run.sh corner suspect     your sequence on the suspect core
# Options (before the command): SEED=7  COUNT=200  CHOICE=0|1|2  TOOL=xcelium|verilator  GUI=1
# Uses Xcelium when xrun is on the PATH, otherwise Verilator 5.040 or later.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"; cd "$ROOT"
TEST="${1:-random}"; DUT="${2:-mine}"; SEED="${SEED:-1}"; COUNT="${COUNT:-50}"
ID="$(cat .cn/id 2>/dev/null || echo "")"
[ -n "$ID" ] || { echo "Run ./cn setup <your-id> first (team01 ... team15, or mentor)."; exit 1; }
M="${CHOICE:-$(cat .cn/choice 2>/dev/null || echo 1)}"
case "$TEST" in random) T=cpu8x_rand_test;; corner) T=cpu8x_corner_test;; *) sed -n '2,8p' "$0"; exit 1;; esac
case "$DUT" in
  mine)    CORE=design/cpu8x/rtl/cpu8x_core.v;;
  suspect) CORE=labs/lab_uvm/suspect/cpu8x_core_carry.v; M=1;;      # the suspect is an iterative multiplier
  mentor)  CORE=mentor/rtl/cpu8x_core.v;;
  *) sed -n '2,8p' "$0"; exit 1;;
esac
[ -f "$CORE" ] || { echo "$CORE not found."; exit 1; }
SEQ="${SEQ_DIR:-$HERE}"                                             # mentors: SEQ_DIR=mentor/lab_uvm
[ -d "$SEQ" ] && SEQ="$(cd "$SEQ" && pwd)"
RTL="$CORE design/cpu8x/rtl/cpu8x_top.v design/cpu8x/rtl/ram256.v"
TB="$HERE/tb/cpu8x_pkg.sv $HERE/tb/cpu8x_if.sv $HERE/tb/cpu8x_uvm_pkg.sv $HERE/tb/tb_top.sv"
if [ -z "${TOOL:-}" ]; then if command -v xrun >/dev/null; then TOOL=xcelium; else TOOL=verilator; fi; fi
W="$ROOT/.cn/uvm/$ID/${TOOL}_${DUT}_m$M"; mkdir -p "$W"; LOG="$W/$TEST.log"; rm -f "$LOG"
echo "== UVM lab: $TEST test on the $DUT core, MUL_IMPL=$M, seed $SEED, $TOOL"
if [ "$TOOL" = xcelium ]; then
  VIEW=""; [ "${GUI:-0}" = 1 ] && VIEW="-gui"
  xrun -64bit -sv -uvm -timescale 1ns/1ps -access +rwc -define MUL_IMPL="$M" -incdir "$SEQ" $RTL $TB \
       -top tb_top -xmlibdirname "$W/xcelium.d" -l "$LOG" -svseed "$SEED" $VIEW \
       +UVM_TESTNAME=$T +UVM_NO_RELNOTES +COUNT="$COUNT" </dev/null >"$W/$TEST.screen" 2>&1
  RC=$?
else
  command -v verilator >/dev/null || { echo "No xrun and no verilator on the PATH."; exit 1; }
  V="$(verilator --version | awk '{print $2}')"
  awk -v v="$V" 'BEGIN{exit !(v+0 >= 5.040)}' || { echo "Verilator $V is too old for UVM: use Xcelium, or Verilator 5.040 or later."; exit 1; }
  command -v z3 >/dev/null || { echo "z3 is needed for randomize() with Verilator: sudo apt install z3"; exit 1; }
  U="$HERE/uvm-2020.3.2"
  echo "   building (the first build compiles UVM and takes a few minutes)"
  verilator --binary --timing --vpi -j 0 -Wno-fatal -Wno-lint -Wno-style -CFLAGS -O0 -DMUL_IMPL="$M" --Mdir "$W/obj" \
       +incdir+"$SEQ" +incdir+"$U" +incdir+"$U/shim" "$U/uvm_pkg_all_v2020_3_2_dpi.svh" $TB $RTL "$U/dpi/uvm_dpi.cc" \
       --timescale 1ns/1ps --top-module tb_top >"$W/build.log" 2>&1 </dev/null \
    || { grep -E "%Error|error:" "$W/build.log" | head -20; echo "Build failed: full log in ${W#$ROOT/}/build.log"; exit 1; }
  "$W/obj/Vtb_top" +UVM_TESTNAME=$T +UVM_NO_RELNOTES +COUNT="$COUNT" +verilator+seed+"$SEED" >"$LOG" 2>&1 </dev/null
  RC=$?
fi
ERR='UVM_(ERROR|FATAL) .*@|\*[EF],'; N="$(grep -cE "$ERR" "$LOG" 2>/dev/null)"
grep -hE "$ERR" "$LOG" 2>/dev/null | head -5; [ "${N:-0}" -gt 5 ] && echo "   ... and $((N - 5)) more in the log"
grep -hE "^COVER|^RESULT" "$LOG" 2>/dev/null
if ! grep -q "^RESULT verdict=" "$LOG" 2>/dev/null; then
  echo "No verdict: the run did not finish (exit code $RC). Read ${LOG#$ROOT/}"; tail -15 "$LOG" 2>/dev/null; exit 1
fi
echo "   Log: ${LOG#$ROOT/}"
python3 - "$ROOT" "$ID" "$M" "$TEST" "$DUT" "$TOOL" "$LOG" <<'PY'
import json, os, re, sys, time
root, rid, m, test, dut, tool, log = sys.argv[1:]
r = dict(re.findall(r"^RESULT (\w+)=(\S+)", open(log, errors="replace").read(), re.M))
d = os.path.join(root, "results", rid)
if not os.path.isdir(d): os.makedirs(d)
p = os.path.join(d, "labuvm_m%s.json" % m)
rec = json.load(open(p)) if os.path.exists(p) else {"lab": "labuvm", "id": rid, "mul_impl": int(m), "values": {}, "note": ""}
rec["time"] = time.strftime("%Y-%m-%d %H:%M"); v = rec["values"]; v["simulator"] = tool
k = "%s_%s" % (test, dut)
v[k] = r.get("verdict", "?"); v[k + "_programs"] = r.get("programs", "?"); v[k + "_bins"] = r.get("mul_bins_hit", "?")
json.dump(rec, open(p, "w"), indent=1)
print("== Recorded results/%s/%s   %s = %s" % (rid, os.path.basename(p), k, v[k]))
PY
