# Tempus sign-off timing on the routed netlist and Innovus SPEF (Lab 9, Cadence flow).
# Works with legacy Tempus (read_view_definition, read_verilog, set_top_module; Tempus 20.2 at the lab, 30 Dec)
# and with Stylus-style Tempus (read_mmmc, read_netlist, init_design).
set run $env(CN_RUN)
set out $run/pnr_route
read_lib -lef [list $env(CN_SKY130_REF)/techlef/sky130_fd_sc_hd__nom.tlef $env(CN_SKY130_REF)/lef/sky130_fd_sc_hd.lef]
if {[llength [info commands read_view_definition]]} {
    read_view_definition $env(CN_CDS)/mmmc.tcl
    read_verilog $out/cpu8x_core.v
    set_top_module cpu8x_core
} else {
    read_mmmc $env(CN_CDS)/mmmc.tcl
    read_netlist $out/cpu8x_core.v -top cpu8x_core
    init_design
}
read_spef -rc_corner rc_nom $out/cpu8x_core.spef
# The SDC clock is ideal: the routed design has a real clock tree, so use its propagated latency
# In MMMC, SDC commands typed after loading go to the interactive constraint mode: name it (as tested at the lab)
if {[catch { set_interactive_constraint_modes [list cm]; set_propagated_clock [all_clocks]; set_interactive_constraint_modes {} }]} {
    set_propagated_clock [all_clocks]
}
catch { setAnalysisMode -analysisType onChipVariation -cppr both }
catch { set_analysis_mode -analysis_type on_chip_variation }
report_timing -late  -max_paths 5 > $out/tempus_setup.rpt
report_timing -early -max_paths 5 > $out/tempus_hold.rpt
proc cn_wns {kind file} {
    set s ""
    catch { set s [get_property [report_timing -collection -max_paths 1 -$kind] slack] }
    if {$s eq "" || [string match *INF* $s]} {
        set txt ""
        catch { set fh [open $file]; set txt [read $fh]; close $fh }
        regexp {Slack Time\s+(-?[0-9.]+)} $txt -> s
    }
    return $s
}
set f [open $out/tempus.txt w]
puts $f "signoff_setup_wns_ns=[cn_wns late $out/tempus_setup.rpt]"
puts $f "signoff_hold_wns_ns=[cn_wns early $out/tempus_hold.rpt]"
close $f
exit
