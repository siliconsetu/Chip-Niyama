"""Anchor deck content for Chip Niyama (first cut, 24 Dec 2026).
Slide kinds: section, concept, code, demo, lab, results, activity.
'results' slides are filled from results/mentor/*.json at build time."""

DAYS = {
"Day 1": dict(theme="Spec, architecture and RTL", sessions=[
  dict(slot="S1 09:00–10:40", title="Opening, the chip flow and the lab kit", lead="Silicon Setu, with BSS and Ignytion IO", slides=[
    ("concept", "Why faculty, why now", ["Chips are designed by teams who learned from teachers", "Three days: one CPU, every step from spec to GDSII", "You leave with a kit you can run in your own lab", "Niyama: the discipline of doing each step properly"]),
    ("concept", "The flow: each hand-off is a file", ["Spec (.md) → architecture (.drawio, PPA table)", "RTL (.v) → testbench, assertions (.v, .sv)", "Netlist (.v) + constraints (.sdc)", "Layout (.def, .odb) → GDSII (.gds)", "Sign-off reports: timing, DRC, LVS"]),
    ("concept", "Five lenses: PPACT", ["Performance: cycles x clock period", "Power: switching activity x capacitance", "Area: cells, flip-flops, die size", "Cost and Time: tools, engineers, shuttles", "Improve one lens, another usually pays"]),
    ("concept", "Our design: CPU8-X", ["CPU8: 8-bit multi-cycle CPU, 10 opcodes, 256-byte memory", "New: MUL A,B → C, carry on overflow", "Your choice: 0 software loop, 1 iterative, 2 single-cycle", "You carry your choice all the way to GDS"]),
    ("demo", "Demo: one clone, one command", ["git clone <repo> ~/Chip-Niyama && cd ~/Chip-Niyama", "./cn setup team05", "./cn check", "./cn lab01"]),
    ("lab", "Lab 1: kit check", dict(time="35 min", steps=["./cn setup teamNN", "./cn lab01", "No internet? Unzip the USB copy: same folders"], done=["Every tool shows a version or 'found'", "fails 0 on Icarus and Verilator", "cycles_fib14 = 548"])),
    ("results", "Lab 1 results: mentor first", "lab01"),
  ]),
  dict(slot="S2 11:00–12:40", title="Specification in depth", lead="Silicon Setu, with BSS", slides=[
    ("concept", "A spec others can build from", ["Functional: what the block does, exactly", "Non-functional: speed, area, power targets", "Interface contract: ports, timing, reset", "Out of scope: what it will not do", "Verification hooks: how we will know it works"]),
    ("concept", "The ISA is a spec", ["Opcode, length, registers read and written", "Flags: when carry is set, when not", "Timing: cycles per instruction is part of the contract", "Undefined behaviour is a bug waiting to happen"]),
    ("concept", "Pictures that are specs", ["Block diagram: draw.io (.drawio is XML, it diffs in git)", "Timing diagram: WaveDrom JSON", "FSM chart: states, transitions, outputs", "Each picture lives next to the RTL"]),
    ("demo", "Demo: draw.io and WaveDrom", ["Open design/cpu8x/spec/cpu8x_blocks.drawio", "Add the MUL unit's inside", "wavedrom.com/editor.html ← spec/mul_timing.json", "Export PNG into the spec"]),
    ("lab", "Lab 2: write the MUL spec", dict(time="50 min", steps=["Edit spec/CPU8X_MUL_Spec.md (7 sections)", "Update the block and timing diagrams", "Swap with another team, review", "./cn lab02"], done=["spec_sections_done 7/7", "wavedrom_json valid", "Reviewer's name in the header"])),
  ]),
  dict(slot="S3 13:30–15:00", title="Architecture trade-offs in depth", lead="Silicon Setu and BSS together", slides=[
    ("concept", "Three ways to multiply", ["Software: loop of ADD, no hardware, many cycles", "Iterative shift-add: one adder, 8 cycles", "Single-cycle: an array of adders, 1 cycle", "Same answer, different PPA"]),
    ("concept", "How to estimate before RTL", ["Cycles: a cycle-accurate model of the ISA", "Area: quick synthesis onto the real library", "Delay: logic depth from the mapper (no wires yet)", "Time per task = cycles x clock period"]),
    ("concept", "Amdahl's law", ["Speed-up = 1 / ((1 − f) + f / s)", "f: fraction of time in multiplies", "s: how much faster MUL is", "A 15x faster MUL helps little if f is small"]),
    ("demo", "Demo: the trade-off flow", ["python3 arch/cycle_model.py", "./cn lab03   → arch/out/ppa_table.csv", "Yosys maps each variant onto sky130_fd_sc_hd"]),
    ("lab", "Lab 3: measure, then choose", dict(time="30 min", steps=["./cn lab03", "python3 arch/cycle_model.py --x 200 --y 3", "./cn choose 0|1|2"], done=["Your PPA table equals the mentor's", "One sentence: why your choice"])),
    ("results", "Lab 3 results: the PPA table", "lab03"),
    ("activity", "Architecture Review Board", ["Each team: 1 minute for its choice", "Board asks: what does the spec need?", "Surprise: at 8 bits the iterative unit is not much smaller", "What changes at 32 bits?"]),
  ]),
  dict(slot="S4 15:20–17:00", title="RTL design in depth", lead="Silicon Setu, with BSS", slides=[
    ("concept", "RTL is hardware", ["Every always block is circuits running in parallel", "Datapath (registers, adders) vs control (FSM)", "Synthesizable subset: no delays, no initial values", "Blocking (=) for logic, non-blocking (<=) for flops"]),
    ("concept", "FSM style in CPU8", ["One state register, one case statement", "Each state: what happens on the next clock", "S_MUL: one partial product per cycle", "Reset puts every register in a known state"]),
    ("code", "Shift-add, one cycle of it", ["psum  = {1'b0, phi} + (plo[0] ? {1'b0, a} : 9'd0);", "pnext = {psum, plo[7:1]};    // add, then shift", "after 8 cycles: C = pnext[7:0]", "carry = |pnext[15:8]"]),
    ("concept", "Lint before you simulate", ["verilator --lint-only -Wall", "Width mismatches, unused signals, latches", "Fix warnings: each one is a question", "Clean lint is the first sign-off"]),
    ("lab", "Lab 4: implement MUL", dict(time="60 min", steps=["Edit the TODOs in design/cpu8x/rtl/cpu8x_core.v", "./cn lab04"], done=["lint_errors 0, fails 0", "cycles_mul_15x17: 38 (m1) or 30 (m2)"])),
    ("results", "Lab 4 results: mentor first", "lab04"),
  ]),
]),
"Day 2": dict(theme="Verification, synthesis and timing, into the back end", sessions=[
  dict(slot="S1 09:00–10:40", title="Verification in depth", lead="Silicon Setu, with BSS", slides=[
    ("concept", "Verification is most of the work", ["A plan before code: what, how, when done", "Self-checking: the bench compares with a model", "Directed tests for corners, random for the rest", "Coverage tells you what you never tried"]),
    ("concept", "Two kinds of coverage", ["Code coverage: lines and branches that ran", "Functional coverage: spec cases you hit", "Bins for MUL: 0, 1, 255x255, overflow, no overflow", "Neither proves the design right"]),
    ("demo", "Demo: coverage with Verilator", ["./cn lab05", "verilator_coverage --annotate", "Find the %000000 lines: why never run?"]),
    ("lab", "Lab 5: random tests and coverage", dict(time="55 min", steps=["tb_cpu8x.v: N_RANDOM = 200", "Fill the five functional bins", "./cn lab05"], done=["fails 0", "func_bins_hit 5/5", "line coverage close to the mentor's"])),
    ("results", "Lab 5 results: mentor first", "lab05"),
  ]),
  dict(slot="S2 11:00–12:40", title="Assertions (SVA, 1 hour), then UVM and Crucible", lead="Silicon Setu, with Ignytion IO", slides=[
    ("concept", "Assertions: the spec, inside the simulation", ["A property is checked on every clock", "Immediate: assert (x) now", "Concurrent: a |-> b, a |=> b, $past(x, n)", "bind adds them without editing the RTL"]),
    ("code", "A5: MUL takes exactly 8 cycles", ["a_mul_latency: assert property (@(posedge clk)", "  disable iff (!rst_n)", "  ($past(state,9) == S_DEC && $past(ir,9) == OP_MUL)", "  |-> state == S_FETCH);"]),
    ("concept", "Why assertions, not more tests", ["Tests check outputs; assertions check behaviour", "They fire at the cycle the bug happens", "They document the spec for the next engineer", "In formal tools they become proofs"]),
    ("demo", "Demo: one assertion fires", ["A1 to A4 in design/cpu8x/sva/cpu8x_sva.sv", "bash mentor/demos/demo_sva_fail.sh", "Read the failure: time, assertion, instance"]),
    ("lab", "Lab 6: catch the suspect", dict(time="30 min", steps=["Write A5 (latency) and A6 (result)", "./cn lab06"], done=["own_design_clean yes", "suspect_caught yes: a_mul_latency", "The suspect passes every test; your assertion still fails it"])),
    ("results", "Lab 6 results: mentor first", "lab06"),
    ("concept", "UVM and Crucible (40 min)", ["UVM: agents, sequences, scoreboard, reuse", "CPU8 UVM bench runs on Verilator 5.052", "Crucible: Ignytion IO's development framework", "Demo only: the CPU8 unit in Crucible"]),
  ]),
  dict(slot="S3 13:30–15:00", title="Synthesis and static timing in depth", lead="BSS and Silicon Setu together", slides=[
    ("concept", "From RTL to gates", ["Elaborate → optimise → map to the library", "sky130_fd_sc_hd: about 400 cells, Liberty timing", "The netlist is the hand-off to layout", "Constraints (.sdc) say what 'fast enough' means"]),
    ("concept", "Setup and hold", ["Setup: data must arrive before the next edge", "Hold: data must not change too soon after it", "Slack = required − arrival; negative fails", "Corners: slow, typical, fast silicon"]),
    ("concept", "Reading a timing report", ["Startpoint, endpoint, path group", "Each cell's delay, then the clock", "Worst negative slack (WNS), total (TNS)", "Fix: logic, cell size, or the clock"]),
    ("demo", "Demo: LibreLane to timing", ["./cn lab07", "runs/<tag>/*sta*/ reports", "Find the worst path in CPU8-X"]),
    ("lab", "Lab 7: how fast is your chip?", dict(time="50 min", steps=["./cn lab07", "./cn lab07 --period=5", "Lower the period until setup fails"], done=["cells and area equal the mentor's", "Your fastest clean clock and its path"])),
    ("results", "Lab 7 results: mentor first", "lab07"),
  ]),
  dict(slot="S4 15:20–17:00", title="Floor plan, placement and clock tree", lead="BSS, with Silicon Setu", slides=[
    ("concept", "Floor plan and power", ["Die and core size from utilisation", "Pins on the edges: pin_order.cfg", "Power grid: rings and straps on metal", "Bad floor plan: congestion forever"]),
    ("concept", "Placement", ["Global: spread cells, minimise wire", "Detailed: legal rows, no overlaps", "Density target vs routability", "Timing-driven: critical cells closer"]),
    ("concept", "Clock tree synthesis", ["One clock, many flip-flops", "Skew: arrival difference between flops", "Latency: source to flop", "Buffers balance the tree"]),
    ("demo", "Demo: the placed design in KLayout", ["./cn lab08", "OpenInKLayout: rows, cells, the clock tree", "Change FP_CORE_UTIL, see the die shrink"]),
    ("lab", "Lab 8: your CPU8-X to CTS", dict(time="55 min", steps=["./cn lab08", "Try FP_CORE_UTIL 60", "Screenshot the placed design"], done=["Skew and utilisation near the mentor's", "Picture of your clock tree"])),
    ("results", "Lab 8 results: mentor first", "lab08"),
  ]),
]),
"Day 3": dict(theme="To GDSII, then capstone talks", sessions=[
  dict(slot="S1 09:00–10:40", title="Routing and sign-off", lead="BSS, with Silicon Setu", slides=[
    ("concept", "Routing", ["Global: which channels each net uses", "Detailed: exact tracks and vias", "Antenna: long wires charge gates during etch", "DRC errors after routing: fix, don't ignore"]),
    ("concept", "Sign-off checks", ["DRC: the layout follows the foundry's rules", "LVS: the layout is the netlist", "Extraction: real wire R and C (SPEF)", "Sign-off STA with the extracted wires"]),
    ("concept", "IR drop and ECO", ["Current through the grid drops the voltage", "Slower cells where the grid is weak", "ECO: small fixes without redoing the flow"]),
    ("lab", "Lab 9: clean GDS", dict(time="65 min", steps=["./cn lab09", "Fix any DRC or LVS error", "bash pd/capture_stages.sh <tag>"], done=["DRC 0 (route, Magic, KLayout)", "LVS 0", "Setup and hold WNS ≥ 0"])),
    ("results", "Lab 9 results: mentor first", "lab09"),
  ]),
  dict(slot="S2 11:00–12:40", title="Capstone: tape out and prepare", lead="Silicon Setu and BSS together", slides=[
    ("concept", "From GDS to silicon", ["Shuttles: many designs share one wafer run", "SKY130 open PDK: real tapeouts by students", "What a production PDK adds: corners, DFM, fill", "Demo by a mentor: an industrial flow (NDA)"]),
    ("lab", "Capstone build", dict(time="55 min", steps=["./cn capstone --period=<your best>", "./cn pack", "Capstone slides from the template"], done=["Clean GDS, timing met", "PPA row in the results deck"])),
    ("activity", "Your 10-minute talk", ["1. Spec: what you promised", "2. Choice: why this multiplier", "3. PPA: cycles, area, clock, power", "4. Layout: one picture", "5. How I will teach this"]),
  ]),
  dict(slot="S3 and S4", title="Capstone presentations and close", lead="Jury: Silicon Setu, BSS, Ignytion IO", slides=[
    ("activity", "Capstone rules", ["12 teams, 10 minutes + 2 for questions", "Jury scores: spec, decision, results, clarity", "Leaderboard: architecture choice vs silicon result", "Six teams before tea, six after"]),
    ("results", "Capstone leaderboard", "capstone"),
    ("concept", "Taking it back to campus", ["The repo runs on any Ubuntu lab server", "Labs map to UG VLSI and PG electives", "Commercial flow (Phase B) uses the same labs", "Mentors stay reachable after the bootcamp"]),
  ]),
]),
}
