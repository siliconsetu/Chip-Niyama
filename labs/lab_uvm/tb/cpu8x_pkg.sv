// cpu8x_pkg: reference model and random program generator for CPU8-X (UVM lab).
// The model knows the ISA only. It does not know how the RTL multiplies.
`ifndef MUL_IMPL
`define MUL_IMPL 1
`endif
package cpu8x_pkg;
  typedef enum bit [7:0] {LDA=8'h00, LDB=8'h01, LDD=8'h02, STA=8'h03, STC=8'h04, ADD=8'h05,
                          DEC=8'h06, JNZ=8'h07, OUT=8'h08, HLT=8'h09, MUL=8'h0A} op_e;
  localparam bit [7:0] RES = 8'd200;      // every program stores C here and outputs it

  function automatic int op_len(bit [7:0] op);
    return (op == ADD || op == DEC || op == HLT || op == MUL) ? 1 : 2;
  endfunction

  // ---------------- reference model ----------------
  class cpu8x_model;
    bit [7:0]  mem [256];
    bit [7:0]  pc, a, b, c, d;
    bit        carry, halted, illegal;
    bit [7:0]  outs[$];                   // what OUT must show
    bit [7:0]  mul_a[$], mul_b[$];        // operands of each MUL, for coverage

    function void load(bit [7:0] image [256]);
      foreach (image[i]) mem[i] = image[i];
      pc = 0; a = 0; b = 0; c = 0; d = 0; carry = 0; halted = 0; illegal = 0;
      outs.delete(); mul_a.delete(); mul_b.delete();
    endfunction

    function void step();
      bit [7:0]  op, x;
      bit [7:0]  nxt;
      bit [15:0] p;
      op  = mem[pc];
      nxt = pc + 8'd1;
      x   = mem[nxt];
      case (op)
        LDA: begin a = mem[x]; pc = pc + 8'd2; end
        LDB: begin b = mem[x]; pc = pc + 8'd2; end
        LDD: begin d = mem[x]; pc = pc + 8'd2; end
        STA: begin mem[x] = a; pc = pc + 8'd2; end
        STC: begin mem[x] = c; pc = pc + 8'd2; end
        ADD: begin {carry, c} = {1'b0, a} + {1'b0, b}; pc = pc + 8'd1; end
        DEC: begin d = d - 8'd1; pc = pc + 8'd1; end
        JNZ: begin if (d != 0) pc = x; else pc = pc + 8'd2; end
        OUT: begin outs.push_back(mem[x]); pc = pc + 8'd2; end
        HLT: halted = 1;
        MUL: if (`MUL_IMPL == 0) begin halted = 1; illegal = 1; end      // no multiplier: trap
             else begin
               p = {8'd0, a} * {8'd0, b};
               c = p[7:0]; carry = (p > 16'd255);                        // spec, section 4
               mul_a.push_back(a); mul_b.push_back(b);
               pc = pc + 8'd1;
             end
        default: begin halted = 1; illegal = 1; end
      endcase
    endfunction

    function void run(int max_steps = 100000);
      for (int i = 0; i < max_steps && !halted; i++) step();
    endfunction
  endclass

  // ---------------- one program ----------------
  // Random: straight-line code plus forward jumps, so every program ends.
  // Code lives in 0..127, data in 128..255.
  class cpu8x_program;
    rand bit [7:0] ops[];
    rand bit [7:0] opnd[];
    rand bit [7:0] data[128];
    rand int unsigned n;
         bit [7:0] image[256];

    constraint c_len  { n inside {[4:24]}; ops.size() == n; opnd.size() == n; }
    constraint c_mix  { foreach (ops[i]) ops[i] dist {LDA:=3, LDB:=3, LDD:=1, STA:=1, STC:=1, ADD:=2,
                                                      DEC:=1, JNZ:=1, OUT:=2, MUL:=3}; }
    constraint c_addr { foreach (opnd[i]) opnd[i] inside {[128:255]}; }
    constraint c_data { foreach (data[i]) data[i] dist {8'h00:/15, 8'hFF:/15, [8'h01:8'hFE]:/70}; }

    // Put the epilogue at address pc: store C, output it, halt.
    function void finish_at(int pc);
      image[pc]     = STC; image[pc + 1] = RES;
      image[pc + 2] = OUT; image[pc + 3] = RES;
      image[pc + 4] = HLT;
    endfunction

    function void post_randomize();
      int addr[$];
      int pc;
      pc = 0;
      foreach (image[i]) image[i] = 0;
      foreach (ops[i]) begin addr.push_back(pc); pc += op_len(ops[i]); end
      addr.push_back(pc);
      foreach (ops[i]) begin
        image[addr[i]] = ops[i];
        if (op_len(ops[i]) == 2) begin
          if (ops[i] == JNZ) image[addr[i] + 1] = 8'(addr[$urandom_range(n, i + 1)]);
          else               image[addr[i] + 1] = opnd[i];
        end
      end
      finish_at(pc);
      foreach (data[i]) if (i + 128 != 200) image[128 + i] = data[i];
    endfunction

    // Directed: load x and y, multiply, output the result. Use this in your sequence.
    function void build_mul(bit [7:0] x, bit [7:0] y);
      foreach (image[i]) image[i] = 0;
      image[0] = LDA; image[1] = 8'd128;
      image[2] = LDB; image[3] = 8'd129;
      image[4] = MUL;
      finish_at(5);
      image[128] = x; image[129] = y;
    endfunction
  endclass
endpackage
