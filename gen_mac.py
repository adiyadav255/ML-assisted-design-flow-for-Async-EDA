#!/usr/bin/env python3
"""
Parameterized Feedforward Pipelined Multiply-Accumulate (MAC) RTL Generator
Computes P = (A * B) + C across clean pipeline register boundaries so
async_converter.py extracts stages 100% automatically without feedback loops.
"""

import os


def generate_pipelined_mac(width=8, num_stages=2, signed=True, out_dir="rtl_dataset"):
    assert width >= 4, "Bit width must be >= 4"
    assert num_stages >= 2, "MAC requires >= 2 stages (multiplier + accumulator)"
    os.makedirs(out_dir, exist_ok=True)

    prod_w = 2 * width
    acc_w = prod_w + 1
    sign_kw = "signed " if signed else ""
    mod_name = f"mac_{width}bit_{num_stages}stage"
    v_path = os.path.join(out_dir, f"{mod_name}.v")

    mult_stages = num_stages - 1  # Final stage is dedicated to wide accumulation

    lines = [
        f"module {mod_name} (",
        "    input  wire clk,",
        "    input  wire rst,",
        f"    input  wire {sign_kw}[{width-1}:0] a,",
        f"    input  wire {sign_kw}[{width-1}:0] b,",
        f"    input  wire {sign_kw}[{prod_w-1}:0] c_in,",
        f"    output wire {sign_kw}[{acc_w-1}:0] acc_out",
        ");",
        "",
        f"    reg {sign_kw}[{width-1}:0] a_reg;",
        f"    reg {sign_kw}[{width-1}:0] b_reg;",
        f"    reg {sign_kw}[{prod_w-1}:0] c_reg_0;",
        "    always @(posedge clk or posedge rst) begin",
        "        if (rst) begin",
        f"            a_reg <= {width}'d0;",
        f"            b_reg <= {width}'d0;",
        f"            c_reg_0 <= {prod_w}'d0;",
        "        end else begin",
        "            a_reg <= a;",
        "            b_reg <= b;",
        "            c_reg_0 <= c_in;",
        "        end",
        "    end",
        "",
    ]

    # Partial products
    for i in range(width):
        lines.append(f"    wire [{width-1}:0] pp_{i};")
        for j in range(width):
            if signed and ((i == width - 1) ^ (j == width - 1)):
                lines.append(f"    assign pp_{i}[{j}] = ~(a_reg[{i}] & b_reg[{j}]);")
            else:
                lines.append(f"    assign pp_{i}[{j}] = a_reg[{i}] & b_reg[{j}];")

    lines.append("")
    lines.append(f"    wire [{prod_w-1}:0] row_sum_0;")
    lines.append(f"    assign row_sum_0 = {{{{{width}{{1'b0}}}}, pp_0}};")

    cut_rows = set()
    if mult_stages > 1:
        for s in range(1, mult_stages):
            cut_rows.add(int(round(s * (width - 1) / mult_stages)))

    stage_idx = 0
    for r in range(1, width):
        shifted = f"{{{{({prod_w - width - r}){{1'b0}}}}, pp_{r}, {{{r}{{1'b0}}}}}}"
        lines.append(f"    wire [{prod_w-1}:0] comb_sum_{r};")
        lines.append(f"    assign comb_sum_{r} = row_sum_{r-1} + {shifted};")

        if r in cut_rows:
            stage_idx += 1
            lines.extend([
                f"    reg [{prod_w-1}:0] row_sum_{r};",
                f"    reg {sign_kw}[{prod_w-1}:0] c_reg_{stage_idx};",
                "    always @(posedge clk or posedge rst) begin",
                "        if (rst) begin",
                f"            row_sum_{r} <= {prod_w}'d0;",
                f"            c_reg_{stage_idx} <= {prod_w}'d0;",
                "        end else begin",
                f"            row_sum_{r} <= comb_sum_{r};",
                f"            c_reg_{stage_idx} <= c_reg_{stage_idx-1};",
                "        end",
                "    end",
            ])
        else:
            lines.append(f"    wire [{prod_w-1}:0] row_sum_{r};")
            lines.append(f"    assign row_sum_{r} = comb_sum_{r};")

    # Multiplier output register boundary
    lines.extend([
        "",
        f"    wire [{prod_w-1}:0] mult_raw;",
    ])
    if signed:
        sign_fix = (1 << (prod_w - 1)) + (1 << width)
        lines.append(f"    assign mult_raw = row_sum_{width-1} + {prod_w}'d{sign_fix};")
    else:
        lines.append(f"    assign mult_raw = row_sum_{width-1};")

    lines.extend([
        f"    reg {sign_kw}[{prod_w-1}:0] prod_reg;",
        f"    reg {sign_kw}[{prod_w-1}:0] c_acc_reg;",
        "    always @(posedge clk or posedge rst) begin",
        "        if (rst) begin",
        f"            prod_reg <= {prod_w}'d0;",
        f"            c_acc_reg <= {prod_w}'d0;",
        "        end else begin",
        "            prod_reg <= mult_raw;",
        f"            c_acc_reg <= c_reg_{stage_idx};",
        "        end",
        "    end",
        "",
        f"    // Final Stage ({num_stages}): Wide Carry-Propagate Accumulation",
        f"    wire {sign_kw}[{acc_w-1}:0] acc_comb;",
        "    assign acc_comb = prod_reg + c_acc_reg;",
        f"    reg {sign_kw}[{acc_w-1}:0] acc_reg;",
        "    always @(posedge clk or posedge rst) begin",
        "        if (rst) begin",
        f"            acc_reg <= {acc_w}'d0;",
        "        end else begin",
        "            acc_reg <= acc_comb;",
        "        end",
        "    end",
        "    assign acc_out = acc_reg;",
        "endmodule",
        "",
    ])

    with open(v_path, "w") as f:
        f.write("\n".join(lines))

    print(f"[GENERATED] {v_path} ({width}-bit MAC, {num_stages} stages)")
    return v_path, mod_name


if __name__ == "__main__":
    generate_pipelined_mac(width=8, num_stages=2)
