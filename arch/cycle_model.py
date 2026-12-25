#!/usr/bin/env python3
"""CPU8-X cycle model (Lab 3). An instruction-set simulator that counts clock cycles
the same way the RTL does, for each multiplier choice.

  python3 arch/cycle_model.py                 # table for all three choices
  python3 arch/cycle_model.py --x 15 --y 17   # pick the multiply operands

Cycle cost per instruction (from the RTL state machine):
  1-byte ops (ADD, DEC, HALT, MUL on MUL_IMPL 2): 3   FETCH, IR, DEC
  JMPDNZ: 4      STA/STC: 5      LDA/LDB/LDD/OUT: 6
  MUL on MUL_IMPL 1 (iterative): 3 + 8 = 11
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.join(HERE, "..", "design", "cpu8x", "prog")
NAMES = {0: "software loop", 1: "iterative shift-add", 2: "single-cycle"}


def load_hex(path):
    mem, addr = [0] * 256, 0
    for line in open(path):
        line = line.split("//")[0].strip()
        if not line:
            continue
        for tok in line.split():
            if tok.startswith("@"):
                addr = int(tok[1:], 16)
            else:
                mem[addr] = int(tok, 16); addr += 1
    return mem


def run(mem, mul_impl, limit=200000):
    """Returns (cycles until halted, outputs, illegal). The count includes the HALT
    instruction and the first clock after reset, so it matches the testbench exactly."""
    pc = a = b = c = d = 0
    carry = 0; cycles = 0; outs = []
    while cycles < limit:
        op = mem[pc]
        if op == 0x05:   c = (a + b) & 0xFF; carry = int(a + b > 255); pc += 1; cycles += 3
        elif op == 0x06: d = (d - 1) & 0xFF; pc += 1; cycles += 3
        elif op == 0x09: return cycles + 4, outs, False
        elif op == 0x0A:
            if mul_impl == 0: return cycles + 4, outs, True
            p = a * b; c = p & 0xFF; carry = int(p > 255); pc += 1
            cycles += 3 + (8 if mul_impl == 1 else 0)
        elif op in (0, 1, 2, 8):
            v = mem[mem[(pc + 1) & 0xFF]]
            if op == 0: a = v
            elif op == 1: b = v
            elif op == 2: d = v
            else: outs.append(v)
            pc += 2; cycles += 6
        elif op in (3, 4):
            mem[mem[(pc + 1) & 0xFF]] = a if op == 3 else c; pc += 2; cycles += 5
        elif op == 7:
            pc = mem[(pc + 1) & 0xFF] if d != 0 else pc + 2; cycles += 4
        else:
            return cycles + 4, outs, True
        pc &= 0xFF
    raise RuntimeError("no HALT within the cycle limit")


def mul_cycles(mul_impl, x, y):
    prog = "mul_sw.hex" if mul_impl == 0 else "mul_hw.hex"
    mem = load_hex(os.path.join(PROG, prog)); mem[64], mem[65] = x, y
    cyc, outs, ill = run(mem, mul_impl)
    assert not ill and outs == [(x * y) & 0xFF], (mul_impl, x, y, outs)
    return cyc


def fib_cycles(mul_impl, n=14):
    mem = load_hex(os.path.join(PROG, "fibonacci.hex")); mem[100] = n
    return run(mem, mul_impl)[0]


def table(x, y):
    rows = []
    for m in (0, 1, 2):
        rows.append(dict(mul_impl=m, name=NAMES[m], cycles_mul=mul_cycles(m, x, y), cycles_fib14=fib_cycles(m)))
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--x", type=int, default=15); ap.add_argument("--y", type=int, default=17)
    args = ap.parse_args()
    print(f"Cycles for one multiply program ({args.x} x {args.y}) and for Fibonacci(14):")
    print(f"{'MUL_IMPL':>8}  {'choice':<22}{'cycles_mul':>11}{'cycles_fib14':>13}")
    for r in table(args.x, args.y):
        print(f"{r['mul_impl']:>8}  {r['name']:<22}{r['cycles_mul']:>11}{r['cycles_fib14']:>13}")
