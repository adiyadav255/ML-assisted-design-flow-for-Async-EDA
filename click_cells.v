`timescale 1ns/1ps
// Phase-decoupled Click Controller Elements (Wang et al., Fig. 2 & Fig. 9b)

module click_source (
    input  wire rst_n,
    input  wire ack_in,
    output wire req_out,
    output wire local_clk
);
    reg q;
    always @(posedge local_clk or negedge rst_n) begin
        if (!rst_n) q <= 1'b0;
        else        q <= ~q;
    end
    assign #1 local_clk = rst_n ? ~(ack_in ^ q) : 1'b0;
    assign req_out = q;
endmodule

module click_reg (
    input  wire rst_n,
    input  wire in_req,
    input  wire out_ack,
    output wire in_ack,
    output wire out_req,
    output wire local_clk
);
    reg pi, po;
    always @(posedge local_clk or negedge rst_n) begin
        if (!rst_n) begin
            pi <= 1'b0;
            po <= 1'b0;
        end else begin
            pi <= ~pi;
            po <= ~po;
        end
    end
    assign #1 local_clk = rst_n ? ((in_req ^ pi) & ~(out_ack ^ po)) : 1'b0;
    assign in_ack  = pi;
    assign out_req = po;
endmodule

module click_sink (
    input  wire rst_n,
    input  wire in_req,
    output wire in_ack,
    output wire local_clk
);
    reg q;
    always @(posedge local_clk or negedge rst_n) begin
        if (!rst_n) q <= 1'b0;
        else        q <= ~q;
    end
    assign #1 local_clk = rst_n ? (in_req ^ q) : 1'b0;
    assign in_ack = q;
endmodule
