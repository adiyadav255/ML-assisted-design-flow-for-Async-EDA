read_liberty /home/aditya-yadav/miniforge3/envs/eda/share/pdk/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog bw_mult_8bit_2stage_synth.v
link_design bw_mult_8bit_2stage
read_sdc rtl_dataset/bw_mult_8bit_2stage_ptc.sdc

# List all propagated clocks and their periods
foreach clk [all_clocks] {
    puts "Clock: [get_property $clk full_name] | Period: [get_property $clk period] ns"
}

# Report worst-case setup path (T_CL,max) and hold path across Click stages
report_checks -path_delay max -fields {slew cap input_pins} -digits 4
report_checks -path_delay min -digits 4
exit
