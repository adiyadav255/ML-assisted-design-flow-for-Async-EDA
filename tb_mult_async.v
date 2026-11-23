`timescale 1ns/1ps

module tb_mult_async;
    reg               rst_n;
    reg  signed [7:0] a;
    reg  signed [7:0] b;
    wire signed [15:0] prod;

    bw_mult_8bit_2stage dut (
        .clk(1'b0), // Unused in async datapath
        .rst_n(rst_n),
        .a(a),
        .b(b),
        .prod(prod)
    );

    initial begin
        $dumpfile("async_mult.vcd");
        $dumpvars(0, tb_mult_async);

        rst_n = 1'b0;
        a = 8'sd0;
        b = 8'sd0;
        #25;

        // Release reset: Click chain starts self-timed handshakes
        rst_n = 1'b1;

        // Test 1: 7 * 6 = 42
        a = 8'sd7; b = 8'sd6;
        #60;
        $display("[TEST 1] %0d * %0d = %0d (Expected: 42)", a, b, prod);

        // Test 2: -12 * 10 = -120
        a = -8'sd12; b = 8'sd10;
        #60;
        $display("[TEST 2] %0d * %0d = %0d (Expected: -120)", a, b, prod);

        // Test 3: -15 * -8 = 120
        a = -8'sd15; b = -8'sd8;
        #60;
        $display("[TEST 3] %0d * %0d = %0d (Expected: 120)", a, b, prod);

        $finish;
    end
endmodule
