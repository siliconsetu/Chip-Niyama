#!/usr/bin/env python3
"""Lab 3, Day 1 laptop version: compare three multipliers for CPU8-X. Needs only Python 3.

  python lab03_laptop.py                  the trade-off table for 15 x 17
  python lab03_laptop.py --x 200 --y 3    other operands (0 to 255)
  python lab03_laptop.py --share 20       speed-up when 20% of the original run time is multiplies

Cycles come from a model that runs the real CPU8-X programs, instruction by instruction.
Area, flip-flops and delay are reference numbers from the mentors' Yosys run on SKY130
(24 December 2026). They are synthesis estimates with no wires yet.
"""
import argparse

NAMES = ["0 software loop", "1 iterative", "2 single-cycle"]
AREA, FLOPS, DELAY = [3533, 4706, 5384], [71, 91, 71], [2.41, 2.80, 2.25]   # um2, count, ns
# mem[66] = mem[64] * mem[65], low byte
SOFT = [0x02, 65, 0x00, 66, 0x01, 64, 0x05, 0x04, 66, 0x06, 0x07, 2, 0x08, 66, 0x09]
HARD = [0x00, 64, 0x01, 65, 0x0A, 0x04, 66, 0x08, 66, 0x09]


def run(choice, x, y):
    """Run one multiply program. Returns (clock cycles, result)."""
    mem = [0] * 256
    prog = SOFT if choice == 0 else HARD
    mem[:len(prog)] = prog
    mem[64], mem[65] = x, y
    pc = a = b = c = d = out = cycles = 0
    while True:
        op, arg = mem[pc], mem[pc + 1]
        if op == 0x09:                                   # HALT, plus the first clock after reset
            return cycles + 4, out
        if op == 0x05:   c = (a + b) & 255; pc += 1; cycles += 3                 # ADD
        elif op == 0x06: d = (d - 1) & 255; pc += 1; cycles += 3                 # DEC
        elif op == 0x0A: c = (a * b) & 255; pc += 1; cycles += 3 + (8 if choice == 1 else 0)   # MUL
        elif op == 0x07: pc = arg if d else pc + 2; cycles += 4                  # JMPDNZ
        elif op == 0x04: mem[arg] = c; pc += 2; cycles += 5                      # STORE C
        else:                                                                    # LOAD A, B, D and OUT
            v = mem[arg]; pc += 2; cycles += 6
            if op == 0x00: a = v
            elif op == 0x01: b = v
            elif op == 0x02: d = v
            else: out = v


def speedup(share, factor):
    f = share / 100.0
    return 1 / ((1 - f) + f / factor)


def main():
    ap = argparse.ArgumentParser(description="Lab 3 laptop version: compare three multipliers")
    ap.add_argument("--x", type=int, default=15)
    ap.add_argument("--y", type=int, default=17)
    ap.add_argument("--share", type=float, help="percent of the original run time spent in multiplies")
    o = ap.parse_args()
    if not (0 <= o.x <= 255 and 0 <= o.y <= 255):
        ap.error("x and y must be 0 to 255: CPU8-X registers are 8 bits wide")
    if o.y == 0:
        print("Note: the software loop needs y of 1 or more. With y = 0 it goes round 256 times.\n")
    if o.share is not None and not 0 <= o.share <= 100:
        ap.error("share is a percentage, 0 to 100")
    cyc = [run(m, o.x, o.y)[0] for m in range(3)]
    print("%d x %d = %d, low byte %d\n" % (o.x, o.y, o.x * o.y, (o.x * o.y) & 255))
    print("%-16s %8s %9s %11s %9s %10s %8s" % ("multiplier", "cycles", "area um2", "flip-flops", "delay ns", "ns, delay", "ns, 10"))
    for m in range(3):
        print("%-16s %8d %9d %11d %9.2f %10.0f %8d" % (NAMES[m], cyc[m], AREA[m], FLOPS[m], DELAY[m], cyc[m] * DELAY[m], cyc[m] * 10))
    print("\nns, delay = cycles x logic delay (the best case).   ns, 10 = cycles x 10 ns, the clock we use in this course.")
    if o.share is not None:
        print("\nIf %g%% of the original run time is multiplies, the whole program speeds up by:" % o.share)
        for m in (1, 2):
            print("  %-16s %.2f times" % (NAMES[m], speedup(o.share, cyc[0] / float(cyc[m]))))


if __name__ == "__main__":
    main()
