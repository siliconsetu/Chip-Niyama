// Radix-4 SRT divider, teaching model for case study CS4. Not Intel's circuit.
// Divisor and dividend are scaled to 1.xxx (4 integer bits, 68 fraction bits). Two quotient bits per clock.
module srt_div #(parameter TABLE = "table_good.hex") (
  input  logic               clk, rst_n, start,
  input  logic        [71:0] dividend, divisor,
  output logic               busy, done,
  output logic signed [71:0] quotient,      // quotient x 4^33
  output logic        [5:0]  step);

  logic [2:0] rom [0:2047];                 // 16 divisor columns x 128 remainder rows
  initial $readmemh(TABLE, rom);

  logic [71:0] s, c, d, m, sum, carry;      // remainder is kept as s + c
  logic [6:0]  p7;
  logic signed [2:0] q;

  assign p7    = s[71:65] + c[71:65];       // both halves cut to 1/8, then added
  assign q     = rom[{d[67:64], p7}];       // the table lookup
  assign m     = (q == 1) ? ~d : (q == 2) ? ~(d << 1) : (q == -1) ? d : (q == -2) ? (d << 1) : 72'd0;
  assign sum   = s ^ c ^ m;
  assign carry = {((s & c) | (s & m) | (c & m)), 1'b0} | 72'(q > 0);

  always_ff @(posedge clk or negedge rst_n)
    if (!rst_n) begin busy <= 0; done <= 0; step <= 0; quotient <= 0; s <= 0; c <= 0; d <= 0; end
    else if (start && !busy) begin busy <= 1; done <= 0; step <= 1; quotient <= 0; s <= dividend; c <= 0; d <= divisor; end
    else if (busy) begin
      quotient <= (quotient <<< 2) + 72'(q);
      s <= sum << 2;  c <= carry << 2;
      step <= step + 1;
      if (step == 34) begin busy <= 0; done <= 1; end
    end

  // The internal rule: after each subtraction, the remainder is within 2/3 of the divisor.
  logic signed [71:0] left;
  logic signed [74:0] left3, limit;
  assign left  = sum + carry;
  assign left3 = 75'(left) * 3;
  assign limit = 75'({3'b0, d}) * 2;

  a_remainder_bound: assert property (@(posedge clk) disable iff (!rst_n)
      busy |-> (left3 <= limit && left3 >= -limit))
    else $display("ASSERTION a_remainder_bound failed at step %0d (digit read: %0d)", step, q);
endmodule
