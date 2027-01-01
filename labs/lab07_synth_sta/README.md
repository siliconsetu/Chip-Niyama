# Lab 7: synthesis and timing

**When:** Day 5 S4 · 55 min, with the quiz

**Goal:** Synthesise your CPU8-X on SKY130, read the timing before layout, and prove that the netlist equals your RTL.

**Cadence flow (the college's server):** `./cn lab07` runs Genus, then Conformal LEC. It prints the report folder: `synth/timing.rpt` is the worst path, `synth/area.rpt` the area, `lec/` the proof. `lec_nonequivalent` must be 0. Genus reads the typical corner here; Tempus checks the slow corner in Lab 9. The steps below are the same; the report paths and the mentor's cell counts are for the open-source flow (LibreLane: Yosys and OpenSTA).

## Steps
```bash
./cn lab07                    # 10 ns clock
./cn lab07 --period=5        # tighten the clock until setup fails
Read pd/work/<id>/runs/<tag>/*sta*/ reports: the worst path, start and end points
```

## Done when
* Same `cells` and `cell_area_um2` as the mentor for your choice
* Your fastest clock with setup WNS >= 0, and which path limits it

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.

## To discuss
Compare with Lab 3's estimate: what did ABC's logic delay leave out?
