#!/usr/bin/env python3
"""
Parametric Feedforward Pipelined Multiplier RTL Generator
Emits cleanly sliced Baugh-Wooley (signed) and Array (unsigned) multipliers
designed for 100% automated AST pipeline extraction (Wang et al., Algorithm 1).
"""

import os
import argparse


def generate_pipelined_multiplier(width=8, num_stages=2, signed=True, out_dir="rtl_dataset"):
    if width < 4:
        raise ValueError("Width must be >= 4.")
    if num_stages < 1 or num_stages > width:
        raise ValueError(f"num_stages must be between 1 and {width}.")

    arch_prefix = "bw_mult" if signed else "arr_mult"
    mod_name = f"{arch_prefix}_{width}bit_{num_stages}stage"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"{mod_name}.v")

    cut_rows = set()
    if num_stages > 1:
        for s in range(1, num_stages):
            row_idx = round(s * width / num_stages)
            if 0 < row_idx < width:
                cut_rows.add(row_idx)

    lines = [
        f"// Auto-generated {'Signed Baugh-Wooley' if signed else 'Unsigned Array'} Multiplier",
        f"// Width: {width}-bit | Pipeline Stages: {num_stages} (Cuts at rows: {sorted(list(cut_rows))})",
        f"module {mod_name} (",
        "    input  wire                  clk,",
        "    input  wire                  rst_n,",
        f"    input  wire [{width-1}:0]            a,",
        f"    input  wire [{width-1}:0]            b,",
        f"    output wire [{2*width-1}:0]           prod",
        ");",
        ""
    ]

    # --- Stage 0: Input Registers ---
    lines.extend([
        "  // --- Stage 0: Primary Input Registers ---",
        f"  reg [{width-1}:0] a_reg_0;",
        f"  reg [{width-1}:0] b_reg_0;",
        "  always @(posedge clk or negedge rst_n) begin",
        "    if (!rst_n) begin",
        f"      a_reg_0 <= {width}'d0;",
        f"      b_reg_0 <= {width}'d0;",
        "    end else begin",
        "      a_reg_0 <= a;",
        "      b_reg_0 <= b;",
        "    end",
        "  end",
        ""
    ])

    cur_a = "a_reg_0"
    cur_b = "b_reg_0"
    stage_counter = 1

    lines.append("  // --- Baugh-Wooley Partial Product & Accumulation Rows ---")
    for r in range(width):
        if r in cut_rows:
            next_a = f"a_reg_{stage_counter}"
            next_b = f"b_reg_{stage_counter}"
            next_acc = f"acc_reg_{stage_counter}"

            lines.extend([
                f"\n  // --- Pipeline Cut: Stage {stage_counter} Registers (Before Row {r}) ---",
                f"  reg [{width-1}:0]   {next_a};",
                f"  reg [{width-1}:0]   {next_b};",
                f"  reg [{2*width-1}:0] {next_acc};",
                "  always @(posedge clk or negedge rst_n) begin",
                "    if (!rst_n) begin",
                f"      {next_a}   <= {width}'d0;",
                f"      {next_b}   <= {width}'d0;",
                f"      {next_acc} <= {2*width}'d0;",
                "    end else begin",
                f"      {next_a}   <= {cur_a};",
                f"      {next_b}   <= {cur_b};",
                f"      {next_acc} <= row_acc_{r-1};",
                "    end",
                "  end\n"
            ])
            cur_a = next_a
            cur_b = next_b
            stage_counter += 1

        lines.append(f"  // Row {r} Partial Products & Ripple-Carry Accumulation")
        lines.append(f"  wire [{width-1}:0]   pp_{r};")
        lines.append(f"  wire [{2*width-1}:0] term_{r};")
        lines.append(f"  wire [{2*width-1}:0] row_acc_{r};")

        for c in range(width):
            is_msb_row = (r == width - 1)
            is_msb_col = (c == width - 1)
            if signed and (is_msb_row ^ is_msb_col):
                lines.append(f"  assign pp_{r}[{c}] = ~({cur_a}[{c}] & {cur_b}[{r}]);")
            else:
                lines.append(f"  assign pp_{r}[{c}] = {cur_a}[{c}] & {cur_b}[{r}];")

        # Shift row r partial products by r bits into 2N-bit column alignment
        pad_hi = width - r
        if r == 0:
            lines.append(f"  assign term_0 = {{{pad_hi}'d0, pp_0}};")
            if signed:
                # Baugh-Wooley constant correction: +2^N + 2^(2N-1)
                bw_const = (1 << width) + (1 << (2 * width - 1))
                lines.append(f"  assign row_acc_0 = term_0 + {2*width}'d{bw_const};")
            else:
                lines.append("  assign row_acc_0 = term_0;")
        else:
            prev_acc = f"acc_reg_{stage_counter-1}" if r in cut_rows else f"row_acc_{r-1}"
            if pad_hi > 0:
                lines.append(f"  assign term_{r} = {{{pad_hi}'d0, pp_{r}, {r}'d0}};")
            else:
                lines.append(f"  assign term_{r} = {{pp_{r}, {r}'d0}};")
            lines.append(f"  assign row_acc_{r} = {prev_acc} + term_{r};")
        lines.append("")

    # --- Output Register Stage ---
    final_stage = stage_counter
    lines.extend([
        f"  // --- Final Output Register (Stage {final_stage}) ---",
        f"  reg [{2*width-1}:0] prod_reg;",
        "  always @(posedge clk or negedge rst_n) begin",
        "    if (!rst_n) begin",
        f"      prod_reg <= {2*width}'d0;",
        "    end else begin",
        f"      prod_reg <= row_acc_{width-1};",
        "    end",
        "  end",
        "",
        "  assign prod = prod_reg;",
        "endmodule",
        ""
    ])

    with open(out_path, "w") as f:
        f.write("\n".join(lines))
    print(f"[GENERATED] {out_path} ({width}-bit, {num_stages+1} total register boundaries)")
    return out_path, mod_name


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate pipelined multipliers for async desynchronization.")
    parser.add_argument("--sweep", action="store_true", help="Generate a full sweep of bit-widths and stage counts.")
    parser.add_argument("--width", type=int, default=8, help="Operand bit-width (default: 8).")
    parser.add_argument("--stages", type=int, default=2, help="Internal pipeline cuts (default: 2).")
    parser.add_argument("--unsigned", action="store_true", help="Generate unsigned array multiplier instead of signed Baugh-Wooley.")
    args = parser.parse_args()

    if args.sweep:
        for w in [8, 12, 16, 24, 32]:
            for stg in [1, 2, 4, 6]:
                if stg <= w:
                    generate_pipelined_multiplier(width=w, num_stages=stg, signed=True)
    else:
        generate_pipelined_multiplier(
            width=args.width,
            num_stages=args.stages,
            signed=not args.unsigned
        )
