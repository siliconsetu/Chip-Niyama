# Lab 6 extension: two more rules, then break it on purpose

**When:** self-study, about 20 minutes: if you finish Lab 6 early, in the clinic, or at home · only after `./cn lab06` shows `own_design_clean yes` and `suspect_caught yes`

## 1. Two more rules (10 min)
Add these to `design/cpu8x/sva/cpu8x_sva.sv`, above the line that starts with `generate`. Write each one yourself before you look at the hint.

* **A7:** A and B do not change while the CPU is multiplying.
* **A8:** carry changes only after an ADD or a MUL.

Hint for A7: `state == S_MUL |=> $stable(...)`. Hint for A8: `$changed(carry) |-> $past(ir) == ...`. The ADD opcode is `8'h05`.

Run `./cn lab06` again. Your design must stay clean.

## 2. Break it on purpose (10 min)
An assertion that has never failed has not been tested. Save your RTL, break one line, and say which assertion will fire **before** you run.
```bash
cp design/cpu8x/rtl/cpu8x_core.v /tmp/$USER.good.v
nano design/cpu8x/rtl/cpu8x_core.v        # make ONE change from the table
./cn lab06                                 # own_design_clean: which rule fired?
cp /tmp/$USER.good.v design/cpu8x/rtl/cpu8x_core.v
```
| Change | Your prediction | What fired |
|---|---|---|
| In `OP_DEC`, add `carry <= 1'b0;` | | |
| Delete the line `out_valid <= 1'b0;` just below `end else begin` | | |
| MUL_IMPL 1 only: `mcnt == 3'd7` becomes `mcnt == 3'd6` | | |

**Put the good file back**, run `./cn lab06` once more, and check that it is clean. Lab 7 (Day 5 S4) synthesises this file.
