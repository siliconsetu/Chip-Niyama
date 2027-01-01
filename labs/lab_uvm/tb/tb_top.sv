// tb_top: clock, interface, design, and the call that starts UVM.
// Choose the test with +UVM_TESTNAME=cpu8x_rand_test or cpu8x_corner_test.
module tb_top;
  import uvm_pkg::*;
  import cpu8x_uvm_pkg::*;
  logic clk = 0;
  always #5 clk = ~clk;
  cpu8x_if vif (clk);
  cpu8x_top dut (.clk(clk), .rst_n(vif.rst_n), .out_data(vif.out_data), .out_valid(vif.out_valid),
                 .halted(vif.halted), .illegal(vif.illegal), .carry(vif.carry));
  // backdoor: a new program goes straight into the RAM while the CPU is in reset
  always @(vif.load_toggle)
    for (int i = 0; i < 256; i++) dut.u_ram.mem[i] = vif.image[i];
  initial begin
    vif.rst_n = 1'b0;
    uvm_config_db#(virtual cpu8x_if)::set(null, "*", "vif", vif);
    run_test();
  end
endmodule
