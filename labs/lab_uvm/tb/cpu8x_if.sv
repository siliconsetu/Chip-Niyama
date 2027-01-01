// cpu8x_if: the pins of cpu8x_top, plus a program image for the RAM.
// The driver calls load(); tb_top copies the image into the RAM model. (A virtual interface may not
// reach into the design by itself: the SystemVerilog standard forbids it.)
interface cpu8x_if (input logic clk);
  logic       rst_n;
  logic [7:0] out_data;
  logic       out_valid, halted, illegal, carry;
  bit   [7:0] image [256];
  bit         load_toggle = 0;

  task automatic load(input bit [7:0] img [256]);
    for (int i = 0; i < 256; i++) image[i] = img[i];
    load_toggle = ~load_toggle;
  endtask
endinterface
