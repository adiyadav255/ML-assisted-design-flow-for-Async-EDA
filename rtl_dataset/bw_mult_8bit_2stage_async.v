`timescale 1ns/1ps
// Auto-generated Signed Baugh-Wooley Multiplier
// Width: 8-bit | Pipeline Stages: 2 (Cuts at rows: [4])
module bw_mult_8bit_2stage (
    input  wire                  clk,
    input  wire                  rst_n,
    input  wire [7:0]            a,
    input  wire [7:0]            b,
    output wire [15:0]           prod
);

  // --- Stage 0: Primary Input Registers ---
  reg [7:0] a_reg_0;
  reg [7:0] b_reg_0;
  always @(posedge local_clk_0 or negedge rst_n) begin
    if (!rst_n) begin
      a_reg_0 <= 8'd0;
      b_reg_0 <= 8'd0;
    end else begin
      a_reg_0 <= a;
      b_reg_0 <= b;
    end
  end

  // --- Baugh-Wooley Partial Product & Accumulation Rows ---
  // Row 0 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_0;
  wire [15:0] term_0;
  wire [15:0] row_acc_0;
  assign pp_0[0] = a_reg_0[0] & b_reg_0[0];
  assign pp_0[1] = a_reg_0[1] & b_reg_0[0];
  assign pp_0[2] = a_reg_0[2] & b_reg_0[0];
  assign pp_0[3] = a_reg_0[3] & b_reg_0[0];
  assign pp_0[4] = a_reg_0[4] & b_reg_0[0];
  assign pp_0[5] = a_reg_0[5] & b_reg_0[0];
  assign pp_0[6] = a_reg_0[6] & b_reg_0[0];
  assign pp_0[7] = ~(a_reg_0[7] & b_reg_0[0]);
  assign term_0 = {8'd0, pp_0};
  assign row_acc_0 = term_0 + 16'd33024;

  // Row 1 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_1;
  wire [15:0] term_1;
  wire [15:0] row_acc_1;
  assign pp_1[0] = a_reg_0[0] & b_reg_0[1];
  assign pp_1[1] = a_reg_0[1] & b_reg_0[1];
  assign pp_1[2] = a_reg_0[2] & b_reg_0[1];
  assign pp_1[3] = a_reg_0[3] & b_reg_0[1];
  assign pp_1[4] = a_reg_0[4] & b_reg_0[1];
  assign pp_1[5] = a_reg_0[5] & b_reg_0[1];
  assign pp_1[6] = a_reg_0[6] & b_reg_0[1];
  assign pp_1[7] = ~(a_reg_0[7] & b_reg_0[1]);
  assign term_1 = {7'd0, pp_1, 1'd0};
  assign row_acc_1 = row_acc_0 + term_1;

  // Row 2 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_2;
  wire [15:0] term_2;
  wire [15:0] row_acc_2;
  assign pp_2[0] = a_reg_0[0] & b_reg_0[2];
  assign pp_2[1] = a_reg_0[1] & b_reg_0[2];
  assign pp_2[2] = a_reg_0[2] & b_reg_0[2];
  assign pp_2[3] = a_reg_0[3] & b_reg_0[2];
  assign pp_2[4] = a_reg_0[4] & b_reg_0[2];
  assign pp_2[5] = a_reg_0[5] & b_reg_0[2];
  assign pp_2[6] = a_reg_0[6] & b_reg_0[2];
  assign pp_2[7] = ~(a_reg_0[7] & b_reg_0[2]);
  assign term_2 = {6'd0, pp_2, 2'd0};
  assign row_acc_2 = row_acc_1 + term_2;

  // Row 3 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_3;
  wire [15:0] term_3;
  wire [15:0] row_acc_3;
  assign pp_3[0] = a_reg_0[0] & b_reg_0[3];
  assign pp_3[1] = a_reg_0[1] & b_reg_0[3];
  assign pp_3[2] = a_reg_0[2] & b_reg_0[3];
  assign pp_3[3] = a_reg_0[3] & b_reg_0[3];
  assign pp_3[4] = a_reg_0[4] & b_reg_0[3];
  assign pp_3[5] = a_reg_0[5] & b_reg_0[3];
  assign pp_3[6] = a_reg_0[6] & b_reg_0[3];
  assign pp_3[7] = ~(a_reg_0[7] & b_reg_0[3]);
  assign term_3 = {5'd0, pp_3, 3'd0};
  assign row_acc_3 = row_acc_2 + term_3;


  // --- Pipeline Cut: Stage 1 Registers (Before Row 4) ---
  reg [7:0]   a_reg_1;
  reg [7:0]   b_reg_1;
  reg [15:0] acc_reg_1;
  always @(posedge local_clk_0 or negedge rst_n) begin
    if (!rst_n) begin
      a_reg_1   <= 8'd0;
      b_reg_1   <= 8'd0;
      acc_reg_1 <= 16'd0;
    end else begin
      a_reg_1   <= a_reg_0;
      b_reg_1   <= b_reg_0;
      acc_reg_1 <= row_acc_3;
    end
  end

  // Row 4 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_4;
  wire [15:0] term_4;
  wire [15:0] row_acc_4;
  assign pp_4[0] = a_reg_1[0] & b_reg_1[4];
  assign pp_4[1] = a_reg_1[1] & b_reg_1[4];
  assign pp_4[2] = a_reg_1[2] & b_reg_1[4];
  assign pp_4[3] = a_reg_1[3] & b_reg_1[4];
  assign pp_4[4] = a_reg_1[4] & b_reg_1[4];
  assign pp_4[5] = a_reg_1[5] & b_reg_1[4];
  assign pp_4[6] = a_reg_1[6] & b_reg_1[4];
  assign pp_4[7] = ~(a_reg_1[7] & b_reg_1[4]);
  assign term_4 = {4'd0, pp_4, 4'd0};
  assign row_acc_4 = acc_reg_1 + term_4;

  // Row 5 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_5;
  wire [15:0] term_5;
  wire [15:0] row_acc_5;
  assign pp_5[0] = a_reg_1[0] & b_reg_1[5];
  assign pp_5[1] = a_reg_1[1] & b_reg_1[5];
  assign pp_5[2] = a_reg_1[2] & b_reg_1[5];
  assign pp_5[3] = a_reg_1[3] & b_reg_1[5];
  assign pp_5[4] = a_reg_1[4] & b_reg_1[5];
  assign pp_5[5] = a_reg_1[5] & b_reg_1[5];
  assign pp_5[6] = a_reg_1[6] & b_reg_1[5];
  assign pp_5[7] = ~(a_reg_1[7] & b_reg_1[5]);
  assign term_5 = {3'd0, pp_5, 5'd0};
  assign row_acc_5 = row_acc_4 + term_5;

  // Row 6 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_6;
  wire [15:0] term_6;
  wire [15:0] row_acc_6;
  assign pp_6[0] = a_reg_1[0] & b_reg_1[6];
  assign pp_6[1] = a_reg_1[1] & b_reg_1[6];
  assign pp_6[2] = a_reg_1[2] & b_reg_1[6];
  assign pp_6[3] = a_reg_1[3] & b_reg_1[6];
  assign pp_6[4] = a_reg_1[4] & b_reg_1[6];
  assign pp_6[5] = a_reg_1[5] & b_reg_1[6];
  assign pp_6[6] = a_reg_1[6] & b_reg_1[6];
  assign pp_6[7] = ~(a_reg_1[7] & b_reg_1[6]);
  assign term_6 = {2'd0, pp_6, 6'd0};
  assign row_acc_6 = row_acc_5 + term_6;

  // Row 7 Partial Products & Ripple-Carry Accumulation
  wire [7:0]   pp_7;
  wire [15:0] term_7;
  wire [15:0] row_acc_7;
  assign pp_7[0] = ~(a_reg_1[0] & b_reg_1[7]);
  assign pp_7[1] = ~(a_reg_1[1] & b_reg_1[7]);
  assign pp_7[2] = ~(a_reg_1[2] & b_reg_1[7]);
  assign pp_7[3] = ~(a_reg_1[3] & b_reg_1[7]);
  assign pp_7[4] = ~(a_reg_1[4] & b_reg_1[7]);
  assign pp_7[5] = ~(a_reg_1[5] & b_reg_1[7]);
  assign pp_7[6] = ~(a_reg_1[6] & b_reg_1[7]);
  assign pp_7[7] = a_reg_1[7] & b_reg_1[7];
  assign term_7 = {1'd0, pp_7, 7'd0};
  assign row_acc_7 = row_acc_6 + term_7;

  // --- Final Output Register (Stage 2) ---
  reg [15:0] prod_reg;
  always @(posedge local_clk_2 or negedge rst_n) begin
    if (!rst_n) begin
      prod_reg <= 16'd0;
    end else begin
      prod_reg <= row_acc_7;
    end
  end

  assign prod = prod_reg;

  // --- Asynchronous Control Network Wires ---
  wire local_clk_0;
  wire req_s0, ack_s0;
  wire local_clk_1;
  wire req_s1, ack_s1;
  wire req_del_s1;
  wire local_clk_2;
  wire req_s2, ack_s2;
  wire req_del_s2;

  // --- Click Handshake Controllers (Wang et al.) ---
  click_source click_inst_0 (
    .rst_n(rst_n),
    .ack_in(ack_s1),
    .req_out(req_s0),
    .local_clk(local_clk_0)
  );
  assign #10 req_del_s1 = req_s0;
  click_reg click_inst_1 (
    .rst_n(rst_n),
    .in_req(req_del_s1),
    .out_ack(ack_s2),
    .in_ack(ack_s1),
    .out_req(req_s1),
    .local_clk(local_clk_1)
  );
  assign #10 req_del_s2 = req_s1;
  click_sink click_inst_2 (
    .rst_n(rst_n),
    .in_req(req_del_s2),
    .in_ack(ack_s2),
    .local_clk(local_clk_2)
  );
endmodule
