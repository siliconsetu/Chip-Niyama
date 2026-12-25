# Lab 7: synthesis and timing

**When:** Day 2 S3 · 50 min

**Goal:** Synthesize your CPU8-X with LibreLane (Yosys) on SKY130 and read OpenSTA's timing before layout.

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
