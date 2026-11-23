// Auto-generated Signed Baugh-Wooley Multiplier
// Width: 16-bit | Pipeline Stages: 4 (Cuts at rows: [4, 8, 12])
module bw_mult_16bit_4stage (
    input  wire                  clk,
    input  wire                  rst_n,
    input  wire [15:0]            a,
    input  wire [15:0]            b,
    output wire [31:0]           prod
);

  // --- Stage 0: Primary Input Registers ---
  reg [15:0] a_reg_0;
  reg [15:0] b_reg_0;
  always @(posedge local_clk_0 or negedge rst_n) begin
    if (!rst_n) begin
      a_reg_0 <= 16'd0;
      b_reg_0 <= 16'd0;
    end else begin
      a_reg_0 <= a;
      b_reg_0 <= b;
    end
  end

  // --- Baugh-Wooley Partial Product & Accumulation Rows ---
  // Row 0 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_0;
  wire [31:0] term_0;
  wire [31:0] row_acc_0;
  assign pp_0[0] = a_reg_0[0] & b_reg_0[0];
  assign pp_0[1] = a_reg_0[1] & b_reg_0[0];
  assign pp_0[2] = a_reg_0[2] & b_reg_0[0];
  assign pp_0[3] = a_reg_0[3] & b_reg_0[0];
  assign pp_0[4] = a_reg_0[4] & b_reg_0[0];
  assign pp_0[5] = a_reg_0[5] & b_reg_0[0];
  assign pp_0[6] = a_reg_0[6] & b_reg_0[0];
  assign pp_0[7] = a_reg_0[7] & b_reg_0[0];
  assign pp_0[8] = a_reg_0[8] & b_reg_0[0];
  assign pp_0[9] = a_reg_0[9] & b_reg_0[0];
  assign pp_0[10] = a_reg_0[10] & b_reg_0[0];
  assign pp_0[11] = a_reg_0[11] & b_reg_0[0];
  assign pp_0[12] = a_reg_0[12] & b_reg_0[0];
  assign pp_0[13] = a_reg_0[13] & b_reg_0[0];
  assign pp_0[14] = a_reg_0[14] & b_reg_0[0];
  assign pp_0[15] = ~(a_reg_0[15] & b_reg_0[0]);
  assign term_0 = {16'd0, pp_0};
  assign row_acc_0 = term_0 + 32'd2147549184;

  // Row 1 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_1;
  wire [31:0] term_1;
  wire [31:0] row_acc_1;
  assign pp_1[0] = a_reg_0[0] & b_reg_0[1];
  assign pp_1[1] = a_reg_0[1] & b_reg_0[1];
  assign pp_1[2] = a_reg_0[2] & b_reg_0[1];
  assign pp_1[3] = a_reg_0[3] & b_reg_0[1];
  assign pp_1[4] = a_reg_0[4] & b_reg_0[1];
  assign pp_1[5] = a_reg_0[5] & b_reg_0[1];
  assign pp_1[6] = a_reg_0[6] & b_reg_0[1];
  assign pp_1[7] = a_reg_0[7] & b_reg_0[1];
  assign pp_1[8] = a_reg_0[8] & b_reg_0[1];
  assign pp_1[9] = a_reg_0[9] & b_reg_0[1];
  assign pp_1[10] = a_reg_0[10] & b_reg_0[1];
  assign pp_1[11] = a_reg_0[11] & b_reg_0[1];
  assign pp_1[12] = a_reg_0[12] & b_reg_0[1];
  assign pp_1[13] = a_reg_0[13] & b_reg_0[1];
  assign pp_1[14] = a_reg_0[14] & b_reg_0[1];
  assign pp_1[15] = ~(a_reg_0[15] & b_reg_0[1]);
  assign term_1 = {15'd0, pp_1, 1'd0};
  assign row_acc_1 = row_acc_0 + term_1;

  // Row 2 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_2;
  wire [31:0] term_2;
  wire [31:0] row_acc_2;
  assign pp_2[0] = a_reg_0[0] & b_reg_0[2];
  assign pp_2[1] = a_reg_0[1] & b_reg_0[2];
  assign pp_2[2] = a_reg_0[2] & b_reg_0[2];
  assign pp_2[3] = a_reg_0[3] & b_reg_0[2];
  assign pp_2[4] = a_reg_0[4] & b_reg_0[2];
  assign pp_2[5] = a_reg_0[5] & b_reg_0[2];
  assign pp_2[6] = a_reg_0[6] & b_reg_0[2];
  assign pp_2[7] = a_reg_0[7] & b_reg_0[2];
  assign pp_2[8] = a_reg_0[8] & b_reg_0[2];
  assign pp_2[9] = a_reg_0[9] & b_reg_0[2];
  assign pp_2[10] = a_reg_0[10] & b_reg_0[2];
  assign pp_2[11] = a_reg_0[11] & b_reg_0[2];
  assign pp_2[12] = a_reg_0[12] & b_reg_0[2];
  assign pp_2[13] = a_reg_0[13] & b_reg_0[2];
  assign pp_2[14] = a_reg_0[14] & b_reg_0[2];
  assign pp_2[15] = ~(a_reg_0[15] & b_reg_0[2]);
  assign term_2 = {14'd0, pp_2, 2'd0};
  assign row_acc_2 = row_acc_1 + term_2;

  // Row 3 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_3;
  wire [31:0] term_3;
  wire [31:0] row_acc_3;
  assign pp_3[0] = a_reg_0[0] & b_reg_0[3];
  assign pp_3[1] = a_reg_0[1] & b_reg_0[3];
  assign pp_3[2] = a_reg_0[2] & b_reg_0[3];
  assign pp_3[3] = a_reg_0[3] & b_reg_0[3];
  assign pp_3[4] = a_reg_0[4] & b_reg_0[3];
  assign pp_3[5] = a_reg_0[5] & b_reg_0[3];
  assign pp_3[6] = a_reg_0[6] & b_reg_0[3];
  assign pp_3[7] = a_reg_0[7] & b_reg_0[3];
  assign pp_3[8] = a_reg_0[8] & b_reg_0[3];
  assign pp_3[9] = a_reg_0[9] & b_reg_0[3];
  assign pp_3[10] = a_reg_0[10] & b_reg_0[3];
  assign pp_3[11] = a_reg_0[11] & b_reg_0[3];
  assign pp_3[12] = a_reg_0[12] & b_reg_0[3];
  assign pp_3[13] = a_reg_0[13] & b_reg_0[3];
  assign pp_3[14] = a_reg_0[14] & b_reg_0[3];
  assign pp_3[15] = ~(a_reg_0[15] & b_reg_0[3]);
  assign term_3 = {13'd0, pp_3, 3'd0};
  assign row_acc_3 = row_acc_2 + term_3;


  // --- Pipeline Cut: Stage 1 Registers (Before Row 4) ---
  reg [15:0]   a_reg_1;
  reg [15:0]   b_reg_1;
  reg [31:0] acc_reg_1;
  always @(posedge local_clk_0 or negedge rst_n) begin
    if (!rst_n) begin
      a_reg_1   <= 16'd0;
      b_reg_1   <= 16'd0;
      acc_reg_1 <= 32'd0;
    end else begin
      a_reg_1   <= a_reg_0;
      b_reg_1   <= b_reg_0;
      acc_reg_1 <= row_acc_3;
    end
  end

  // Row 4 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_4;
  wire [31:0] term_4;
  wire [31:0] row_acc_4;
  assign pp_4[0] = a_reg_1[0] & b_reg_1[4];
  assign pp_4[1] = a_reg_1[1] & b_reg_1[4];
  assign pp_4[2] = a_reg_1[2] & b_reg_1[4];
  assign pp_4[3] = a_reg_1[3] & b_reg_1[4];
  assign pp_4[4] = a_reg_1[4] & b_reg_1[4];
  assign pp_4[5] = a_reg_1[5] & b_reg_1[4];
  assign pp_4[6] = a_reg_1[6] & b_reg_1[4];
  assign pp_4[7] = a_reg_1[7] & b_reg_1[4];
  assign pp_4[8] = a_reg_1[8] & b_reg_1[4];
  assign pp_4[9] = a_reg_1[9] & b_reg_1[4];
  assign pp_4[10] = a_reg_1[10] & b_reg_1[4];
  assign pp_4[11] = a_reg_1[11] & b_reg_1[4];
  assign pp_4[12] = a_reg_1[12] & b_reg_1[4];
  assign pp_4[13] = a_reg_1[13] & b_reg_1[4];
  assign pp_4[14] = a_reg_1[14] & b_reg_1[4];
  assign pp_4[15] = ~(a_reg_1[15] & b_reg_1[4]);
  assign term_4 = {12'd0, pp_4, 4'd0};
  assign row_acc_4 = acc_reg_1 + term_4;

  // Row 5 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_5;
  wire [31:0] term_5;
  wire [31:0] row_acc_5;
  assign pp_5[0] = a_reg_1[0] & b_reg_1[5];
  assign pp_5[1] = a_reg_1[1] & b_reg_1[5];
  assign pp_5[2] = a_reg_1[2] & b_reg_1[5];
  assign pp_5[3] = a_reg_1[3] & b_reg_1[5];
  assign pp_5[4] = a_reg_1[4] & b_reg_1[5];
  assign pp_5[5] = a_reg_1[5] & b_reg_1[5];
  assign pp_5[6] = a_reg_1[6] & b_reg_1[5];
  assign pp_5[7] = a_reg_1[7] & b_reg_1[5];
  assign pp_5[8] = a_reg_1[8] & b_reg_1[5];
  assign pp_5[9] = a_reg_1[9] & b_reg_1[5];
  assign pp_5[10] = a_reg_1[10] & b_reg_1[5];
  assign pp_5[11] = a_reg_1[11] & b_reg_1[5];
  assign pp_5[12] = a_reg_1[12] & b_reg_1[5];
  assign pp_5[13] = a_reg_1[13] & b_reg_1[5];
  assign pp_5[14] = a_reg_1[14] & b_reg_1[5];
  assign pp_5[15] = ~(a_reg_1[15] & b_reg_1[5]);
  assign term_5 = {11'd0, pp_5, 5'd0};
  assign row_acc_5 = row_acc_4 + term_5;

  // Row 6 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_6;
  wire [31:0] term_6;
  wire [31:0] row_acc_6;
  assign pp_6[0] = a_reg_1[0] & b_reg_1[6];
  assign pp_6[1] = a_reg_1[1] & b_reg_1[6];
  assign pp_6[2] = a_reg_1[2] & b_reg_1[6];
  assign pp_6[3] = a_reg_1[3] & b_reg_1[6];
  assign pp_6[4] = a_reg_1[4] & b_reg_1[6];
  assign pp_6[5] = a_reg_1[5] & b_reg_1[6];
  assign pp_6[6] = a_reg_1[6] & b_reg_1[6];
  assign pp_6[7] = a_reg_1[7] & b_reg_1[6];
  assign pp_6[8] = a_reg_1[8] & b_reg_1[6];
  assign pp_6[9] = a_reg_1[9] & b_reg_1[6];
  assign pp_6[10] = a_reg_1[10] & b_reg_1[6];
  assign pp_6[11] = a_reg_1[11] & b_reg_1[6];
  assign pp_6[12] = a_reg_1[12] & b_reg_1[6];
  assign pp_6[13] = a_reg_1[13] & b_reg_1[6];
  assign pp_6[14] = a_reg_1[14] & b_reg_1[6];
  assign pp_6[15] = ~(a_reg_1[15] & b_reg_1[6]);
  assign term_6 = {10'd0, pp_6, 6'd0};
  assign row_acc_6 = row_acc_5 + term_6;

  // Row 7 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_7;
  wire [31:0] term_7;
  wire [31:0] row_acc_7;
  assign pp_7[0] = a_reg_1[0] & b_reg_1[7];
  assign pp_7[1] = a_reg_1[1] & b_reg_1[7];
  assign pp_7[2] = a_reg_1[2] & b_reg_1[7];
  assign pp_7[3] = a_reg_1[3] & b_reg_1[7];
  assign pp_7[4] = a_reg_1[4] & b_reg_1[7];
  assign pp_7[5] = a_reg_1[5] & b_reg_1[7];
  assign pp_7[6] = a_reg_1[6] & b_reg_1[7];
  assign pp_7[7] = a_reg_1[7] & b_reg_1[7];
  assign pp_7[8] = a_reg_1[8] & b_reg_1[7];
  assign pp_7[9] = a_reg_1[9] & b_reg_1[7];
  assign pp_7[10] = a_reg_1[10] & b_reg_1[7];
  assign pp_7[11] = a_reg_1[11] & b_reg_1[7];
  assign pp_7[12] = a_reg_1[12] & b_reg_1[7];
  assign pp_7[13] = a_reg_1[13] & b_reg_1[7];
  assign pp_7[14] = a_reg_1[14] & b_reg_1[7];
  assign pp_7[15] = ~(a_reg_1[15] & b_reg_1[7]);
  assign term_7 = {9'd0, pp_7, 7'd0};
  assign row_acc_7 = row_acc_6 + term_7;


  // --- Pipeline Cut: Stage 2 Registers (Before Row 8) ---
  reg [15:0]   a_reg_2;
  reg [15:0]   b_reg_2;
  reg [31:0] acc_reg_2;
  always @(posedge local_clk_1 or negedge rst_n) begin
    if (!rst_n) begin
      a_reg_2   <= 16'd0;
      b_reg_2   <= 16'd0;
      acc_reg_2 <= 32'd0;
    end else begin
      a_reg_2   <= a_reg_1;
      b_reg_2   <= b_reg_1;
      acc_reg_2 <= row_acc_7;
    end
  end

  // Row 8 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_8;
  wire [31:0] term_8;
  wire [31:0] row_acc_8;
  assign pp_8[0] = a_reg_2[0] & b_reg_2[8];
  assign pp_8[1] = a_reg_2[1] & b_reg_2[8];
  assign pp_8[2] = a_reg_2[2] & b_reg_2[8];
  assign pp_8[3] = a_reg_2[3] & b_reg_2[8];
  assign pp_8[4] = a_reg_2[4] & b_reg_2[8];
  assign pp_8[5] = a_reg_2[5] & b_reg_2[8];
  assign pp_8[6] = a_reg_2[6] & b_reg_2[8];
  assign pp_8[7] = a_reg_2[7] & b_reg_2[8];
  assign pp_8[8] = a_reg_2[8] & b_reg_2[8];
  assign pp_8[9] = a_reg_2[9] & b_reg_2[8];
  assign pp_8[10] = a_reg_2[10] & b_reg_2[8];
  assign pp_8[11] = a_reg_2[11] & b_reg_2[8];
  assign pp_8[12] = a_reg_2[12] & b_reg_2[8];
  assign pp_8[13] = a_reg_2[13] & b_reg_2[8];
  assign pp_8[14] = a_reg_2[14] & b_reg_2[8];
  assign pp_8[15] = ~(a_reg_2[15] & b_reg_2[8]);
  assign term_8 = {8'd0, pp_8, 8'd0};
  assign row_acc_8 = acc_reg_2 + term_8;

  // Row 9 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_9;
  wire [31:0] term_9;
  wire [31:0] row_acc_9;
  assign pp_9[0] = a_reg_2[0] & b_reg_2[9];
  assign pp_9[1] = a_reg_2[1] & b_reg_2[9];
  assign pp_9[2] = a_reg_2[2] & b_reg_2[9];
  assign pp_9[3] = a_reg_2[3] & b_reg_2[9];
  assign pp_9[4] = a_reg_2[4] & b_reg_2[9];
  assign pp_9[5] = a_reg_2[5] & b_reg_2[9];
  assign pp_9[6] = a_reg_2[6] & b_reg_2[9];
  assign pp_9[7] = a_reg_2[7] & b_reg_2[9];
  assign pp_9[8] = a_reg_2[8] & b_reg_2[9];
  assign pp_9[9] = a_reg_2[9] & b_reg_2[9];
  assign pp_9[10] = a_reg_2[10] & b_reg_2[9];
  assign pp_9[11] = a_reg_2[11] & b_reg_2[9];
  assign pp_9[12] = a_reg_2[12] & b_reg_2[9];
  assign pp_9[13] = a_reg_2[13] & b_reg_2[9];
  assign pp_9[14] = a_reg_2[14] & b_reg_2[9];
  assign pp_9[15] = ~(a_reg_2[15] & b_reg_2[9]);
  assign term_9 = {7'd0, pp_9, 9'd0};
  assign row_acc_9 = row_acc_8 + term_9;

  // Row 10 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_10;
  wire [31:0] term_10;
  wire [31:0] row_acc_10;
  assign pp_10[0] = a_reg_2[0] & b_reg_2[10];
  assign pp_10[1] = a_reg_2[1] & b_reg_2[10];
  assign pp_10[2] = a_reg_2[2] & b_reg_2[10];
  assign pp_10[3] = a_reg_2[3] & b_reg_2[10];
  assign pp_10[4] = a_reg_2[4] & b_reg_2[10];
  assign pp_10[5] = a_reg_2[5] & b_reg_2[10];
  assign pp_10[6] = a_reg_2[6] & b_reg_2[10];
  assign pp_10[7] = a_reg_2[7] & b_reg_2[10];
  assign pp_10[8] = a_reg_2[8] & b_reg_2[10];
  assign pp_10[9] = a_reg_2[9] & b_reg_2[10];
  assign pp_10[10] = a_reg_2[10] & b_reg_2[10];
  assign pp_10[11] = a_reg_2[11] & b_reg_2[10];
  assign pp_10[12] = a_reg_2[12] & b_reg_2[10];
  assign pp_10[13] = a_reg_2[13] & b_reg_2[10];
  assign pp_10[14] = a_reg_2[14] & b_reg_2[10];
  assign pp_10[15] = ~(a_reg_2[15] & b_reg_2[10]);
  assign term_10 = {6'd0, pp_10, 10'd0};
  assign row_acc_10 = row_acc_9 + term_10;

  // Row 11 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_11;
  wire [31:0] term_11;
  wire [31:0] row_acc_11;
  assign pp_11[0] = a_reg_2[0] & b_reg_2[11];
  assign pp_11[1] = a_reg_2[1] & b_reg_2[11];
  assign pp_11[2] = a_reg_2[2] & b_reg_2[11];
  assign pp_11[3] = a_reg_2[3] & b_reg_2[11];
  assign pp_11[4] = a_reg_2[4] & b_reg_2[11];
  assign pp_11[5] = a_reg_2[5] & b_reg_2[11];
  assign pp_11[6] = a_reg_2[6] & b_reg_2[11];
  assign pp_11[7] = a_reg_2[7] & b_reg_2[11];
  assign pp_11[8] = a_reg_2[8] & b_reg_2[11];
  assign pp_11[9] = a_reg_2[9] & b_reg_2[11];
  assign pp_11[10] = a_reg_2[10] & b_reg_2[11];
  assign pp_11[11] = a_reg_2[11] & b_reg_2[11];
  assign pp_11[12] = a_reg_2[12] & b_reg_2[11];
  assign pp_11[13] = a_reg_2[13] & b_reg_2[11];
  assign pp_11[14] = a_reg_2[14] & b_reg_2[11];
  assign pp_11[15] = ~(a_reg_2[15] & b_reg_2[11]);
  assign term_11 = {5'd0, pp_11, 11'd0};
  assign row_acc_11 = row_acc_10 + term_11;


  // --- Pipeline Cut: Stage 3 Registers (Before Row 12) ---
  reg [15:0]   a_reg_3;
  reg [15:0]   b_reg_3;
  reg [31:0] acc_reg_3;
  always @(posedge local_clk_2 or negedge rst_n) begin
    if (!rst_n) begin
      a_reg_3   <= 16'd0;
      b_reg_3   <= 16'd0;
      acc_reg_3 <= 32'd0;
    end else begin
      a_reg_3   <= a_reg_2;
      b_reg_3   <= b_reg_2;
      acc_reg_3 <= row_acc_11;
    end
  end

  // Row 12 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_12;
  wire [31:0] term_12;
  wire [31:0] row_acc_12;
  assign pp_12[0] = a_reg_3[0] & b_reg_3[12];
  assign pp_12[1] = a_reg_3[1] & b_reg_3[12];
  assign pp_12[2] = a_reg_3[2] & b_reg_3[12];
  assign pp_12[3] = a_reg_3[3] & b_reg_3[12];
  assign pp_12[4] = a_reg_3[4] & b_reg_3[12];
  assign pp_12[5] = a_reg_3[5] & b_reg_3[12];
  assign pp_12[6] = a_reg_3[6] & b_reg_3[12];
  assign pp_12[7] = a_reg_3[7] & b_reg_3[12];
  assign pp_12[8] = a_reg_3[8] & b_reg_3[12];
  assign pp_12[9] = a_reg_3[9] & b_reg_3[12];
  assign pp_12[10] = a_reg_3[10] & b_reg_3[12];
  assign pp_12[11] = a_reg_3[11] & b_reg_3[12];
  assign pp_12[12] = a_reg_3[12] & b_reg_3[12];
  assign pp_12[13] = a_reg_3[13] & b_reg_3[12];
  assign pp_12[14] = a_reg_3[14] & b_reg_3[12];
  assign pp_12[15] = ~(a_reg_3[15] & b_reg_3[12]);
  assign term_12 = {4'd0, pp_12, 12'd0};
  assign row_acc_12 = acc_reg_3 + term_12;

  // Row 13 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_13;
  wire [31:0] term_13;
  wire [31:0] row_acc_13;
  assign pp_13[0] = a_reg_3[0] & b_reg_3[13];
  assign pp_13[1] = a_reg_3[1] & b_reg_3[13];
  assign pp_13[2] = a_reg_3[2] & b_reg_3[13];
  assign pp_13[3] = a_reg_3[3] & b_reg_3[13];
  assign pp_13[4] = a_reg_3[4] & b_reg_3[13];
  assign pp_13[5] = a_reg_3[5] & b_reg_3[13];
  assign pp_13[6] = a_reg_3[6] & b_reg_3[13];
  assign pp_13[7] = a_reg_3[7] & b_reg_3[13];
  assign pp_13[8] = a_reg_3[8] & b_reg_3[13];
  assign pp_13[9] = a_reg_3[9] & b_reg_3[13];
  assign pp_13[10] = a_reg_3[10] & b_reg_3[13];
  assign pp_13[11] = a_reg_3[11] & b_reg_3[13];
  assign pp_13[12] = a_reg_3[12] & b_reg_3[13];
  assign pp_13[13] = a_reg_3[13] & b_reg_3[13];
  assign pp_13[14] = a_reg_3[14] & b_reg_3[13];
  assign pp_13[15] = ~(a_reg_3[15] & b_reg_3[13]);
  assign term_13 = {3'd0, pp_13, 13'd0};
  assign row_acc_13 = row_acc_12 + term_13;

  // Row 14 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_14;
  wire [31:0] term_14;
  wire [31:0] row_acc_14;
  assign pp_14[0] = a_reg_3[0] & b_reg_3[14];
  assign pp_14[1] = a_reg_3[1] & b_reg_3[14];
  assign pp_14[2] = a_reg_3[2] & b_reg_3[14];
  assign pp_14[3] = a_reg_3[3] & b_reg_3[14];
  assign pp_14[4] = a_reg_3[4] & b_reg_3[14];
  assign pp_14[5] = a_reg_3[5] & b_reg_3[14];
  assign pp_14[6] = a_reg_3[6] & b_reg_3[14];
  assign pp_14[7] = a_reg_3[7] & b_reg_3[14];
  assign pp_14[8] = a_reg_3[8] & b_reg_3[14];
  assign pp_14[9] = a_reg_3[9] & b_reg_3[14];
  assign pp_14[10] = a_reg_3[10] & b_reg_3[14];
  assign pp_14[11] = a_reg_3[11] & b_reg_3[14];
  assign pp_14[12] = a_reg_3[12] & b_reg_3[14];
  assign pp_14[13] = a_reg_3[13] & b_reg_3[14];
  assign pp_14[14] = a_reg_3[14] & b_reg_3[14];
  assign pp_14[15] = ~(a_reg_3[15] & b_reg_3[14]);
  assign term_14 = {2'd0, pp_14, 14'd0};
  assign row_acc_14 = row_acc_13 + term_14;

  // Row 15 Partial Products & Ripple-Carry Accumulation
  wire [15:0]   pp_15;
  wire [31:0] term_15;
  wire [31:0] row_acc_15;
  assign pp_15[0] = ~(a_reg_3[0] & b_reg_3[15]);
  assign pp_15[1] = ~(a_reg_3[1] & b_reg_3[15]);
  assign pp_15[2] = ~(a_reg_3[2] & b_reg_3[15]);
  assign pp_15[3] = ~(a_reg_3[3] & b_reg_3[15]);
  assign pp_15[4] = ~(a_reg_3[4] & b_reg_3[15]);
  assign pp_15[5] = ~(a_reg_3[5] & b_reg_3[15]);
  assign pp_15[6] = ~(a_reg_3[6] & b_reg_3[15]);
  assign pp_15[7] = ~(a_reg_3[7] & b_reg_3[15]);
  assign pp_15[8] = ~(a_reg_3[8] & b_reg_3[15]);
  assign pp_15[9] = ~(a_reg_3[9] & b_reg_3[15]);
  assign pp_15[10] = ~(a_reg_3[10] & b_reg_3[15]);
  assign pp_15[11] = ~(a_reg_3[11] & b_reg_3[15]);
  assign pp_15[12] = ~(a_reg_3[12] & b_reg_3[15]);
  assign pp_15[13] = ~(a_reg_3[13] & b_reg_3[15]);
  assign pp_15[14] = ~(a_reg_3[14] & b_reg_3[15]);
  assign pp_15[15] = a_reg_3[15] & b_reg_3[15];
  assign term_15 = {1'd0, pp_15, 15'd0};
  assign row_acc_15 = row_acc_14 + term_15;

  // --- Final Output Register (Stage 4) ---
  reg [31:0] prod_reg;
  always @(posedge local_clk_4 or negedge rst_n) begin
    if (!rst_n) begin
      prod_reg <= 32'd0;
    end else begin
      prod_reg <= row_acc_15;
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
  wire local_clk_3;
  wire req_s3, ack_s3;
  wire req_del_s3;
  wire local_clk_4;
  wire req_s4, ack_s4;
  wire req_del_s4;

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
  click_reg click_inst_2 (
    .rst_n(rst_n),
    .in_req(req_del_s2),
    .out_ack(ack_s3),
    .in_ack(ack_s2),
    .out_req(req_s2),
    .local_clk(local_clk_2)
  );
  assign #10 req_del_s3 = req_s2;
  click_reg click_inst_3 (
    .rst_n(rst_n),
    .in_req(req_del_s3),
    .out_ack(ack_s4),
    .in_ack(ack_s3),
    .out_req(req_s3),
    .local_clk(local_clk_3)
  );
  assign #10 req_del_s4 = req_s3;
  click_sink click_inst_4 (
    .rst_n(rst_n),
    .in_req(req_del_s4),
    .in_ack(ack_s4),
    .local_clk(local_clk_4)
  );
endmodule
