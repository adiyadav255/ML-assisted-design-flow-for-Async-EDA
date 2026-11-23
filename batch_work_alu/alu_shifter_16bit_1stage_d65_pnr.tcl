set_thread_count 2
read_lef /home/aditya-yadav/miniforge3/envs/eda/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__min.tlef
read_lef /home/aditya-yadav/miniforge3/envs/eda/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef
read_liberty /home/aditya-yadav/miniforge3/envs/eda/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog batch_work_alu/alu_shifter_16bit_1stage_synth.v
link_design alu_shifter_16bit_1stage
read_sdc batch_work_alu/alu_shifter_16bit_1stage_ptc.sdc
initialize_floorplan -utilization 55 -aspect_ratio 1.0 -core_space 4.0 -site unithd
make_tracks
place_pins -hor_layers met3 -ver_layers met2
global_placement -density 0.65
detailed_placement
write_def batch_work_alu/alu_shifter_16bit_1stage_d65_placed.def
set_routing_layers -signal met1-met5
global_route -congestion_iterations 15
set block [ord::get_db_block]
foreach net [$block getNets] {
    if {[$net getSigType] == "POWER" || [$net getSigType] == "GROUND"} {
        $net setSigType "SIGNAL"
    }
}
detailed_route -droute_end_iter 10
estimate_parasitics -global_routing
set_propagated_clock [all_clocks]
report_checks -path_delay max -unconstrained -group_count 10 -fields {slew cap input_pins} -digits 4
report_power
exit
