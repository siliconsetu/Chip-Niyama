# Innovus floor plan to route for cpu8x_core on SKY130 (Labs 8 and 9, Cadence flow). Ran at the college on 30 Dec 2026, including the OCV order and
# the CCOpt slew target below. Still to rerun there: no scan flops from Genus, and -skip_routing on the power nets.
# Legacy (non-Stylus) commands, Innovus 20.1 or later. Called by ./cn with:
#   CN_RUN, CN_SKY130_REF, CN_CDS (this folder), CN_STAGE = cts | route, CN_UTIL (e.g. 0.5)
#   optional: CN_STREAMOUT_MAP (GDS layer map from the SKY130 Cadence kit)
set run   $env(CN_RUN)
set ref   $env(CN_SKY130_REF)
set stage $env(CN_STAGE)
set out   $run/pnr_$stage
file mkdir $out
set init_lef_file [list $ref/techlef/sky130_fd_sc_hd__nom.tlef $ref/lef/sky130_fd_sc_hd.lef]
set init_verilog  $run/synth/cpu8x_core.vg
set init_top_cell cpu8x_core
set init_pwr_net  VPWR
set init_gnd_net  VGND
set init_mmmc_file $env(CN_CDS)/mmmc.tcl
init_design
setDesignMode -process 130

foreach {net pin} {VPWR VPWR VPWR VPB VGND VGND VGND VNB} {
    globalNetConnect $net -type pgpin -pin $pin -inst * -override
}
globalNetConnect VPWR -type tiehi
globalNetConnect VGND -type tielo

# Floor plan: aspect 1, target utilisation CN_UTIL, 6 um core margin for the ring
floorPlan -site unithd -r 1.0 $env(CN_UTIL) 6 6 6 6
addWellTap -cell sky130_fd_sc_hd__tapvpwrvgnd_1 -cellInterval 13 -prefix WELLTAP

# Pins (same sides as the open-source flow: pd/constraints/pin_order.cfg)
proc pins {pat} { return [dbGet [dbGet -p top.terms.name $pat].name] }
editPin -layer met3 -side Top    -spreadType side -pin [concat [pins mem_addr*] [pins mem_we]]
editPin -layer met3 -side Bottom -spreadType side -pin [pins mem_rdata*]
editPin -layer met2 -side Right  -spreadType side -pin [pins mem_wdata*]
editPin -layer met2 -side Left   -spreadType side -pin [concat [pins clk] [pins rst_n] [pins out_*] [pins halted] [pins illegal] [pins carry]]

# Power: core ring on met4/met5, met4 stripes, follow-pins on met1
addRing   -nets {VPWR VGND} -type core_rings -layer {top met5 bottom met5 left met4 right met4} -width 1.6 -spacing 1.6 -offset 1.0
addStripe -nets {VPWR VGND} -layer met4 -direction vertical -width 1.6 -spacing 1.6 -set_to_set_distance 40 -start_from left -start_offset 10
sroute -connect {corePin} -nets {VPWR VGND}
# Power nets are special-routed only. Without this NanoRoute adds regular stubs towards the VNB body pins
# (pwell in the SKY130 LEF, so never connectable): 275 VGND opens in verify_conn at the lab, 30 Dec.
setAttribute -net {VPWR VGND} -skip_routing true

setNanoRouteMode -routeBottomRoutingLayer 2 -routeTopRoutingLayer 5
setPlaceMode -place_global_place_io_pins false
place_opt_design -out_dir $out/rpt_place

set_ccopt_property buffer_cells   {sky130_fd_sc_hd__clkbuf_2 sky130_fd_sc_hd__clkbuf_4 sky130_fd_sc_hd__clkbuf_8}
set_ccopt_property inverter_cells {sky130_fd_sc_hd__clkinv_2 sky130_fd_sc_hd__clkinv_4}
# Tested at the lab on 30 Dec: without a target, CCOpt stopped with IMPCCOPT-1013 and IMPCCOPT-2196
set_ccopt_property target_max_trans 0.5
# OCV before CTS: CCOpt then sets the compensating source latency for both early and late. Switching to OCV only
# after routing (as before) left the capture clock uncompensated at ss: setup read +0.355 ns where it was about -0.23.
setAnalysisMode -analysisType onChipVariation -cppr both
create_ccopt_clock_tree_spec
ccopt_design -outDir $out/rpt_cts
optDesign -postCTS -hold -outDir $out/rpt_cts_hold
report_ccopt_skew_groups -file $out/skew.rpt

if {$stage eq "route"} {
    routeDesign
    optDesign -postRoute -setup -hold -outDir $out/rpt_route
    addFiller -cell {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1} -prefix FILL
    ecoRoute
    verify_drc          -report $out/verify_drc.rpt
    verifyConnectivity  -report $out/verify_conn.rpt
    setExtractRCMode -engine postRoute
    extractRC
    rcOut -spef $out/cpu8x_core.spef -rc_corner rc_nom
    saveNetlist $out/cpu8x_core.v
    saveNetlist -includePowerGround -excludeLeafCell $out/cpu8x_core_pg.v
    defOut -routing $out/cpu8x_core.def
    if {[info exists env(CN_STREAMOUT_MAP)]} {
        streamOut $out/cpu8x_core.gds -mapFile $env(CN_STREAMOUT_MAP) -merge $ref/gds/sky130_fd_sc_hd.gds -units 1000 -mode ALL
    } else {
        puts "CN: CN_STREAMOUT_MAP not set, GDS not written (Pegasus DRC/LVS needs it)"
    }
}

# Metrics as key=value lines for ./cn
set f [open $out/metrics.txt w]
set cells [dbGet top.insts.cell.name -e]
set real 0; set area 0.0
foreach i [dbGet top.insts -e] {
    set n [dbGet $i.cell.name]
    if {[string match *fill_* $n] || [string match *tapvpwrvgnd* $n]} continue
    incr real; set area [expr {$area + [dbGet $i.area]}]
}
set w [dbGet top.fPlan.box_sizex]; set h [dbGet top.fPlan.box_sizey]
set cw [dbGet top.fPlan.coreBox_sizex]; set ch [dbGet top.fPlan.coreBox_sizey]
puts $f "cells=$real"
puts $f "cell_area_um2=[format %.1f $area]"
puts $f "die_area_um2=[format %.1f [expr {$w*$h}]]"
puts $f "utilization=[format %.4f [expr {$area/($cw*$ch)}]]"
# Worst slack: from the timing collection, or else from the report text (the lab run left setup blank)
proc cn_wns {kind} {
    set s ""
    catch { set s [get_property [report_timing -collection -max_paths 1 -$kind] slack] }
    if {$s eq "" || [string match *INF* $s]} {
        global out
        catch { report_timing -max_paths 1 -$kind > $out/wns_$kind.rpt }
        set txt ""
        catch { set fh [open $out/wns_$kind.rpt]; set txt [read $fh]; close $fh }
        regexp {Slack Time\s+(-?[0-9.]+)} $txt -> s
    }
    return $s
}
puts $f "setup_wns_ns=[cn_wns late]"
puts $f "hold_wns_ns=[cn_wns early]"
if {$stage eq "route"} {
    set wl 0.0
    foreach l [dbGet top.nets.wires.length -e] { set wl [expr {$wl + $l}] }
    puts $f "wirelength_um=[format %.0f $wl]"
}
close $f
report_timing -max_paths 5 -late  > $out/timing_setup.rpt
report_timing -max_paths 5 -early > $out/timing_hold.rpt
report_power -outfile $out/power.rpt
saveDesign $out/cpu8x_core_$stage.enc
exit
