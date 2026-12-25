# Tempus sign-off timing on the routed netlist and Innovus SPEF (Lab 9, Cadence flow). UNTESTED first cut.
set run $env(CN_RUN)
set out $run/pnr_route
read_lib -lef [list $env(CN_SKY130_REF)/techlef/sky130_fd_sc_hd__nom.tlef $env(CN_SKY130_REF)/lef/sky130_fd_sc_hd.lef]
read_mmmc $env(CN_CDS)/mmmc.tcl
read_netlist $out/cpu8x_core.v -top cpu8x_core
init_design
read_spef -rc_corner rc_nom $out/cpu8x_core.spef
set_analysis_mode -analysis_type on_chip_variation
report_timing -late  -max_paths 5 > $out/tempus_setup.rpt
report_timing -early -max_paths 5 > $out/tempus_hold.rpt
set f [open $out/tempus.txt w]
puts $f "signoff_setup_wns_ns=[get_property [report_timing -collection -late -max_paths 1] slack]"
puts $f "signoff_hold_wns_ns=[get_property [report_timing -collection -early -max_paths 1] slack]"
close $f
exit
