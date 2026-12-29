# Lab 9: routing and sign-off

**When:** Day 3 S1 · 65 min

**Goal:** Route, extract, check timing, DRC and LVS: a clean GDS.

## Steps
```bash
./cn lab09
If DRC or LVS is not zero, read the report in the run folder and fix
./cn pictures lab09              # pictures of every stage: pd/work/<id>/stage_capture_<tag>/
```

### The pictures step, in plain words
1. Wait until `./cn lab09` has finished, then run `./cn pictures lab09` (about 30 s, needs Docker; changes nothing in your run).
2. It prints the folder it wrote, for example `pd/work/team05/stage_capture_lab09_m1_p10p0/`. Inside: one PNG per stage
   (floorplan, pdn, placement, cts, routing, gds), the clock tree drawn in bright colours
   (clock_before_cts, clock_after_cts, clock_routed) and results.txt (the numbers per stage).
3. Copy the folder to your laptop: in MobaXterm, go to that folder in the left-hand file panel, select the files,
   right-click, Download. Open the PNGs with any picture viewer (.svg files, made when Pillow is missing, open in a browser).
4. Compare with the mentor's pictures in the anchor deck. Cadence flow: there is no `./cn pictures`; take screenshots in Innovus.

## Done when
* `route_drc 0`, `magic_drc 0`, `klayout_drc 0`, `lvs_errors 0`, setup and hold WNS >= 0

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.

## Mentor note: the slow corner
`setup_wns_ns` is the worst slack across all nine corners (it is set by ss_100C_1v60). In the
mentor reference at 10 ns, MUL_IMPL=1 misses by about 0.07 ns there while the typical corner has
about 3.5 ns to spare. Fixing it is the exercise: read the worst path, then either relax the clock
(`./cn lab09 --period=11`) or change the RTL, and re-run.
