# Lab 3: architecture trade-off

**When:** Day 1 S3 · 30 min (+ 15 min review board)

**Goal:** Measure, don't guess: cycles from a model, area and logic delay from Yosys on SKY130, for all three multipliers.

## Steps
```bash
./cn lab03                    # writes arch/out/ppa_table.csv
python3 arch/cycle_model.py --x 200 --y 3   # try other operands
./cn choose 0|1|2            # your team's decision
```

## Done when
* Your table equals the mentor's (same tools, same netlists)
* A written reason for your choice: cycles x delay, area, and what the spec needs

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.

## To discuss
Surprise to discuss: the iterative unit adds 20 flip-flops, so it is not much smaller than the single-cycle multiplier at 8 bits. At 32 bits the answer flips.
