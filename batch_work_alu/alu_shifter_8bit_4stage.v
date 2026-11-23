module alu_shifter_8bit_4stage (
    input  wire clk,
    input  wire rst,
    input  wire [7:0] op_a,
    input  wire [7:0] op_b,
    input  wire [2:0] shamt,
    input  wire [2:0] opcode,
    output wire [7:0] alu_out
);

    reg [7:0] a_s0;
    reg [7:0] b_s0;
    reg [2:0] sh_s0;
    reg [2:0] op_s0;
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            a_s0 <= 8'd0;
            b_s0 <= 8'd0;
            sh_s0 <= 3'd0;
            op_s0 <= 3'd0;
        end else begin
            a_s0 <= op_a;
            b_s0 <= op_b;
            sh_s0 <= shamt;
            op_s0 <= opcode;
        end
    end

    wire [7:0] sh_lvl_0;
    assign sh_lvl_0 = sh_s0[0] ? (op_s0[0] ? {{1{1'b0}}, a_s0[7:1]} : {a_s0[6:0], {1{1'b0}}}) : a_s0;
    reg [7:0] d_s1;
    reg [7:0] b_s1;
    reg [2:0] sh_s1;
    reg [2:0] op_s1;
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            d_s1 <= 8'd0;
            b_s1 <= 8'd0;
            sh_s1 <= 3'd0;
            op_s1 <= 3'd0;
        end else begin
            d_s1 <= sh_lvl_0;
            b_s1 <= b_s0;
            sh_s1 <= sh_s0;
            op_s1 <= op_s0;
        end
    end
    wire [7:0] sh_lvl_1;
    assign sh_lvl_1 = sh_s1[1] ? (op_s1[0] ? {{2{1'b0}}, d_s1[7:2]} : {d_s1[5:0], {2{1'b0}}}) : d_s1;
    reg [7:0] d_s2;
    reg [7:0] b_s2;
    reg [2:0] sh_s2;
    reg [2:0] op_s2;
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            d_s2 <= 8'd0;
            b_s2 <= 8'd0;
            sh_s2 <= 3'd0;
            op_s2 <= 3'd0;
        end else begin
            d_s2 <= sh_lvl_1;
            b_s2 <= b_s1;
            sh_s2 <= sh_s1;
            op_s2 <= op_s1;
        end
    end
    wire [7:0] sh_lvl_2;
    assign sh_lvl_2 = sh_s2[2] ? (op_s2[0] ? {{4{1'b0}}, d_s2[7:4]} : {d_s2[3:0], {4{1'b0}}}) : d_s2;
    reg [7:0] d_s3;
    reg [7:0] b_s3;
    reg [2:0] sh_s3;
    reg [2:0] op_s3;
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            d_s3 <= 8'd0;
            b_s3 <= 8'd0;
            sh_s3 <= 3'd0;
            op_s3 <= 3'd0;
        end else begin
            d_s3 <= sh_lvl_2;
            b_s3 <= b_s2;
            sh_s3 <= sh_s2;
            op_s3 <= op_s2;
        end
    end

    wire [7:0] alu_comb;
    assign alu_comb = (op_s3 == 3'b000) ? (d_s3 + b_s3) :
                      (op_s3 == 3'b001) ? (d_s3 - b_s3) :
                      (op_s3 == 3'b010) ? (d_s3 ^ b_s3) :
                      (op_s3 == 3'b011) ? (d_s3 & b_s3) :
                      (op_s3 == 3'b100) ? (d_s3 | b_s3) :
                                             ~(d_s3 ^ b_s3);

    reg [7:0] out_reg;
    always @(posedge clk or posedge rst) begin
        if (rst) begin
            out_reg <= 8'd0;
        end else begin
            out_reg <= alu_comb;
        end
    end
    assign alu_out = out_reg;
endmodule
