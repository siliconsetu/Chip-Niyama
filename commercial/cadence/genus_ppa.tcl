# Genus area and logic delay of one cpu8x_core variant (Lab 3, Cadence flow: the Yosys + ABC step of the open flow).
# Called by ./cn lab03 with CN_LIB, CN_VERILOG, CN_OUT set. Reports go to $CN_OUT.*
set lib $env(CN_LIB)
set out $env(CN_OUT)
read_libs $lib
catch { set_db use_scan_seqs_for_non_dft false }
foreach p {*/sky130_fd_sc_hd__sdf* */sky130_fd_sc_hd__sedf*} { catch { set_db [get_db lib_cells $p] .dont_use true } }
read_hdl -sv $env(CN_VERILOG)
elaborate cpu8x_core
create_clock -name clk -period 10 [get_ports clk]
syn_generic
syn_map
syn_opt
report_area  > $out.area.rpt
report_gates > $out.gates.rpt
# Logic delay: the longest register-to-register data path (the multiplier's critical path)
if {[catch { report_timing -from [all_registers] -to [all_registers] > $out.timing.rpt }]} {
    report_timing > $out.timing.rpt
}
exit
