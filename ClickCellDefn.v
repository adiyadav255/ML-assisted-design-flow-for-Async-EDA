// Standard-cell Phase-Decoupled Click Elements (Wang et al.)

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
    assign local_clk = ~(ack_in ^ q);
    assign req_out   = q;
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
    assign local_clk = (in_req ^ pi) & ~(out_ack ^ po);
    assign in_ack    = pi;
    assign out_req   = po;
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
    assign local_clk = in_req ^ q;
    assign in_ack    = q;
endmodule
