create_clock -name VCLK_STAGE_0 -period 2.0 [get_pins -of_objects [get_nets local_clk_0] -filter "direction == output"]
create_generated_clock -name VCLK_STAGE_1 -source [get_pins -of_objects [get_nets local_clk_0] -filter "direction == output"] -divide_by 1 [get_pins -of_objects [get_nets local_clk_1] -filter "direction == output"]
create_generated_clock -name VCLK_STAGE_2 -source [get_pins -of_objects [get_nets local_clk_1] -filter "direction == output"] -divide_by 1 [get_pins -of_objects [get_nets local_clk_2] -filter "direction == output"]
create_generated_clock -name VCLK_STAGE_3 -source [get_pins -of_objects [get_nets local_clk_2] -filter "direction == output"] -divide_by 1 [get_pins -of_objects [get_nets local_clk_3] -filter "direction == output"]
