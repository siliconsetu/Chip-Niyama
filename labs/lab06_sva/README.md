# Lab 6: SVA assertions (1-hour session)

**When:** Day 2 S2 · concept 20, demo 10, lab 30

**Goal:** Turn the spec into assertions; let them catch a bug the testbench misses. Replaces Jasper formal in this program.

## Steps
```bash
Demo (mentor): A1 to A4 in design/cpu8x/sva/cpu8x_sva.sv, how bind works, one assertion failing
You: write A5 (latency) and A6 (result) for your choice
./cn lab06                    # your design, then labs/lab06_sva/suspect/
```

## Done when
* `own_design_clean yes`
* `suspect_caught yes: a_mul_latency` (the suspect takes 9 cycles; the spec says 8; its testbench still passes)

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.

## To discuss
Assertions are written with $past() so they run on Verilator 5.020; `##[m:n]` sequences need Verilator 5.052 or a commercial simulator.
