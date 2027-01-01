// Divides A by B with the good table and with the faulty table.  Example: +A=4195835 +B=3145727
module tb_srt_div;
  logic clk = 0, rst_n = 0, start = 0;
  logic [71:0] n, d;
  logic bg, dg, bf, df;
  logic signed [71:0] qg, qf;
  logic [5:0] sg, sf;
  longint a = 4195835, b = 3145727;
  int ea, eb;
  always #5 clk = ~clk;

  srt_div #(.TABLE("table_good.hex"))   good   (.clk, .rst_n, .start, .dividend(n), .divisor(d), .busy(bg), .done(dg), .quotient(qg), .step(sg));
  srt_div #(.TABLE("table_faulty.hex")) faulty (.clk, .rst_n, .start, .dividend(n), .divisor(d), .busy(bf), .done(df), .quotient(qf), .step(sf));

  function automatic real value(logic signed [71:0] q);
    return $itor($signed(q[71:20])) / (2.0 ** 46) * (2.0 ** (ea - eb));   // keep the top bits for the print
  endfunction

  initial begin
    void'($value$plusargs("A=%d", a)); void'($value$plusargs("B=%d", b));
    ea = $clog2(a + 1) - 1; eb = $clog2(b + 1) - 1;
    n = 72'(a) << (68 - ea); d = 72'(b) << (68 - eb);
    repeat (2) @(negedge clk); rst_n = 1;
    @(negedge clk) start = 1; @(negedge clk) start = 0;
    wait (dg && df); @(negedge clk);
    $display("%0d / %0d   good table %.9f   faulty table %.9f", a, b, value(qg), value(qf));
    $finish;
  end
endmodule
