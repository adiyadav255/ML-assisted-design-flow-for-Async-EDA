module alu_shifter_32bit_4stage (
    input  wire clk,
    input  wire rst,
    input  wire [31:0] op_a,
    input  wire [31:0] op_b,
    input  wire [4:0] shamt,
    input  wire [2:0] opcode,
    output wire [31:0] alu_out
);

    reg [31:0] a_s0;
    reg [31:0] b_s0;
    reg [4:0] sh_s0;
    reg [2:0] op_s0;
    always @(posedge local_clk_0 or posedge rst) begin
        if (rst) begin
            a_s0 <= 32'd0;
            b_s0 <= 32'd0;
            sh_s0 <= 5'd0;
            op_s0 <= 3'd0;
        end else begin
            a_s0 <= op_a;
            b_s0 <= op_b;
            sh_s0 <= shamt;
            op_s0 <= opcode;
        end
    end

    wire [31:0] sh_lvl_0;
    assign sh_lvl_0 = sh_s0[0] ? (op_s0[0] ? {{1{1'b0}}, a_s0[31:1]} : {a_s0[30:0], {1{1'b0}}}) : a_s0;
    wire [31:0] sh_lvl_1;
    assign sh_lvl_1 = sh_s0[1] ? (op_s0[0] ? {{2{1'b0}}, sh_lvl_0[31:2]} : {sh_lvl_0[29:0], {2{1'b0}}}) : sh_lvl_0;
    reg [31:0] d_s1;
    reg [31:0] b_s1;
    reg [4:0] sh_s1;
    reg [2:0] op_s1;
    always @(posedge local_clk_0 or posedge rst) begin
        if (rst) begin
            d_s1 <= 32'd0;
            b_s1 <= 32'd0;
            sh_s1 <= 5'd0;
            op_s1 <= 3'd0;
        end else begin
            d_s1 <= sh_lvl_1;
            b_s1 <= b_s0;
            sh_s1 <= sh_s0;
            op_s1 <= op_s0;
        end
    end
    wire [31:0] sh_lvl_2;
    assign sh_lvl_2 = sh_s1[2] ? (op_s1[0] ? {{4{1'b0}}, d_s1[31:4]} : {d_s1[27:0], {4{1'b0}}}) : d_s1;
    wire [31:0] sh_lvl_3;
    assign sh_lvl_3 = sh_s1[3] ? (op_s1[0] ? {{8{1'b0}}, sh_lvl_2[31:8]} : {sh_lvl_2[23:0], {8{1'b0}}}) : sh_lvl_2;
    reg [31:0] d_s2;
    reg [31:0] b_s2;
    reg [4:0] sh_s2;
    reg [2:0] op_s2;
    always @(posedge local_clk_1 or posedge rst) begin
        if (rst) begin
            d_s2 <= 32'd0;
            b_s2 <= 32'd0;
            sh_s2 <= 5'd0;
            op_s2 <= 3'd0;
        end else begin
            d_s2 <= sh_lvl_3;
            b_s2 <= b_s1;
            sh_s2 <= sh_s1;
            op_s2 <= op_s1;
        end
    end
    wire [31:0] sh_lvl_4;
    assign sh_lvl_4 = sh_s2[4] ? (op_s2[0] ? {{16{1'b0}}, d_s2[31:16]} : {d_s2[15:0], {16{1'b0}}}) : d_s2;

    wire [31:0] alu_comb;
    assign alu_comb = (op_s2 == 3'b000) ? (sh_lvl_4 + b_s2) :
                      (op_s2 == 3'b001) ? (sh_lvl_4 - b_s2) :
                      (op_s2 == 3'b010) ? (sh_lvl_4 ^ b_s2) :
                      (op_s2 == 3'b011) ? (sh_lvl_4 & b_s2) :
                      (op_s2 == 3'b100) ? (sh_lvl_4 | b_s2) :
                                             ~(sh_lvl_4 ^ b_s2);

    reg [31:0] out_reg;
    always @(posedge local_clk_3 or posedge rst) begin
        if (rst) begin
            out_reg <= 32'd0;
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
  click_sink click_inst_3 (
    .rst_n(rst_n),
    .in_req(req_del_s3),
    .in_ack(ack_s3),
    .local_clk(local_clk_3)
  );
endmodule
