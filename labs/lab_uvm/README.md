# UVM self-study: run the bench, then add a sequence

**When:** self-study, about 30 min, after the demo in Day 5 S1: in the clinic, or at home. Not part of a timed session

**Goal:** Run the bench from the demo, find each part in the code, and write the sequence that finds the bug the random test misses. In the demo you saw the mentor's sequence find it. Here you write your own.

| Part | File in `labs/lab_uvm/tb/` | Class |
|---|---|---|
| Sequence and sequencer | `cpu8x_uvm_pkg.sv`, `../corner_seq.svh` | `cpu8x_rand_seq`, `cpu8x_corner_seq` |
| Driver | `cpu8x_uvm_pkg.sv` | `cpu8x_driver` |
| Monitor | `cpu8x_uvm_pkg.sv` | `cpu8x_monitor` |
| Scoreboard | `cpu8x_uvm_pkg.sv`, with the model in `cpu8x_pkg.sv` | `cpu8x_scoreboard` |

## Steps
```bash
cd ~/Chip-Niyama
bash labs/lab_uvm/run.sh                    # 1. random test on your own Lab 4 RTL (5 min)
bash labs/lab_uvm/run.sh random suspect     # 2. random test on a colleague's core: PASS. Look at the COVER line (5 min)
nano labs/lab_uvm/corner_seq.svh            # 3. fill in the three TODOs (10 min)
bash labs/lab_uvm/run.sh corner suspect     # 4. your sequence on the colleague's core (5 min)
bash labs/lab_uvm/run.sh corner             # 5. your sequence on your own RTL (5 min)
```
The `COVER` line has one flag per product range. A 0 is a hole: no test has been there.

## Done when
* `random_mine = PASS`
* `corner_suspect = FAIL`, with a scoreboard message that names the operands
* `corner_mine = PASS` and `corner_mine_bins = 5/5`
* You can say in one sentence what is wrong with the colleague's core

Teams that chose MUL_IMPL 0 have no multiplier, so MUL must trap on their own core. Steps 1 and 5 then show 0/5 bins and PASS. Steps 2 to 4 are the same for everyone, because the colleague's core is always MUL_IMPL 1.

Results go to `results/<your-id>/labuvm_m<N>.json`. `./cn show labuvm` prints them.

## Useful options
```bash
SEED=7 COUNT=200 bash labs/lab_uvm/run.sh   # another seed, more programs
GUI=1 bash labs/lab_uvm/run.sh corner       # open SimVision (Xcelium only)
```

## If it does not run
* **Randomize or UVM licence error in Xcelium:** tell the mentor. Use the printed output on the slides and write the sequence on paper.
* **No verdict:** open the log named at the end of the output and search for `*E,` or `UVM_FATAL`.

## To discuss
* You changed one file. The driver, monitor and scoreboard did not change. That is what UVM buys.
* Would more random programs have found the bug? About 7 of the 65,536 operand pairs give exactly 256.
