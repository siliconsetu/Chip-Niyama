# Phase B: the same labs on Cadence tools

**Status, 1 January 2027.** The scripts ran on the college's Cadence tools on 30 December 2026. The open-source
flow (Phase A) is unchanged and stays the fallback: `./cn flow open`.

| Lab | On the college's tools | Still to confirm there |
|---|---|---|
| 1, 4, 6 | passed (Xcelium, HAL) | none |
| 3 | not run | the Genus version, `genus_ppa.tcl`: run `./cn flow cadence && ./cn lab03` once. Day 1 does not depend on it: teams use the laptop version |
| 5 | coverage report not read | an IMC that matches Xcelium; the one found on the server was older |
| 7 | passed: Genus 326 cells, LEC 120 equal, 0 different (MUL_IMPL 1) | none |
| 8 | ran: 337 cells after CTS, setup +0.075 ns, hold +0.056 ns | one rerun with the latest scripts |
| 9 | ran: 337 cells, 10,549 µm of wire, routing DRC 0, skew 0.011 ns, hold +0.058 ns in Innovus and Tempus. Setup at 10 ns is on the edge: Innovus +0.008 ns, Tempus -0.006 ns. (An earlier run the same day gave 433 cells: on-chip variation was switched on only after routing, so the tool added hold buffers that were not needed.) | one rerun with the latest scripts; if setup is negative, `./cn lab09 --period=10.5` |
| 9, DRC and LVS in Pegasus | not run | needs a SKY130 Cadence kit (below) |
| UVM demo | not run on Xcelium | `mentor/lab_uvm/README.md`, 5 minutes |

```bash
./cn flow cadence        # Labs 1, 3 to 9 and the capstone now use Cadence tools
./cn lab04               # same commands as before
./cn flow open           # back to the open-source flow at any time
```

Cadence results are recorded as `lab04c`, `lab07c` ... next to the open-source `lab04`, `lab07`, so
one results deck shows both. Mentor reference for the Cadence flow, on the college server:
`bash mentor/run_reference.sh --cadence`.

## Tool for each lab

| Lab | Open-source (Phase A, tested) | Cadence (Phase B) | Script |
|---|---|---|---|
| 1 Kit check, regression | Icarus, Verilator | Xcelium `xrun` | `cn_cadence.py` |
| 2 Spec | draw.io, WaveDrom | same (no Cadence tool needed) | `cn` |
| 3 Trade-off | Python, Yosys | Python, Genus | `genus_ppa.tcl` |
| 4 RTL, lint | Verilator -Wall, Icarus | Xcelium HAL, `xrun` | `cn_cadence.py` |
| 5 Coverage | Verilator coverage | Xcelium coverage, IMC | `imc_report.tcl` |
| 6 SVA | Verilator --assert | Xcelium `-assert`, SimVision to debug | `cn_cadence.py` |
| 7 Synthesis, equivalence | Yosys (LibreLane), OpenSTA | Genus, Conformal LEC | `genus_synth.tcl`, `lec.do` |
| 8 Floor plan to CTS | OpenROAD | Innovus (`ccopt_design`) | `innovus_pnr.tcl`, `mmmc.tcl` |
| 9 Route, sign-off | OpenROAD, OpenRCX, OpenSTA, Magic, KLayout, Netgen | Innovus, Quantus (via `extractRC`), Tempus, Pegasus | `innovus_pnr.tcl`, `tempus_sta.tcl` |

Corners match the open-source flow: setup at ss_100C_1v60 and tt, hold at ff_n40C_1v95 and tt.

## What SKY130 gives and what needs a Cadence kit

| Needed by | From open_pdks SKY130A (we have it) | Needs a SKY130 Cadence kit |
|---|---|---|
| Genus, Xcelium, Conformal, Tempus | Liberty, Verilog models | — |
| Innovus | tech LEF, cell LEF, GDS | GDS layer map for `streamOut` (`CN_STREAMOUT_MAP`) |
| Quantus RC | — | `qrcTechFile` (`CN_QRC_TECH`); without it Innovus uses its own RC |
| Pegasus DRC, LVS | CDL netlists | Pegasus rule decks (`CN_PEGASUS_DRC`, `CN_PEGASUS_LVS`) |

A community kit (github.com/ravengraves/sky130_cadence) provides the map, QRC file and Pegasus decks
and was tested by its author with Pegasus, Genus, Quantus 25.1 and Innovus 20.16. Ask the college
whether it, or Cadence's own SKY130 kit, is installed. Without them, Labs 1 to 8 still run on Cadence;
Lab 9 DRC and LVS fall back to the open-source flow (Magic, KLayout, Netgen).

## Server setup (lab admin, once)

The college runs all tools on one or two shared servers, reached from lab machines with MobaXterm
(SSH with its built-in X server, so SimVision and the Innovus GUI open on the lab machine).

1. Copy the USB kit to the server (no internet needed): `Chip-Niyama_student.zip`, the SKY130A tree.
2. Put SKY130A under a shared path, e.g. `/cad/pdk/sky130A`.
3. Fill in `commercial/cadence/cadence_env.sh` from `cadence_env.sh.example` (licence, tool paths, PDK).
4. For the open-source fallback on the same server: Icarus, Verilator, Yosys from Ubuntu or RHEL
   packages (setup/README.md). LibreLane needs Docker or Nix: check with the admin.

## Each participant (on the server, in their own login)

```bash
unzip /cad/chip_niyama/Chip-Niyama_student.zip -d ~     # or: git clone /cad/chip_niyama/Chip-Niyama.git ~/Chip-Niyama
cd ~/Chip-Niyama && source commercial/cadence/cadence_env.sh
./cn setup team05 && ./cn flow cadence && ./cn lab01
```

Every run writes inside the participant's own folder (`.cn/cds/<id>/`), so 15 teams can share one server.
