# Lab 3: architecture trade-off

**When:** Day 1 S4 · 16:00 to 16:35 (35 min), then A2, the architecture review board

**Goal:** Compare cycles, area and time for three multipliers with real numbers, and choose the one your team will build.

## Steps, on a laptop
Open `lab03_laptop.html` in any browser (no internet needed), or run `python lab03_laptop.py`. Fill in the team sheet as you go.

1. Guess the cycles for 15 x 17, then read the table (8 min)
2. Swap the operands: 200 x 3, then 3 x 200 (5 min)
3. Move the slider to 20% and read the speed-up (6 min)
4. Three customers: which multiplier fits each? (8 min)
5. Choose, and write one sentence with a number in it (8 min)

After the review board, both people in the pair record the choice, each in their own login:
```bash
./cn choose 1                # 0 software, 1 iterative, 2 single-cycle
```

## Optional, on the server
```bash
python3 arch/cycle_model.py --x 200 --y 3    # the same model in the kit
./cn lab03                                   # measures all three; writes arch/out/ppa_table.csv
```
With Yosys the table equals the mentor's. Where there is no Yosys, or in the Cadence flow, this uses Genus; that path has not been run on the college's server yet.

## Done when
* The team sheet is filled in and one multiplier is ticked
* Your reason has a number in it: cycles x clock period, area, and what the customer needs
* `./cn choose` has been run in both logins

## To discuss
The iterative unit adds 20 flip-flops, so at 8 bits it is not much smaller than the single-cycle one. What happens at 32 bits?
