# Lab 5: verification and coverage

**When:** Day 2 S1 · 55 min

**Goal:** Grow the testbench: random multiplies, functional coverage bins, line coverage.

## Steps
```bash
design/cpu8x/tb/tb_cpu8x.v: set N_RANDOM to 200 and fill the five bins (TODO)
./cn lab05
Open design/cpu8x/coverage_annotated/cpu8x_core.v: which lines never ran (%000000)?
```

## Done when
* `fails 0`, `func_bins_hit 5/5`, line coverage close to the mentor's for your choice (65% m0, 80% m1)

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.

## To discuss
Why can line coverage never reach 100% here? (The other multiplier's code is in the same file.)
