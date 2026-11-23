#!/usr/bin/env python3
"""
Flat, Pyverilog-Clean Parameterized Pipelined AES Round Generator
(SubBytes + ShiftRows + MixColumns + AddRoundKey)
Single top module with pure Verilog-2001 constructs so async_converter.py
extracts pipeline stages 100% automatically.
"""

import os

AES_SBOX = [
    0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
    0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
    0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
    0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
    0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
    0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
    0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
    0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
    0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
    0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
    0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
    0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
    0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
    0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
    0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
    0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16,
]


def generate_pipelined_aes(width=64, num_stages=2, out_dir="rtl_dataset"):
    assert width in (32, 64, 128), "Width must be 32, 64, or 128 bits"
    assert num_stages in (1, 2, 4), "Stages must be 1, 2, or 4"
    os.makedirs(out_dir, exist_ok=True)

    num_bytes = width // 8
    num_cols = width // 32
    mod_name = f"aes_round_{width}bit_{num_stages}stage"
    v_path = os.path.join(out_dir, f"{mod_name}.v")

    lines = [
        f"module {mod_name} (",
        "    input  wire clk,",
        "    input  wire rst,",
        f"    input  wire [{width-1}:0] state_in,",
        f"    input  wire [{width-1}:0] round_key,",
        f"    output wire [{width-1}:0] state_out",
        ");",
        "",
        f"    reg [{width-1}:0] st_s0;",
        f"    reg [{width-1}:0] rk_s0;",
        "    always @(posedge clk or posedge rst) begin",
        "        if (rst) begin",
        f"            st_s0 <= {width}'d0;",
        f"            rk_s0 <= {width}'d0;",
        "        end else begin",
        "            st_s0 <= state_in;",
        "            rk_s0 <= round_key;",
        "        end",
        "    end",
        "",
        f"    // Step 1: SubBytes ({num_bytes} parallel 8-bit S-Boxes)",
        f"    reg [{width-1}:0] sb_comb;",
        "    always @(*) begin",
    ]

    for b in range(num_bytes):
        hi, lo = (b + 1) * 8 - 1, b * 8
        lines.append(f"        case (st_s0[{hi}:{lo}])")
        for idx, val in enumerate(AES_SBOX):
            lines.append(f"            8'h{idx:02x}: sb_comb[{hi}:{lo}] = 8'h{val:02x};")
        lines.append(f"            default: sb_comb[{hi}:{lo}] = 8'h00;")
        lines.append("        endcase")

    lines.extend([
        "    end",
        f"    wire [{width-1}:0] sb_wire;",
        "    assign sb_wire = sb_comb;",
        "",
    ])

    if num_stages >= 2:
        lines.extend([
            f"    reg [{width-1}:0] sb_reg;",
            f"    reg [{width-1}:0] rk_s1;",
            "    always @(posedge clk or posedge rst) begin",
            "        if (rst) begin",
            f"            sb_reg <= {width}'d0;",
            f"            rk_s1  <= {width}'d0;",
            "        end else begin",
            "            sb_reg <= sb_wire;",
            "            rk_s1  <= rk_s0;",
            "        end",
            "    end",
        ])
        post_sb = "sb_reg"
        rk_post_sb = "rk_s1"
    else:
        post_sb = "sb_wire"
        rk_post_sb = "rk_s0"

    # Step 2: ShiftRows permutation
    lines.append(f"\n    // Step 2: ShiftRows")
    lines.append(f"    wire [{width-1}:0] sr_wire;")
    for c in range(num_cols):
        for r in range(4):
            src_col = (c + r) % num_cols
            dst_byte = c * 4 + r
            src_byte = src_col * 4 + r
            lines.append(
                f"    assign sr_wire[{(dst_byte+1)*8-1}:{dst_byte*8}] = "
                f"{post_sb}[{(src_byte+1)*8-1}:{src_byte*8}];"
            )

    if num_stages == 4:
        lines.extend([
            f"    reg [{width-1}:0] sr_reg;",
            f"    reg [{width-1}:0] rk_s2;",
            "    always @(posedge clk or posedge rst) begin",
            "        if (rst) begin",
            f"            sr_reg <= {width}'d0;",
            f"            rk_s2  <= {width}'d0;",
            "        end else begin",
            "            sr_reg <= sr_wire;",
            f"            rk_s2  <= {rk_post_sb};",
            "        end",
            "    end",
        ])
        post_sr = "sr_reg"
        rk_post_sr = "rk_s2"
    else:
        post_sr = "sr_wire"
        rk_post_sr = rk_post_sb

    # Step 3: MixColumns GF(2^8) MDS Diffusion (pure assign expressions)
    lines.append(f"\n    // Step 3: MixColumns ({num_cols} columns)")
    lines.append(f"    wire [{width-1}:0] mc_wire;")
    for c in range(num_cols):
        b0_hi, b0_lo = c * 32 + 31, c * 32 + 24
        b1_hi, b1_lo = c * 32 + 23, c * 32 + 16
        b2_hi, b2_lo = c * 32 + 15, c * 32 + 8
        b3_hi, b3_lo = c * 32 + 7,  c * 32
        lines.extend([
            f"    wire [7:0] c{c}_s0 = {post_sr}[{b0_hi}:{b0_lo}];",
            f"    wire [7:0] c{c}_s1 = {post_sr}[{b1_hi}:{b1_lo}];",
            f"    wire [7:0] c{c}_s2 = {post_sr}[{b2_hi}:{b2_lo}];",
            f"    wire [7:0] c{c}_s3 = {post_sr}[{b3_hi}:{b3_lo}];",
            f"    wire [7:0] c{c}_x0 = c{c}_s0[7] ? ({{c{c}_s0[6:0], 1'b0}} ^ 8'h1b) : {{c{c}_s0[6:0], 1'b0}};",
            f"    wire [7:0] c{c}_x1 = c{c}_s1[7] ? ({{c{c}_s1[6:0], 1'b0}} ^ 8'h1b) : {{c{c}_s1[6:0], 1'b0}};",
            f"    wire [7:0] c{c}_x2 = c{c}_s2[7] ? ({{c{c}_s2[6:0], 1'b0}} ^ 8'h1b) : {{c{c}_s2[6:0], 1'b0}};",
            f"    wire [7:0] c{c}_x3 = c{c}_s3[7] ? ({{c{c}_s3[6:0], 1'b0}} ^ 8'h1b) : {{c{c}_s3[6:0], 1'b0}};",
            f"    assign mc_wire[{b0_hi}:{b0_lo}] = c{c}_x0 ^ (c{c}_x1 ^ c{c}_s1) ^ c{c}_s2 ^ c{c}_s3;",
            f"    assign mc_wire[{b1_hi}:{b1_lo}] = c{c}_s0 ^ c{c}_x1 ^ (c{c}_x2 ^ c{c}_s2) ^ c{c}_s3;",
            f"    assign mc_wire[{b2_hi}:{b2_lo}] = c{c}_s0 ^ c{c}_s1 ^ c{c}_x2 ^ (c{c}_x3 ^ c{c}_s3);",
            f"    assign mc_wire[{b3_hi}:{b3_lo}] = (c{c}_x0 ^ c{c}_s0) ^ c{c}_s1 ^ c{c}_s2 ^ c{c}_x3;",
        ])

    if num_stages == 4:
        lines.extend([
            f"    reg [{width-1}:0] mc_reg;",
            f"    reg [{width-1}:0] rk_s3;",
            "    always @(posedge clk or posedge rst) begin",
            "        if (rst) begin",
            f"            mc_reg <= {width}'d0;",
            f"            rk_s3  <= {width}'d0;",
            "        end else begin",
            "            mc_reg <= mc_wire;",
            f"            rk_s3  <= {rk_post_sr};",
            "        end",
            "    end",
        ])
        post_mc = "mc_reg"
        rk_post_mc = "rk_s3"
    else:
        post_mc = "mc_wire"
        rk_post_mc = rk_post_sr

    lines.extend([
        "",
        "    // Step 4: AddRoundKey + Output Register",
        f"    wire [{width-1}:0] ark_wire;",
        f"    assign ark_wire = {post_mc} ^ {rk_post_mc};",
        f"    reg [{width-1}:0] out_reg;",
        "    always @(posedge clk or posedge rst) begin",
        "        if (rst) begin",
        f"            out_reg <= {width}'d0;",
        "        end else begin",
        "            out_reg <= ark_wire;",
        "        end",
        "    end",
        "    assign state_out = out_reg;",
        "endmodule",
        "",
    ])

    with open(v_path, "w") as f:
        f.write("\n".join(lines))

    print(f"[GENERATED] {v_path} ({width}-bit AES Round, {num_stages} stages)")
    return v_path, mod_name


if __name__ == "__main__":
    generate_pipelined_aes(width=64, num_stages=2)
