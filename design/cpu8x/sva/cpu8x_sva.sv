// cpu8x_sva: SystemVerilog assertions for cpu8x_core (Chip Niyama Lab 6). A1 to A4 are done (demo);
// write A5 and A6 for your multiplier (TODO below).
// Bound into the core with the bind statement at the end, so the RTL is not edited.
// Run: see labs/lab06_sva/README.md (Verilator --assert).
module cpu8x_sva #(parameter integer MUL_IMPL = 1) (
    input wire       clk,
    input wire       rst_n,
    input wire [3:0] state,
    input wire [7:0] ir, a, b, c,
    input wire       mem_we, out_valid, halted, illegal, carry
);
    localparam [3:0] S_FETCH = 4'd0, S_DEC = 4'd2, S_MWR = 4'd6, S_HALT = 4'd7, S_MUL = 4'd8;
    localparam [7:0] OP_MUL = 8'h0A;
    wire [15:0] prod = a * b;

    // A1: memory writes happen only in the write state
    a_we_only_in_mwr: assert property (@(posedge clk) disable iff (!rst_n)
        mem_we |-> state == S_MWR);

    // A2: out_valid is a one-cycle pulse
    a_out_pulse: assert property (@(posedge clk) disable iff (!rst_n)
        out_valid |=> !out_valid);

    // A3: once halted, the CPU stays halted
    a_halt_sticky: assert property (@(posedge clk) disable iff (!rst_n)
        halted |=> halted);

    // A4: illegal implies halted
    a_illegal_halts: assert property (@(posedge clk) disable iff (!rst_n)
        illegal |-> halted);

    // Written with $past() so they run on Verilator 5.020 (Ubuntu 24.04) as well as newer tools.
    generate if (MUL_IMPL == 1) begin : g_iter
        // TODO Lab 6, A5 (latency): the spec says MUL spends exactly 8 cycles in S_MUL,
        //   so the CPU is back in S_FETCH 9 cycles after S_DEC decoded a MUL.
        //   Hint: $past(state, 9) == S_DEC && $past(ir, 9) == OP_MUL |-> ...
        // TODO Lab 6, A6 (result): when MUL finishes, c is the low byte of a*b (use prod)
        //   and carry == (prod > 255).
    end else if (MUL_IMPL == 2) begin : g_comb
        // TODO Lab 6, A5 (latency): one cycle after S_DEC decoded a MUL, the CPU is in S_FETCH.
        // TODO Lab 6, A6 (result): one cycle after S_DEC decoded a MUL, c == prod[7:0] and carry flags overflow.
    end else begin : g_none
        // A5: without a multiplier, MUL must trap
        a_mul_traps: assert property (@(posedge clk) disable iff (!rst_n)
            ($past(state) == S_DEC && $past(ir) == OP_MUL) |-> (halted && illegal));
    end endgenerate

    // C1, C2: cover that MUL ran with and without overflow
    c_mul_ovf:   cover property (@(posedge clk) state == S_DEC && ir == OP_MUL && prod > 16'd255);
    c_mul_noovf: cover property (@(posedge clk) state == S_DEC && ir == OP_MUL && prod <= 16'd255);
endmodule

bind cpu8x_core cpu8x_sva #(.MUL_IMPL(MUL_IMPL)) u_sva (
    .clk(clk), .rst_n(rst_n), .state(state), .ir(ir), .a(a), .b(b), .c(c),
    .mem_we(mem_we), .out_valid(out_valid), .halted(halted), .illegal(illegal), .carry(carry));
