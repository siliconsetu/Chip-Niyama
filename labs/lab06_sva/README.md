# Lab 6: assertions

**When:** Day 5 S1 · 10:00 to 10:40 (40 min, with the quiz), after 40 min of concepts and 20 min of demos

**Goal:** Turn two sentences of the spec into assertions, and let them catch a bug that the testbench misses.

## Steps
Edit `design/cpu8x/sva/cpu8x_sva.sv`. A1 to A4 are done. Write the part for your multiplier:
* **A5, latency** (15 min): MUL takes exactly 8 cycles in S_MUL (MUL_IMPL 1), or goes straight back to fetch (MUL_IMPL 2)
* **A6, result** (10 min): when MUL ends, C is the low byte of A x B and carry is 1 when the product is more than 255
```bash
./cn lab06                    # your design first, then labs/lab06_sva/suspect/ (10 min)
./cn show lab06
```
Teams with MUL_IMPL 0 write A5 in the `g_iter` part: the suspect is always an iterative design.

## Done when
* `own_design_clean yes`
* `suspect_caught yes: a_mul_latency` (the suspect takes 9 cycles, the spec says 8, and its testbench still passes)

Results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`).

## Finished early, or at home
* `labs/lab06_sva/extension/README.md`: two more rules, then break your design on purpose
* `labs/lab_uvm/README.md`: write a UVM sequence

## To discuss
The kit's assertions use `$past()`, so they run on Verilator 5.020 as well. In Xcelium you may also write A5 forwards: `(state == S_DEC && ir == OP_MUL) |=> (state == S_MUL)[*8] ##1 (state == S_FETCH)`.
