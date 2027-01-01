# Genus synthesis of cpu8x_core on SKY130 (Lab 7, Cadence flow). Ran at the college on 30 Dec 2026.
# Called by ./cn lab07 with CN_RUN, CN_MUL_IMPL, CN_RTL, CN_SKY130_REF set.
set run $env(CN_RUN)
set ref $env(CN_SKY130_REF)
file mkdir $run/synth
read_libs $ref/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_physical -lef [list $ref/techlef/sky130_fd_sc_hd__nom.tlef $ref/lef/sky130_fd_sc_hd.lef]
read_hdl -sv -define MUL_IMPL=$env(CN_MUL_IMPL) $env(CN_RTL)
elaborate cpu8x_core
check_design -unresolved
read_sdc $run/cpu8x_core.sdc
# No DFT in this course: map to plain flops, not scan flops (otherwise Innovus stops with IMPSP-9099)
catch { set_db use_scan_seqs_for_non_dft false }
foreach p {*/sky130_fd_sc_hd__sdf* */sky130_fd_sc_hd__sedf*} { catch { set_db [get_db lib_cells $p] .dont_use true } }
set_db syn_generic_effort medium
set_db syn_map_effort medium
set_db syn_opt_effort medium
syn_generic
syn_map
syn_opt
report_area   > $run/synth/area.rpt
report_timing > $run/synth/timing.rpt
report_gates  > $run/synth/gates.rpt
report_qor    > $run/synth/qor.rpt
write_hdl     > $run/synth/cpu8x_core.vg
write_sdc     > $run/synth/cpu8x_core_out.sdc
exit
