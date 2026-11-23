module alu_shifter_16bit_4stage (
    input  wire clk,
    input  wire rst,
    input  wire [15:0] op_a,
    input  wire [15:0] op_b,
    input  wire [3:0] shamt,
    input  wire [2:0] opcode,
    output wire [15:0] alu_out
);

    reg [15:0] a_s0;
    reg [15:0] b_s0;
    reg [3:0] sh_s0;
    reg [2:0] op_s0;
    always @(posedge local_clk_0 or posedge rst) begin
        if (rst) begin
            a_s0 <= 16'd0;
            b_s0 <= 16'd0;
            sh_s0 <= 4'd0;
            op_s0 <= 3'd0;
        end else begin
            a_s0 <= op_a;
            b_s0 <= op_b;
            sh_s0 <= shamt;
            op_s0 <= opcode;
        end
    end

    wire [15:0] sh_lvl_0;
    assign sh_lvl_0 = sh_s0[0] ? (op_s0[0] ? {{1{1'b0}}, a_s0[15:1]} : {a_s0[14:0], {1{1'b0}}}) : a_s0;
    reg [15:0] d_s1;
    reg [15:0] b_s1;
    reg [3:0] sh_s1;
    reg [2:0] op_s1;
    always @(posedge local_clk_0 or posedge rst) begin
        if (rst) begin
            d_s1 <= 16'd0;
            b_s1 <= 16'd0;
            sh_s1 <= 4'd0;
            op_s1 <= 3'd0;
        end else begin
            d_s1 <= sh_lvl_0;
            b_s1 <= b_s0;
            sh_s1 <= sh_s0;
            op_s1 <= op_s0;
        end
    end
    wire [15:0] sh_lvl_1;
    assign sh_lvl_1 = sh_s1[1] ? (op_s1[0] ? {{2{1'b0}}, d_s1[15:2]} : {d_s1[13:0], {2{1'b0}}}) : d_s1;
    reg [15:0] d_s2;
    reg [15:0] b_s2;
    reg [3:0] sh_s2;
    reg [2:0] op_s2;
    always @(posedge local_clk_1 or posedge rst) begin
        if (rst) begin
            d_s2 <= 16'd0;
            b_s2 <= 16'd0;
            sh_s2 <= 4'd0;
            op_s2 <= 3'd0;
        end else begin
            d_s2 <= sh_lvl_1;
            b_s2 <= b_s1;
            sh_s2 <= sh_s1;
            op_s2 <= op_s1;
        end
    end
    wire [15:0] sh_lvl_2;
    assign sh_lvl_2 = sh_s2[2] ? (op_s2[0] ? {{4{1'b0}}, d_s2[15:4]} : {d_s2[11:0], {4{1'b0}}}) : d_s2;
    reg [15:0] d_s3;
    reg [15:0] b_s3;
    reg [3:0] sh_s3;
    reg [2:0] op_s3;
    always @(posedge local_clk_2 or posedge rst) begin
        if (rst) begin
            d_s3 <= 16'd0;
            b_s3 <= 16'd0;
            sh_s3 <= 4'd0;
            op_s3 <= 3'd0;
        end else begin
            d_s3 <= sh_lvl_2;
            b_s3 <= b_s2;
            sh_s3 <= sh_s2;
            op_s3 <= op_s2;
        end
    end
    wire [15:0] sh_lvl_3;
    assign sh_lvl_3 = sh_s3[3] ? (op_s3[0] ? {{8{1'b0}}, d_s3[15:8]} : {d_s3[7:0], {8{1'b0}}}) : d_s3;

    wire [15:0] alu_comb;
    assign alu_comb = (op_s3 == 3'b000) ? (sh_lvl_3 + b_s3) :
                      (op_s3 == 3'b001) ? (sh_lvl_3 - b_s3) :
                      (op_s3 == 3'b010) ? (sh_lvl_3 ^ b_s3) :
                      (op_s3 == 3'b011) ? (sh_lvl_3 & b_s3) :
                      (op_s3 == 3'b100) ? (sh_lvl_3 | b_s3) :
                                             ~(sh_lvl_3 ^ b_s3);

    reg [15:0] out_reg;
    always @(posedge local_clk_4 or posedge rst) begin
        if (rst) begin
            out_reg <= 16'd0;
        end else begin
            out_reg <= alu_comb;
        end
    end
    assign alu_out = out_reg;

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
