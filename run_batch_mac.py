#!/usr/bin/env python3
"""
Memory-Safe, Resume-Ready Batch EDA Sweep for Asynchronous Click MAC Units.
Appends 27 MAC samples (widths=[8,12,16], stages=[2,3,4], densities=[0.50,0.65,0.80])
to ml_dataset/dataset_summary.csv and ml_dataset/graphs/.
"""

import os
import subprocess
from gen_mac import generate_pipelined_mac
from extract_dataset import extract_sample


def find_sky130_files():
    pdk_base = os.path.expanduser("~/miniforge3/envs/eda/share/pdk/sky130A")
    lib_path = clef_path = None
    tlef_path = os.path.join(
        pdk_base, "libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__min.tlef"
    )
    for root, _, files in os.walk(pdk_base):
        for fn in files:
            full = os.path.join(root, fn)
            if fn == "sky130_fd_sc_hd__tt_025C_1v80.lib":
                lib_path = full
            elif fn == "sky130_fd_sc_hd.lef":
                clef_path = full
    if not (lib_path and os.path.exists(tlef_path) and clef_path):
        raise FileNotFoundError(f"Missing Sky130 PDK files under {pdk_base}")
    return lib_path, tlef_path, clef_path


def run_cmd(cmd):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\n{res.stderr}\n{res.stdout[-500:]}")
    return res.stdout


def main():
    lib_path, tlef_path, clef_path = find_sky130_files()
    work_dir = "batch_work_mac"
    os.makedirs(work_dir, exist_ok=True)

    widths = [8, 12, 16]
    stages_list = [2, 3, 4]
    densities = [0.50, 0.65, 0.80]

    total = len(widths) * len(stages_list) * len(densities)
    idx = 0

    for w in widths:
        for stg in stages_list:
            sync_v, mod_name = generate_pipelined_mac(
                width=w, num_stages=stg, signed=True, out_dir=work_dir
            )
            async_v = os.path.join(work_dir, f"{mod_name}_async.v")
            ptc_sdc = os.path.join(work_dir, f"{mod_name}_ptc.sdc")
            synth_v = os.path.join(work_dir, f"{mod_name}_synth.v")

            if not os.path.exists(synth_v):
                run_cmd(f"python3 async_converter.py {sync_v} {mod_name}")

            if not os.path.exists(ptc_sdc):
                import re
                with open(async_v, "r") as af:
                    clk_ids = sorted({int(m) for m in re.findall(r"\blocal_clk_(\d+)\b", af.read())})
                with open(ptc_sdc, "w") as f:
                    f.write(f'create_clock -name VCLK_STAGE_{clk_ids[0]} -period 2.0 [get_pins -of_objects [get_nets local_clk_{clk_ids[0]}] -filter "direction == output"]\n')
                    for prev_c, curr_c in zip(clk_ids[:-1], clk_ids[1:]):
                        f.write(
                            f'create_generated_clock -name VCLK_STAGE_{curr_c} '
                            f'-source [get_pins -of_objects [get_nets local_clk_{prev_c}] -filter "direction == output"] '
                            f'-divide_by 1 [get_pins -of_objects [get_nets local_clk_{curr_c}] -filter "direction == output"]\n'
                        )

            if not os.path.exists(synth_v):
                import re
                with open(async_v, "r") as af:
                    clk_ids = sorted({int(m) for m in re.findall(r"\blocal_clk_(\d+)\b", af.read())})
                with open(ptc_sdc, "w") as f:
                    f.write(f'create_clock -name VCLK_STAGE_{clk_ids[0]} -period 2.0 [get_pins -of_objects [get_nets local_clk_{clk_ids[0]}] -filter "direction == output"]\n')
                    for prev_c, curr_c in zip(clk_ids[:-1], clk_ids[1:]):
                        f.write(
                            f'create_generated_clock -name VCLK_STAGE_{curr_c} '
                            f'-source [get_pins -of_objects [get_nets local_clk_{prev_c}] -filter "direction == output"] '
                            f'-divide_by 1 [get_pins -of_objects [get_nets local_clk_{curr_c}] -filter "direction == output"]\n'
                        )

                ys_path = os.path.join(work_dir, f"{mod_name}.ys")
                with open(ys_path, "w") as f:
                    f.write(f"""read_liberty -lib {lib_path}
read_verilog click_cells.v
read_verilog {async_v}
hierarchy -check -top {mod_name}
setattr -mod -set keep_hierarchy 1 click_source click_reg click_sink
setattr -mod -set keep 1 click_source click_reg click_sink
synth -top {mod_name}
dfflibmap -liberty {lib_path}
abc -liberty {lib_path}
hilomap -singleton -hicell sky130_fd_sc_hd__conb_1 HI -locell sky130_fd_sc_hd__conb_1 LO
opt_clean -purge
write_verilog -noattr -noexpr {synth_v}
""")
                run_cmd(f"yosys -s {ys_path}")

            for dens in densities:
                idx += 1
                design_id = f"{mod_name}_d{int(dens * 100)}"
                graph_pkl = os.path.join("ml_dataset", "graphs", f"{design_id}.pkl")

                if os.path.exists(graph_pkl):
                    print(f"[{idx}/{total}] [SKIP] {design_id} already extracted")
                    continue

                placed_def = os.path.join(work_dir, f"{design_id}_placed.def")
                timing_rpt = os.path.join(work_dir, f"{design_id}_timing.rpt")
                power_rpt = os.path.join(work_dir, f"{design_id}_power.rpt")
                tcl_path = os.path.join(work_dir, f"{design_id}_pnr.tcl")

                util = max(35, int(dens * 100) - 10)
                with open(tcl_path, "w") as f:
                    f.write(f"""set_thread_count 3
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
global_route -congestion_iterations 20
set block [ord::get_db_block]
foreach net [$block getNets] {{
    if {{[$net getSigType] == "POWER" || [$net getSigType] == "GROUND"}} {{
        $net setSigType "SIGNAL"
    }}
}}
detailed_route -droute_end_iter 15
estimate_parasitics -global_routing
set_propagated_clock [all_clocks]
report_checks -path_delay max -unconstrained -group_count 10 -fields {{slew cap input_pins}} -digits 4
report_power
exit
""")
                try:
                    print(f"[{idx}/{total}] Running PnR + STA for {design_id}...")
                    pnr_out = run_cmd(f"openroad -exit {tcl_path}")
                    with open(timing_rpt, "w") as rf:
                        rf.write(pnr_out)
                    with open(power_rpt, "w") as pf:
                        pf.write(pnr_out)
                    extract_sample(
                        design_id, w, stg, dens,
                        synth_v, placed_def, timing_rpt, power_rpt, out_dir="ml_dataset"
                    )
                except Exception as e:
                    print(f"[{idx}/{total}] [WARN] Skipping {design_id}: {e}")


if __name__ == "__main__":
    main()
