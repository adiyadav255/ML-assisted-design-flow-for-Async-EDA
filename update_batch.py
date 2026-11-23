with open("run_batch_dataset.py", "r") as f:
    code = f.read()

# 1. Fix .tlef lookup
code = code.replace('elif fn.endswith("sky130_fd_sc_hd.tlef"):', 'elif fn.endswith("nom.tlef") or fn.endswith("min.tlef"):')

# 2. Ensure SDC uses net-based output pin lookup for OpenROAD compatibility
old_sdc_block = '''            with open(ptc_sdc, "r") as f:
                sdc_lines = [ln for ln in f.readlines() if "set_clock_tree_exceptions" not in ln]
            with open(ptc_sdc, "w") as f:
                f.writelines(sdc_lines)'''

new_sdc_block = '''            with open(ptc_sdc, "w") as f:
                f.write('create_clock -name VCLK_STAGE_0 -period 2.0 [get_pins -of_objects [get_nets local_clk_0] -filter "direction == output"]\\n')
                for s in range(1, stg + 1):
                    f.write(f'create_generated_clock -name VCLK_STAGE_{s} -source [get_pins -of_objects [get_nets local_clk_{s-1}] -filter "direction == output"] -divide_by 1 [get_pins -of_objects [get_nets local_clk_{s}] -filter "direction == output"]\\n')'''

assert old_sdc_block in code, "SDC block not found"
code = code.replace(old_sdc_block, new_sdc_block)

# 3. Update OpenROAD Tcl template & stdout log capture
old_tcl_block = '''                util = max(35, int(dens * 100) - 10)
                with open(tcl_path, "w") as f:
                    f.write(f"""set_thread_count 2
read_lef {tlef_path}
read_lef {clef_path}
read_liberty {lib_path}
read_verilog {synth_v}
link_design {mod_name}
read_sdc {ptc_sdc}
initialize_floorplan -utilization {util} -aspect_ratio 1.0 -core_space 4.0 -site unithd
make_tracks
global_placement -density {dens}
detailed_placement
write_def {placed_def}
set_routing_layers -signal met1-met5
global_route -congestion_iterations 40
detailed_route
estimate_parasitics -global_routing
report_checks -path_delay max -fields {{slew cap input_pins}} -digits 4 > {timing_rpt}
report_power > {power_rpt}
exit
""")
                try:
                    run_cmd(f"openroad -exit {tcl_path}")'''

new_tcl_block = '''                util = max(35, int(dens * 100) - 10)
                with open(tcl_path, "w") as f:
                    f.write(f"""set_thread_count 2
read_lef {tlef_path}
read_lef {clef_path}
read_liberty {lib_path}
read_verilog {synth_v}
link_design {mod_name}
read_sdc {ptc_sdc}
initialize_floorplan -utilization {util} -aspect_ratio 1.0 -core_space 4.0 -site unithd
make_tracks
place_pins -hor_layers met3 -ver_layers met2
global_placement -density {dens}
detailed_placement
write_def {placed_def}
set_routing_layers -signal met1-met5
global_route -congestion_iterations 40
set block [ord::get_db_block]
foreach net [\\$block getNets] {{
    if {{[\\$net getSigType] == "POWER" || [\\$net getSigType] == "GROUND"}} {{
        \\$net setSigType "SIGNAL"
    }}
}}
detailed_route
estimate_parasitics -global_routing
set_propagated_clock [all_clocks]
report_checks -path_delay max -unconstrained -group_count 10 -fields {{slew cap input_pins}} -digits 4
report_power
exit
""")
                try:
                    pnr_out = run_cmd(f"openroad -exit {tcl_path}")
                    with open(timing_rpt, "w") as rf:
                        rf.write(pnr_out)
                    with open(power_rpt, "w") as pf:
                        pf.write(pnr_out)'''

assert old_tcl_block in code, "Tcl block not found"
code = code.replace(old_tcl_block, new_tcl_block)

with open("run_batch_dataset.py", "w") as f:
    f.write(code)
print("Successfully updated run_batch_dataset.py!")
