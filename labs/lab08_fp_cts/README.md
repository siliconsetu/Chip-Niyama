# Lab 8: floor plan, placement, clock tree

**When:** Day 2 S4 · 55 min

**Goal:** Take your variant through floor plan, power grid, placement and CTS.

## Steps
```bash
./cn lab08
Edit pd/configs/base.json: FP_CORE_UTIL 40 -> 60, run again: what changes?
./cn pictures lab08            # floor plan, power grid, placement, clock tree pictures
View in KLayout: cd pd/work/<id> && python3 -m librelane --dockerized --last-run --flow OpenInKLayout config_m<N>.json
```

### The pictures step, in plain words
1. Wait until `./cn lab08` has finished, then run `./cn pictures lab08` (about 30 s, needs Docker; changes nothing in your run).
2. It prints the folder it wrote, for example `pd/work/team05/stage_capture_lab08_m1_p10p0/`. Inside: one PNG per stage
   (floorplan, pdn, placement, cts), the clock tree drawn in bright colours
   (clock_before_cts, clock_after_cts) and results.txt (the numbers per stage).
3. Copy the folder to your laptop: in MobaXterm, go to that folder in the left-hand file panel, select the files,
   right-click, Download. Open the PNGs with any picture viewer (.svg files, made when Pillow is missing, open in a browser).
4. Compare with the mentor's pictures in the anchor deck. Cadence flow: there is no `./cn pictures`; take screenshots in Innovus.

## Done when
* Clock skew and utilization within a few % of the mentor's run
* A screenshot of your placed design with the clock tree

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.
