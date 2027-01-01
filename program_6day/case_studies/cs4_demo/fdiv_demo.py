#!/usr/bin/env python3
"""Pentium FDIV demo: a small model of a radix-4 SRT divider with the five bad table cells.

  python3 fdiv_demo.py                    the famous example, good table against faulty table
  python3 fdiv_demo.py 5505001 294911     any two positive integers
  python3 fdiv_demo.py --random 20000     random testing: how many divisions read a bad cell?
  python3 fdiv_demo.py --directed 20000   the same number of tests, aimed at the corner
  python3 fdiv_demo.py --check-table      check every table cell against the rule instead of running tests

A teaching model written from the published analyses of the bug. It is not Intel's circuit.
Needs only Python 3, no packages.
"""
import random, sys

BITS = 68                        # fraction bits kept in the partial remainder
WIDTH = BITS + 4                 # plus four integer bits, sign included
MASK = (1 << WIDTH) - 1
STEPS = 34                       # each step gives two quotient bits
# The five cells: (divisor cut to 1/16, remainder cut to 1/8). They should hold +2; the faulty chips read 0.
BAD = {(17, 23), (20, 27), (23, 31), (26, 35), (29, 39)}


def allowed(q, p8, d16):
    """The rule: after choosing digit q, the next remainder must stay within 8/3 of the divisor.
    That holds when (q - 2/3) D <= P <= (q + 2/3) D. P is somewhere in [p8, p8 + 2) eighths,
    because it is kept as sum + carry and both are cut short. D is in [d16, d16 + 1) sixteenths."""
    low = q == -2 or all(6 * p8 >= (3 * q - 2) * d for d in (d16, d16 + 1))
    high = q == 2 or all(6 * (p8 + 2) <= (3 * q + 2) * d for d in (d16, d16 + 1))
    return low and high


def reachable(p8, d16):
    return 3 * p8 < 4 * (d16 + 1) and 3 * (p8 + 2) > -4 * (d16 + 1)


def table(p8, d16, faulty):
    if not reachable(p8, d16) or (faulty and (d16, p8) in BAD):
        return 0
    return max((q for q in range(-2, 3) if allowed(q, p8, d16)), key=abs)


def signed(x, bits):
    return x - (1 << bits) if x >> (bits - 1) else x


def divide(a, b, faulty=False):
    """Return (quotient, list of quotient digits, True if a bad cell was read)."""
    ea, eb = a.bit_length() - 1, b.bit_length() - 1
    D = (b << BITS) >> eb
    s, c = (a << BITS) >> ea, 0              # the remainder, kept as sum and carry
    d16, drop = D >> (BITS - 4), BITS - 3
    quotient, digits, hit = 0, [], False
    for _ in range(STEPS):
        p8 = signed(((s >> drop) + (c >> drop)) & 127, 7)
        q = table(p8, d16, faulty)
        hit |= (d16, p8) in BAD
        digits.append(q)
        quotient = 4 * quotient + q
        m, cin = (abs(q) * D) & MASK, 0
        if q > 0:
            m, cin = ~m & MASK, 1            # subtract: add the complement, plus one
        s, c = s ^ c ^ m, (((s & c) | (s & m) | (c & m)) << 1 | cin) & MASK
        s, c = (s << 2) & MASK, (c << 2) & MASK
    return quotient / 4 ** (STEPS - 1) * 2.0 ** (ea - eb), digits, hit


def show(a, b):
    good, gd, _ = divide(a, b)
    bad, bd, _ = divide(a, b, faulty=True)
    print(f"{a} / {b}")
    print(f"  Python          {a / b:.12f}")
    print(f"  good table      {good:.12f}     a - (a/b) x b = {a - good * b:.0f}")
    print(f"  faulty table    {bad:.12f}     a - (a/b) x b = {a - bad * b:.0f}")
    if gd == bd:
        print("  no bad cell was read: both tables give the same answer")
    else:
        k = next(i for i, (x, y) in enumerate(zip(gd, bd)) if x != y)
        print(f"  first wrong digit: step {k + 1}, read {bd[k]}, should be {gd[k]}")


def trial(n, directed):
    rng, hits = random.Random(1), 0
    for _ in range(n):
        a, b = (rng.getrandbits(52) | 1 << 52 for _ in "ab")
        if directed:                         # simple fractions, nudged: divisor just under a risky edge
            b = (rng.choice([18, 21, 24, 27, 30]) << 48) - rng.randrange(1, 1 << 20)
            a = (rng.randrange(17, 32) << 48) + rng.choice([-1, 1]) * rng.randrange(1, 1 << 20)
        hits += divide(a, b, True)[2]
    print(f"{n} {'directed' if directed else 'random'} divisions: {hits} read a bad cell")


def check_table():
    cells = [(d, p) for d in range(16, 32) for p in range(-64, 64) if reachable(p, d)]
    wrong = [(d, p) for d, p in cells if not allowed(table(p, d, True), p, d)]
    print(f"{len(cells)} reachable cells checked, {len(wrong)} break the rule:")
    for d, p in wrong:
        print(f"  divisor {d / 16:.4f}  remainder {p / 8:.3f}  holds 0, should hold {table(p, d, False)}")


def main(argv):
    if argv[:1] == ["--check-table"]:
        check_table()
    elif argv[:1] in (["--random"], ["--directed"]):
        trial(int(argv[1]) if len(argv) > 1 else 20000, argv[0] == "--directed")
    elif len(argv) == 2:
        show(int(argv[0]), int(argv[1]))
    else:
        show(4195835, 3145727)


if __name__ == "__main__":
    main(sys.argv[1:])
