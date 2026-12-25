# Lab 9: routing and sign-off

**When:** Day 3 S1 · 65 min

**Goal:** Route, extract, check timing, DRC and LVS: a clean GDS.

## Steps
```bash
./cn lab09
If DRC or LVS is not zero, read the report in the run folder and fix
bash pd/capture_stages.sh <tag>   (inside the LibreLane shell) for pictures of every stage
```

## Done when
* `route_drc 0`, `magic_drc 0`, `klayout_drc 0`, `lvs_errors 0`, setup and hold WNS >= 0

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.

## Mentor note: the slow corner
`setup_wns_ns` is the worst slack across all nine corners (it is set by ss_100C_1v60). In the
mentor reference at 10 ns, MUL_IMPL=1 misses by about 0.07 ns there while the typical corner has
about 3.6 ns to spare. Fixing it is the exercise: read the worst path, then either relax the clock
(`./cn lab09 --period=11`) or change the RTL, and re-run.
