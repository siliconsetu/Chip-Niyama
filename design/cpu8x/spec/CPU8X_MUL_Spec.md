# CPU8-X: MUL instruction specification (Lab 2)

Team: ________  Multiplier choice (MUL_IMPL): ___  Reviewed by team: ________

Fill every section and delete each TODO line. `./cn lab02` checks this file.

## 1. Purpose
TODO: one paragraph. Why add MUL to CPU8? Which programs get faster, and by how much (use Lab 3 later)?

## 2. Instruction encoding
TODO: opcode byte (0x0A), length in bytes, which registers it reads and writes. Draw the byte layout.

## 3. Behaviour
TODO: exact result: C <= low byte of A x B. What happens to A, B and D? What if MUL_IMPL = 0?

## 4. Flags
TODO: when is carry set? Give three examples (no overflow, overflow, 0 x anything).

## 5. Timing
TODO: cycles per MUL for your choice, from decode to the next fetch. Paste the WaveDrom picture (spec/mul_timing.json).

## 6. Interface and reset
TODO: which ports change (none should). Reset value of every new register.

## 7. Verification hooks
TODO: three checks a verifier must write from this spec (they become your Lab 5 tests and Lab 6 assertions).
