# Capstone

**When:** Day 6 S3 (50 min lab, 40 min to prepare the talk) and S4 (8 talks, one for each team of two pairs: 5 min and 2 min for questions)

**Goal:** Each pair builds its own chip: your multiplier, your fastest clean clock, your GDS, your 5-minute talk.

## Steps
```bash
./cn capstone --period=<your best>
./cn pack                     # results_<id>.zip for the mentor
```
Slides: `decks/Capstone_Template_5min.pptx`, four slides of one minute each: promise and choice, how we know it works, our chip in one picture and five numbers, how we will teach it.

## Done when
* GDS clean (DRC, LVS 0), timing met, PPA row in the results deck

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.
