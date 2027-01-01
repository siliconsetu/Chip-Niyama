# Lab 5: verification and coverage

**When:** Day 4 S4 · 65 min, after 35 min of concepts

**Goal:** Grow the testbench: random multiplies, functional coverage bins, code coverage, and one test from your own A9 test plan.

## 1. Random tests and bins (30 min)
Edit `design/cpu8x/tb/tb_cpu8x.v`:
* set `N_RANDOM` to 200
* fill in the five bins at the `TODO Lab 5` comment
```bash
./cn lab05
./cn show lab05
```

## 2. Read the coverage (15 min)
Which lines never ran, and why? Write a reason for each: a missing test, or code that this build can never reach.
* Cadence flow: open the IMC summary that `./cn lab05` names at the end. If there is no IMC report, use the simulation results and do part 3; the mentor shows the coverage on the projector.
* Open-source flow: `less design/cpu8x/coverage_annotated/cpu8x_core.v`, then search for `%000000`.

## 3. One test from your plan (10 min)
Take one row of your A9 test plan that the bench does not cover yet. Add a directed test and a bin for it. Example: products next to the carry limit.
```verilog
// in the case statement, just above "default:"
12: begin x = 51; y = 5;  end     // 255: the largest product with carry 0
13: begin x = 64; y = 4;  end     // 256: the smallest product with carry 1
```
```verilog
// with the other bins; declare bins_255 and bins_256 next to bins_ovf
if (p == 255) bins_255 = 1;
if (p == 256) bins_256 = 1;
```
Add the two bins to the `func_bins_hit` line and change `/5` to `/7`. The two directed tests take the place of two random ones, so the number of tests stays 228.

## 4. Results (10 min)
Compare with the mentor's run, then `./cn pack` and hand in.

## Done when
* `fails 0`, and every bin you defined is hit (5/5, or 7/7 with the example)
* Line coverage is close to the mentor's for your choice (open-source flow: 65% for MUL_IMPL 0, 80% for 1)
* You can name the row of your test plan that you turned into a test

Results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`).

## To discuss
Why can line coverage never reach 100% here? (The other multipliers' code is in the same file.)
