# Analysis views for Innovus and Tempus: setup at ss_100C_1v60 and tt, hold at ff_n40C_1v95 and tt.
# Same three corners LibreLane reports, so slack numbers can be compared. Ran at the college on 30 Dec 2026.
set ref $env(CN_SKY130_REF)
create_library_set -name ls_tt -timing [list $ref/lib/sky130_fd_sc_hd__tt_025C_1v80.lib]
create_library_set -name ls_ss -timing [list $ref/lib/sky130_fd_sc_hd__ss_100C_1v60.lib]
create_library_set -name ls_ff -timing [list $ref/lib/sky130_fd_sc_hd__ff_n40C_1v95.lib]
if {[info exists env(CN_QRC_TECH)] && [file exists $env(CN_QRC_TECH)]} {
    create_rc_corner -name rc_nom -qx_tech_file $env(CN_QRC_TECH) -T 25
} else {
    create_rc_corner -name rc_nom -T 25
}
create_delay_corner -name dc_tt -library_set ls_tt -rc_corner rc_nom
create_delay_corner -name dc_ss -library_set ls_ss -rc_corner rc_nom
create_delay_corner -name dc_ff -library_set ls_ff -rc_corner rc_nom
create_constraint_mode -name cm -sdc_files [list $env(CN_RUN)/cpu8x_core.sdc]
create_analysis_view -name av_tt -constraint_mode cm -delay_corner dc_tt
create_analysis_view -name av_ss -constraint_mode cm -delay_corner dc_ss
create_analysis_view -name av_ff -constraint_mode cm -delay_corner dc_ff
set_analysis_view -setup [list av_ss av_tt] -hold [list av_ff av_tt]
