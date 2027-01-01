// cpu8x_corner_seq: YOUR sequence (UVM lab, step 3). This is the only file you edit.
// The random test never multiplies two numbers whose product is exactly 255 or 256.
// Write a sequence that does. The spec says: carry = 1 when the product is more than 255.
class cpu8x_corner_seq extends uvm_sequence #(cpu8x_item);
  `uvm_object_utils(cpu8x_corner_seq)
  function new(string name = "cpu8x_corner_seq"); super.new(name); endfunction

  // Runs one program: x times y. Done for you.
  virtual task mul(bit [7:0] x, bit [7:0] y);
    cpu8x_item it;
    it = cpu8x_item::type_id::create("it");
    start_item(it);
    it.prog.build_mul(x, y);
    finish_item(it);
  endtask

  virtual task body();
    mul(3, 5);              // an example: product 15, nowhere near the edge
    // TODO 1: two multiplies whose product is exactly 255
    // TODO 2: two multiplies whose product is exactly 256
    // TODO 3: zero, one, and the largest product
  endtask
endclass
