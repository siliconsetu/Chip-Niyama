"""Anchor deck content v2 for Chip Niyama (26 Dec 2026).

Each session is a list of timed segments; each segment holds slides. Every slide has presenter
notes. Commands and paths match the repo as cloned to ~/Chip-Niyama (open-source flow by
default; the same commands run the Cadence flow after ./cn flow cadence).

Slide kinds:
  C  concept bullets         K  code block            D  live demo (terminal lines)
  LB lab brief (2-3 min)     LS lab steps             R  mentor results table (from results/mentor)
  A  activity                I  picture with bullets
"""


def C(t, b, n): return dict(k="C", t=t, b=b, n=n)
def K(t, b, n): return dict(k="K", t=t, b=b, n=n)
def D(t, b, n): return dict(k="D", t=t, b=b, n=n)
def A(t, b, n): return dict(k="A", t=t, b=b, n=n)
def R(t, lab, n): return dict(k="R", t=t, b=lab, n=n)
def I(t, img, b, n): return dict(k="I", t=t, b=b, img=img, n=n)
def LS(t, steps, n, cadence=None): return dict(k="LS", t=t, b=steps, cad=cadence, n=n)
def LB(t, goal, files, you, done, time, n): return dict(k="LB", t=t, goal=goal, files=files, you=you, done=done, time=time, n=n)


CAD_SAME = "Cadence flow: run ./cn flow cadence once; the lab commands stay the same."

DAYS = {}

# ============================================================================ DAY 1
DAYS["Day 1"] = dict(theme="Spec, architecture and RTL", sessions=[

dict(slot="S1 09:00–10:40", title="Opening, the chip flow and the lab kit", lead="Silicon Setu, with BSS and Ignytion IO", segments=[
 ("09:00", "09:05", "Welcome", [
  A("How the three days run", [
     "4 sessions a day: 09:00, 11:00, 13:30, 15:20",
     "Each session: concept, demo, lab, results",
     "Results: mentor's run first, then every team",
     "Teams of two; one design all the way to GDS",
     "Day 3 afternoon: your 10-minute capstone talk"],
    "Welcome everyone. Introduce the three partners and the mentors in one line each. "
    "Explain the rhythm: every session has the same shape, so participants always know where they are. "
    "Point out the results session at the end of every lab: the mentor's reference run is shown first, "
    "then each team's numbers appear in the same columns, so differences jump out. "
    "Logistics: logins, the lab machines, breaks at 10:40, 12:40 lunch, 15:00 tea, clinic 17:00 to 17:30."),
 ]),
 ("09:05", "09:40", "Concept", [
  C("Why faculty, why now", [
     "Chips are designed by teams; teams are taught by teachers",
     "Industry needs engineers who have run the whole flow",
     "Three days: one CPU, every step from spec to GDSII",
     "You leave with a kit that runs in your own lab"],
    "Set the purpose. The goal is not to make participants experts in every tool, but to let them run "
    "every step once on a real design, so they can teach it with confidence. Mention that the same kit, "
    "labs and results format will work in their own college lab, with open-source tools or with Cadence. "
    "Niyama: the discipline of doing each step properly, and knowing what each step hands to the next."),
  C("From transistors to a chip", [
     "Transistor → standard cell (NAND, flip-flop, buffer)",
     "Cells → blocks (ALU, register file, FSM)",
     "Blocks → a chip, with I/O, power and clock",
     "We design at RTL; tools build the cells into layout"],
    "Build the mental ladder. A standard cell is a small pre-designed layout with a known function, "
    "timing and power, delivered by the foundry or library vendor. Our RTL never draws a transistor; "
    "synthesis picks cells, and place-and-route arranges and wires them. Ask: who has seen a cell library "
    "data sheet? It will appear in Lab 3 and Lab 7."),
  C("The flow: each hand-off is a file", [
     "Spec (.md) → architecture (.drawio, PPA table)",
     "RTL (.v) → testbench and assertions (.v, .sv)",
     "Netlist (.v) + constraints (.sdc)",
     "Layout (.def, .odb) → GDSII (.gds)",
     "Sign-off reports: timing, DRC, LVS"],
    "This is the single most important slide of the morning. Every arrow is a file someone else depends on. "
    "When a student asks what verification or STA is, answer with: which file does it read and which file does "
    "it produce. In the repo these files sit in design/cpu8x (spec, rtl, tb, sva) and pd/work/<id>/runs/<tag> "
    "(netlist, def, gds, reports). Labs 1 to 9 walk this chain once."),
  C("Who does what in a chip team", [
     "Architect: spec, trade-offs, PPA targets",
     "RTL designer: the Verilog, lint clean",
     "Verification: testbench, coverage, assertions",
     "Physical design: floor plan to routed layout",
     "Sign-off: timing, DRC, LVS, power"],
    "Map the roles onto the three days: Day 1 is architect and RTL designer, Day 2 morning is verification, "
    "Day 2 afternoon and Day 3 are physical design and sign-off. In industry verification is often the largest "
    "team. Ask participants which roles their students usually picture when they think of VLSI."),
  C("Five lenses: PPACT", [
     "Performance: cycles × clock period",
     "Power: activity × capacitance × V² × f",
     "Area: cells, flip-flops, die size",
     "Cost and Time: tools, engineers, shuttles, schedule",
     "Improve one lens, another usually pays"],
    "Every decision in the next three days is judged on these lenses. Performance is not just clock speed: "
    "a fast clock with many cycles can lose to a slower clock with few. Dynamic power is roughly alpha C V squared f. "
    "Area drives cost. Keep this slide in mind for the Architecture Review Board this afternoon."),
  C("What a PDK gives you", [
     "Device models (SPICE) and design rules",
     "Standard cells: Liberty timing, LEF shapes, GDS",
     "Rule decks: DRC and LVS",
     "Extraction data: wire R and C",
     "SKY130: all of this is open (open_pdks)"],
    "A process design kit is the contract between the designer and the foundry. Liberty (.lib) files give each "
    "cell's delay and power, LEF gives its outline and pins for placement, GDS gives the real shapes. "
    "SKY130 from SkyWater is fully open, which is why every participant can take a design to GDS without an NDA. "
    "With Cadence tools, the same library is used; some Cadence-format files come from a SKY130 Cadence kit."),
  C("SKY130 in numbers", [
     "130 nm CMOS, 1.8 V core",
     "Local interconnect (li1) + 5 metal layers",
     "sky130_fd_sc_hd: high-density cells, 2.72 µm rows",
     "Corners: ss 100°C 1.60 V, tt 25°C 1.80 V, ff −40°C 1.95 V"],
    "These numbers come back in Labs 7 to 9. The three corners are what LibreLane reports: setup slack is worst "
    "at the slow corner (ss, hot, low voltage) and hold slack is worst at the fast corner (ff, cold, high voltage). "
    "Row height 2.72 µm is why the placement pictures show horizontal stripes."),
  C("Our design: CPU8-X", [
     "CPU8: 8-bit multi-cycle CPU from Chip Yathirai",
     "Registers A, B, C, D; one 256-byte memory",
     "New instruction: MUL A,B → C, carry on overflow",
     "Your choice: 0 software, 1 iterative, 2 single-cycle",
     "You carry your choice all the way to GDS"],
    "CPU8 is small enough to understand in one sitting and big enough to show real trade-offs. "
    "The only change we make is a multiply instruction. Each team picks one of three architectures in Lab 3 "
    "and keeps it through RTL, verification and layout, so by Day 3 the room holds a real comparison of "
    "architecture choice against silicon result. MUL_IMPL is the switch in the RTL and in every ./cn command."),
  K("The CPU8-X instruction set", [
     "0x00  LOAD (a) -> A      0x05  ADD A,B -> C",
     "0x01  LOAD (a) -> B      0x06  DEC D",
     "0x02  LOAD (a) -> D      0x07  JMPDNZ a",
     "0x03  LOAD A -> (a)      0x08  OUT (a)",
     "0x04  LOAD C -> (a)      0x09  HALT",
     "0x0A  MUL A,B -> C   (new: low byte, carry if > 255)"],
    "Walk through two or three opcodes. LOAD and JMPDNZ are two bytes (opcode then address), ADD, DEC, HALT and MUL "
    "are one byte. Every instruction passes through the same states: fetch, capture opcode, decode, then operand "
    "and memory states as needed. Any other opcode is illegal and halts the CPU with illegal = 1. "
    "This table is the top of design/cpu8x/rtl/cpu8x_core.v."),
 ]),
 ("09:40", "10:05", "Demo", [
  D("Demo: one clone, everything inside", [
     "git clone <repo> ~/Chip-Niyama   (or unzip the USB copy)",
     "cd ~/Chip-Niyama && ls",
     "design/  labs/  arch/  pd/  decks/  results/  cn",
     "cat labs/lab01_kit/README.md"],
    "Show that one clone, or one unzip from USB on a machine without internet, brings every lab, script and deck. "
    "Open the folder tree slowly. design/cpu8x holds spec, rtl, tb, sva and prog. labs/ has one README per lab with "
    "steps and done-when. pd/ holds the layout configs and constraints. results/ is where every lab writes its numbers."),
  D("Demo: ./cn runs every lab", [
     "./cn setup team05        # once: your team id",
     "./cn check               # tools, versions, PDK",
     "./cn lab01 ... ./cn lab09",
     "./cn choose 1            # your multiplier",
     "./cn show  ·  ./cn pack"],
    "./cn is the only command participants need to remember. Each lab command runs the tools, prints what matters "
    "and records the numbers. ./cn show prints what you have recorded; ./cn pack zips your results for the mentor. "
    "Mention ./cn flow cadence: the same commands then use Xcelium, Genus, Innovus and friends."),
  K("Every lab writes the same kind of file", [
     "results/team05/lab04_m1.json",
     "{ \"lab\": \"lab04\", \"id\": \"team05\", \"mul_impl\": 1,",
     "  \"values\": { \"lint_errors\": 0, \"tests\": 28,",
     "              \"fails\": 0, \"cycles_mul_15x17\": 38 } }",
     "Mentor's reference: results/mentor/ (same format)"],
    "This is what makes the results sessions work. Every team's file has the same keys as the mentor's, "
    "so ./cn results can lay them side by side. Values that must match (tests, fails, cycles, DRC, LVS) turn red "
    "when they differ; physical numbers like area show the percentage difference from the mentor."),
  D("Demo: Lab 1 live on the projector", [
     "./cn setup mentor",
     "./cn lab01",
     "→ tool versions, then 28 tests on Icarus and Verilator",
     "→ Recorded results/mentor/lab01.json"],
    "Run Lab 1 live so the room sees exactly what success looks like before they start. Point at the tool versions, "
    "the two simulators, fails 0 and cycles_fib14 548. Then run ./cn show. If the projector login is on the server, "
    "this also proves the server is healthy before 24 people log in."),
 ]),
 ("10:05", "10:40", "Lab 1", [
  LB("Lab 1 brief: kit check",
     "Prove your login is ready: tools found, PDK found, the CPU8 regression passing on two simulators.",
     ["labs/lab01_kit/README.md", "design/cpu8x/tb/tb_cpu8x.v", "design/cpu8x/prog/fibonacci.hex"],
     ["Set your team id once", "Run the kit check and the regression", "Read the RESULT lines", "Open the testbench: how does it check itself?"],
     ["Every tool shows a version, present or found", "fails 0 on Icarus and Verilator", "cycles_fib14 = 548"],
     "35 min",
     "Two to three minutes. Read the goal aloud. Lab 1 is deliberately easy: its job is to catch broken logins, "
     "missing tools and PDK paths on Day 1 morning, not on Day 2 afternoon. Ask each team to put up a hand when "
     "fails is 0. Mentors walk the room; anything other than a version or found in the tool list goes to the lab admin."),
  LS("Lab 1 steps", [
     "cd ~/Chip-Niyama",
     "./cn setup team05            # your team number",
     "./cn lab01",
     "./cn show lab01",
     "less design/cpu8x/tb/tb_cpu8x.v"],
    "Both people in a team use the same team id. If ./cn says a tool is missing, check the setup line in ~/.bashrc. "
    "Early finishers: read the testbench and find where it compares the CPU's output with the expected value.",
    CAD_SAME),
  R("Lab 1 results: mentor first", "lab01",
    "Last five minutes. Show the mentor row, then run ./cn results on the collected zips if teams have packed, or ask "
    "for a show of hands. Any team with fails not 0 at this point has an environment problem: fix it at the break."),
 ]),
]),

dict(slot="S2 11:00–12:40", title="Specification in depth", lead="Silicon Setu, with BSS", segments=[
 ("11:00", "11:35", "Concept", [
  C("A spec others can build from", [
     "Functional: what the block does, exactly",
     "Non-functional: speed, area, power targets",
     "Interface contract: ports, timing, reset",
     "Out of scope: what it will not do",
     "Verification hooks: how we will know it works"],
    "A specification is written for three readers at once: the designer, the verifier and the physical designer. "
    "If any of them has to ask the author a question, the spec is incomplete. Stress out of scope: saying what the "
    "block does not do prevents weeks of argument later."),
  C("Requirements that can be tested", [
     "Bad: \"MUL should be fast\"",
     "Good: \"MUL completes in 8 extra cycles\"",
     "Bad: \"handle overflow\"",
     "Good: \"carry = 1 when A×B > 255, else 0\"",
     "Every requirement gets an ID and a check"],
    "This is the habit to pass on to students. A requirement that cannot be checked by a test or an assertion is a wish. "
    "Each sentence in section 3 to 5 of the MUL spec should map to a line in Lab 5's testbench or Lab 6's assertions."),
  C("The ISA is a spec", [
     "Opcode, length, registers read and written",
     "Flags: when carry is set, when it is cleared",
     "Timing: cycles per instruction is part of the contract",
     "Undefined behaviour is a bug waiting to happen"],
    "Point out that programmers depend on the ISA, so changing cycle counts or flag behaviour breaks software. "
    "For MUL: does it change carry when the product fits? (Yes: it clears it.) Does MUL_IMPL 0 trap as illegal? (Yes.)"),
  C("Interface and reset contract", [
     "Ports, widths, directions, active level",
     "Synchronous memory: data one cycle after address",
     "rst_n: asynchronous assert, every register known",
     "Handshakes: out_valid is a one-cycle pulse"],
    "These are the facts the verifier turns into assertions in Lab 6 (A1 to A4 check exactly this kind of thing). "
    "The one-cycle memory latency is why CPU8 has separate S_MRD and S_MDAT states."),
  C("Pictures that are specs", [
     "Block diagram: draw.io (.drawio is XML, it diffs in git)",
     "Timing diagram: WaveDrom JSON",
     "FSM chart: states, transitions, outputs",
     "Each picture lives next to the RTL"],
    "Pictures in a spec must be source files, not screenshots, so they can be reviewed and versioned like code. "
    "draw.io stores XML; WaveDrom is JSON you can edit in a text editor. Both live in design/cpu8x/spec/."),
  K("The CPU8-X state machine", [
     "S_FETCH → S_IR → S_DEC",
     "S_DEC → S_OPND → S_MRD → S_MDAT     (loads)",
     "S_DEC → S_OPND → S_MWR              (stores)",
     "S_DEC → S_MUL (8 cycles) → S_FETCH  (MUL_IMPL 1)",
     "S_DEC → S_HALT                      (HALT, illegal)"],
    "Draw this on the board as you talk. The iterative multiplier adds one state, S_MUL, which repeats 8 times. "
    "The single-cycle multiplier adds no state: the product is ready in S_DEC. That single difference explains the "
    "cycle counts in Lab 3 and the latency assertion in Lab 6."),
  C("The MUL spec template: 7 sections", [
     "1 Purpose    2 Encoding    3 Behaviour",
     "4 Flags      5 Timing      6 Interface and reset",
     "7 Verification hooks",
     "File: design/cpu8x/spec/CPU8X_MUL_Spec.md"],
    "Open the template and show the TODO under each heading. Section 7 is the bridge to Day 2: each hook becomes a "
    "test or an assertion. Teams will swap specs for review, so it must stand on its own."),
 ]),
 ("11:35", "11:50", "Demo", [
  D("Demo: draw.io and WaveDrom", [
     "draw.io: open design/cpu8x/spec/cpu8x_blocks.drawio",
     "Add the MUL unit and its wires to C and carry",
     "wavedrom.com/editor.html ← paste spec/mul_timing.json",
     "Change one signal, export PNG into the spec"],
    "Use the draw.io desktop app on a laptop (works offline). Show that the drawing is just XML by opening it in a "
    "text editor. In WaveDrom, show how a clock and a data bus are described and how the picture updates as you type. "
    "Remind teams to save the JSON back into the repo, not only the PNG."),
 ]),
 ("11:50", "12:40", "Lab 2", [
  LB("Lab 2 brief: write the MUL spec",
     "Write the MUL specification your designer, verifier and layout engineer will all work from.",
     ["design/cpu8x/spec/CPU8X_MUL_Spec.md", "design/cpu8x/spec/cpu8x_blocks.drawio", "design/cpu8x/spec/mul_timing.json"],
     ["Fill all 7 sections for your multiplier", "Update the block and timing diagrams", "Swap with a neighbour team and review", "Record it with ./cn lab02"],
     ["spec_sections_done 7/7", "wavedrom_json valid", "Reviewer's name in the header"],
     "50 min",
     "Teams have not chosen a multiplier yet: tell them to write for the iterative version (MUL_IMPL 1) and note what "
     "changes for the others. Give 30 minutes for writing, 15 for the swap review, 5 for the results. Reviewers should "
     "look for untestable words: fast, small, handle, should."),
  LS("Lab 2 steps", [
     "cd ~/Chip-Niyama",
     "nano design/cpu8x/spec/CPU8X_MUL_Spec.md",
     "draw.io: design/cpu8x/spec/cpu8x_blocks.drawio",
     "wavedrom.com/editor.html: spec/mul_timing.json",
     "./cn lab02"],
    "If the server only has a terminal editor, nano is enough for Markdown; laptops can edit the diagrams and copy them "
    "back with MobaXterm's file panel. ./cn lab02 counts filled sections and checks the WaveDrom JSON parses.",
    "No Cadence tools in this lab."),
  R("Lab 2 results: mentor first", "lab02",
    "The mentor's spec is complete by definition; show the model answer in mentor/spec only after teams have recorded theirs."),
 ]),
]),

dict(slot="S3 13:30–15:00", title="Architecture trade-offs in depth", lead="Silicon Setu and BSS together", segments=[
 ("13:30", "14:00", "Concept", [
  C("Three ways to multiply", [
     "0 Software: a loop of ADD and DEC, no hardware",
     "1 Iterative shift-add: one adder, 8 cycles",
     "2 Single-cycle: an array of adders, 1 cycle",
     "Same answer, very different PPA"],
    "Write 15 × 17 on the board and do it by shift-and-add in binary, one partial product per row. "
    "The iterative unit does one row per clock; the single-cycle unit builds all rows in logic at once; "
    "software adds A to itself B times. All three give 255 with carry 0."),
  C("Shift-add, one row per clock", [
     "Partial product: A if the multiplier bit is 1, else 0",
     "Add it to the running high byte",
     "Shift the 16-bit product right by one",
     "After 8 cycles: low byte → C, carry = high byte ≠ 0"],
    "This is the algorithm in the reference RTL. Only one 8-bit adder plus a 16-bit shift register is needed, "
    "which is why it looks small on paper. The surprise in Lab 3 is that the extra flip-flops and counter eat most "
    "of the saving at 8 bits."),
  C("How to estimate before RTL", [
     "Cycles: a cycle-accurate model of the ISA",
     "Area: quick synthesis onto the real library",
     "Delay: logic depth from the mapper (no wires yet)",
     "Time per task = cycles × clock period"],
    "Early estimates must be cheap. arch/cycle_model.py is a Python instruction-set simulator that gives the same "
    "cycle counts as the RTL. Yosys with ABC maps each variant onto sky130_fd_sc_hd and reports area and logic delay. "
    "Wires are missing, so delay is optimistic: Lab 7 will show by how much."),
  C("Amdahl's law", [
     "Speed-up = 1 / ((1 − f) + f / s)",
     "f: fraction of time spent in multiplies",
     "s: how much faster MUL becomes",
     "A 15× faster MUL helps little if f is small"],
    "Work an example: if multiplies are 20 percent of run time and MUL is 15 times faster, speed-up is "
    "1 / (0.8 + 0.2/15) = 1.23. Good architects ask what the workload is before choosing hardware. "
    "This is the argument the review board should hear."),
  C("Area is not just the adder", [
     "Flip-flops cost more than gates",
     "Iterative: +16-bit product register, +counter, +state",
     "Single-cycle: more gates, no new flip-flops",
     "At 8 bits the two are close; at 32 bits they are not"],
    "Prepare them for the Lab 3 result: iterative 4706 µm² against single-cycle 5384 µm², while software is 3533. "
    "The iterative design adds 20 flip-flops. At 32 bits the array multiplier grows with the square of the width and "
    "the iterative one grows linearly, so the answer flips."),
 ]),
 ("14:00", "14:15", "Demo", [
  D("Demo: the trade-off flow", [
     "python3 arch/cycle_model.py",
     "./cn lab03",
     "→ arch/out/ppa_table.csv",
     "Yosys maps each variant onto sky130_fd_sc_hd"],
    "Run it live. Show the cycle model printing cycles for 15 × 17 and Fibonacci, then ./cn lab03 producing area, "
    "flip-flops and logic delay for all three variants. Open ppa_table.csv. Point at the ns per multiply column: "
    "cycles times the delay is the honest comparison."),
 ]),
 ("14:15", "14:45", "Lab 3", [
  LB("Lab 3 brief: measure, then choose",
     "Measure cycles, area and delay for all three multipliers, then choose one for your team.",
     ["arch/cycle_model.py", "arch/out/ppa_table.csv", "labs/lab03_arch/README.md"],
     ["Run the sweep", "Try other operands in the cycle model", "Decide, and write one sentence why", "Record your choice: ./cn choose"],
     ["Your table equals the mentor's", "./cn choose done", "One sentence: why this multiplier"],
     "30 min",
     "Encourage disagreement: aim for a mix of choices across the 12 teams, so Day 3 has a real comparison. "
     "Teams choosing 0 will have little RTL to write in Lab 4: give them the stretch task of beating 475 cycles in software."),
  LS("Lab 3 steps", [
     "cd ~/Chip-Niyama",
     "./cn lab03",
     "python3 arch/cycle_model.py --x 200 --y 3",
     "./cn choose 0|1|2",
     "./cn show lab03"],
    "The table must match the mentor's exactly: same tools, same netlists. The choice is stored in .cn/ and every "
    "later lab uses it unless the command names another, e.g. ./cn lab04 1.",
    "Cadence flow: Lab 3 uses Yosys and Python in both flows."),
  R("Lab 3 results: the PPA table", "lab03",
    "Read the table row by row. Ask: which is fastest per multiply, which is smallest, which has the shortest logic path? "
    "Then hand over to the review board."),
 ]),
 ("14:45", "15:00", "Review board", [
  A("Architecture Review Board", [
     "Each team: one minute for its choice",
     "Board asks: what does the spec need?",
     "Surprise: at 8 bits iterative is not much smaller",
     "What changes at 32 bits?"],
    "Mentors from Silicon Setu and BSS sit as the board. Keep strictly to one minute per team; with 12 teams this is "
    "the whole slot. Reward reasoning, not the choice itself. Write each team's choice on the whiteboard: the Day 3 "
    "leaderboard will compare it with their silicon."),
 ]),
]),

dict(slot="S4 15:20–17:00", title="RTL design in depth", lead="Silicon Setu, with BSS", segments=[
 ("15:20", "15:50", "Concept", [
  C("RTL is hardware", [
     "Every always block is a circuit running in parallel",
     "Datapath (registers, adders) and control (FSM)",
     "Synthesizable subset: no delays, no initial values",
     "Blocking (=) for logic, non-blocking (<=) for flops"],
    "The most common student mistake is to read Verilog like C, top to bottom. Draw two always blocks and show they "
    "run at the same time. Initial values and # delays are ignored by synthesis; reset is the only way to start known."),
  C("Datapath and control", [
     "Datapath: A, B, C, D, PC, IR, AR and the adder",
     "Control: the state register and its case statement",
     "Control decides what the datapath loads each cycle",
     "MUL adds datapath (product, counter) and control (S_MUL)"],
    "Show where each lives in cpu8x_core.v. A clean split makes the RTL easy to review and easy to verify: the "
    "assertions in Lab 6 watch the control state, the testbench watches the datapath results."),
  C("FSM style in CPU8", [
     "One state register, one case statement",
     "Each state says what happens on the next clock",
     "S_MUL: one partial product per cycle",
     "Reset puts every register in a known state"],
    "CPU8 uses a single clocked always block with a case on state. That style is easy to read and synthesizes well. "
    "Mention the alternative two-process style (next-state logic separate) and why we did not use it here: more lines, "
    "same hardware."),
  K("Shift-add, one cycle of it", [
     "psum  = {1'b0, phi} + (plo[0] ? {1'b0, a} : 9'd0);",
     "pnext = {psum, plo[7:1]};      // add, then shift",
     "after 8 cycles:  c     <= pnext[7:0];",
     "                 carry <= |pnext[15:8];"],
    "phi and plo are the high and low bytes of the 16-bit product register; plo starts as the multiplier B. "
    "Each cycle adds A when the lowest bit is 1, then shifts everything right. After 8 shifts plo holds the low "
    "byte of the product and phi the high byte. This is the core of the Lab 4 TODO for MUL_IMPL 1."),
  C("Reset and the start of time", [
     "rst_n low: every register gets a known value",
     "Asynchronous assert, synchronous release",
     "Forgotten reset = X in simulation, random on silicon",
     "Your MUL registers need a reset line too"],
    "The Lab 4 TODO at line 89 asks for exactly this. Mention that some datapath registers can skip reset to save "
    "area, but only when the control guarantees they are written before being read. For teaching, reset everything."),
  C("Lint before you simulate", [
     "verilator --lint-only -Wall",
     "Width mismatches, unused signals, latches",
     "Each warning is a question about intent",
     "Clean lint is the first sign-off"],
    "./cn lab04 runs lint first and records warnings and errors. Errors must be zero. Warnings should be read and "
    "either fixed or explained. In the Cadence flow the same step runs Xcelium HAL."),
  C("CDC and metastability: a first look", [
     "One clock in CPU8: no crossings",
     "Real chips: many clocks, data must cross safely",
     "Two-flop synchroniser for single bits",
     "FIFOs or handshakes for buses"],
    "Out of scope for the labs but in the syllabus of most VLSI courses. Two minutes: why a flip-flop sampling an "
    "asynchronous signal can go metastable, and the standard fixes."),
 ]),
 ("15:50", "16:00", "Demo", [
  D("Demo: a lint warning finds a bug", [
     "Change c <= pnext[7:0] to c <= pnext[8:0]",
     "verilator --lint-only -Wall -DMUL_IMPL=1 \\",
     "  --top-module cpu8x_top design/cpu8x/rtl/*.v",
     "→ %Warning-WIDTH ... read it, fix it"],
    "Use a scratch copy of the reference core so you do not break your own. The point: the simulator may still pass, "
    "but lint tells you the code does not say what you meant. Then show ./cn lab04 printing lint_warnings and lint_errors."),
 ]),
 ("16:00", "17:00", "Lab 4", [
  LB("Lab 4 brief: implement MUL",
     "Write the RTL for your multiplier, lint clean, and pass the CPU8-X tests.",
     ["design/cpu8x/rtl/cpu8x_core.v (5 TODOs)", "design/cpu8x/prog/mul_hw.hex", "labs/lab04_rtl/README.md"],
     ["Declare your registers", "Reset them", "Start MUL in S_DEC", "MUL_IMPL 1: add and shift in S_MUL", "Run lint and the tests"],
     ["lint_errors 0, fails 0", "cycles_mul_15x17: 38 (m1) or 30 (m2)", "MUL_IMPL 0: 475, or better in software"],
     "60 min",
     "This is the longest lab of Day 1. Remind teams the TODOs are numbered in the file. The single-cycle version is a "
     "few lines; the iterative one needs a counter and the S_MUL state. If a team is stuck after 30 minutes, show them "
     "the shift-add slide again rather than the answer. Clinic 17:00 to 17:30 is for anyone not yet at fails 0."),
  LS("Lab 4 steps", [
     "cd ~/Chip-Niyama",
     "nano design/cpu8x/rtl/cpu8x_core.v      # the TODOs",
     "./cn lab04",
     "./cn show lab04",
     "./cn lab04 2     # try another variant"],
    "./cn lab04 lints, then simulates with the multiplier chosen in Lab 3. The test program multiplies 12 directed "
    "operand pairs, then runs Fibonacci. cycles_mul_15x17 must equal the mentor's for your choice.",
    "Cadence flow: ./cn flow cadence, same commands (HAL, Xcelium)."),
  R("Lab 4 results: mentor first", "lab04",
    "Look at the cycles column: 475, 38, 30. That is the whole architecture story in three numbers. "
    "Any team with a different cycle count has a control bug: the Lab 6 assertion will catch exactly that tomorrow."),
  A("Day 1 wrap-up", [
     "Spec written, architecture chosen, RTL passing",
     "Tomorrow: prove it (verification, assertions)",
     "Then make it real: synthesis, timing, placement",
     "Clinic now until 17:30"],
    "Ask each team to say their multiplier and their Lab 4 status in five words. Remind them to ./cn pack at the end of "
    "every day so the mentor has their results even if a login breaks overnight."),
 ]),
]),
])

# ============================================================================ DAY 2
DAYS["Day 2"] = dict(theme="Verification, synthesis and timing, into the back end", sessions=[

dict(slot="S1 09:00–10:40", title="Verification in depth", lead="Silicon Setu, with BSS", segments=[
 ("09:00", "09:35", "Concept", [
  C("Verification is most of the work", [
     "A plan before code: what, how, when done",
     "Self-checking: the bench compares with a model",
     "Directed tests for corners, random for the rest",
     "Coverage tells you what you never tried"],
    "In industry, verification engineers often outnumber designers. Yesterday's 28 tests passed, but they are only "
    "12 multiplies. Today we ask: how do we know we tested enough? The answer is a plan, a model and coverage."),
  C("The verification plan", [
     "List every feature from the spec",
     "For each: stimulus, check, coverage point",
     "Sign-off criteria: tests pass, coverage met",
     "Section 7 of your spec is the start of the plan"],
    "Connect back to Lab 2. A plan turns the spec's requirements into rows: requirement ID, how it is stimulated, "
    "how it is checked, which coverage bin proves it was exercised. Without a plan, coverage numbers have no meaning."),
  C("A self-checking testbench", [
     "Drive: load a program and operands",
     "Predict: a reference model (a × b in the bench)",
     "Compare: CPU result against the model",
     "Report: RESULT lines, fails count"],
    "Open design/cpu8x/tb/tb_cpu8x.v and show the three parts. The model here is simply a*b computed in the testbench. "
    "In bigger designs the model is a C or Python reference, or the instruction-set simulator from Lab 3."),
  C("Directed and random tests", [
     "Directed: the corners you can name (0, 1, 255×255)",
     "Random: many cases you would not think of",
     "Seeded: a failing random test can be replayed",
     "Constrained random: legal stimulus only"],
    "Lab 5 adds 200 random multiplies. Explain $urandom with a seed so failures are reproducible. In UVM this becomes "
    "constrained-random sequences, which we will see in the Crucible demo."),
  C("Two kinds of coverage", [
     "Code coverage: lines and branches that ran",
     "Functional coverage: spec cases you hit",
     "Bins for MUL: 0, 1, 255×255, overflow, no overflow",
     "Neither proves the design is right"],
    "Code coverage is automatic but blind: a line can run and still compute the wrong answer. Functional coverage "
    "is written by hand from the spec and says which interesting cases were exercised. You need both."),
  C("Reading line coverage", [
     "verilator_coverage writes an annotated copy",
     "%000000 in front of a line: it never ran",
     "Ask why: dead code, missing test, or other variant",
     "Here: the other multiplier's code never runs"],
    "This explains why line coverage is 65 to 80 percent and never 100: the file holds all three variants, and only "
    "one is compiled in each run. That is a useful discussion point for students: coverage must be read, not just maximised."),
 ]),
 ("09:35", "10:30", "Lab 5", [
  D("Demo: coverage in two commands", [
     "./cn lab05",
     "less design/cpu8x/coverage_annotated/cpu8x_core.v",
     "/%000000      # search for lines that never ran"],
    "Five minutes, at the start of the lab segment. Show the annotated file and one line that never ran. "
    "In the Cadence flow the same command collects Xcelium coverage and the report opens in IMC."),
  LB("Lab 5 brief: random tests and coverage",
     "Grow the testbench to 200 random multiplies and five functional bins, then read the coverage.",
     ["design/cpu8x/tb/tb_cpu8x.v (N_RANDOM, bins TODO)", "design/cpu8x/coverage_annotated/", "labs/lab05_verif/README.md"],
     ["Set N_RANDOM = 200", "Fill the five functional bins", "Run with coverage", "Explain every line that never ran"],
     ["fails 0, mul_tests 212", "func_bins_hit 5/5", "line coverage close to the mentor's"],
     "55 min",
     "Two to three minutes. The bins are: product 0, operand 1, 255 × 255, overflow, no overflow. A bin is set to 1 when "
     "the bench sees that case. If a team's random tests never hit 255 × 255, that is the point: directed tests still matter."),
  LS("Lab 5 steps", [
     "cd ~/Chip-Niyama",
     "nano design/cpu8x/tb/tb_cpu8x.v    # N_RANDOM, bins",
     "./cn lab05",
     "less design/cpu8x/coverage_annotated/cpu8x_core.v",
     "./cn show lab05"],
    "Coverage numbers depend on the multiplier: about 65 percent for MUL_IMPL 0 and 80 percent for 1. "
    "A team far below the mentor has untested logic in its own RTL: ask them which lines.",
    "Cadence flow: ./cn flow cadence, same commands (Xcelium, IMC)."),
  R("Lab 5 results: mentor first", "lab05",
    "Compare func_bins_hit first: it must be 5/5. Then line coverage: within a few percent of the mentor is fine."),
 ]),
 ("10:30", "10:40", "Quiz", [
  A("Quiz 1: five questions, five minutes", [
     "1 What does a self-checking bench compare?",
     "2 Why seed random tests?",
     "3 Code vs functional coverage: one line each",
     "4 Why can't line coverage reach 100% here?",
     "5 Which bin did random tests miss most?"],
    "Answers: 1 the design's output with a reference model; 2 to replay a failure; 3 code coverage counts what ran, "
    "functional coverage counts spec cases hit; 4 the file holds all three multipliers and only one is compiled; "
    "5 usually 255 × 255, which is why it is also a directed test."),
 ]),
]),

dict(slot="S2 11:00–12:40", title="Assertions (SVA, 1 hour), then UVM and Crucible", lead="Silicon Setu, with Ignytion IO", segments=[
 ("11:00", "11:20", "SVA concept", [
  C("Assertions: the spec inside the simulation", [
     "A property is checked on every clock",
     "Immediate: assert (x) at one moment",
     "Concurrent: a |-> b, a |=> b, $past(x, n)",
     "bind attaches them without editing the RTL"],
    "Assertions turn sentences in the spec into checks that run all the time. The testbench checks outputs at the end; "
    "an assertion fires at the exact cycle the rule is broken, which shortens debug dramatically."),
  K("Reading a concurrent assertion", [
     "a_out_pulse: assert property (@(posedge clk)",
     "    disable iff (!rst_n)",
     "    out_valid |=> !out_valid);",
     "// whenever out_valid is 1, next cycle it is 0"],
    "Read it left to right: on every rising clock, unless in reset, if out_valid is 1 then on the next cycle it must be 0. "
    "|-> means same cycle, |=> means next cycle. This is A2 in design/cpu8x/sva/cpu8x_sva.sv."),
  C("Implication and $past", [
     "a |-> b: if a now, then b now",
     "a |=> b: if a now, then b next cycle",
     "$past(x, n): x as it was n cycles ago",
     "We use $past instead of ##n so Verilator 5.020 runs it"],
    "Commercial simulators support the full sequence syntax (##[1:8], [*8]). Verilator 5.020 does not, so the lab "
    "assertions look backwards with $past. Same meaning, simpler tools. Xcelium runs both forms."),
  K("A5: MUL takes exactly 8 cycles", [
     "a_mul_latency: assert property (@(posedge clk)",
     "  disable iff (!rst_n)",
     "  ($past(state,9) == S_DEC && $past(ir,9) == OP_MUL",
     "   && !$past(halted,9))  |->  state == S_FETCH);"],
    "Nine cycles ago the CPU decoded a MUL; now it must be back in fetch: one cycle out of S_DEC plus eight in S_MUL. "
    "Teams write their own version for their multiplier. For MUL_IMPL 2 the rule is one cycle after S_DEC."),
  C("Why assertions catch what tests miss", [
     "Tests check results; assertions check behaviour",
     "A 9-cycle MUL still gives the right answer",
     "The testbench passes; the spec is still broken",
     "In formal tools the same assertions become proofs"],
    "This sets up the suspect design in Lab 6: it multiplies correctly but takes one cycle too many. Every test passes. "
    "Only an assertion written from the timing section of the spec catches it. Mention that Jasper and similar formal "
    "tools prove assertions for all inputs; we run them in simulation in this program."),
 ]),
 ("11:20", "11:30", "SVA demo", [
  D("Demo: one assertion fires", [
     "less design/cpu8x/sva/cpu8x_sva.sv     # A1 to A4",
     "bash mentor/demos/demo_sva_fail.sh",
     "→ Assertion failed ... a_we_only_in_mwr",
     "Read it: time, assertion name, instance path"],
    "The demo script copies the reference core, forces a memory write in the wrong state, and runs the assertions. "
    "Point at the three parts of the message. This runs from the mentor login (the script lives in mentor/demos/)."),
 ]),
 ("11:30", "12:00", "Lab 6", [
  LB("Lab 6 brief: catch the suspect",
     "Write the latency and result assertions for your multiplier, then catch a design that passes every test.",
     ["design/cpu8x/sva/cpu8x_sva.sv (A5, A6 TODOs)", "labs/lab06_sva/suspect/cpu8x_core_suspect.v", "labs/lab06_sva/README.md"],
     ["Write A5: latency", "Write A6: result (c is the low byte of a×b)", "Run on your design: no failures", "Run on the suspect: A5 must fire"],
     ["own_design_clean yes", "suspect_caught yes: a_mul_latency"],
     "30 min",
     "Two minutes. Tell them the suspect passes every test in the testbench. The only way to catch it is to write the "
     "timing rule from the spec. Teams with MUL_IMPL 0 still write A5 for the iterative suspect (the lab always runs it with MUL_IMPL 1)."),
  LS("Lab 6 steps", [
     "cd ~/Chip-Niyama",
     "nano design/cpu8x/sva/cpu8x_sva.sv     # A5, A6",
     "./cn lab06",
     "./cn show lab06"],
    "./cn lab06 runs your design with your assertions first, then the suspect. If your own design fires an assertion, "
    "either the assertion or the RTL is wrong: read the time and compare with the waveform.",
    "Cadence flow: ./cn flow cadence, same commands (Xcelium)."),
  R("Lab 6 results: mentor first", "lab06",
    "suspect_caught must say a_mul_latency. A team whose A5 did not fire wrote a rule that is too loose: ask them to read it aloud."),
 ]),
 ("12:00", "12:15", "UVM concept", [
  C("UVM in one slide", [
     "Agent: driver, monitor, sequencer for one interface",
     "Sequences: reusable, constrained-random stimulus",
     "Scoreboard: compares with a reference model",
     "Environment: agents + scoreboard + coverage"],
    "Fifteen minutes of concept. Our CPU8 bench already has the same parts in plain Verilog: stimulus, model, compare, "
    "coverage. UVM gives them a standard structure so teams can reuse them across projects."),
  C("Crucible from Ignytion IO", [
     "Industry-grade development framework",
     "Project structure, regressions, reports in one place",
     "The CPU8 unit set up in Crucible",
     "Access for participants after the bootcamp"],
    "Hand over to the Ignytion IO mentor for the demo. Keep the focus on how a framework organises the same steps the "
    "participants have run by hand today: build, run, check, report."),
 ]),
 ("12:15", "12:40", "Crucible demo", [
  D("Demo: CPU8 in UVM and Crucible", [
     "UVM bench: agent, sequence, scoreboard for CPU8",
     "Run a regression; read the report",
     "Crucible: the same unit, tracked end to end",
     "Questions"],
    "Demo only, on the mentor's machine. Show one failing test and how the report points to it. Close by linking back to "
    "the results format the participants use: a framework does the same comparison at scale."),
 ]),
]),

dict(slot="S3 13:30–15:00", title="Synthesis and static timing in depth", lead="BSS and Silicon Setu together", segments=[
 ("13:30", "14:00", "Concept", [
  C("From RTL to gates", [
     "Elaborate: build the design hierarchy",
     "Optimise: simplify the logic",
     "Map: choose cells from sky130_fd_sc_hd",
     "Output: a gate netlist and constraints"],
    "Synthesis translates behaviour into a network of library cells. Yosys does it in the open flow, Genus in the "
    "Cadence flow. The netlist is a Verilog file of cell instances; open one from a run folder to show it."),
  C("Liberty: what the tools know about a cell", [
     "Function: Y = !(A & B)",
     "Delay tables: input slew × output load",
     "Power: internal and leakage",
     "One file per corner: ss, tt, ff"],
    "Liberty files are text. Grep a NAND2 in sky130_fd_sc_hd__tt_025C_1v80.lib and show its delay table. "
    "Timing tools interpolate in these tables; that is where every number in a timing report comes from."),
  K("Constraints: what fast enough means", [
     "create_clock -name clk -period 10 [get_ports clk]",
     "set_clock_uncertainty 0.25 [get_clocks clk]",
     "set_input_delay  3 -clock clk [get_ports mem_rdata*]",
     "set_output_delay 3 -clock clk [get_ports mem_addr*]",
     "set_false_path -from [get_ports rst_n]"],
    "This is pd/constraints/cpu8x_core.sdc, simplified: the period comes from ./cn (10 ns unless --period is given). "
    "Input and output delays reserve 30 percent of the period for the outside world. Without an SDC, timing tools "
    "have nothing to check against."),
  C("Setup and hold", [
     "Setup: data must arrive before the next edge",
     "Hold: data must not change too soon after it",
     "Slack = required − arrival; negative fails",
     "Setup fixes: faster logic or slower clock; hold fixes: delay"],
    "Draw two flip-flops with logic between them and a clock. Setup is a max-delay check, hold is a min-delay check. "
    "Changing the clock period fixes setup but never hold: hold is fixed by adding delay on the fast path."),
  C("Corners and variation", [
     "Slow (ss, 100°C, 1.60 V): worst setup",
     "Fast (ff, −40°C, 1.95 V): worst hold",
     "Typical (tt, 25°C, 1.80 V): what most chips see",
     "OCV: margins for variation within one die"],
    "LibreLane checks all three corners and reports the worst. That is why Lab 9's MUL_IMPL 1 run shows −0.07 ns "
    "setup slack: at the slow corner it misses, at typical it has about 3.5 ns to spare."),
  K("Reading a timing report", [
     "Startpoint: ir_reg[1] (rising edge of clk)",
     "Endpoint:   c_reg[6]  (rising edge of clk)",
     "  ... cell by cell: delay, arrival ...",
     "data arrival time      7.81",
     "data required time     9.62      slack  1.81 (MET)"],
    "A report lists one path: where it starts, every cell it passes, the time it arrives and the time it must arrive. "
    "The numbers here are illustrative. Teams will find their own worst path in Lab 7 under pd/work/<id>/runs/<tag>/12-openroad-staprepnr/."),
  C("Equivalence checking and DFT", [
     "LEC: proves the netlist equals the RTL",
     "Needed after every synthesis or ECO",
     "DFT: scan chains make flip-flops testable",
     "ATPG: patterns that find manufacturing faults"],
    "Concepts only in the open flow. In the Cadence flow Lab 7 also runs Conformal LEC and records the non-equivalent "
    "point count, which must be 0. Scan and ATPG are shown as a mentor demo if Modus is available."),
 ]),
 ("14:00", "14:10", "Demo", [
  D("Demo: synthesis and timing before layout", [
     "./cn lab07",
     "ls pd/work/mentor/runs/lab07_m1_p10p0/",
     "less .../12-openroad-staprepnr/nom_ss_100C_1v60/max.rpt",
     "Find startpoint, endpoint, slack"],
    "Show the run folder layout: each numbered folder is one step. The pre-layout STA folder has one subfolder per "
    "corner; max reports are setup, min reports are hold. If the file name differs in your LibreLane version, ls the folder."),
 ]),
 ("14:10", "15:00", "Lab 7", [
  LB("Lab 7 brief: how fast is your chip?",
     "Synthesize your CPU8-X on SKY130, then tighten the clock until setup fails and find the limiting path.",
     ["pd/constraints/cpu8x_core.sdc", "pd/work/<id>/runs/lab07_m<N>_p<period>/", "labs/lab07_synth_sta/README.md"],
     ["Run at 10 ns", "Lower the period: 8, 6, 5 ...", "Find the fastest clean clock", "Name the worst path's start and end"],
     ["cells and area equal the mentor's at 10 ns", "Your fastest clock with setup WNS ≥ 0", "The path that limits it"],
     "50 min",
     "Each run takes a few minutes. Teams should change only --period between runs, so the run tags differ "
     "(lab07_m1_p8p0, lab07_m1_p6p0). Compare with Lab 3's logic delay: wires and input/output delays make the real "
     "number larger."),
  LS("Lab 7 steps", [
     "cd ~/Chip-Niyama",
     "./cn lab07                     # 10 ns",
     "./cn lab07 --period=6",
     "ls pd/work/team05/runs/",
     "./cn show lab07"],
    "Results record the last run; note your fastest clean period on paper. The worst path is usually from the "
    "instruction register through decode to C for MUL_IMPL 2, and through the product register for MUL_IMPL 1.",
    "Cadence flow: same commands; Genus + LEC (non-equivalent must be 0)."),
  R("Lab 7 results: mentor first", "lab07",
    "At 10 ns every variant passes. Ask teams to call out their fastest clean period and write them on the board next "
    "to yesterday's architecture choices."),
 ]),
]),

dict(slot="S4 15:20–17:00", title="Floor plan, placement and clock tree", lead="BSS, with Silicon Setu", segments=[
 ("15:20", "15:55", "Concept", [
  C("Floor plan: the shape of the chip", [
     "Core area from cell area ÷ utilisation",
     "Die = core + margin for power rings and pins",
     "Rows of 2.72 µm for the hd cells",
     "Too dense: congestion; too sparse: long wires"],
    "FP_CORE_UTIL in pd/configs/base.json is 40 percent. That leaves room for buffers, the clock tree and routing. "
    "Lab 8 asks teams to try 60 and see the die shrink and congestion rise."),
  C("Pins and the outside world", [
     "Pins on the die edge, grouped by function",
     "Order set in pd/constraints/pin_order.cfg",
     "Memory address north, data in south",
     "Pin placement shapes every wire inside"],
    "Show pin_order.cfg. Pin placement is often decided by the package or the SoC around the block, not by the block "
    "designer; a bad choice forces long wires that no placement can fix."),
  I("Power grid", "pd_pdn.jpg", [
     "Rings around the core, straps across it",
     "Every row's power rail ties into the straps",
     "Too thin: IR drop, slow cells",
     "Your CPU8-X power grid after Lab 8"],
    "This picture is the mentor's Lab 9 run for MUL_IMPL 1, captured with ./cn pictures. Vertical straps on a higher "
    "metal feed the horizontal rails in every row. IR drop comes back on Day 3."),
  I("Placement", "pd_placement.jpg", [
     "Global: spread cells, minimise total wire",
     "Detailed: snap to legal row sites",
     "Timing-driven: critical cells pulled together",
     "Density target vs routability"],
    "Each small rectangle in a row is a cell. Fill cells are added later to close the gaps. Point out the tap cells "
    "at regular intervals: they tie the wells and are required by SKY130's rules."),
  C("Clock tree synthesis", [
     "One clock pin, 75 to 95 flip-flops",
     "Skew: difference in clock arrival between flops",
     "Latency: from the clock pin to a flop",
     "Buffers and inverters balance the tree"],
    "Before CTS the clock is ideal: it arrives everywhere at once. CTS builds a real tree, and the timing report "
    "now includes real clock arrival times. Small skew helps setup on some paths and hurts hold on others."),
  I("The clock tree on your CPU8-X", "pd_cts.jpg", [
     "Clock buffers added near groups of flops",
     "Hold buffers inserted after CTS",
     "Skew about 0.25 ns in the mentor's run",
     "Check: hold WNS ≥ 0 after CTS"],
    "Point out where the clock buffers sit. After CTS, LibreLane repairs hold violations by inserting delay buffers; "
    "the Lab 9 metrics show about 46 hold buffers for the single-cycle variant."),
 ]),
 ("15:55", "16:05", "Demo", [
  D("Demo: placement and CTS, then pictures", [
     "./cn lab08",
     "./cn pictures lab08",
     "→ pd/work/mentor/stage_capture_lab08_m1_p10p0/",
     "floorplan.png  pdn.png  placement.png  cts.png"],
    "./cn pictures runs a small script inside the LibreLane container and writes one picture per stage plus a results "
    "table. On a lab machine, open the PNGs through MobaXterm's file panel. For interactive viewing use OpenInKLayout "
    "(command on the next slide), which needs X11 or VNC."),
 ]),
 ("16:05", "17:00", "Lab 8", [
  LB("Lab 8 brief: your CPU8-X to CTS",
     "Take your design through floor plan, power grid, placement and clock tree, and see what utilisation does.",
     ["pd/configs/base.json (FP_CORE_UTIL)", "pd/constraints/pin_order.cfg", "labs/lab08_fp_cts/README.md"],
     ["Run to CTS at 40% utilisation", "Take the pictures", "Change FP_CORE_UTIL to 60, run again", "Compare die area, skew, slack"],
     ["Skew and utilisation near the mentor's", "Pictures of your placed design and clock tree"],
     "55 min",
     "Tell teams to change FP_CORE_UTIL back to 40 after the experiment, because Lab 9 and the capstone compare against "
     "the mentor at 40. Each run takes a few minutes; use the time to read the clock tree report in the run folder."),
  LS("Lab 8 steps", [
     "cd ~/Chip-Niyama",
     "./cn lab08 && ./cn pictures lab08",
     "nano pd/configs/base.json     # FP_CORE_UTIL 60",
     "./cn lab08     # then set it back to 40",
     "cd pd/work/team05 && python3 -m librelane --dockerized \\",
     "  --last-run --flow OpenInKLayout config_m1.json"],
    "The KLayout viewer needs a display (MobaXterm X11 or VNC). The pictures from ./cn pictures need nothing but a PNG viewer.",
    "Cadence flow: ./cn flow cadence, same commands (Innovus)."),
  R("Lab 8 results: mentor first", "lab08",
    "Utilisation and die area should match the mentor at 40 percent. Skew within a few percent is fine; different "
    "variants have different flip-flop counts, so compare against the mentor row for the same MUL_IMPL."),
  A("Day 2 wrap-up", [
     "Verified, asserted, synthesized, placed, clocked",
     "Tomorrow: route, sign off, capstone",
     "./cn pack before you leave",
     "Clinic now until 17:30"],
    "Ask teams to note their fastest clean clock from Lab 7: it is their capstone target tomorrow. Check every team has "
    "a Lab 8 result recorded before they leave."),
 ]),
]),
])

# ============================================================================ DAY 3
DAYS["Day 3"] = dict(theme="To GDSII, then capstone talks", sessions=[

dict(slot="S1 09:00–10:40", title="Routing and sign-off", lead="BSS, with Silicon Setu", segments=[
 ("09:00", "09:35", "Concept", [
  C("Routing", [
     "Global: which region each net passes through",
     "Detailed: exact tracks and vias on each metal",
     "Preferred directions alternate by layer",
     "Congestion: more wires than tracks"],
    "Global routing plans; detailed routing commits. SKY130 has li1 and five metals; routing mostly uses met1 to met4. "
    "If detailed routing cannot finish, it reports DRC violations, which is why route_drc is a must-match value."),
  I("Your CPU8-X routed", "pd_routing.jpg", [
     "Every net now has real wires and vias",
     "Fill cells close the gaps in the rows",
     "route_drc must be 0",
     "Wirelength about 13 mm for MUL_IMPL 1"],
    "This is the mentor's routed MUL_IMPL 1 design. Ask how long the total wire is: about 13 millimetres in a block "
    "of about 0.018 square millimetres."),
  C("Antenna effects", [
     "During etch, long wires collect charge",
     "Charge can damage the thin gate oxide",
     "Fix: diodes, or jump to a higher metal",
     "The router checks and repairs automatically"],
    "A manufacturing effect that becomes a design rule. LibreLane inserts antenna diodes where needed. Students often "
    "find this surprising: the chip can be damaged before it is finished."),
  C("Extraction and sign-off timing", [
     "Extraction: real R and C of every wire (SPEF)",
     "Sign-off STA uses the extracted parasitics",
     "All corners: setup at slow, hold at fast",
     "This is the timing that decides tapeout"],
    "Before routing, wire delay is estimated. After routing, extraction computes it from the shapes. Slack usually "
    "drops: compare Lab 7's slack with Lab 9's for the same variant and clock."),
  C("DRC and LVS", [
     "DRC: every shape follows the foundry's rules",
     "Widths, spacings, enclosures, densities",
     "LVS: the layout's circuit equals the netlist",
     "Both must be clean before tapeout"],
    "LibreLane runs DRC twice, with Magic and KLayout, and LVS with Netgen. Teams see magic_drc, klayout_drc and "
    "lvs_errors in their results. In the Cadence flow, Pegasus does both when the SKY130 rule decks are installed."),
  C("IR drop, electromigration and ECO", [
     "Current through the grid drops the voltage",
     "Lower voltage: slower cells",
     "High current density wears wires out (EM)",
     "ECO: small late fixes without redoing the flow"],
    "Introductory only. IR drop is why the power grid matters. An ECO is a small, targeted change after layout, such "
    "as resizing one cell on a failing path, checked again with LEC and STA."),
  I("The finished GDS", "pd_gds.jpg", [
     "All layers, ready for the foundry",
     "This file is what tapeout means",
     "Yours: pd/work/<id>/runs/<tag>/final/gds/",
     "./cn pictures lab09 makes this picture"],
    "Pause here: this is the moment the whole flow builds towards. Every shape on this picture was placed by tools "
    "driven by the RTL the teams wrote on Day 1."),
 ]),
 ("09:35", "10:40", "Lab 9", [
  LB("Lab 9 brief: a clean GDS",
     "Route your design, extract, sign off timing, DRC and LVS, and fix what fails.",
     ["pd/work/<id>/runs/lab09_m<N>_p<period>/final/", "labs/lab09_route_signoff/README.md"],
     ["Run the full flow", "Read DRC, LVS and timing", "If setup fails: relax --period or fix the RTL", "Take the pictures"],
     ["route_drc, magic_drc, klayout_drc 0", "lvs_errors 0", "setup and hold WNS ≥ 0"],
     "65 min",
     "Expect the MUL_IMPL 1 teams to see −0.07 ns setup slack at 10 ns: the slow corner. That is the exercise, not a "
     "mistake. They can relax the clock to 11 ns or look at the path. Each full run takes about 10 to 15 minutes on a "
     "shared server, so start the first run within the first five minutes."),
  LS("Lab 9 steps", [
     "cd ~/Chip-Niyama",
     "./cn lab09",
     "./cn lab09 --period=11       # if setup WNS < 0",
     "./cn pictures lab09",
     "ls pd/work/team05/runs/lab09_m1_p10p0/final/gds/"],
    "If DRC or LVS is not zero, the reports are in the numbered magic-drc, klayout-drc and netgen-lvs folders of the "
    "run. Ask a mentor before editing anything in pd/configs.",
    "Cadence flow: same commands (Innovus, Tempus, Pegasus)."),
  R("Lab 9 results: mentor first", "lab09",
    "DRC and LVS must be 0 for every team. Setup slack is the interesting column: discuss why MUL_IMPL 1 misses at "
    "the slow corner and MUL_IMPL 2 does not, even though Lab 3 said the iterative logic was shorter."),
 ]),
]),

dict(slot="S2 11:00–12:40", title="Capstone: tape out and prepare", lead="Silicon Setu and BSS together", segments=[
 ("11:00", "11:10", "Concept", [
  C("From GDS to silicon", [
     "Shuttles: many designs share one wafer run",
     "SKY130: real tapeouts by students and researchers",
     "Production PDKs add corners, DFM, fill, sign-off decks",
     "Mentor demo: an industrial flow (under NDA)"],
    "Ten minutes. Explain multi-project wafers and why open PDKs changed teaching. If the mentor shows an industrial "
    "PDK flow, it is a demo only: nothing under NDA goes into the participants' repo."),
 ]),
 ("11:10", "12:05", "Capstone build", [
  LB("Capstone brief: your own chip",
     "Build your final chip: your multiplier, your fastest clean clock, a clean GDS, and the numbers for your talk.",
     ["labs/capstone/README.md", "decks/Capstone_Template.pptx", "results/<id>/"],
     ["Run the full flow at your best period", "Take the pictures", "Pack your results", "Start your slides"],
     ["DRC 0, LVS 0, timing met", "results_<id>.zip handed in", "Capstone slides started"],
     "55 min",
     "Teams use the fastest clean period from Lab 7 or Lab 9. If it fails at sign-off, step back by 0.5 ns. The packed "
     "results feed the leaderboard shown during the talks."),
  LS("Capstone steps", [
     "cd ~/Chip-Niyama",
     "./cn capstone --period=<your best>",
     "./cn pictures lab09",
     "./cn pack                  # results_team05.zip",
     "cp results_team05.zip /cad/chip_niyama/inbox/"],
    "The drop folder path is the one the lab admin set up; check the whiteboard. The capstone run records under "
    "capstone in the results deck. Copy the pictures to your laptop for the slides with MobaXterm's file panel.",
    CAD_SAME),
 ]),
 ("12:05", "12:40", "Talk preparation", [
  A("Your 10-minute talk", [
     "1 Spec: what you promised",
     "2 Choice: why this multiplier",
     "3 Verification: how you know it works",
     "4 Silicon: area, clock, power, one layout picture",
     "5 How I will teach this"],
    "The template in decks/Capstone_Template.pptx has these six slides. Slide 5 is the one the jury weighs most: how "
    "each participant will use this in their own course. Two minutes per section; rehearse once in the team."),
 ]),
]),

dict(slot="S3 13:30–15:00", title="Capstone presentations, teams 1 to 6", lead="Jury: Silicon Setu, BSS, Ignytion IO", segments=[
 ("13:30", "13:45", "Rules", [
  A("Capstone rules", [
     "10 minutes talk + 2 minutes questions",
     "Jury scores: spec, decision, verification, results, teaching",
     "Leaderboard: architecture choice vs silicon result",
     "Teams 1 to 6 now, 7 to 12 after tea"],
    "Explain the score sheet. Keep time strictly with a visible timer; with six talks of 12 minutes this slot is full. "
    "The leaderboard is built from the packed results with ./cn results."),
 ]),
 ("13:45", "15:00", "Talks", [
  A("Talks: teams 1 to 6", [
     "13:45 Team 1     14:21 Team 4",
     "13:57 Team 2     14:33 Team 5",
     "14:09 Team 3     14:45 Team 6",
     "Jury scores after each talk"],
    "Twelve minutes per team including questions. Have the next team ready at the side. Note one strength and one "
    "question per team on the score sheet."),
  R("Capstone leaderboard", "capstone",
    "Run ./cn results after collecting the zips and show the capstone table here. Sort mentally by area, clock and "
    "multiply time; ask the room whether the Day 1 choices held up."),
 ]),
]),

dict(slot="S4 15:20–17:00", title="Capstone presentations, teams 7 to 12, and close", lead="Jury: Silicon Setu, BSS, Ignytion IO", segments=[
 ("15:20", "16:35", "Talks", [
  A("Talks: teams 7 to 12", [
     "15:20 Team 7     15:56 Team 10",
     "15:32 Team 8     16:08 Team 11",
     "15:44 Team 9     16:20 Team 12",
     "Jury scores after each talk"],
    "Same format as before tea. Leave the leaderboard visible between talks."),
 ]),
 ("16:35", "16:50", "Take it home", [
  C("Taking it back to campus", [
     "The repo runs on any Ubuntu lab server or VPS",
     "Labs map to UG VLSI and PG electives",
     "Cadence flow: ./cn flow cadence, same labs",
     "Mentors stay reachable after the bootcamp"],
    "Show the participant repo and the course-mapping template. Every lab can be run as a separate lab sheet in a "
    "semester course; the results format lets them grade a class the same way we compared teams here."),
 ]),
 ("16:50", "17:00", "Close", [
  A("Close", [
     "Jury verdict and awards",
     "Feedback form",
     "Certificates from the three partners",
     "Thank you"],
    "Announce the jury's results, thank the college and the lab team, and hand out certificates."),
 ]),
]),
])
