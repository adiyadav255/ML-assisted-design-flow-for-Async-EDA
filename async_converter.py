#!/usr/bin/env python3
"""
Bundled-Data Asynchronous RTL Desynchronization Converter
Reference: Wang et al., "An End-to-End Bundled-Data Asynchronous Circuits Design Flow:
           From RTL to GDS", IEEE TVLSI 2024/2025.
"""

import sys
import os
import re
from collections import defaultdict
import pyverilog.vparser.ast as vast
from pyverilog.vparser.parser import parse


def get_identifiers(node):
    names = set()
    if isinstance(node, vast.Identifier):
        names.add(node.name)
    elif hasattr(node, "children"):
        for child in node.children():
            names.update(get_identifiers(child))
    return names


class AsyncConverter:
    def __init__(self, verilog_file, top_module_name, clk_name="clk", rst_name="rst_n"):
        self.verilog_file = verilog_file
        self.top_name = top_module_name
        self.clk_name = clk_name
        self.rst_name = rst_name

        self.inports = set()
        self.outports = set()
        self.combsets = []
        self.seqsets = []
        self.pipeDict = defaultdict(list)

    def preprocess(self):
        """Step 1: Extract inports, outports, combsets, and seqsets via AST traversal"""
        ast, _ = parse([self.verilog_file])
        top_module = None
        for desc in ast.description.definitions:
            if isinstance(desc, vast.ModuleDef) and desc.name == self.top_name:
                top_module = desc
                break

        if not top_module:
            raise ValueError(f"Module '{self.top_name}' not found in {self.verilog_file}")

        # 1. Extract primary I/O ports (supports both ANSI portlist and body Decl)
        port_nodes = []
        if top_module.portlist:
            for p in top_module.portlist.ports:
                port_nodes.append(p.first if hasattr(p, "first") else p)
        for item in top_module.items:
            if isinstance(item, vast.Decl):
                port_nodes.extend(item.list)

        for decl_item in port_nodes:
            if isinstance(decl_item, vast.Input):
                if decl_item.name not in [self.clk_name, self.rst_name]:
                    self.inports.add(decl_item.name)
            elif isinstance(decl_item, vast.Output):
                self.outports.add(decl_item.name)

        # 2. Extract combinational paths (assign statements and combinational always blocks)
        for item in top_module.items:
            if isinstance(item, vast.Assign):
                lhs_names = get_identifiers(item.left)
                rhs_names = get_identifiers(item.right)
                for lhs in lhs_names:
                    self.combsets.append((lhs, rhs_names))

            elif isinstance(item, vast.Always):
                is_clocked = False
                if item.sens_list and item.sens_list.list:
                    for edge in item.sens_list.list:
                        if getattr(edge, "type", None) in ("posedge", "negedge") and get_identifiers(edge.sig) == {self.clk_name}:
                            is_clocked = True
                            break

                def extract_assignments(b_node, nonblocking=True):
                    assignments = []
                    target_cls = vast.NonblockingSubstitution if nonblocking else vast.BlockingSubstitution
                    if isinstance(b_node, target_cls):
                        lhs = get_identifiers(b_node.left)
                        rhs = get_identifiers(b_node.right)
                        for l in lhs:
                            assignments.append((l, rhs))
                    elif hasattr(b_node, "children"):
                        for child in b_node.children():
                            assignments.extend(extract_assignments(child, nonblocking))
                    return assignments

                if is_clocked:
                    self.seqsets.extend(extract_assignments(item.statement, nonblocking=True))
                else:
                    self.combsets.extend(extract_assignments(item.statement, nonblocking=False))

    def findconnect(self, inpins, target_set):
        """Graph traversal step to link dependencies"""
        connected_modules = []
        outpins = set()
        for target, src_pins in target_set:
            if src_pins.intersection(inpins):
                connected_modules.append(target)
                outpins.add(target)
        return connected_modules, outpins

    def process_pipeline(self):
        """Step 2: Algorithm 1 - Auto-Identification of Linear Pipeline (Wang et al.)"""
        inpins = set(self.inports)
        stage = 0
        visited_seq = set()

        while True:
            # Propagate transitively through multi-level combinational dependencies
            active_pins = set(inpins)
            while True:
                _, comb_outs = self.findconnect(active_pins, self.combsets)
                new_pins = comb_outs - active_pins
                if not new_pins:
                    break
                active_pins.update(new_pins)

            # Find sequential registers driven by this combinational cone
            seq_mods, seq_outs = self.findconnect(active_pins, self.seqsets)
            new_seq = list(dict.fromkeys(m for m in seq_mods if m not in visited_seq))

            if not new_seq:
                break

            self.pipeDict[stage] = new_seq
            visited_seq.update(new_seq)

            # Propagate from stage registers to check if primary outputs are reached
            post_reg_pins = set(seq_outs)
            while True:
                _, final_comb = self.findconnect(post_reg_pins, self.combsets)
                new_post = final_comb - post_reg_pins
                if not new_post:
                    break
                post_reg_pins.update(new_post)

            if post_reg_pins.intersection(self.outports):
                break
            else:
                inpins = set(seq_outs)
                stage += 1

        print(f"[INFO] Pipeline identification complete: {len(self.pipeDict)} stages detected.")
        for stg, regs in self.pipeDict.items():
            preview = ", ".join(regs[:4]) + ("..." if len(regs) > 4 else "")
            print(f"  - Stage {stg}: {len(regs)} registers ({preview})")

    def generate_async_rtl(self, out_rtl_path):
        """Step 3: Emit desynchronized RTL with Click controllers and simulation delays"""
        num_stages = len(self.pipeDict)
        if num_stages == 0:
            raise RuntimeError("No pipeline stages identified.")

        with open(self.verilog_file, "r") as f:
            code = f.read()

        wire_decls = ["\n  // --- Asynchronous Control Network Wires ---"]
        for i in range(num_stages):
            wire_decls.append(f"  wire local_clk_{i};")
            wire_decls.append(f"  wire req_s{i}, ack_s{i};")
            if i > 0:
                wire_decls.append(f"  wire req_del_s{i};")

        instantiations = ["\n  // --- Click Handshake Controllers (Wang et al.) ---"]

        if num_stages == 1:
            instantiations.append(
                f"  click_source click_inst_0 (\n"
                f"    .rst_n({self.rst_name}),\n"
                f"    .ack_in(req_s0),\n"
                f"    .req_out(req_s0),\n"
                f"    .local_clk(local_clk_0)\n"
                f"  );"
            )
        else:
            # 1. Source Controller (Stage 0)
            instantiations.append(
                f"  click_source click_inst_0 (\n"
                f"    .rst_n({self.rst_name}),\n"
                f"    .ack_in(ack_s1),\n"
                f"    .req_out(req_s0),\n"
                f"    .local_clk(local_clk_0)\n"
                f"  );"
            )

            # 2. Reg Controllers (Intermediate Stages)
            for i in range(1, num_stages - 1):
                instantiations.append(f"  assign #10 req_del_s{i} = req_s{i-1};")
                instantiations.append(
                    f"  click_reg click_inst_{i} (\n"
                    f"    .rst_n({self.rst_name}),\n"
                    f"    .in_req(req_del_s{i}),\n"
                    f"    .out_ack(ack_s{i+1}),\n"
                    f"    .in_ack(ack_s{i}),\n"
                    f"    .out_req(req_s{i}),\n"
                    f"    .local_clk(local_clk_{i})\n"
                    f"  );"
                )

            # 3. Sink Controller (Final Stage)
            last = num_stages - 1
            instantiations.append(f"  assign #10 req_del_s{last} = req_s{last-1};")
            instantiations.append(
                f"  click_sink click_inst_{last} (\n"
                f"    .rst_n({self.rst_name}),\n"
                f"    .in_req(req_del_s{last}),\n"
                f"    .in_ack(ack_s{last}),\n"
                f"    .local_clk(local_clk_{last})\n"
                f"  );"
            )

        modified_code = code
        for stage, regs in self.pipeDict.items():
            for reg in regs:
                pattern = rf"always\s*@\(\s*posedge\s+{self.clk_name}([^)]*)\)\s*begin[\s\S]*?\b{re.escape(reg)}\b[\s\S]*?<="
                def clk_repl(match):
                    return match.group(0).replace(f"posedge {self.clk_name}", f"posedge local_clk_{stage}")
                modified_code = re.sub(pattern, clk_repl, modified_code)

        payload = "\n".join(wire_decls) + "\n" + "\n".join(instantiations) + "\n"
        final_code = re.sub(r"\bendmodule\b", payload + "endmodule", modified_code)

        with open(out_rtl_path, "w") as f:
            f.write(final_code)
        print(f"[SUCCESS] Wrote asynchronous Verilog to {out_rtl_path}")

    def generate_ptc_sdc(self, out_sdc_path, target_period_ns=2.0):
        """Step 4: Emit SDC using Propagated Timing Constraints (PTC) method"""
        num_stages = len(self.pipeDict)
        sdc_lines = [
            "# Propagated Timing Constraints (PTC) SDC",
            "# Auto-generated based on Wang et al. (IEEE TVLSI 2024)",
            "",
            "# 1. Define Primary Virtual Clock at Stage 0 Click Pulse",
            f"create_clock -name VCLK_STAGE_0 -period {target_period_ns} [get_pins click_inst_0/local_clk]",
            ""
        ]

        for i in range(1, num_stages):
            src_inst = f"click_inst_{i-1}"
            cur_inst = f"click_inst_{i}"
            sdc_lines.append(
                f"# Derived clock for Stage {i}\n"
                f"create_generated_clock -name VCLK_STAGE_{i} \\\n"
                f"  -source [get_pins {src_inst}/local_clk] \\\n"
                f"  -divide_by 1 [get_pins {cur_inst}/local_clk]"
            )

        sdc_lines.append("\n# Prevent PnR CTS from skew-balancing asynchronous local clock pins")
        for i in range(num_stages):
            sdc_lines.append(f"# OpenROAD CTS exclusion handled in PnR Tcl:  [get_pins click_inst_{i}/local_clk]")

        with open(out_sdc_path, "w") as f:
            f.write("\n".join(sdc_lines) + "\n")
        print(f"[SUCCESS] Wrote PTC SDC constraints to {out_sdc_path}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python3 async_converter.py <input_sync.v> <top_module_name>")
        sys.exit(1)

    src_v = sys.argv[1]
    top_mod = sys.argv[2]

    converter = AsyncConverter(src_v, top_mod)
    converter.preprocess()
    converter.process_pipeline()

    base_name = os.path.splitext(src_v)[0]
    converter.generate_async_rtl(f"{base_name}_async.v")
    converter.generate_ptc_sdc(f"{base_name}_ptc.sdc", target_period_ns=2.0)
