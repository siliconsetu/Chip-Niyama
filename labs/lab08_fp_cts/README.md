# Lab 8: floor plan, placement, clock tree

**When:** Day 2 S4 · 55 min

**Goal:** Take your variant through floor plan, power grid, placement and CTS.

## Steps
```bash
./cn lab08
Edit pd/configs/base.json: FP_CORE_UTIL 40 -> 60, run again: what changes?
View: cd pd/work/<id> && python3 -m librelane --dockerized --last-run --flow OpenInKLayout config_m<N>.json
```

## Done when
* Clock skew and utilization within a few % of the mentor's run
* A screenshot of your placed design with the clock tree

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.
