# Lab 1: kit check

**When:** Day 1 S1 · 35 min

**Goal:** Prove the machine is ready: tools present, the PDK found, the CPU8 regression passing.

## Steps
```bash
./cn setup teamNN            # once: your team id
./cn lab01
```

## Done when
* Every tool line shows a version, `present` or `found`
* `fails_iverilog 0` and `fails_verilator 0`, `cycles_fib14 548` (same as the mentor)

The results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`). `./cn show` prints yours.

## To discuss
Open the waveform: `cd design/cpu8x && iverilog -g2012 -DMUL_IMPL=0 -o sim tb/tb_cpu8x.v rtl/*.v && vvp sim` then add `$dumpvars` if you want a VCD for GTKWave.
