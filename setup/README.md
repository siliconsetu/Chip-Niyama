# Setting up a machine

One clone gets everything: all labs, all scripts, the decks.

```bash
git clone <repo-url> ~/Chip-Niyama && cd ~/Chip-Niyama
bash setup/install_ubuntu.sh          # once per machine (needs internet)
source ~/cn-venv/bin/activate
./cn setup team05                     # your id: team01 ... team12 (mentors: mentor)
./cn check                            # every line should say a version, "present" or "found"
```

## No internet (lab server or laptop)
The USB drive has the same repo as a zip plus the large downloads:

| File on the USB | What to do |
|---|---|
| `Chip-Niyama_student.zip` | `unzip Chip-Niyama_student.zip -d ~` (same folders as the git clone) |
| `librelane-3.0.17-image.tar` | `docker load -i librelane-3.0.17-image.tar` |
| `sky130-ciel.tar.gz` | `tar xzf sky130-ciel.tar.gz -C ~` (creates `~/.ciel`) |
| `wheels/` | `pip install --no-index -f wheels librelane==3.0.17 python-pptx` |
| `apt-debs/` | `sudo dpkg -i apt-debs/*.deb` (Icarus, Verilator, Yosys, GTKWave for Ubuntu 24.04) |

The mentor builds the USB kit with `bash tools/make_release.sh --usb` on a machine with internet.

## Versions we test with
Ubuntu 24.04 packages: Icarus 12.0, Verilator 5.020, Yosys 0.33. LibreLane 3.0.17 (Docker), SKY130A with `sky130_fd_sc_hd`.
Lab 6 assertions are written with `$past()` so they also run on Verilator 5.020.
