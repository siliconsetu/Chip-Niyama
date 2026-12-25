// Self-checking testbench for cpu8x_top (Chip Niyama, Labs 1, 4 and 5).
// Plain Verilog: runs on Icarus and on Verilator 5 (--binary --timing).
// Run from design/cpu8x. Pick the multiplier with -DMUL_IMPL=0|1|2 (default 1).
//   1. Fibonacci 0..14 iterations (the CPU8 regression)
//   2. Multiply: 12 edge cases (+ random pairs in Lab 5), checked against a model
//      MUL_IMPL 1, 2: prog/mul_hw.hex (MUL instruction); MUL_IMPL 0: prog/mul_sw.hex (software loop)
//   3. Illegal opcode trap
// It prints RESULT lines that tools/record.py turns into results/<id>/labNN.json.
/* verilator coverage_off */  // coverage counts only the CPU core
`timescale 1ns/1ps
`ifndef MUL_IMPL
`define MUL_IMPL 1
`endif
module tb_cpu8x;
    localparam integer N_RANDOM = 0;   // TODO Lab 5: run 200 random multiplies
    reg clk = 0, rst_n = 0;
    wire [7:0] out_data; wire out_valid, halted, illegal, carry;
    integer errors = 0, tests = 0, n, outs, cycles, k, i;
    integer fib14_cycles = 0, mul_cycles = 0, mul_tests = 0;
    integer bins_zero = 0, bins_one = 0, bins_max = 0, bins_ovf = 0, bins_noovf = 0;
    reg [7:0] f1, f2, f3, x, y; reg exp_carry; reg [15:0] p; reg [31:0] lfsr = 32'h1234_5678;

    cpu8x_top dut (.clk(clk), .rst_n(rst_n), .out_data(out_data),
        .out_valid(out_valid), .halted(halted), .illegal(illegal), .carry(carry));

    always #5 clk = ~clk;
    always @(posedge clk) if (out_valid) outs = outs + 1;

    task clear_mem; begin for (i = 0; i < 256; i = i + 1) dut.u_ram.mem[i] = 8'h00; end endtask

    task go; begin
        outs = 0; cycles = 0;
        repeat (2) @(posedge clk);
        #1 rst_n = 1;
        while (!halted && cycles < 100000) begin @(posedge clk); cycles = cycles + 1; end
        #1;
    end endtask

    task check(input ok, input [8*48:1] what); begin
        tests = tests + 1;
        if (!ok) begin errors = errors + 1; $display("FAIL %0s", what); end
    end endtask

    initial begin
        $display("CPU8-X testbench, MUL_IMPL=%0d", `MUL_IMPL);
        // 1. Fibonacci
        for (n = 0; n <= 14; n = n + 1) begin
            f1 = 1; f2 = 1; exp_carry = 0;
            for (k = 0; k < ((n == 0) ? 256 : n); k = k + 1) begin
                {exp_carry, f3} = {1'b0, f1} + {1'b0, f2}; f1 = f2; f2 = f3;
            end
            rst_n = 0; clear_mem; $readmemh("prog/fibonacci.hex", dut.u_ram.mem);
            dut.u_ram.mem[100] = n[7:0];
            go;
            if (n == 14) fib14_cycles = cycles;
            check(halted && !illegal && outs == 1 && out_data === f2 && carry === exp_carry, "fibonacci");
            if (!(halted && !illegal && outs == 1 && out_data === f2))
                $display("  iterations=%0d out=%0d expected=%0d", n, out_data, f2);
        end
        $display("PASS-COUNT after Fibonacci: %0d of %0d", tests - errors, tests);
        // 2. Multiply
        for (k = 0; k < 12 + N_RANDOM; k = k + 1) begin
            case (k)
                0: begin x = 0;   y = 7;   end   1: begin x = 7;   y = 1;   end
                2: begin x = 255; y = 255; end   3: begin x = 1;   y = 255; end
                4: begin x = 16;  y = 16;  end   5: begin x = 15;  y = 17;  end
                6: begin x = 128; y = 2;   end   7: begin x = 3;   y = 85;  end
                8: begin x = 0;   y = 0;   end   9: begin x = 200; y = 0;   end
                10: begin x = 1;  y = 1;   end   11: begin x = 255; y = 1; end
                default: begin
                    lfsr = {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]};
                    x = lfsr[7:0]; y = lfsr[15:8];
                end
            endcase
            if (`MUL_IMPL == 0 && y == 0) y = 1;           // the software loop needs y >= 1
            p = x * y;
            rst_n = 0; clear_mem;
            if (`MUL_IMPL == 0) $readmemh("prog/mul_sw.hex", dut.u_ram.mem);
            else                $readmemh("prog/mul_hw.hex", dut.u_ram.mem);
            dut.u_ram.mem[64] = x; dut.u_ram.mem[65] = y;
            go;
            mul_tests = mul_tests + 1;
            if (x == 15 && y == 17) mul_cycles = cycles;   // reference point for the PPA table
            // TODO Lab 5: functional coverage. Set each bin to 1 when it is hit:
            //   bins_zero (an operand is 0), bins_one (an operand is 1), bins_max (255 x 255),
            //   bins_ovf (product > 255), bins_noovf (product <= 255)
            check(halted && !illegal && outs == 1 && out_data === p[7:0] &&
                  (`MUL_IMPL == 0 || carry === (p > 255)), "multiply");
            if (!(halted && !illegal && outs == 1 && out_data === p[7:0]))
                $display("  %0d x %0d: out=%0d expected=%0d carry=%b halted=%b illegal=%b", x, y, out_data, p[7:0], carry, halted, illegal);
        end
        // 3. Illegal opcode
        rst_n = 0; clear_mem; $readmemh("prog/fibonacci.hex", dut.u_ram.mem);
        dut.u_ram.mem[100] = 3; dut.u_ram.mem[18] = 8'hFF;
        go;
        check(halted && illegal, "illegal opcode trap");

        if ($test$plusargs("inject_failure")) begin errors = errors + 1; $display("FAIL injected (negative control)"); end
        $display("RESULT mul_impl=%0d", `MUL_IMPL);
        $display("RESULT tests=%0d", tests);
        $display("RESULT fails=%0d", errors);
        $display("RESULT mul_tests=%0d", mul_tests);
        $display("RESULT cycles_mul_15x17=%0d", mul_cycles);
        $display("RESULT cycles_fib14=%0d", fib14_cycles);
        $display("RESULT func_bins_hit=%0d/5", bins_zero + bins_one + bins_max + bins_ovf + bins_noovf);
        if (errors == 0) $display("ALL TESTS PASSED");
        else $display("TESTS FAILED: %0d", errors);
        $finish;
    end
endmodule
