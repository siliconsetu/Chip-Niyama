# Setting up a machine

For the college server and the 6-day program, start with [`SETUP_6DAY.md`](SETUP_6DAY.md). This page is the general reference.

One clone gets everything: all labs, all scripts, the decks.

```bash
git clone <repo-url> ~/Chip-Niyama && cd ~/Chip-Niyama
bash setup/install_ubuntu.sh          # once per machine (needs internet)
source ~/cn-venv/bin/activate
./cn setup team05                     # your id: team01 ... team15 (mentors: mentor)
./cn check                            # every line should say a version, "present" or "found"
```

## No internet (lab server or laptop): the lab kit
The mentor builds one kit folder on a machine with internet and Docker: `bash tools/make_release.sh --usb`
(writes `dist/usb/`, about 2.1 GB, every file under 4 GB).

| File in the kit | What it is |
|---|---|
| `Chip-Niyama_student.zip`, `Chip-Niyama_mentor.zip` | the repo (the student one has no `mentor/`) |
| `librelane-3.0.17-image.tar.gz` | the LibreLane container: Icarus, Verilator, Yosys, OpenROAD, KLayout, Magic, Netgen |
| `sky130-hd-pdk.tar.gz` | SKY130A with `sky130_fd_sc_hd` only |
| `cn-tools-conda.tar.gz` | portable Icarus, Verilator with g++, Yosys, Python: any x86-64 Linux with glibc 2.17+, no root |
| `lab_probe.sh` | read-only report on a machine: OS, resources, Docker, Cadence, licence, reachable sites |
| `lab_install.sh` | the installer below |

```bash
cd ~/kit && sha256sum -c SHA256SUMS                                   # every line OK
bash ~/kit/lab_install.sh shared ~/kit /opt/chip-niyama               # once per server (or ~/cn-shared)
bash /opt/chip-niyama/lab_install.sh user /opt/chip-niyama team05     # once per login
source ~/.bashrc && cd ~/Chip-Niyama && ./cn check
```

No root is needed. Where LibreLane is not installed, `./cn lab07` to `lab09` and `./cn pictures` run inside the
LibreLane container by themselves (Docker or Podman). `bash tools/cn_shell.sh` opens a shell in that container.
Cadence: `bash tools/cadence_find.sh` writes `commercial/cadence/cadence_env.sh` (see `commercial/README.md`).

## Versions we test with
Ubuntu 24.04 packages: Icarus 12.0, Verilator 5.020, Yosys 0.33. LibreLane 3.0.17 (Docker), SKY130A with `sky130_fd_sc_hd`.
Lab 6 assertions are written with `$past()` so they also run on Verilator 5.020.
