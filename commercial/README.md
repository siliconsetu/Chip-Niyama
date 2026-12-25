# Phase B: the same labs on Cadence tools

**Status: UNTESTED first cut.** These scripts were written for the college's Cadence installation and
have not been run on Cadence tools yet (we have no access to their servers). Only the `./cn`
plumbing was checked, with a stand-in for `xrun`. Plan a pilot on site before the event (see the
plan deck). The open-source flow (Phase A) is unchanged and stays the fallback: `./cn flow open`.

```bash
./cn flow cadence        # Labs 1 and 4 to 9 and the capstone now use Cadence tools
./cn lab04               # same commands as before
./cn flow open           # back to the tested open-source flow at any time
```

Cadence results are recorded as `lab04c`, `lab07c` ... next to the open-source `lab04`, `lab07`, so
one results deck shows both. Mentor reference for the Cadence flow, on the college server:
`CN_FLOW=cadence bash mentor/run_reference.sh --pd`.

## Tool for each lab

| Lab | Open-source (Phase A, tested) | Cadence (Phase B, untested) | Script |
|---|---|---|---|
| 1 Kit check, regression | Icarus, Verilator | Xcelium `xrun` | `cn_cadence.py` |
| 2 Spec, 3 trade-off | draw.io, WaveDrom, Python, Yosys | same (no Cadence tool needed) | `cn` |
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

Every run writes inside the participant's own folder (`.cn/cds/<id>/`), so 12 teams can share one server.
