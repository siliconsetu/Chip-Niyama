// cpu8x_top: CPU8-X core + 256-byte RAM, the unit for simulation.
/* verilator coverage_off */  // coverage counts only the CPU core
`default_nettype none
module cpu8x_top #(parameter INIT = "") (
    input  wire       clk,
    input  wire       rst_n,
    output wire [7:0] out_data,
    output wire       out_valid,
    output wire       halted,
    output wire       illegal,
    output wire       carry
);
    wire [7:0] addr, wdata, rdata;
    wire       we;
    cpu8x_core u_core (.clk(clk), .rst_n(rst_n), .mem_addr(addr), .mem_we(we), .mem_wdata(wdata),
                      .mem_rdata(rdata), .out_data(out_data), .out_valid(out_valid),
                      .halted(halted), .illegal(illegal), .carry(carry));
    ram256 #(.INIT(INIT)) u_ram (.clk(clk), .addr(addr), .we(we), .wdata(wdata), .rdata(rdata));
endmodule
`default_nettype wire
