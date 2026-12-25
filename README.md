# Chip Niyama: The Art and Discipline of Taking Code to Silicon

A 3-Day Bootcamp for Faculty on Spec to GDSII · Silicon Setu · Ignytion IO · Bharath Semiconductor Society

**One clone has everything:** every lab, the design, the scripts, the decks.
No internet? The USB drive has the same repo as a zip (`setup/README.md`).

```bash
git clone <repo-url> ~/Chip-Niyama && cd ~/Chip-Niyama
bash setup/install_ubuntu.sh && source ~/cn-venv/bin/activate     # once per machine
./cn setup team05          # your id
./cn check                 # tools, PDK
./cn lab01                 # ... lab09, capstone
```

Every lab ends by writing `results/<your-id>/<lab>.json`. The mentor's reference run is in
`results/mentor/` in the same format; the results deck puts them side by side.

## The design: CPU8-X
CPU8 (8-bit multi-cycle CPU, 10-opcode ISA, 256-byte memory) plus a `MUL` instruction.
Each team picks the multiplier (`./cn choose 0|1|2`) and carries it to GDS:

| MUL_IMPL | Multiplier | Cycles, 15 x 17 program | Area (Yosys, SKY130) |
|---|---|---|---|
| 0 | software loop (no hardware) | 475 | 3533 um² |
| 1 | iterative shift-add, 8 cycles | 38 | 4706 um² |
| 2 | single-cycle | 30 | 5384 um² |

## Labs
| Lab | Day / slot | What | Tools (open-source flow) |
|---|---|---|---|
| 1 | D1 S1 | Kit check | Icarus, Verilator, Yosys |
| 2 | D1 S2 | MUL spec, block diagram, timing diagram | draw.io, WaveDrom |
| 3 | D1 S3 | Architecture trade-off: cycles, area, delay | Python cycle model, Yosys + SKY130 |
| 4 | D1 S4 | RTL: implement MUL | Verilator lint, Icarus |
| 5 | D2 S1 | Random tests, functional and line coverage | Verilator coverage |
| 6 | D2 S2 | SVA assertions (1-hour session) | Verilator --assert |
| 7 | D2 S3 | Synthesis and timing before layout | LibreLane: Yosys, OpenSTA |
| 8 | D2 S4 | Floor plan, placement, clock tree | LibreLane: OpenROAD, KLayout |
| 9 | D3 S1 | Routing, DRC, LVS, sign-off timing | LibreLane: OpenROAD, Magic, KLayout, Netgen |
| Capstone | D3 S2–S4 | Own variant, own clock, GDS, 10-minute talk | all |

Guides: `labs/<lab>/README.md`. Decks: `decks/`.

## Folders
| Folder | What |
|---|---|
| `cn` | the one command for all labs |
| `design/cpu8x/` | RTL (starter), programs, testbench, assertions, spec template |
| `arch/` | cycle model, reference netlists for Lab 3 |
| `pd/` | LibreLane config, SDC, pin order, stage capture |
| `labs/` | one guide per lab |
| `results/` | `mentor/` reference results; each team's folder appears when it runs a lab |
| `tools/` | results deck, release and USB zips |
| `decks/` | anchor decks for Days 1 to 3 |
| `commercial/` | Phase B: the same labs on Synopsys and Cadence tools (after the college confirms licences) |
| `mentor/` | **mentors only**: reference RTL, testbench, assertions, spec, seeded bug, reference run. Not in the student zip |

## Collecting results
Teams: `./cn pack` and hand over `results_<id>.zip`. Mentor: drop the zips in `results/inbox/`, then `./cn results`
builds `decks/Chip_Niyama_Lab_Results.pptx` (mentor row first, mismatches in red).
