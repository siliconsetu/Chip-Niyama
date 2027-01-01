// Conformal LEC: RTL against the Genus netlist (Lab 7, Cadence flow). Ran at the college on 30 Dec 2026: 120 points equivalent, 0 not.
// ./cn lab07 replaces the @...@ fields.
set log file @RUN@/lec/lec.log -replace
read library -liberty -both @LIB@
read design -golden -sv09 -define MUL_IMPL=@M@ -root cpu8x_core @RTL@
read design -revised -verilog -root cpu8x_core @RUN@/synth/cpu8x_core.vg
set system mode lec
add compared points -all
compare
report compare data -summary > @RUN@/lec/compare_summary.rpt
report verification > @RUN@/lec/verification.rpt
exit -force
