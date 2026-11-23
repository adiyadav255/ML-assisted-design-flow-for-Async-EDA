module mac_16bit_4stage (
    input  wire clk,
    input  wire rst,
    input  wire signed [15:0] a,
    input  wire signed [15:0] b,
    input  wire signed [31:0] c_in,
    output wire signed [32:0] acc_out
);

    reg signed [15:0] a_reg;
    reg signed [15:0] b_reg;
    reg signed [31:0] c_reg_0;
    always @(posedge local_clk_0 or posedge rst) begin
        if (rst) begin
            a_reg <= 16'd0;
            b_reg <= 16'd0;
            c_reg_0 <= 32'd0;
        end else begin
            a_reg <= a;
            b_reg <= b;
            c_reg_0 <= c_in;
        end
    end

    wire [15:0] pp_0;
    assign pp_0[0] = a_reg[0] & b_reg[0];
    assign pp_0[1] = a_reg[0] & b_reg[1];
    assign pp_0[2] = a_reg[0] & b_reg[2];
    assign pp_0[3] = a_reg[0] & b_reg[3];
    assign pp_0[4] = a_reg[0] & b_reg[4];
    assign pp_0[5] = a_reg[0] & b_reg[5];
    assign pp_0[6] = a_reg[0] & b_reg[6];
    assign pp_0[7] = a_reg[0] & b_reg[7];
    assign pp_0[8] = a_reg[0] & b_reg[8];
    assign pp_0[9] = a_reg[0] & b_reg[9];
    assign pp_0[10] = a_reg[0] & b_reg[10];
    assign pp_0[11] = a_reg[0] & b_reg[11];
    assign pp_0[12] = a_reg[0] & b_reg[12];
    assign pp_0[13] = a_reg[0] & b_reg[13];
    assign pp_0[14] = a_reg[0] & b_reg[14];
    assign pp_0[15] = ~(a_reg[0] & b_reg[15]);
    wire [15:0] pp_1;
    assign pp_1[0] = a_reg[1] & b_reg[0];
    assign pp_1[1] = a_reg[1] & b_reg[1];
    assign pp_1[2] = a_reg[1] & b_reg[2];
    assign pp_1[3] = a_reg[1] & b_reg[3];
    assign pp_1[4] = a_reg[1] & b_reg[4];
    assign pp_1[5] = a_reg[1] & b_reg[5];
    assign pp_1[6] = a_reg[1] & b_reg[6];
    assign pp_1[7] = a_reg[1] & b_reg[7];
    assign pp_1[8] = a_reg[1] & b_reg[8];
    assign pp_1[9] = a_reg[1] & b_reg[9];
    assign pp_1[10] = a_reg[1] & b_reg[10];
    assign pp_1[11] = a_reg[1] & b_reg[11];
    assign pp_1[12] = a_reg[1] & b_reg[12];
    assign pp_1[13] = a_reg[1] & b_reg[13];
    assign pp_1[14] = a_reg[1] & b_reg[14];
    assign pp_1[15] = ~(a_reg[1] & b_reg[15]);
    wire [15:0] pp_2;
    assign pp_2[0] = a_reg[2] & b_reg[0];
    assign pp_2[1] = a_reg[2] & b_reg[1];
    assign pp_2[2] = a_reg[2] & b_reg[2];
    assign pp_2[3] = a_reg[2] & b_reg[3];
    assign pp_2[4] = a_reg[2] & b_reg[4];
    assign pp_2[5] = a_reg[2] & b_reg[5];
    assign pp_2[6] = a_reg[2] & b_reg[6];
    assign pp_2[7] = a_reg[2] & b_reg[7];
    assign pp_2[8] = a_reg[2] & b_reg[8];
    assign pp_2[9] = a_reg[2] & b_reg[9];
    assign pp_2[10] = a_reg[2] & b_reg[10];
    assign pp_2[11] = a_reg[2] & b_reg[11];
    assign pp_2[12] = a_reg[2] & b_reg[12];
    assign pp_2[13] = a_reg[2] & b_reg[13];
    assign pp_2[14] = a_reg[2] & b_reg[14];
    assign pp_2[15] = ~(a_reg[2] & b_reg[15]);
    wire [15:0] pp_3;
    assign pp_3[0] = a_reg[3] & b_reg[0];
    assign pp_3[1] = a_reg[3] & b_reg[1];
    assign pp_3[2] = a_reg[3] & b_reg[2];
    assign pp_3[3] = a_reg[3] & b_reg[3];
    assign pp_3[4] = a_reg[3] & b_reg[4];
    assign pp_3[5] = a_reg[3] & b_reg[5];
    assign pp_3[6] = a_reg[3] & b_reg[6];
    assign pp_3[7] = a_reg[3] & b_reg[7];
    assign pp_3[8] = a_reg[3] & b_reg[8];
    assign pp_3[9] = a_reg[3] & b_reg[9];
    assign pp_3[10] = a_reg[3] & b_reg[10];
    assign pp_3[11] = a_reg[3] & b_reg[11];
    assign pp_3[12] = a_reg[3] & b_reg[12];
    assign pp_3[13] = a_reg[3] & b_reg[13];
    assign pp_3[14] = a_reg[3] & b_reg[14];
    assign pp_3[15] = ~(a_reg[3] & b_reg[15]);
    wire [15:0] pp_4;
    assign pp_4[0] = a_reg[4] & b_reg[0];
    assign pp_4[1] = a_reg[4] & b_reg[1];
    assign pp_4[2] = a_reg[4] & b_reg[2];
    assign pp_4[3] = a_reg[4] & b_reg[3];
    assign pp_4[4] = a_reg[4] & b_reg[4];
    assign pp_4[5] = a_reg[4] & b_reg[5];
    assign pp_4[6] = a_reg[4] & b_reg[6];
    assign pp_4[7] = a_reg[4] & b_reg[7];
    assign pp_4[8] = a_reg[4] & b_reg[8];
    assign pp_4[9] = a_reg[4] & b_reg[9];
    assign pp_4[10] = a_reg[4] & b_reg[10];
    assign pp_4[11] = a_reg[4] & b_reg[11];
    assign pp_4[12] = a_reg[4] & b_reg[12];
    assign pp_4[13] = a_reg[4] & b_reg[13];
    assign pp_4[14] = a_reg[4] & b_reg[14];
    assign pp_4[15] = ~(a_reg[4] & b_reg[15]);
    wire [15:0] pp_5;
    assign pp_5[0] = a_reg[5] & b_reg[0];
    assign pp_5[1] = a_reg[5] & b_reg[1];
    assign pp_5[2] = a_reg[5] & b_reg[2];
    assign pp_5[3] = a_reg[5] & b_reg[3];
    assign pp_5[4] = a_reg[5] & b_reg[4];
    assign pp_5[5] = a_reg[5] & b_reg[5];
    assign pp_5[6] = a_reg[5] & b_reg[6];
    assign pp_5[7] = a_reg[5] & b_reg[7];
    assign pp_5[8] = a_reg[5] & b_reg[8];
    assign pp_5[9] = a_reg[5] & b_reg[9];
    assign pp_5[10] = a_reg[5] & b_reg[10];
    assign pp_5[11] = a_reg[5] & b_reg[11];
    assign pp_5[12] = a_reg[5] & b_reg[12];
    assign pp_5[13] = a_reg[5] & b_reg[13];
    assign pp_5[14] = a_reg[5] & b_reg[14];
    assign pp_5[15] = ~(a_reg[5] & b_reg[15]);
    wire [15:0] pp_6;
    assign pp_6[0] = a_reg[6] & b_reg[0];
    assign pp_6[1] = a_reg[6] & b_reg[1];
    assign pp_6[2] = a_reg[6] & b_reg[2];
    assign pp_6[3] = a_reg[6] & b_reg[3];
    assign pp_6[4] = a_reg[6] & b_reg[4];
    assign pp_6[5] = a_reg[6] & b_reg[5];
    assign pp_6[6] = a_reg[6] & b_reg[6];
    assign pp_6[7] = a_reg[6] & b_reg[7];
    assign pp_6[8] = a_reg[6] & b_reg[8];
    assign pp_6[9] = a_reg[6] & b_reg[9];
    assign pp_6[10] = a_reg[6] & b_reg[10];
    assign pp_6[11] = a_reg[6] & b_reg[11];
    assign pp_6[12] = a_reg[6] & b_reg[12];
    assign pp_6[13] = a_reg[6] & b_reg[13];
    assign pp_6[14] = a_reg[6] & b_reg[14];
    assign pp_6[15] = ~(a_reg[6] & b_reg[15]);
    wire [15:0] pp_7;
    assign pp_7[0] = a_reg[7] & b_reg[0];
    assign pp_7[1] = a_reg[7] & b_reg[1];
    assign pp_7[2] = a_reg[7] & b_reg[2];
    assign pp_7[3] = a_reg[7] & b_reg[3];
    assign pp_7[4] = a_reg[7] & b_reg[4];
    assign pp_7[5] = a_reg[7] & b_reg[5];
    assign pp_7[6] = a_reg[7] & b_reg[6];
    assign pp_7[7] = a_reg[7] & b_reg[7];
    assign pp_7[8] = a_reg[7] & b_reg[8];
    assign pp_7[9] = a_reg[7] & b_reg[9];
    assign pp_7[10] = a_reg[7] & b_reg[10];
    assign pp_7[11] = a_reg[7] & b_reg[11];
    assign pp_7[12] = a_reg[7] & b_reg[12];
    assign pp_7[13] = a_reg[7] & b_reg[13];
    assign pp_7[14] = a_reg[7] & b_reg[14];
    assign pp_7[15] = ~(a_reg[7] & b_reg[15]);
    wire [15:0] pp_8;
    assign pp_8[0] = a_reg[8] & b_reg[0];
    assign pp_8[1] = a_reg[8] & b_reg[1];
    assign pp_8[2] = a_reg[8] & b_reg[2];
    assign pp_8[3] = a_reg[8] & b_reg[3];
    assign pp_8[4] = a_reg[8] & b_reg[4];
    assign pp_8[5] = a_reg[8] & b_reg[5];
    assign pp_8[6] = a_reg[8] & b_reg[6];
    assign pp_8[7] = a_reg[8] & b_reg[7];
    assign pp_8[8] = a_reg[8] & b_reg[8];
    assign pp_8[9] = a_reg[8] & b_reg[9];
    assign pp_8[10] = a_reg[8] & b_reg[10];
    assign pp_8[11] = a_reg[8] & b_reg[11];
    assign pp_8[12] = a_reg[8] & b_reg[12];
    assign pp_8[13] = a_reg[8] & b_reg[13];
    assign pp_8[14] = a_reg[8] & b_reg[14];
    assign pp_8[15] = ~(a_reg[8] & b_reg[15]);
    wire [15:0] pp_9;
    assign pp_9[0] = a_reg[9] & b_reg[0];
    assign pp_9[1] = a_reg[9] & b_reg[1];
    assign pp_9[2] = a_reg[9] & b_reg[2];
    assign pp_9[3] = a_reg[9] & b_reg[3];
    assign pp_9[4] = a_reg[9] & b_reg[4];
    assign pp_9[5] = a_reg[9] & b_reg[5];
    assign pp_9[6] = a_reg[9] & b_reg[6];
    assign pp_9[7] = a_reg[9] & b_reg[7];
    assign pp_9[8] = a_reg[9] & b_reg[8];
    assign pp_9[9] = a_reg[9] & b_reg[9];
    assign pp_9[10] = a_reg[9] & b_reg[10];
    assign pp_9[11] = a_reg[9] & b_reg[11];
    assign pp_9[12] = a_reg[9] & b_reg[12];
    assign pp_9[13] = a_reg[9] & b_reg[13];
    assign pp_9[14] = a_reg[9] & b_reg[14];
    assign pp_9[15] = ~(a_reg[9] & b_reg[15]);
    wire [15:0] pp_10;
    assign pp_10[0] = a_reg[10] & b_reg[0];
    assign pp_10[1] = a_reg[10] & b_reg[1];
    assign pp_10[2] = a_reg[10] & b_reg[2];
    assign pp_10[3] = a_reg[10] & b_reg[3];
    assign pp_10[4] = a_reg[10] & b_reg[4];
    assign pp_10[5] = a_reg[10] & b_reg[5];
    assign pp_10[6] = a_reg[10] & b_reg[6];
    assign pp_10[7] = a_reg[10] & b_reg[7];
    assign pp_10[8] = a_reg[10] & b_reg[8];
    assign pp_10[9] = a_reg[10] & b_reg[9];
    assign pp_10[10] = a_reg[10] & b_reg[10];
    assign pp_10[11] = a_reg[10] & b_reg[11];
    assign pp_10[12] = a_reg[10] & b_reg[12];
    assign pp_10[13] = a_reg[10] & b_reg[13];
    assign pp_10[14] = a_reg[10] & b_reg[14];
    assign pp_10[15] = ~(a_reg[10] & b_reg[15]);
    wire [15:0] pp_11;
    assign pp_11[0] = a_reg[11] & b_reg[0];
    assign pp_11[1] = a_reg[11] & b_reg[1];
    assign pp_11[2] = a_reg[11] & b_reg[2];
    assign pp_11[3] = a_reg[11] & b_reg[3];
    assign pp_11[4] = a_reg[11] & b_reg[4];
    assign pp_11[5] = a_reg[11] & b_reg[5];
    assign pp_11[6] = a_reg[11] & b_reg[6];
    assign pp_11[7] = a_reg[11] & b_reg[7];
    assign pp_11[8] = a_reg[11] & b_reg[8];
    assign pp_11[9] = a_reg[11] & b_reg[9];
    assign pp_11[10] = a_reg[11] & b_reg[10];
    assign pp_11[11] = a_reg[11] & b_reg[11];
    assign pp_11[12] = a_reg[11] & b_reg[12];
    assign pp_11[13] = a_reg[11] & b_reg[13];
    assign pp_11[14] = a_reg[11] & b_reg[14];
    assign pp_11[15] = ~(a_reg[11] & b_reg[15]);
    wire [15:0] pp_12;
    assign pp_12[0] = a_reg[12] & b_reg[0];
    assign pp_12[1] = a_reg[12] & b_reg[1];
    assign pp_12[2] = a_reg[12] & b_reg[2];
    assign pp_12[3] = a_reg[12] & b_reg[3];
    assign pp_12[4] = a_reg[12] & b_reg[4];
    assign pp_12[5] = a_reg[12] & b_reg[5];
    assign pp_12[6] = a_reg[12] & b_reg[6];
    assign pp_12[7] = a_reg[12] & b_reg[7];
    assign pp_12[8] = a_reg[12] & b_reg[8];
    assign pp_12[9] = a_reg[12] & b_reg[9];
    assign pp_12[10] = a_reg[12] & b_reg[10];
    assign pp_12[11] = a_reg[12] & b_reg[11];
    assign pp_12[12] = a_reg[12] & b_reg[12];
    assign pp_12[13] = a_reg[12] & b_reg[13];
    assign pp_12[14] = a_reg[12] & b_reg[14];
    assign pp_12[15] = ~(a_reg[12] & b_reg[15]);
    wire [15:0] pp_13;
    assign pp_13[0] = a_reg[13] & b_reg[0];
    assign pp_13[1] = a_reg[13] & b_reg[1];
    assign pp_13[2] = a_reg[13] & b_reg[2];
    assign pp_13[3] = a_reg[13] & b_reg[3];
    assign pp_13[4] = a_reg[13] & b_reg[4];
    assign pp_13[5] = a_reg[13] & b_reg[5];
    assign pp_13[6] = a_reg[13] & b_reg[6];
    assign pp_13[7] = a_reg[13] & b_reg[7];
    assign pp_13[8] = a_reg[13] & b_reg[8];
    assign pp_13[9] = a_reg[13] & b_reg[9];
    assign pp_13[10] = a_reg[13] & b_reg[10];
    assign pp_13[11] = a_reg[13] & b_reg[11];
    assign pp_13[12] = a_reg[13] & b_reg[12];
    assign pp_13[13] = a_reg[13] & b_reg[13];
    assign pp_13[14] = a_reg[13] & b_reg[14];
    assign pp_13[15] = ~(a_reg[13] & b_reg[15]);
    wire [15:0] pp_14;
    assign pp_14[0] = a_reg[14] & b_reg[0];
    assign pp_14[1] = a_reg[14] & b_reg[1];
    assign pp_14[2] = a_reg[14] & b_reg[2];
    assign pp_14[3] = a_reg[14] & b_reg[3];
    assign pp_14[4] = a_reg[14] & b_reg[4];
    assign pp_14[5] = a_reg[14] & b_reg[5];
    assign pp_14[6] = a_reg[14] & b_reg[6];
    assign pp_14[7] = a_reg[14] & b_reg[7];
    assign pp_14[8] = a_reg[14] & b_reg[8];
    assign pp_14[9] = a_reg[14] & b_reg[9];
    assign pp_14[10] = a_reg[14] & b_reg[10];
    assign pp_14[11] = a_reg[14] & b_reg[11];
    assign pp_14[12] = a_reg[14] & b_reg[12];
    assign pp_14[13] = a_reg[14] & b_reg[13];
    assign pp_14[14] = a_reg[14] & b_reg[14];
    assign pp_14[15] = ~(a_reg[14] & b_reg[15]);
    wire [15:0] pp_15;
    assign pp_15[0] = ~(a_reg[15] & b_reg[0]);
    assign pp_15[1] = ~(a_reg[15] & b_reg[1]);
    assign pp_15[2] = ~(a_reg[15] & b_reg[2]);
    assign pp_15[3] = ~(a_reg[15] & b_reg[3]);
    assign pp_15[4] = ~(a_reg[15] & b_reg[4]);
    assign pp_15[5] = ~(a_reg[15] & b_reg[5]);
    assign pp_15[6] = ~(a_reg[15] & b_reg[6]);
    assign pp_15[7] = ~(a_reg[15] & b_reg[7]);
    assign pp_15[8] = ~(a_reg[15] & b_reg[8]);
    assign pp_15[9] = ~(a_reg[15] & b_reg[9]);
    assign pp_15[10] = ~(a_reg[15] & b_reg[10]);
    assign pp_15[11] = ~(a_reg[15] & b_reg[11]);
    assign pp_15[12] = ~(a_reg[15] & b_reg[12]);
    assign pp_15[13] = ~(a_reg[15] & b_reg[13]);
    assign pp_15[14] = ~(a_reg[15] & b_reg[14]);
    assign pp_15[15] = a_reg[15] & b_reg[15];

    wire [31:0] row_sum_0;
    assign row_sum_0 = {{16{1'b0}}, pp_0};
    wire [31:0] comb_sum_1;
    assign comb_sum_1 = row_sum_0 + {{(15){1'b0}}, pp_1, {1{1'b0}}};
    wire [31:0] row_sum_1;
    assign row_sum_1 = comb_sum_1;
    wire [31:0] comb_sum_2;
    assign comb_sum_2 = row_sum_1 + {{(14){1'b0}}, pp_2, {2{1'b0}}};
    wire [31:0] row_sum_2;
    assign row_sum_2 = comb_sum_2;
    wire [31:0] comb_sum_3;
    assign comb_sum_3 = row_sum_2 + {{(13){1'b0}}, pp_3, {3{1'b0}}};
    wire [31:0] row_sum_3;
    assign row_sum_3 = comb_sum_3;
    wire [31:0] comb_sum_4;
    assign comb_sum_4 = row_sum_3 + {{(12){1'b0}}, pp_4, {4{1'b0}}};
    wire [31:0] row_sum_4;
    assign row_sum_4 = comb_sum_4;
    wire [31:0] comb_sum_5;
    assign comb_sum_5 = row_sum_4 + {{(11){1'b0}}, pp_5, {5{1'b0}}};
    reg [31:0] row_sum_5;
    reg signed [31:0] c_reg_1;
    always @(posedge local_clk_0 or posedge rst) begin
        if (rst) begin
            row_sum_5 <= 32'd0;
            c_reg_1 <= 32'd0;
        end else begin
            row_sum_5 <= comb_sum_5;
            c_reg_1 <= c_reg_0;
        end
    end
    wire [31:0] comb_sum_6;
    assign comb_sum_6 = row_sum_5 + {{(10){1'b0}}, pp_6, {6{1'b0}}};
    wire [31:0] row_sum_6;
    assign row_sum_6 = comb_sum_6;
    wire [31:0] comb_sum_7;
    assign comb_sum_7 = row_sum_6 + {{(9){1'b0}}, pp_7, {7{1'b0}}};
    wire [31:0] row_sum_7;
    assign row_sum_7 = comb_sum_7;
    wire [31:0] comb_sum_8;
    assign comb_sum_8 = row_sum_7 + {{(8){1'b0}}, pp_8, {8{1'b0}}};
    wire [31:0] row_sum_8;
    assign row_sum_8 = comb_sum_8;
    wire [31:0] comb_sum_9;
    assign comb_sum_9 = row_sum_8 + {{(7){1'b0}}, pp_9, {9{1'b0}}};
    wire [31:0] row_sum_9;
    assign row_sum_9 = comb_sum_9;
    wire [31:0] comb_sum_10;
    assign comb_sum_10 = row_sum_9 + {{(6){1'b0}}, pp_10, {10{1'b0}}};
    reg [31:0] row_sum_10;
    reg signed [31:0] c_reg_2;
    always @(posedge local_clk_0 or posedge rst) begin
        if (rst) begin
            row_sum_10 <= 32'd0;
            c_reg_2 <= 32'd0;
        end else begin
            row_sum_10 <= comb_sum_10;
            c_reg_2 <= c_reg_1;
        end
    end
    wire [31:0] comb_sum_11;
    assign comb_sum_11 = row_sum_10 + {{(5){1'b0}}, pp_11, {11{1'b0}}};
    wire [31:0] row_sum_11;
    assign row_sum_11 = comb_sum_11;
    wire [31:0] comb_sum_12;
    assign comb_sum_12 = row_sum_11 + {{(4){1'b0}}, pp_12, {12{1'b0}}};
    wire [31:0] row_sum_12;
    assign row_sum_12 = comb_sum_12;
    wire [31:0] comb_sum_13;
    assign comb_sum_13 = row_sum_12 + {{(3){1'b0}}, pp_13, {13{1'b0}}};
    wire [31:0] row_sum_13;
    assign row_sum_13 = comb_sum_13;
    wire [31:0] comb_sum_14;
    assign comb_sum_14 = row_sum_13 + {{(2){1'b0}}, pp_14, {14{1'b0}}};
    wire [31:0] row_sum_14;
    assign row_sum_14 = comb_sum_14;
    wire [31:0] comb_sum_15;
    assign comb_sum_15 = row_sum_14 + {{(1){1'b0}}, pp_15, {15{1'b0}}};
    wire [31:0] row_sum_15;
    assign row_sum_15 = comb_sum_15;

    wire [31:0] mult_raw;
    assign mult_raw = row_sum_15 + 32'd2147549184;
    reg signed [31:0] prod_reg;
    reg signed [31:0] c_acc_reg;
    always @(posedge local_clk_1 or posedge rst) begin
        if (rst) begin
            prod_reg <= 32'd0;
            c_acc_reg <= 32'd0;
        end else begin
            prod_reg <= mult_raw;
            c_acc_reg <= c_reg_2;
        end
    end

    // Final Stage (4): Wide Carry-Propagate Accumulation
    wire signed [32:0] acc_comb;
    assign acc_comb = prod_reg + c_acc_reg;
    reg signed [32:0] acc_reg;
    always @(posedge local_clk_2 or posedge rst) begin
        if (rst) begin
            acc_reg <= 33'd0;
        end else begin
            acc_reg <= acc_comb;
        end
    end
    assign acc_out = acc_reg;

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
