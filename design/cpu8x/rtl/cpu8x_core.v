// cpu8x_core: CPU8 extended with a MUL instruction (Chip Niyama case study). STARTER: complete the TODOs in Lab 4.
// CPU8 is the 8-bit multi-cycle CPU from Chip Yathirai (CPU Role Play ISA + HALT).
// MUL_IMPL selects the multiplier architecture (set with -DMUL_IMPL=n or the parameter):
//   0 = no hardware multiplier: MUL traps as illegal; programs multiply in software
//   1 = iterative shift-add: 8 extra cycles, small
//   2 = single-cycle combinational: no extra cycles, longest logic path
// Von Neumann: one 256 x 8 memory holds program and data; synchronous read
// (data is valid on the cycle after the address is presented).
//
//  Opcode  Bytes  Assembly            Action
//  0x00    2      LOAD (a) -> A       A <= mem[a]
//  0x01    2      LOAD (a) -> B       B <= mem[a]
//  0x02    2      LOAD (a) -> D       D <= mem[a]
//  0x03    2      LOAD A -> (a)       mem[a] <= A
//  0x04    2      LOAD C -> (a)       mem[a] <= C
//  0x05    1      ADD A,B -> C        C <= A + B   (carry flag set on overflow)
//  0x06    1      DEC D               D <= D - 1
//  0x07    2      JMPDNZ a            if (D != 0) PC <= a
//  0x08    2      OUT (a)             out_data <= mem[a], out_valid pulses
//  0x09    1      HALT                stop; halted = 1
//  0x0A    1      MUL A,B -> C        C <= low byte of A*B; carry <= (A*B > 255)   (MUL_IMPL 1, 2)
//  other          (illegal)           stop; halted = 1, illegal = 1
`default_nettype none
`ifndef MUL_IMPL
`define MUL_IMPL 1
`endif
module cpu8x_core #(parameter integer MUL_IMPL = `MUL_IMPL) (
    input  wire       clk,
    input  wire       rst_n,
    // memory port
    output reg  [7:0] mem_addr,
    output reg        mem_we,
    output reg  [7:0] mem_wdata,
    input  wire [7:0] mem_rdata,
    // output port and status
    output reg  [7:0] out_data,
    output reg        out_valid,
    output reg        halted,
    output reg        illegal,
    output reg        carry
);
    localparam [7:0] OP_LDA = 8'h00, OP_LDB = 8'h01, OP_LDD = 8'h02, OP_STA = 8'h03,
                     OP_STC = 8'h04, OP_ADD = 8'h05, OP_DEC = 8'h06, OP_JNZ = 8'h07,
                     OP_OUT = 8'h08, OP_HLT = 8'h09, OP_MUL = 8'h0A;

    localparam [3:0] S_FETCH = 4'd0,  // present PC
                     S_IR    = 4'd1,  // capture opcode
                     S_DEC   = 4'd2,  // decode; 1-byte ops finish, else request operand
                     S_OPND  = 4'd3,  // capture operand into AR
                     S_MRD   = 4'd4,  // present AR for a data read
                     S_MDAT  = 4'd5,  // capture data
                     S_MWR   = 4'd6,  // write register to mem[AR]
                     S_HALT  = 4'd7,
                     S_MUL   = 4'd8;  // iterative multiply, 8 cycles (MUL_IMPL 1)

    reg [3:0] state;
    reg [7:0] pc, ar, ir;
    reg [7:0] a, b, c, d;

    // ---- multiplier datapath ----
    // TODO Lab 4: declare the registers and wires your multiplier needs.
    //   MUL_IMPL 1 (iterative): a partial-product register, a counter, an adder
    //   MUL_IMPL 2 (single-cycle): the 16-bit product of A and B

    // memory address / write control (combinational from state)
    always @(*) begin
        mem_we    = 1'b0;
        mem_wdata = 8'h00;
        case (state)
            S_FETCH: mem_addr = pc;
            S_DEC:   mem_addr = pc + 8'd1;          // operand byte
            S_MRD:   mem_addr = ar;
            S_MWR: begin
                mem_addr  = ar;
                mem_we    = 1'b1;
                mem_wdata = (ir == OP_STA) ? a : c;
            end
            default: mem_addr = pc;
        endcase
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= S_FETCH;
            pc <= 8'h00; ar <= 8'h00; ir <= 8'h00;
            a <= 8'h00; b <= 8'h00; c <= 8'h00; d <= 8'h00;
            out_data <= 8'h00; out_valid <= 1'b0;
            halted <= 1'b0; illegal <= 1'b0; carry <= 1'b0;
            // TODO Lab 4: reset your multiplier registers here
        end else begin
            out_valid <= 1'b0;
            case (state)
                S_FETCH: state <= S_IR;
                S_IR: begin
                    ir    <= mem_rdata;
                    state <= S_DEC;
                end
                S_DEC: begin
                    case (ir)
                        OP_ADD: begin
                            {carry, c} <= {1'b0, a} + {1'b0, b};
                            pc    <= pc + 8'd1;
                            state <= S_FETCH;
                        end
                        OP_DEC: begin
                            d     <= d - 8'd1;
                            pc    <= pc + 8'd1;
                            state <= S_FETCH;
                        end
                        OP_HLT: begin
                            halted <= 1'b1;
                            state  <= S_HALT;
                        end
                        OP_MUL: begin
                            if (MUL_IMPL == 2) begin
                                // TODO Lab 4: C <= low byte of A*B, carry <= (A*B > 255),
                                //             then next instruction (pc + 1, S_FETCH)
                                halted <= 1'b1; illegal <= 1'b1; state <= S_HALT;   // remove this line
                            end else if (MUL_IMPL == 1) begin
                                // TODO Lab 4: load your multiplier registers, go to S_MUL
                                halted <= 1'b1; illegal <= 1'b1; state <= S_HALT;   // remove this line
                            end else begin                    // no multiplier: trap
                                halted  <= 1'b1;
                                illegal <= 1'b1;
                                state   <= S_HALT;
                            end
                        end
                        OP_LDA, OP_LDB, OP_LDD, OP_STA, OP_STC, OP_JNZ, OP_OUT: begin
                            pc    <= pc + 8'd1;             // now points at the operand
                            state <= S_OPND;
                        end
                        default: begin
                            halted  <= 1'b1;
                            illegal <= 1'b1;
                            state   <= S_HALT;
                        end
                    endcase
                end
                S_OPND: begin
                    ar <= mem_rdata;
                    if (ir == OP_JNZ) begin
                        pc    <= (d != 8'd0) ? mem_rdata : pc + 8'd1;
                        state <= S_FETCH;
                    end else if (ir == OP_STA || ir == OP_STC) begin
                        state <= S_MWR;
                    end else begin
                        state <= S_MRD;
                    end
                end
                S_MRD: state <= S_MDAT;
                S_MDAT: begin
                    case (ir)
                        OP_LDA:  a <= mem_rdata;
                        OP_LDB:  b <= mem_rdata;
                        OP_LDD:  d <= mem_rdata;
                        default: begin                       // OP_OUT
                            out_data  <= mem_rdata;
                            out_valid <= 1'b1;
                        end
                    endcase
                    pc    <= pc + 8'd1;
                    state <= S_FETCH;
                end
                S_MWR: begin
                    pc    <= pc + 8'd1;
                    state <= S_FETCH;
                end
                S_MUL: begin                                 // one partial product per cycle
                    // TODO Lab 4 (MUL_IMPL 1): add and shift once per cycle; after exactly
                    // 8 cycles write C and carry, pc <= pc + 1, state <= S_FETCH (spec: 8 cycles)
                    state <= S_HALT;                         // remove this line
                end
                default: state <= S_HALT;                    // S_HALT (and unused codes): stay
            endcase
        end
    end
endmodule
`default_nettype wire
