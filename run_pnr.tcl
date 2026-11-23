set_thread_count 2

# 1. Load Technology LEF, Standard-Cell LEF, & Liberty
read_lef /home/aditya-yadav/miniforge3/envs/eda/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__min.tlef
read_lef /home/aditya-yadav/miniforge3/envs/eda/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef
read_liberty /home/aditya-yadav/miniforge3/envs/eda/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib

# 2. Load Synthesized Netlist & PTC SDC
read_verilog bw_mult_8bit_2stage_synth.v
link_design bw_mult_8bit_2stage
read_sdc rtl_dataset/bw_mult_8bit_2stage_ptc.sdc

# 3. Floorplan, Routing Tracks & I/O Pin Placement
initialize_floorplan -utilization 55 -aspect_ratio 1.0 -core_space 4.0 -site unithd
make_tracks
place_pins -hor_layers met3 -ver_layers met2

# 4. Global & Detailed Placement (Pre-Route DEF for Input Features X)
global_placement -density 0.65
detailed_placement
write_def bw_mult_8bit_2stage_placed.def

# 5. Global & Detailed Routing (Convert any tie-cell POWER/GROUND net tag to SIGNAL)
set_routing_layers -signal met1-met5
global_route -congestion_iterations 50
set block [ord::get_db_block]
foreach net [$block getNets] {
    if {[$net getSigType] == "POWER" || [$net getSigType] == "GROUND"} {
        $net setSigType "SIGNAL"
    }
}
detailed_route

# 6. Post-Route Parasitic Estimation & Sign-Off STA / Power Reports (Targets Y)
estimate_parasitics -global_routing
set_propagated_clock [all_clocks]
 report_checks -path_delay max -unconstrained -group_count 10 -fields {slew cap input_pins -digits 4 }
 report_power 
write_def bw_mult_8bit_2stage_routed.def
exit
