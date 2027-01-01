# CS4 demo: the Pentium division bug

Python only: `python3 fdiv_demo.py` (also `--random 20000`, `--directed 20000`, `--check-table`, or any two integers)

Assertion demo, a small SystemVerilog divider with the good and the faulty table. Run it in this folder:

    verilator --binary --assert --timing -Wno-fatal tb_srt_div.sv srt_div.sv && ./obj_dir/Vtb_srt_div
    xrun -sv tb_srt_div.sv srt_div.sv          # expected to work; not yet run on Xcelium

Add `+A=22 +B=7` to try other numbers. Tested on Verilator 5.020. A teaching model, not Intel's circuit.
