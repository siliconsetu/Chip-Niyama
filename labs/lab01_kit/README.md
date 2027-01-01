# Lab 1: EDA lab setup

**When:** Day 1 S2 · 11:50 to 12:40 (50 min, with the brief, the course space and a short quiz)

**Goal:** Prove that your login, your workspace and the tools work, and that CPU8 passes its regression. Every later lab uses this setup.

Both people in a pair do steps 1 to 3, each in their own login. One person hands in.

## 1. Log in
MobaXterm: **Session**, then **SSH**. Enter the server address (on the board) and your username. Keep **X11-Forwarding** ticked.
```bash
bash                         # only if the prompt ends in %
cd ~/Chip-Niyama && ls       # the kit: no such folder? ask a mentor
```

## 2. Name your team and run
```bash
./cn setup team05            # your team number, team01 to team15. Once
./cn flow cadence            # use the Cadence tools. Once
./cn lab01                   # tool versions, then 28 tests in Xcelium
./cn show lab01
```
No Cadence on this machine? Use `./cn flow open`. Lab 1 then runs the same tests on Icarus and Verilator.

## 3. Check that windows open
```bash
echo $DISPLAY                # must not be empty
simvision &                  # a window opens: close it again, it holds a licence
```

## 4. Course space and hand-in
*(Google Classroom. If the program uses another course space, only this section changes.)*

1. In a browser on your PC, open classroom.google.com, choose **+**, then **Join class**, and type the class code from the board.
2. On the server: `./cn pack`. It writes `results_team05.zip` in `~/Chip-Niyama`. The zip holds results only.
3. In MobaXterm's left panel, right-click the zip and choose **Download**.
4. In the browser, open the Lab 1 assignment, add the zip and submit. One file for each pair.

Every later lab is handed in the same way. No internet? Give the zip to a mentor on a USB drive.

## Done when
| Line | Cadence flow | Open-source flow |
|---|---|---|
| Tools | a version number for xrun, genus, innovus, tempus, lec | a version, `present` or `found` |
| Tests | `tests 28`, `fails_xcelium 0` | `tests 28`, `fails_iverilog 0`, `fails_verilator 0` |
| Cycles | `cycles_fib14 548` | `cycles_fib14 548` |

`imc` may show an older release than Xcelium (it matters in Lab 5) and `pegasus` may be missing (it matters at the end of Lab 9). Neither stops you today.

## If it does not work
| You see | Do this |
|---|---|
| `command not found` | type `bash`, then `source ~/.bashrc` |
| a licence error | wait a minute and run again, then tell a mentor |
| `Permission denied` | you are in another login's folder: `cd ~/Chip-Niyama` |
| `cannot open display` | log in again with X11-Forwarding ticked |
| tests fail | the kit was edited: ask a mentor for a fresh copy |

Results go to `results/<your-id>/` in the same format as the mentor's (`results/mentor/`).

## To discuss
The design and the tests are known to be good. So what does a failure in Lab 1 tell you? And from Lab 4 on?
