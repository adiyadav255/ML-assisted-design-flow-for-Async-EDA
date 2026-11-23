#!/usr/bin/env python3
"""
Post-Route Dataset Extraction Harness for Bundled-Data Asynchronous Circuits
Parses OpenROAD placed .def, synthesized gate-level .v, and OpenSTA timing/power reports
into tabular CSV (for XGBoost) and NetworkX DAG graphs (for GNNs).
"""

import os
import re
import csv
import math
import pickle
import argparse
import networkx as nx


def parse_def_coordinates(def_path):
    """Extract cell (x, y) placement coordinates (in microns) and die area from OpenROAD .def."""
    coords = {}
    dbu_per_micron = 1000.0
    die_area_um2 = 0.0

    with open(def_path, "r") as f:
        text = f.read()

    m_units = re.search(r"UNITS DISTANCE MICRONS\s+(\d+)", text)
    if m_units:
        dbu_per_micron = float(m_units.group(1))

    m_die = re.search(r"DIEAREA\s*\(\s*(\d+)\s+(\d+)\s*\)\s*\(\s*(\d+)\s+(\d+)\s*\)", text)
    if m_die:
        x0, y0, x1, y1 = map(float, m_die.groups())
        die_area_um2 = ((x1 - x0) / dbu_per_micron) * ((y1 - y0) / dbu_per_micron)

    comp_sec = re.search(r"COMPONENTS\s+\d+\s*;([\s\S]*?)END COMPONENTS", text)
    if comp_sec:
        pattern = re.compile(
            r"-\s+(\S+)\s+(\S+)\s+\+\s+(?:PLACED|FIXED)\s*\(\s*(-?\d+)\s+(-?\d+)\s*\)"
        )
        for match in pattern.finditer(comp_sec.group(1)):
            inst, cell_type, x_dbu, y_dbu = match.groups()
            clean_inst = inst.replace("\\", "")
            coords[clean_inst] = {
                "cell_type": cell_type,
                "x": float(x_dbu) / dbu_per_micron,
                "y": float(y_dbu) / dbu_per_micron,
            }

    return coords, die_area_um2


def build_netlist_dag(synth_v_path, coords):
    """Construct a directed netlist graph annotated with Sky130 cell types and (x, y) geometry."""
    G = nx.DiGraph()
    with open(synth_v_path, "r") as f:
        code = f.read()

    inst_pattern = re.compile(
        r"\b(sky130_fd_sc_hd__\w+|click_\w+)\s+(\S+)\s*\(([\s\S]*?)\)\s*;"
    )
    pin_pattern = re.compile(r"\.(\w+)\s*\(\s*([^)]+?)\s*\)")

    net_drivers = {}
    net_sinks = {}

    for match in inst_pattern.finditer(code):
        cell_type, raw_inst, pin_blob = match.groups()
        inst = raw_inst.replace("\\", "")
        pos = coords.get(inst, {"x": 0.0, "y": 0.0})

        drv_match = re.search(r"_(\d+)$", cell_type)
        drive_strength = int(drv_match.group(1)) if drv_match else 1

        G.add_node(
            inst,
            cell_type=cell_type,
            drive_strength=drive_strength,
            x=pos["x"],
            y=pos["y"],
            is_seq=int("dfrtp" in cell_type or "dfxtp" in cell_type),
        )

        for p_match in pin_pattern.finditer(pin_blob):
            pin_name, net_name = p_match.groups()
            net_name = net_name.strip()
            if pin_name in ("Y", "X", "Q", "Q_N", "LO", "HI", "local_clk", "req_out", "out_req", "in_ack"):
                net_drivers[net_name] = inst
            else:
                net_sinks.setdefault(net_name, []).append(inst)

    total_hpwl = 0.0
    for net_name, drv in net_drivers.items():
        sinks = net_sinks.get(net_name, [])
        if not sinks or drv not in G:
            continue
        xs = [G.nodes[drv]["x"]] + [G.nodes[s]["x"] for s in sinks if s in G]
        ys = [G.nodes[drv]["y"]] + [G.nodes[s]["y"] for s in sinks if s in G]
        hpwl = (max(xs) - min(xs)) + (max(ys) - min(ys))
        total_hpwl += hpwl

        for s in sinks:
            if s in G and drv != s:
                manhattan = abs(G.nodes[drv]["x"] - G.nodes[s]["x"]) + abs(
                    G.nodes[drv]["y"] - G.nodes[s]["y"]
                )
                G.add_edge(drv, s, net=net_name, manhattan_um=manhattan, net_fanout=len(sinks))

    return G, total_hpwl


def parse_timing_report(timing_rpt_path):
    """Extract stage-by-stage max arrival times (T_CL,max) and logic depths from OpenSTA report."""
    if not os.path.exists(timing_rpt_path):
        return 0.0, 0, {}

    with open(timing_rpt_path, "r") as f:
        text = f.read()

    blocks = text.split("Startpoint:")[1:]
    stage_delays = {}
    stage_depths = {}

    for idx, blk in enumerate(blocks):
        m_grp = re.search(r"Path Group:\s+(\S+)", blk)
        grp = m_grp.group(1) if m_grp else f"path_{idx}"
        m_arr = re.search(r"([0-9]+\.[0-9]+)\s+data arrival time", blk)
        if m_arr:
            arr_ns = float(m_arr.group(1))
            cells = re.findall(r"\(sky130_fd_sc_hd__\w+\)", blk)
            depth = max(0, len(cells) - 2)
            if grp not in stage_delays or arr_ns > stage_delays[grp]:
                stage_delays[grp] = arr_ns
                stage_depths[grp] = depth

    max_tcl_ns = max(stage_delays.values()) if stage_delays else 0.0
    max_depth = max(stage_depths.values()) if stage_depths else 0
    return max_tcl_ns, max_depth, stage_delays


def parse_power_report(power_rpt_path):
    """Extract Total, Internal, Switching, and Leakage power (Watts -> uW)."""
    if not os.path.exists(power_rpt_path):
        return 0.0, 0.0

    with open(power_rpt_path, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 5 and parts[0] == "Total":
                try:
                    internal_w = float(parts[1])
                    switching_w = float(parts[2])
                    total_w = float(parts[4])
                    return (internal_w + switching_w) * 1e6, total_w * 1e6
                except ValueError:
                    continue
    return 0.0, 0.0


def compute_target_dmb_count(tcl_max_ns, t_setup_ns=0.16, t_click_ns=0.35, t_buf_ns=0.085):
    """
    Compute analytical reference Delay-Matching Buffer count N_DMB from RTC inequality:
      N_DMB = ceil((T_CL,max + T_setup - T_Click) / t_buf_delay)
    """
    required_delay = max(0.0, tcl_max_ns + t_setup_ns - t_click_ns)
    return math.ceil(required_delay / t_buf_ns)


def extract_sample(design_id, width, stages, density, synth_v, placed_def, timing_rpt, power_rpt, out_dir):
    os.makedirs(os.path.join(out_dir, "graphs"), exist_ok=True)
    csv_path = os.path.join(out_dir, "dataset_summary.csv")

    coords, die_area = parse_def_coordinates(placed_def)
    G, total_hpwl = build_netlist_dag(synth_v, coords)
    tcl_max_ns, max_depth, stage_delays = parse_timing_report(timing_rpt)
    dyn_uw, tot_uw = parse_power_report(power_rpt)
    target_dmb = compute_target_dmb_count(tcl_max_ns)

    G.graph["design_id"] = design_id
    G.graph["tcl_max_ns"] = tcl_max_ns
    G.graph["dyn_power_uw"] = dyn_uw
    G.graph["target_dmb_count"] = target_dmb
    graph_path = os.path.join(out_dir, "graphs", f"{design_id}.pkl")
    with open(graph_path, "wb") as gf:
        pickle.dump(G, gf)

    row = {
        "design_id": design_id,
        "bit_width": width,
        "pipeline_stages": stages,
        "placement_density": density,
        "num_cells": G.number_of_nodes(),
        "num_edges": G.number_of_edges(),
        "num_seq_cells": sum(nx.get_node_attributes(G, "is_seq").values()),
        "die_area_um2": round(die_area, 3),
        "total_hpwl_um": round(total_hpwl, 3),
        "max_logic_depth": max_depth,
        "post_route_tcl_max_ns": round(tcl_max_ns, 4),
        "dyn_power_uw": round(dyn_uw, 4),
        "total_power_uw": round(tot_uw, 4),
        "target_dmb_count": target_dmb,
    }

    write_header = not os.path.exists(csv_path)
    with open(csv_path, "a", newline="") as cf:
        writer = csv.DictWriter(cf, fieldnames=list(row.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(row)

    print(f"[EXTRACTED] {design_id}: Cells={row['num_cells']}, Depth={max_depth}, "
          f"T_CL_max={tcl_max_ns:.4f} ns, P_dyn={dyn_uw:.2f} uW, Target_DMB={target_dmb}")
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract ML features (X) and sign-off targets (Y).")
    parser.add_argument("--id", default="bw_mult_8bit_2stage_d65", help="Unique sample ID")
    parser.add_argument("--width", type=int, default=8)
    parser.add_argument("--stages", type=int, default=2)
    parser.add_argument("--density", type=float, default=0.65)
    parser.add_argument("--synth", default="bw_mult_8bit_2stage_synth.v")
    parser.add_argument("--def_file", default="bw_mult_8bit_2stage_placed.def")
    parser.add_argument("--timing", default="post_route_timing.rpt")
    parser.add_argument("--power", default="post_route_power.rpt")
    parser.add_argument("--out_dir", default="ml_dataset")
    args = parser.parse_args()

    extract_sample(
        args.id, args.width, args.stages, args.density,
        args.synth, args.def_file, args.timing, args.power, args.out_dir
    )
