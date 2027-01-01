// cpu8x_uvm_pkg: the UVM bench for CPU8-X. Read it in this order, one class per role:
//   item        one program to run
//   sequence    makes items             (sequencer hands them to the driver)
//   driver      loads the program, releases reset, waits for HALT
//   monitor     watches the pins and reports what came out
//   scoreboard  runs the same program on the reference model and compares
//   coverage    notes which multiply cases were exercised
//   env, test   put the parts together and choose the sequence
package cpu8x_uvm_pkg;
  import uvm_pkg::*;
  import cpu8x_pkg::*;
  `include "uvm_macros.svh"

  // ---------------- item and result ----------------
  class cpu8x_item extends uvm_sequence_item;
    `uvm_object_utils(cpu8x_item)
    rand cpu8x_program prog;
    function new(string name = "cpu8x_item"); super.new(name); prog = new(); endfunction
  endclass

  class cpu8x_result extends uvm_object;
    `uvm_object_utils(cpu8x_result)
    bit [7:0] outs[$];
    bit       carry, illegal, timeout;
    function new(string name = "cpu8x_result"); super.new(name); endfunction
  endclass

  // ---------------- sequences ----------------
  class cpu8x_rand_seq extends uvm_sequence #(cpu8x_item);
    `uvm_object_utils(cpu8x_rand_seq)
    int unsigned count = 50;
    function new(string name = "cpu8x_rand_seq"); super.new(name); endfunction
    virtual task body();
      cpu8x_item it;
      repeat (count) begin
        it = cpu8x_item::type_id::create("it");
        start_item(it);
        if (!it.prog.randomize()) `uvm_fatal("RAND", "randomize failed")
        finish_item(it);
      end
    endtask
  endclass

  `include "corner_seq.svh"          // cpu8x_corner_seq: YOUR sequence

  // ---------------- driver ----------------
  class cpu8x_driver extends uvm_driver #(cpu8x_item);
    `uvm_component_utils(cpu8x_driver)
    virtual cpu8x_if vif;
    uvm_analysis_port #(cpu8x_item) stim_ap;       // tells the scoreboard what was run
    function new(string name, uvm_component parent); super.new(name, parent); stim_ap = new("stim_ap", this); endfunction
    virtual function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      if (!uvm_config_db#(virtual cpu8x_if)::get(this, "", "vif", vif)) `uvm_fatal("VIF", "no interface")
    endfunction
    virtual task run_phase(uvm_phase phase);
      int cycles;
      forever begin
        seq_item_port.get_next_item(req);
        vif.rst_n <= 1'b0;
        repeat (2) @(posedge vif.clk);
        vif.load(req.prog.image);
        stim_ap.write(req);
        @(negedge vif.clk);
        vif.rst_n <= 1'b1;
        cycles = 0;
        @(posedge vif.clk);
        while (vif.halted !== 1'b1 && cycles < 20000) begin @(posedge vif.clk); cycles++; end
        repeat (2) @(posedge vif.clk);             // let the monitor report
        seq_item_port.item_done();
      end
    endtask
  endclass

  // ---------------- monitor ----------------
  class cpu8x_monitor extends uvm_monitor;
    `uvm_component_utils(cpu8x_monitor)
    virtual cpu8x_if vif;
    uvm_analysis_port #(cpu8x_result) res_ap;
    function new(string name, uvm_component parent); super.new(name, parent); res_ap = new("res_ap", this); endfunction
    virtual function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      if (!uvm_config_db#(virtual cpu8x_if)::get(this, "", "vif", vif)) `uvm_fatal("VIF", "no interface")
    endfunction
    virtual task run_phase(uvm_phase phase);
      cpu8x_result r;
      int cycles;
      forever begin
        @(negedge vif.clk);                        // sample mid-cycle, when the outputs are stable
        if (vif.rst_n !== 1'b1) continue;
        r = cpu8x_result::type_id::create("r");
        cycles = 0;
        while (vif.halted !== 1'b1 && cycles < 19990) begin
          if (vif.out_valid === 1'b1) r.outs.push_back(vif.out_data);
          @(negedge vif.clk); cycles++;
        end
        r.carry = vif.carry; r.illegal = vif.illegal; r.timeout = (vif.halted !== 1'b1);
        res_ap.write(r);
        while (vif.rst_n === 1'b1) @(negedge vif.clk);
      end
    endtask
  endclass

  // ---------------- coverage ----------------
  class cpu8x_coverage extends uvm_subscriber #(cpu8x_model);
    `uvm_component_utils(cpu8x_coverage)
    bit [15:0] p;
    bit        hit [5];                            // the same bins, counted by hand for the summary
    covergroup cg_mul;
      cp_product: coverpoint p { bins zero  = {0};
                                 bins small_ = {[1:254]};
                                 bins edge255 = {255};
                                 bins edge256 = {256};
                                 bins big   = {[257:65025]}; }
    endgroup
    function new(string name, uvm_component parent); super.new(name, parent); cg_mul = new(); endfunction
    virtual function void write(cpu8x_model t);
      foreach (t.mul_a[i]) begin
        p = {8'd0, t.mul_a[i]} * {8'd0, t.mul_b[i]};
        cg_mul.sample();
        if      (p == 0)   hit[0] = 1;
        else if (p < 255)  hit[1] = 1;
        else if (p == 255) hit[2] = 1;
        else if (p == 256) hit[3] = 1;
        else               hit[4] = 1;
      end
    endfunction
    virtual function void report_phase(uvm_phase phase);
      int n;
      foreach (hit[i]) n += hit[i];
      $display("COVER  product: zero=%0d  1to254=%0d  255=%0d  256=%0d  257up=%0d   (1 = hit)",
               hit[0], hit[1], hit[2], hit[3], hit[4]);
      $display("RESULT mul_bins_hit=%0d/5", n);
    endfunction
  endclass

  // ---------------- scoreboard ----------------
  `uvm_analysis_imp_decl(_stim)
  `uvm_analysis_imp_decl(_res)
  class cpu8x_scoreboard extends uvm_scoreboard;
    `uvm_component_utils(cpu8x_scoreboard)
    uvm_analysis_imp_stim #(cpu8x_item, cpu8x_scoreboard)   stim_imp;
    uvm_analysis_imp_res  #(cpu8x_result, cpu8x_scoreboard) res_imp;
    uvm_analysis_port #(cpu8x_model) model_ap;     // what the model executed, for coverage
    cpu8x_model expq[$];
    int unsigned started, checked, failed;
    function new(string name, uvm_component parent);
      super.new(name, parent);
      stim_imp = new("stim_imp", this); res_imp = new("res_imp", this); model_ap = new("model_ap", this);
    endfunction
    virtual function void write_stim(cpu8x_item it);
      cpu8x_model m;
      m = new();
      m.load(it.prog.image);
      m.run();
      started++;
      expq.push_back(m);
      model_ap.write(m);
    endfunction
    virtual function void write_res(cpu8x_result r);
      cpu8x_model m;
      string what;
      if (expq.size() == 0) begin `uvm_error("SB", "a result with no stimulus") return; end
      m = expq.pop_front();
      checked++;
      if (r.timeout || r.outs != m.outs || r.carry != m.carry || r.illegal != m.illegal) begin
        failed++;
        what = "";
        if (m.mul_a.size() > 0)
          what = $sformatf(" (last MUL: %0d x %0d)", m.mul_a[m.mul_a.size()-1], m.mul_b[m.mul_b.size()-1]);
        `uvm_error("SB", $sformatf("program %0d%s: design outs=%p carry=%0b illegal=%0b timeout=%0b, model outs=%p carry=%0b illegal=%0b",
                                   checked, what, r.outs, r.carry, r.illegal, r.timeout, m.outs, m.carry, m.illegal))
      end
    endfunction
    virtual function void report_phase(uvm_phase phase);
      $display("RESULT programs=%0d", checked);
      $display("RESULT mismatches=%0d", failed);
      if (checked > 0 && checked == started && failed == 0) $display("RESULT verdict=PASS");
      else $display("RESULT verdict=FAIL");
    endfunction
  endclass

  // ---------------- environment and tests ----------------
  class cpu8x_env extends uvm_env;
    `uvm_component_utils(cpu8x_env)
    uvm_sequencer #(cpu8x_item) sqr;
    cpu8x_driver drv; cpu8x_monitor mon; cpu8x_scoreboard sb; cpu8x_coverage cov;
    function new(string name, uvm_component parent); super.new(name, parent); endfunction
    virtual function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      sqr = uvm_sequencer#(cpu8x_item)::type_id::create("sqr", this);
      drv = cpu8x_driver::type_id::create("drv", this);
      mon = cpu8x_monitor::type_id::create("mon", this);
      sb  = cpu8x_scoreboard::type_id::create("sb", this);
      cov = cpu8x_coverage::type_id::create("cov", this);
    endfunction
    virtual function void connect_phase(uvm_phase phase);
      super.connect_phase(phase);
      drv.seq_item_port.connect(sqr.seq_item_export);
      drv.stim_ap.connect(sb.stim_imp);
      mon.res_ap.connect(sb.res_imp);
      sb.model_ap.connect(cov.analysis_export);
    endfunction
  endclass

  class cpu8x_rand_test extends uvm_test;          // random programs
    `uvm_component_utils(cpu8x_rand_test)
    cpu8x_env env;
    function new(string name, uvm_component parent); super.new(name, parent); endfunction
    virtual function void build_phase(uvm_phase phase);
      super.build_phase(phase);
      env = cpu8x_env::type_id::create("env", this);
    endfunction
    virtual task run_phase(uvm_phase phase);
      cpu8x_rand_seq seq;
      seq = cpu8x_rand_seq::type_id::create("seq");
      void'($value$plusargs("COUNT=%d", seq.count));
      phase.raise_objection(this);
      seq.start(env.sqr);
      phase.drop_objection(this);
    endtask
  endclass

  class cpu8x_corner_test extends cpu8x_rand_test; // same bench, different sequence
    `uvm_component_utils(cpu8x_corner_test)
    function new(string name, uvm_component parent); super.new(name, parent); endfunction
    virtual task run_phase(uvm_phase phase);
      cpu8x_corner_seq seq;
      seq = cpu8x_corner_seq::type_id::create("seq");
      phase.raise_objection(this);
      seq.start(env.sqr);
      phase.drop_objection(this);
    endtask
  endclass
endpackage
