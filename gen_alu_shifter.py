#!/usr/bin/env python3
"""
Parameterized Feedforward Pipelined ALU + Barrel Shifter RTL Generator
Generates MUX/XOR-dominant datapaths (logical/arithmetic shift, bitwise XOR/AND/OR,
add/sub) with clean pipeline register boundaries for async_converter.py.
"""

import os
import math


def generate_pipelined_alu_shifter(width=16, num_stages=2, out_dir="rtl_dataset"):
    assert width in (8, 16, 32), "Width must be 8, 16, or 32"
    assert num_stages in (1, 2, 4), "Stages must be 1, 2, or 4"
    os.makedirs(out_dir, exist_ok=True)

    sh_bits = int(math.log2(width))
    mod_name = f"alu_shifter_{width}bit_{num_stages}stage"
    v_path = os.path.join(out_dir, f"{mod_name}.v")

    lines = [
        f"module {mod_name} (",
        "    input  wire clk,",
        "    input  wire rst,",
        f"    input  wire [{width-1}:0] op_a,",
        f"    input  wire [{width-1}:0] op_b,",
        f"    input  wire [{sh_bits-1}:0] shamt,",
        "    input  wire [2:0] opcode,",
        f"    output wire [{width-1}:0] alu_out",
        ");",
        "",
        f"    reg [{width-1}:0] a_s0;",
        f"    reg [{width-1}:0] b_s0;",
        f"    reg [{sh_bits-1}:0] sh_s0;",
        "    reg [2:0] op_s0;",
        "    always @(posedge clk or posedge rst) begin",
        "        if (rst) begin",
        f"            a_s0 <= {width}'d0;",
        f"            b_s0 <= {width}'d0;",
        f"            sh_s0 <= {sh_bits}'d0;",
        "            op_s0 <= 3'd0;",
        "        end else begin",
        "            a_s0 <= op_a;",
        "            b_s0 <= op_b;",
        "            sh_s0 <= shamt;",
        "            op_s0 <= opcode;",
        "        end",
        "    end",
        "",
    ]

    # Build logarithmic barrel-shifter + ALU stages
    curr_data = "a_s0"
    curr_b = "b_s0"
    curr_sh = "sh_s0"
    curr_op = "op_s0"

    # Distribute barrel-shifter mux levels across requested pipeline stages
    levels_per_stage = max(1, math.ceil(sh_bits / num_stages))
    stage_cnt = 0

    for lvl in range(sh_bits):
        shift_amt = 1 << lvl
        next_wire = f"sh_lvl_{lvl}"
        lines.extend([
            f"    wire [{width-1}:0] {next_wire};",
            f"    assign {next_wire} = {curr_sh}[{lvl}] ? "
            f"({curr_op}[0] ? {{{{{shift_amt}{{1'b0}}}}, {curr_data}[{width-1}:{shift_amt}]}} : "
            f"{{{curr_data}[{width-1-shift_amt}:0], {{{shift_amt}{{1'b0}}}}}}) : {curr_data};",
        ])
        curr_data = next_wire

        # Insert intermediate pipeline registers if num_stages > 1
        if (lvl + 1) % levels_per_stage == 0 and stage_cnt < num_stages - 1:
            stage_cnt += 1
            lines.extend([
                f"    reg [{width-1}:0] d_s{stage_cnt};",
                f"    reg [{width-1}:0] b_s{stage_cnt};",
                f"    reg [{sh_bits-1}:0] sh_s{stage_cnt};",
                f"    reg [2:0] op_s{stage_cnt};",
                "    always @(posedge clk or posedge rst) begin",
                "        if (rst) begin",
                f"            d_s{stage_cnt} <= {width}'d0;",
                f"            b_s{stage_cnt} <= {width}'d0;",
                f"            sh_s{stage_cnt} <= {sh_bits}'d0;",
                f"            op_s{stage_cnt} <= 3'd0;",
                "        end else begin",
                f"            d_s{stage_cnt} <= {curr_data};",
                f"            b_s{stage_cnt} <= {curr_b};",
                f"            sh_s{stage_cnt} <= {curr_sh};",
                f"            op_s{stage_cnt} <= {curr_op};",
                "        end",
                "    end",
            ])
            curr_data = f"d_s{stage_cnt}"
            curr_b = f"b_s{stage_cnt}"
            curr_sh = f"sh_s{stage_cnt}"
            curr_op = f"op_s{stage_cnt}"

    # Final ALU logic reduction + output register boundary
    lines.extend([
        "",
        f"    wire [{width-1}:0] alu_comb;",
        f"    assign alu_comb = ({curr_op} == 3'b000) ? ({curr_data} + {curr_b}) :",
        f"                      ({curr_op} == 3'b001) ? ({curr_data} - {curr_b}) :",
        f"                      ({curr_op} == 3'b010) ? ({curr_data} ^ {curr_b}) :",
        f"                      ({curr_op} == 3'b011) ? ({curr_data} & {curr_b}) :",
        f"                      ({curr_op} == 3'b100) ? ({curr_data} | {curr_b}) :",
        f"                                             ~({curr_data} ^ {curr_b});",
        "",
        f"    reg [{width-1}:0] out_reg;",
        "    always @(posedge clk or posedge rst) begin",
        "        if (rst) begin",
        f"            out_reg <= {width}'d0;",
        "        end else begin",
        "            out_reg <= alu_comb;",
        "        end",
        "    end",
        "    assign alu_out = out_reg;",
        "endmodule",
        "",
    ])

    with open(v_path, "w") as f:
        f.write("\n".join(lines))

    print(f"[GENERATED] {v_path} ({width}-bit ALU/Shifter, {num_stages} stages)")
    return v_path, mod_name


if __name__ == "__main__":
    generate_pipelined_alu_shifter(width=16, num_stages=2)
