"""Anchor deck content v3 for Chip Niyama (27 Dec 2026).

v3 = v2 plus:
  * a "What you will see" slide after every demo, with the real output captured from the mentor's
    runs (decks/source/captured/ and decks/source/img/), so the deck works on a laptop with no
    copy of the kit and no access to the lab machines;
  * clock-tree pictures with the clock nets drawn in bright colours (before CTS, after CTS, routed);
  * the Lab 8 and Lab 9 pictures step spelt out: what to run, where the files go, how to open them;
  * every abbreviation expanded in the presenter notes of the slides that use it, and a glossary
    slide at the end of each day.
The v2 content (anchor_content_v2.py) is not changed; this file copies it and adds to the copy.

Extra slide kinds:
  O   real output: monospaced text in a terminal box
  P   one picture, full width, with a caption
  P2  two pictures side by side, each with a caption
  G   glossary table
"""
import copy, os, re

from anchor_content_v2 import DAYS as DAYS_V2, C, LS

HERE = os.path.dirname(os.path.abspath(__file__))
CAP = os.path.join(HERE, "captured")


def O(t, lines, n, cap="Real output from the mentor's run"):
    return dict(k="O", t=t, b=lines, cap=cap, n=n)


def P(t, img, cap, n): return dict(k="P", t=t, img=img, cap=cap, n=n)
def P2(t, imgs, caps, n): return dict(k="P2", t=t, img=imgs, cap=caps, n=n)


def cap(name, start=None, stop=None, keep=None):
    """Lines of a captured output file, with the capture machine's paths made generic."""
    lines = open(os.path.join(CAP, name)).read().splitlines()
    out = []
    for ln in lines:
        ln = ln.replace("/root/cap/", "~/Chip-Niyama/").replace("/root/.cn_mentor_ref/", "~/Chip-Niyama/")
        ln = ln.replace("~/Chip-Niyama/.cn/", ".cn/").replace("~/Chip-Niyama/design/", "design/")
        ln = ln.replace("~/Chip-Niyama/labs/", "labs/").replace("~/Chip-Niyama/mentor/", "mentor/")
        ln = ln.replace("/usr/local/bin/python3", "python3").replace("/root/pdk/share/pdk", "~/.ciel")
        out.append(ln.rstrip())
    if isinstance(start, str): start = next(i for i, ln in enumerate(out) if ln.startswith(start))
    out = out[start:stop]
    return [ln for ln in out if keep(ln)] if keep else out


DAYS = copy.deepcopy(DAYS_V2)


def find(day, title):
    for sess in DAYS[day]["sessions"]:
        for seg in sess["segments"]:
            for i, x in enumerate(seg[3]):
                if x["t"] == title:
                    return seg[3], i
    raise KeyError(f"{day}: no slide titled {title!r}")


def after(day, title, *slides):
    lst, i = find(day, title)
    lst[i + 1:i + 1] = list(slides)


def edit(day, title, **kw):
    lst, i = find(day, title)
    lst[i].update(kw)
    return lst[i]


NO_MACHINE = (" If the projector laptop has no lab login, skip the live run and use the next slide: "
              "it shows the real output of the same commands.")
for day in DAYS:
    for sess in DAYS[day]["sessions"]:
        for seg in sess["segments"]:
            for x in seg[3]:
                if x["k"] == "D":
                    x["n"] += NO_MACHINE

# ============================================================================ DAY 1
after("Day 1", "Demo: one clone, everything inside",
      O("What you will see: the kit after cloning", [
          "$ cd ~/Chip-Niyama && ls",
          "README.md  arch  cn  commercial  decks  design  labs  pd  results  setup  tools",
          "",
          "$ ls design/cpu8x/*",
          "prog:  fibonacci.hex  mul_hw.hex  mul_sw.hex",
          "rtl:   cpu8x_core.v  cpu8x_top.v  ram256.v",
          "spec:  CPU8X_MUL_Spec.md  cpu8x_blocks.drawio  mul_timing.json",
          "sva:   cpu8x_sva.sv",
          "tb:    sim_main.cpp  tb_cpu8x.v",
          "",
          "$ ls labs",
          "capstone   lab01_kit  lab02_spec  lab03_arch  lab04_rtl  lab05_verif",
          "lab06_sva  lab07_synth_sta  lab08_fp_cts  lab09_route_signoff"],
        "This is the participant kit exactly as cloned. Walk the tree top-down: design/cpu8x is the one design used all "
        "three days; labs/ has one README per lab; arch/ has the cycle model and PPA scripts; pd/ has the layout settings; "
        "results/ is where every lab writes its numbers; cn is the single command. The mentor kit also has mentor/ "
        "(model answers and demo scripts), which participants do not get.",
        cap="The participant kit (mentor kit adds mentor/)"))

after("Day 1", "Demo: ./cn runs every lab",
      O("What you will see: ./cn", ["$ ./cn"] + [l[2:] for l in cap("cn_help.txt")[2:12]],
        "./cn with no arguments prints every command. Participants need only four of them on Day 1: setup, check, "
        "lab01 and show."),
      O("What you will see: ./cn check", ["$ ./cn check"] + cap("cn_check.txt", 1),
        "./cn check lists each tool with its version. "
        "This capture was taken on a build machine without the LibreLane Python package, so it says librelane missing "
        "and prints the warning; on the lab server, after the setup in the runbook, librelane shows 3.0.17 and there is "
        "no warning. If a participant sees missing on the lab server, Labs 7 to 9 will not run: fix it before Day 2."))

after("Day 1", "Demo: Lab 1 live on the projector",
      O("What you will see: Lab 1, the regression", ["$ ./cn lab01", "== Lab 1: kit check ... (tools as in ./cn check)"] +
        cap("lab01.txt", 13, 26, keep=lambda l: l.strip()),
        "Real output of ./cn lab01 on the software multiplier, MUL_IMPL 0. Point at three things: the PASS-COUNT line "
        "(15 of 15 Fibonacci values), fails=0, and the cycle counts: 475 cycles for 15 times 17 in software and 548 "
        "for Fibonacci of 14. The same 28 tests then run again on Verilator; both must say ALL TESTS PASSED. "
        "func_bins_hit 0 of 5 is expected here: the functional bins are about MUL and only fill up in Lab 5."),
      O("What you will see: Lab 1, what gets recorded", cap("lab01.txt", "== Recorded"),
        "The last block of every lab: the numbers that went into results/<id>/lab01.json. These are the columns "
        "that appear in the results deck, mentor row first. As on the previous slide, librelane says missing only "
        "on the capture machine; on the lab server it shows the version."))

after("Day 1", "Demo: draw.io and WaveDrom",
      P("What you will see: the block diagram (draw.io)", "spec_blocks.png",
        "design/cpu8x/spec/cpu8x_blocks.drawio, as delivered; teams add the MUL unit wires and their own notes",
        "This is the drawing in the kit, rendered to a picture so you can show it without draw.io. The red box is the "
        "new MUL unit: teams decide which variant (0, 1 or 2) and draw its connections to registers A and B, result C "
        "and the carry flag. The file is XML, so it can be reviewed and diffed in git like code."),
      P("What you will see: the MUL timing diagram", "spec_mul_timing.png",
        "design/cpu8x/spec/mul_timing.json for the iterative multiplier: FETCH, IR, DEC, then 8 MUL cycles",
        "This is mul_timing.json rendered by WaveDrom. Read it left to right: the instruction is fetched, decoded, and "
        "then the iterative multiplier spends 8 clock cycles in S_MUL before C and carry hold the result and the CPU "
        "returns to FETCH. Teams with MUL_IMPL 2 change MUL x8 to a single cycle; MUL_IMPL 0 teams have no MUL state."),
      O("What you will see: Lab 2, the spec check", ["$ ./cn lab02"] + cap("lab02.txt", 1),
        "./cn lab02 checks that each of the seven spec sections has been filled in (no TODO left), that the WaveDrom "
        "file is valid JSON and that the block diagram exists. It does not judge the quality of the spec: that is the "
        "peer review in the activity."))

PPA = ["$ python3 arch/cycle_model.py"] + cap("cycle.txt") + ["", "$ ./cn lab03      (PPA table, arch/out/ppa_table.csv)",
       "MUL_IMPL  choice             area µm²  cells  flops  delay ns  cycles  ns per MUL",
       "       0  software loop          3533    344     71      2.41     475        1145",
       "       1  iterative shift-add    4706    503     91      2.80      38         106",
       "       2  single-cycle           5384    552     71      2.25      30          68"]
after("Day 1", "Demo: the trade-off flow",
      O("What you will see: cycles and the PPA table", PPA,
        "Real numbers from ./cn lab03, re-spaced to fit the slide. Power, performance, area in one table: the software "
        "loop is the smallest but takes 1145 ns per multiply; the iterative unit adds about 1200 µm² and 20 flip-flops "
        "and is ten times faster; the single-cycle unit is the largest and the fastest. The logic delay is the synthesis "
        "estimate without wires; Lab 7 measures real timing. Ask each team to choose now and justify it in one sentence."))

after("Day 1", "Demo: a lint warning finds a bug",
      O("What you will see: the lint warning", ["$ verilator --lint-only -Wall -DMUL_IMPL=1 --top-module cpu8x_top \\",
                                                 "    design/cpu8x/rtl/*.v"] + cap("lint.txt"),
        "This is the real Verilator message for the deliberate bug: a 9-bit value assigned to the 8-bit register C. "
        "Read it in order: the warning class (WIDTHTRUNC, a width truncation), file and line (cpu8x_core.v line 179), "
        "what it expected (8 bits) and what it got (9 bits), then the source line with a caret under the operator. "
        "The simulation would still run and might even pass: that is why lint is a separate step."),
      O("What you will see: Lab 4, lint then simulation", ["$ ./cn lab04"] + cap("lab04.txt", 2, 26, keep=lambda l: l.strip() and "$finish" not in l and not re.match(
            r"RESULT (mul_impl|mul_tests|func_bins)|   (lint_errors|tests) ", l)),
        "Real output of ./cn lab04 for MUL_IMPL 1. The empty line after the verilator command means no lint warnings. "
        "The testbench then runs the same 28 tests; with the iterative multiplier, 15 times 17 takes 38 cycles instead "
        "of 475. The recorded block at the bottom is what goes into the results table."))

# ============================================================================ DAY 2
after("Day 2", "Demo: coverage in two commands",
      O("What you will see: Lab 5, coverage", ["$ ./cn lab05"] + cap("lab05.txt", 2, 26, keep=lambda l: l.strip() and "$finish" not in l and not re.match(
            r"PASS-COUNT|RESULT (mul_impl|cycles)|See lines|== Recorded|   (tests|fails|mul_tests) ", l)),
        "Real output of ./cn lab05. The random tests raise the count from 28 to 228, of which 212 are multiplies, and "
        "all five functional bins are hit. Line coverage is 80 percent: 91 of 113 lines ran. The next slide shows which "
        "lines did not run and why."),
      O("What you will see: lines that never ran", ["$ less design/cpu8x/coverage_annotated/cpu8x_core.v      (search: /%000000)", ""] +
        cap("cov_excerpt.txt", 7, 23),
        "Each line starts with how many times it ran. %000000 marks lines that never ran. Here they are the MUL_IMPL 2 "
        "and MUL_IMPL 0 branches: this build is MUL_IMPL 1, so those branches can never run. That is a real coverage "
        "lesson: some holes are unreachable by design and are excluded with a waiver, not by writing more tests. "
        "Ask the room: which other %000000 lines would need a new test?",
        cap="Annotated source from the mentor's Lab 5 run (MUL_IMPL 1)"))

after("Day 2", "Demo: one assertion fires",
      O("What you will see: the assertion fires", ["$ bash mentor/demos/demo_sva_fail.sh"] + cap("sva_demo.txt", 0, 5) +
        [cap("sva_demo.txt")[-1]],
        "The demo forces mem_we high in S_MRD, a state where the CPU must only read. Assertion A1, a_we_only_in_mwr, "
        "fires at 65 ns. Read the three parts of the message: the simulation time in brackets, the file and line of the "
        "assertion, and the instance path down to u_sva, which tells you which copy of the checker fired."),
      O("What you will see: Lab 6, the suspect design", ["$ ./cn lab06      (second half)"] + cap("lab06.txt", 16, 30, keep=lambda l: l.strip() and l != "Aborted"),
        "Real output of ./cn lab06, second half. The suspect core passes the testbench (PASS-COUNT 15 of 15) but the "
        "assertion on multiply latency fires: the suspect design takes the wrong number of cycles for MUL. This is the "
        "point of assertions: they check the timing promise in the spec, which the end-to-end test does not look at."))

STA07 = ["$ less pd/work/mentor/runs/lab07_m1_p10p0/12-openroad-staprepnr/nom_ss_100C_1v60/max.rpt", "",
         "Startpoint: _732_ (rising edge-triggered flip-flop clocked by clk)   net plo[0]",
         "Endpoint:   _691_ (rising edge-triggered flip-flop clocked by clk)",
         "   Delay     Time   Description",
         "   0.000    0.000   clock clk (rise edge), ideal clock",
         "   1.097    1.097 v _732_/Q  (dfrtp_2, fanout 20)        plo[0]",
         "   0.542    1.639 v _520_/X  (and3_2)",
         "   1.139    2.778 v _523_/X  (or3b_2)",
         "   ...      ...     6 more cells: a211oi, o31a, xnor2, or4, or4, o32a",
         "   0.641    7.951 v _550_/X  (mux2_1)  →  _691_/D        data arrival time",
         "  10.000            clock period;  −0.250 uncertainty;  −0.269 setup time",
         "            9.481   data required time",
         "            1.530   slack (MET)"]
after("Day 2", "Demo: synthesis and timing before layout",
      O("What you will see: the Lab 7 run folder", ["$ ./cn lab07", "$ ls pd/work/mentor/runs/lab07_m1_p10p0/"] +
        ["01-verilator-lint            07-checker-yosysunmappedcells",
         "02-checker-linttimingconstructs  08-checker-yosyssynthchecks",
         "03-checker-linterrors        09-checker-netlistassignstatements",
         "04-checker-lintwarnings      10-openroad-checksdcfiles",
         "05-yosys-jsonheader          11-openroad-checkmacroinstances",
         "06-yosys-synthesis           12-openroad-staprepnr",
         "final/   flow.log   warning.log   error.log", "",
         "$ ls .../12-openroad-staprepnr/",
         "nom_ff_n40C_1v95  nom_ss_100C_1v60  nom_tt_025C_1v80  ...  summary.rpt",
         "$ ls .../12-openroad-staprepnr/nom_ss_100C_1v60/",
         "max.rpt (setup)  min.rpt (hold)  power.rpt  skew.max.rpt  ..."],
        "One numbered folder per step: lint checks, Yosys synthesis, checks on the netlist, then the pre-layout static "
        "timing analysis in folder 12. Inside it there is one folder per corner: nom_ss_100C_1v60 is the slow corner "
        "(slow-slow transistors, 100 °C, 1.60 V), tt is typical, ff is fast. max.rpt holds the setup paths, min.rpt "
        "the hold paths. final/ holds the netlist and reports handed to Lab 8."),
      O("What you will see: the worst setup path", STA07,
        "This is the real worst path of the mentor's MUL_IMPL 1 design at the slow corner, shortened: the full report "
        "lists all eleven cells with fanout, capacitance and slew. It starts at the flip-flop holding plo[0], the "
        "multiplier's low byte, which drives 20 loads, and ends at another flip-flop of the multiplier. Arrival 7.95 ns, "
        "required 9.48 ns (10 ns clock minus 0.25 ns uncertainty minus the flop's setup time), so slack is +1.53 ns. "
        "The clock is ideal here: there is no clock tree yet. Compare with the Day 3 report, where the clock goes "
        "through real buffers.", cap="pd/.../12-openroad-staprepnr/nom_ss_100C_1v60/max.rpt, shortened (mentor, MUL_IMPL 1)"),
      O("What you will see: Lab 7 recorded results", ["$ ./cn show lab07"] + cap("show07.txt", 10, 19),
        "./cn show prints what you have recorded. These are the mentor's MUL_IMPL 1 numbers; the R slide later shows "
        "all three variants side by side."))

# ---- clock tree with the clock nets in colour
after("Day 2", "The clock tree on your CPU8-X",
      P2("The clock net before and after CTS", ["clock_before_cts.png", "clock_after_cts.png"],
         ["Before: one net from the clk pin (bottom left) to all 91 flip-flops",
          "After: clk → 1 root buffer → 8 leaf buffers → flops"],
         "Both pictures are drawn from the mentor's MUL_IMPL 1 run, from the placement DEF and the CTS DEF. "
         "Blue boxes are flip-flops, orange are clock buffers, grey is every other cell. Left: after placement the "
         "clock is still one net, drawn here as a fly-line from the clock pin to every flip-flop clock pin. One pin "
         "cannot drive 91 loads spread over the die: the slew would be terrible and the far flops would get the edge "
         "late. Right: clock tree synthesis inserted a root buffer, clkbuf_0_clk, near the centre (pink lines), which "
         "drives eight leaf buffers, clkbuf_3_0 to clkbuf_3_7 (green lines), and each leaf drives the 10 to 14 "
         "flip-flops nearest to it. This is the fan-out: 1 to 8 to about 91. Equal-length branches give every flop the "
         "edge at nearly the same time; the difference is the skew, about 0.25 ns here."),
      O("The clock path in a real timing report", [
          "Startpoint: _713_ (flip-flop clocked by clk), after routing, typical corner",
          "   Fanout   Delay     Time   Description",
          "       1    0.076    0.076 ^ clk (in)                        clock pin",
          "       8    0.203    0.279 ^ clkbuf_0_clk/X (clkbuf_16)     root buffer → 8 leaves",
          "      14    0.166    0.448 ^ clkbuf_3_1__f_clk/X (clkbuf_16) leaf → 14 flops",
          "            0.001    0.449 ^ _713_/CLK (dfrtp_2)            clock arrives",
          "            0.395    0.844 v _713_/Q                         data starts: ir[5]",
          "   ...      5 logic cells and an output buffer ...",
          "                     3.227   data arrival at mem_wdata[3]",
          "                     6.750   required (10 − 0.25 uncertainty − 3 output delay)",
          "                     3.523   slack (MET)"],
        "From the mentor's routed Lab 9 run, typical corner (55-openroad-stapostpnr/nom_tt_025C_1v80/max.rpt). The "
        "first lines of every path are now the clock tree itself: the clock enters at the pin, goes through the root "
        "buffer, which has a fanout of 8, then through one leaf buffer, fanout 14, and reaches the flip-flop's clock "
        "pin 0.449 ns after the edge. That 0.449 ns is the clock latency. In Lab 7 the clock was ideal and this part "
        "was zero. Fanout 8 and 14 are exactly the tree in the picture on the previous slide.",
        cap="pd/.../55-openroad-stapostpnr/nom_tt_025C_1v80/max.rpt, shortened (mentor, MUL_IMPL 1)"))

edit("Day 2", "The clock tree on your CPU8-X",
     n="This picture is the stage capture from KLayout after CTS. The next slide draws the same clock nets in bright "
       "colours so the fan-out is visible. After CTS, LibreLane repairs hold violations by inserting delay buffers; "
       "the mentor's Lab 9 run for the single-cycle variant has about 46 hold buffers.")

PIC08 = ["$ ./cn pictures lab08",
         "== Pictures of lab08_m1_p10p0 (about 30 s)",
         "$ docker run --rm ... ghcr.io/librelane/librelane:3.0.17 bash pd/capture_stages.sh lab08_m1_p10p0",
         "== Clock tree pictures (the clock nets in bright colours)",
         "$ python3 pd/render_clock_tree.py pd/work/team05/runs/lab08_m1_p10p0 ...",
         "   pd/work/team05/stage_capture_lab08_m1_p10p0/",
         "      clock_after_cts.png   clock_before_cts.png   cts.png",
         "      floorplan.png   pdn.png   placement.png   results.txt",
         "   To look at them: copy the folder to your laptop (MobaXterm: left-hand",
         "   file panel, right-click, Download) and open the PNG files; .svg files",
         "   open in any web browser."]
after("Day 2", "Demo: placement and CTS, then pictures",
      O("What you will see: ./cn pictures lab08", PIC08,
        "Real output, with the team id shown as team05. ./cn pictures finds your latest Lab 8 run, starts the LibreLane "
        "container once to draw floorplan, pdn, placement and cts with KLayout, then draws the two clock-tree pictures "
        "with plain Python. It takes about 30 seconds and changes nothing in your run. If Pillow is not installed on the "
        "server, the clock pictures come out as .svg instead of .png; open those in a web browser."))

# ---- Lab 8: the pictures step, spelt out
after("Day 2", "Lab 8 steps",
      LS("Lab 8 pictures: what to do", [
          "# 1. After ./cn lab08 has finished (a few minutes):",
          "./cn pictures lab08",
          "# 2. It prints the folder it wrote, for team05 with MUL_IMPL 1:",
          "#    pd/work/team05/stage_capture_lab08_m1_p10p0/",
          "# 3. MobaXterm: in the left-hand file panel go to that folder,",
          "#    select the .png files, right-click, Download",
          "# 4. Open them on your laptop; compare with the next slide",
          "# 5. After the 60% run: ./cn pictures lab08 again (new folder)"],
         "Students do not have to open any layout tool for this step. ./cn pictures reads the run that ./cn lab08 just "
         "made and writes plain picture files. The only thing they need to learn is where the folder is and how to copy "
         "files from the server to their laptop. In MobaXterm the left-hand panel follows the terminal's folder if "
         "'Follow terminal folder' is ticked; otherwise type the path into the panel's path box. On a Linux desktop "
         "they can simply open the PNGs with any image viewer, or run: xdg-open pd/work/team05/stage_capture_*/cts.png. "
         "For an interactive view (zoom, layers) they can use OpenInKLayout from the steps slide, which needs X11 or VNC. "
         "If ./cn pictures says no run found, ./cn lab08 did not finish: look at the last lines of its output.",
         cadence="Cadence flow: no ./cn pictures; take screenshots in the Innovus GUI."),
      C("Lab 8 pictures: what to look for", [
          "floorplan: the die, the core inside it, pins on the edges",
          "pdn: power straps and the rail in every row",
          "placement: cells in rows, gaps for later fill",
          "clock_after_cts: each orange buffer feeds nearby flops",
          "60% run: smaller die, cells packed closer, check skew"],
        "Give teams these five things to check, one per picture. The point is to connect each picture to a number in "
        "their results: die area and utilisation to the floorplan, skew to the clock tree. Ask each team to keep the "
        "clock_after_cts picture for their capstone talk on Day 3. The results.txt file in the same folder has the "
        "same numbers per stage, ready to paste into a lab sheet."))

edit("Day 2", "Lab 8 brief: your CPU8-X to CTS",
     you=["Run to CTS at 40% utilisation", "./cn pictures lab08, download the PNGs",
          "Change FP_CORE_UTIL to 60, run again", "Compare die area, skew, slack"])

# ============================================================================ DAY 3
after("Day 3", "Your CPU8-X routed",
      P("The clock nets after routing", "clock_routed.png",
        "Mentor's MUL_IMPL 1 run, final DEF: every routed wire dim, the clock wires bright yellow, buffers orange",
        "Same design, after detailed routing. All signal wires are drawn dim grey; the clock nets are drawn in bright "
        "yellow over them. Follow one branch: from the clk pin at the bottom edge, up to the root buffer in the middle, "
        "out to each of the eight leaf buffers (orange), then short stubs to each flip-flop (blue). The router builds "
        "the clock first and keeps it on its own tracks, which is why it looks like a tree of straight segments. "
        "Picture made by ./cn pictures lab09 (clock_routed.png)."))

PIC09 = ["$ ./cn pictures lab09",
         "== Pictures of lab09_m1_p10p0 (about 30 s)",
         "== Clock tree pictures (the clock nets in bright colours)",
         "   pd/work/team05/stage_capture_lab09_m1_p10p0/",
         "      clock_after_cts.png   clock_before_cts.png   clock_routed.png",
         "      cts.png   floorplan.png   gds.png   pdn.png   placement.png",
         "      results.txt   routing.png",
         "",
         "$ cat pd/work/team05/stage_capture_lab09_m1_p10p0/results.txt"] + cap("results09.txt", 2, 9)
after("Day 3", "Lab 9 steps",
      LS("Lab 9 pictures: what to do", [
          "# 1. After ./cn lab09 has finished (10 to 15 minutes):",
          "./cn pictures lab09",
          "# 2. Folder: pd/work/team05/stage_capture_lab09_m1_p10p0/",
          "#    adds routing.png, gds.png, clock_routed.png",
          "# 3. Download the .png files and results.txt (MobaXterm",
          "#    file panel, right-click, Download)",
          "# 4. Put gds.png, clock_routed.png and results.txt",
          "#    in your capstone talk"],
         "Same step as Lab 8, run after Lab 9. The folder now also has routing, gds and the routed clock. If the team "
         "re-ran with --period=11, the folder name ends in p11p0 and ./cn pictures picks the latest run automatically. "
         "To picture another variant, add --choice=0, 1 or 2. results.txt is a one-page summary of the run, stage by "
         "stage: it is the easiest way to fill in the lab sheet and the capstone slide.",
         cadence="Cadence flow: screenshots from Innovus; view the GDS in KLayout."),
      O("What you will see: ./cn pictures lab09", PIC09 + ["   ..."],
        "Real output from the mentor's MUL_IMPL 1 run, team id shown as team05. results.txt continues with wirelength, "
        "vias, DRC, setup and hold slack after routing, power, and the Magic, KLayout and LVS results: the next slide."),
      O("What you will see: sign-off in results.txt", cap("results09.txt", 9, 21),
        "The second half of results.txt for the mentor's MUL_IMPL 1 run. Every DRC count is 0 and LVS matches. "
        "Setup slack after routing at the worst corner is −0.07 ns: the slow corner, ss at 100 °C and 1.60 V, misses "
        "10 ns by 72 picoseconds. At the typical corner the same design has +3.5 ns. This is the Lab 9 exercise: "
        "relax the clock with --period=11, or find the path in the max.rpt of the slow corner and shorten it.",
        cap="pd/work/<id>/stage_capture_lab09_m1_p10p0/results.txt (mentor, MUL_IMPL 1)"),
      O("What you will see: timing at every corner", [
          "$ less pd/work/team05/runs/lab09_m1_p10p0/55-openroad-stapostpnr/summary.rpt",
          "",
          "Corner             Hold worst slack   Setup worst slack   Setup violations",
          "nom_tt_025C_1v80        0.3068              3.5234               0",
          "nom_ss_100C_1v60        0.8592             -0.0082               2",
          "nom_ff_n40C_1v95        0.1074              4.7478               0",
          "max_ss_100C_1v60        0.8635             -0.0720               8",
          "min_ss_100C_1v60        0.8547              0.0539               0",
          "Overall                 0.1059             -0.0720              10",
          "",
          "$ tail -1 .../70-netgen-lvs/reports/lvs.netgen.rpt",
          "Final result: Circuits match uniquely.",
          "$ cat .../76-misc-reportmanufacturability/*.rpt",
          "Antenna: Passed   LVS: Passed   DRC: Passed"],
        "The post-route timing summary, shortened to five of the nine corners and four of its columns. Each corner "
        "name is the parasitic extraction (nom, min or max wires) plus the transistor corner (tt typical, ss slow, ff "
        "fast), the temperature and the supply. Only the slow-slow corners miss setup; hold is met everywhere. "
        "The last lines are the LVS verdict and the manufacturability summary: what a team needs to see before they "
        "call the GDS clean.", cap="mentor, MUL_IMPL 1, shortened"))

edit("Day 3", "Lab 9 brief: a clean GDS",
     you=["Run the full flow", "Read DRC, LVS and timing", "If setup fails: relax --period or fix the RTL",
          "./cn pictures lab09, download the PNGs"])

edit("Day 3", "The finished GDS",
     b=["All layers, ready for the foundry", "This file is what tapeout means",
        "Yours: pd/work/<id>/runs/<tag>/final/gds/", "Picture: ./cn pictures lab09 → gds.png"])

edit("Day 2", "Demo: CPU8 in UVM and Crucible",
     n=DAYS["Day 2"]["sessions"][1]["segments"][-1][3][0]["n"].replace(NO_MACHINE, "") +
       " This demo runs on the Ignytion IO mentor's own laptop, so connect that laptop to the projector, or bring "
       "screenshots of one passing and one failing run on the USB stick as a fallback.")

# ============================================================================ abbreviations
ABBR = {
    "ALU": "arithmetic logic unit", "AR": "address register", "ASIC": "application-specific integrated circuit",
    "ATPG": "automatic test pattern generation", "CDC": "clock domain crossing", "CPU": "central processing unit",
    "CTS": "clock tree synthesis", "DEF": "design exchange format: placed and routed layout",
    "DFT": "design for test", "DRC": "design rule check", "ECO": "engineering change order",
    "EDA": "electronic design automation", "EM": "electromigration (wires wearing out under current)",
    "FSM": "finite state machine", "GDS": "GDSII: the layout file sent to the foundry",
    "GDSII": "graphic design system II: the layout file sent to the foundry", "GUI": "graphical user interface",
    "IR": "IR drop: supply voltage lost in the power grid (current × resistance)",
    "ISA": "instruction set architecture", "JSON": "JavaScript Object Notation (results files)",
    "LEC": "logic equivalence checking", "LEF": "library exchange format: cell outlines and pins",
    "LVS": "layout versus schematic", "MPW": "multi-project wafer", "NDA": "non-disclosure agreement",
    "OCV": "on-chip variation", "PC": "program counter", "PDK": "process design kit",
    "PDN": "power distribution network", "PNG": "portable network graphics (a picture file)",
    "PPA": "power, performance, area", "PPACT": "power, performance, area, cost and time",
    "RAM": "random-access memory", "RTL": "register transfer level",
    "SDC": "Synopsys design constraints: clocks, delays, exceptions", "SDF": "standard delay format",
    "SPEF": "standard parasitic exchange format: wire R and C", "STA": "static timing analysis",
    "SVA": "SystemVerilog assertions", "SVG": "scalable vector graphics (a picture file)",
    "TNS": "total negative slack", "USB": "universal serial bus", "UVM": "Universal Verification Methodology",
    "VNC": "virtual network computing (remote desktop)", "WNS": "worst negative slack",
    "X11": "X Window System: Linux windows shown remotely", "SKY130": "SkyWater 130 nm open PDK",
    "MUL_IMPL": "multiplier choice: 0 software, 1 iterative, 2 single-cycle",
    "FP_CORE_UTIL": "floor-plan core utilisation: % of core area used by cells",
    "ss": "slow-slow transistor corner", "tt": "typical-typical transistor corner",
    "ff": "fast-fast transistor corner", "nom": "nominal wire parasitics (also min, max)",
}
IR_CPU = "instruction register (in the CPU)"
PATTERN = re.compile(r"(?<![\w/])(" + "|".join(sorted(map(re.escape, ABBR), key=len, reverse=True)) + r")(?![\w])")


def slide_text(x):
    parts = [x.get("t", "")]
    for key in ("b", "you", "done", "files", "cap"):
        v = x.get(key)
        if isinstance(v, str): parts.append(v)
        elif isinstance(v, list): parts += [s for s in v if isinstance(s, str)]
    if x.get("goal"): parts.append(x["goal"])
    return "\n".join(parts)


def abbreviations(text):
    found = []
    for m in PATTERN.finditer(text):
        a = m.group(1)
        if a in ("ss", "tt", "ff", "nom") and not re.search(r"(nom|min|max)_(ss|tt|ff)|\b(ss|tt|ff) corner", text):
            continue
        if a not in found: found.append(a)
    for m in re.finditer(r"\b(nom|min|max)_(ss|tt|ff)_", text):
        for a in (m.group(1) if m.group(1) == "nom" else None, m.group(2)):
            if a and a not in found: found.append(a)
    if "GDSII" in found and "GDS" in found: found.remove("GDS")
    return found


def meaning(a, day):
    return IR_CPU if (a == "IR" and day == "Day 1") else ABBR[a]


for day, spec in DAYS.items():
    used = []
    for sess in spec["sessions"]:
        for seg in sess["segments"]:
            for x in seg[3]:
                found = abbreviations(slide_text(x) + "\n" + x["n"])
                if found:
                    x["n"] += "\n\nAbbreviations: " + "; ".join(f"{a} = {meaning(a, day)}" for a in found) + "."
                used += [a for a in found if a not in used]
    for sess in spec["sessions"]:
        used += [a for a in abbreviations(sess["title"] + "\n" + "\n".join(s[2] for s in sess["segments"])) if a not in used]
    if "GDSII" in used and "GDS" in used: used.remove("GDS")
    rows = sorted(used, key=str.lower)
    nch = -(-len(rows) // 20); per = -(-len(rows) // nch)
    chunks = [rows[i:i + per] for i in range(0, len(rows), per)]
    last = spec["sessions"][-1]["segments"][-1][3]
    for j, ch in enumerate(chunks, 1):
        last.append(dict(k="G", t=f"{day} glossary" + (f" ({j} of {len(chunks)})" if len(chunks) > 1 else ""),
                         b=[(a, meaning(a, day)) for a in ch],
                         n="Every abbreviation used on today's slides, for reference after the session. The presenter "
                           "notes of each slide also expand the abbreviations that slide uses. Leave this up during the "
                           "clinic, or print it as a handout."))
