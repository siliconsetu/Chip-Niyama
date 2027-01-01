# Setup guide for the 6-day program (4 to 9 January 2027)

For the lab admin and one mentor. Participants follow `labs/lab01_kit/README.md` and the printed Lab 1 card on Day 1.

**Deadline: Monday 4 January, 11:00.** Lab 1 starts at 11:50 and every later lab uses the same login and folder.
Finish parts 1 to 5 before the weekend is over, so that there is time for a second attempt.

| Part | Who | Time |
|---|---|---|
| 1. Check the server | admin, mentor | 15 min |
| 2. Create 30 logins | admin | 15 min |
| 3. Install the kit, once | mentor | 30 min |
| 4. Install for each login, with the Cadence settings | admin or mentor | 20 min |
| 5. Dry run, including the open points | mentor | 60 min |
| 6. Course space | mentor | 20 min |
| 7. Monday morning check | mentor | 10 min |

Names in `<angle brackets>` are yours to fill in. Do not write passwords or the server address into this repo.

## 1. Check the server
In the Cadence login that works today:
```bash
bash lab_probe.sh                  # from the kit folder: OS, disk, Docker, Cadence, licence. Changes nothing
lmstat -a -c $CDS_LIC_FILE | grep "Users of"      # seats per tool; on some servers: lmutil lmstat
```
* **Disk:** 2 GB for each login is comfortable, so about 65 GB for 30, two spares and the mentor.
* **Licences:** at most 15 pairs run at once. Ask for 15 seats of Xcelium (Labs 1, 4, 5, 6), Genus and Conformal (Lab 7), Innovus (Labs 8, 9, capstone) and Tempus (Lab 9). With fewer seats, pairs run in two turns. Xcelium HAL and assertions may need their own features.
* **MobaXterm** on every lab PC, and a web browser with internet for the course space. The server itself needs no internet.

## 2. Create 30 logins
The headcount is 30 at most. Create all 30, and two spares (31 and 32): an unused login costs nothing.
Two people form a lab pair and share a team number, but each has a login: logins 1 and 2 are team01, 3 and 4 are team02, and so on up to team15. One extra login is for the mentor.
If the college uses a central directory, create them there. On a stand-alone server, as root:
```bash
for n in $(seq -w 1 32); do useradd -m -s /bin/bash fdp$n; done      # fdp is an example name
passwd fdp01                                                         # one by one, or your usual method
```
Use `/bin/bash` as the shell. `./cn` needs bash; a csh login also works if the user types `bash` first.
Give the passwords on paper, one slip for each person.

## 3. Install the kit, once
On a machine with internet and the mentor repo, make fresh zips. Old zips from December do not have the 6-day guides or the 30 December fixes.
```bash
bash tools/make_release.sh         # dist/Chip-Niyama_student.zip and dist/Chip-Niyama_mentor.zip
```
Copy the two zips and `tools/lab_install.sh` to the server with MobaXterm, into the kit folder that holds the SKY130 file (`sky130-hd-pdk.tar.gz`). If there is no kit folder yet, build it with `bash tools/make_release.sh --usb` (about 2 GB, see `setup/README.md`).
```bash
bash <kit>/lab_install.sh shared <kit> <shared-folder>     # for example /opt/chip-niyama
```
It skips what is already there, and replaces the two zips. Every login must be able to read `<shared-folder>`.

## 4. Install for each login
Lab 1 expects `~/Chip-Niyama` to be there. Find the file the college uses to set up Cadence (a `cshrc`), then, as root:
```bash
S=<shared-folder>; C=<cadence-cshrc>
for n in $(seq 1 32); do
  u=fdp$(printf %02d $n); t=team$(printf %02d $(( (n+1)/2 )))
  su - $u -c "bash $S/lab_install.sh user $S $t && cd ~/Chip-Niyama && bash tools/cds_from_csh.sh $C && ./cn flow cadence" > /tmp/install_$u.log 2>&1
  echo "$u $t $(su - $u -c 'cd ~/Chip-Niyama && ./cn flow' | tail -1)"
done
```
Try it with one login first (`seq 1 1`) and run Lab 1 there before you do the rest.

* `cds_from_csh.sh` turns the college's csh settings into bash settings and adds them to `~/.bashrc`. This was the missing step on 30 December.
* If Cadence is set up with `module load` or in bash, leave that command out, put the same line in `~/.bashrc`, and run `bash tools/cadence_find.sh`.
* **An old `~/Chip-Niyama` is never replaced.** Rename it first: `mv ~/Chip-Niyama ~/Chip-Niyama_dec`.
* The mentor login gets the mentor kit: `bash $S/lab_install.sh user $S mentor mentor`. Other logins must not be able to read that folder (`chmod 700 ~`), and take `Chip-Niyama_mentor.zip` out of `<shared-folder>` afterwards: it holds the answers.

## 5. Dry run
In one participant login:
```bash
cd ~/Chip-Niyama && ./cn check && ./cn lab01 && ./cn show lab01     # 28 tests, 0 fails, 548 cycles
simvision &                                                         # a window opens on the PC
```
In the mentor login. These points are still open from the visit on 30 December:

| Check | Command | Good result | If not |
|---|---|---|---|
| All labs, all multipliers | `bash mentor/run_reference.sh --cadence` | new files in `results/mentor/` | read the log it names |
| Lab 3 in Genus | `./cn flow cadence && ./cn lab03` | area, flops and delay for 3 multipliers | nothing stops: Day 1 uses `lab03_laptop.html` |
| Lab 5 coverage | `./cn lab05` | an IMC summary at the end | use an IMC from the Xcelium install; else the mentor shows coverage from the open-source flow |
| Lab 9 timing | `./cn lab09`, then `./cn lab09 --period=10.5` | setup and hold at or above 0 | use the clean period as the starting value on Day 6 |
| DRC and LVS in Pegasus | needs the SKY130 Cadence kit | DRC 0, LVS match | Innovus DRC only; write LVS as "not run", or use the open-source flow |
| UVM demo | `mentor/lab_uvm/README.md`, "Before Day 5" | PASS, then FAIL | show it from a mentor laptop |

Then ask four people to run `./cn lab01` at the same moment, to test the licences.

**If Cadence fails on the day:** `./cn flow open` switches a login to Icarus, Verilator and Yosys. Labs 1 to 6 then run from the portable tools pack. Labs 7 to 9 need Docker or Podman.

## 6. Course space
*Google Classroom for now. If this changes, only this part, part 4 of `labs/lab01_kit/README.md`, one slide and the Lab 1 card change.*

The course space holds notices, slides, guides and hand-ins. The tools never use it. A personal Google account is enough: such a class takes up to 250 people.

1. At classroom.google.com choose **+**, then **Create class**. Name: Semiconductor IC Design, January 2027.
2. Invite the other mentors as teachers.
3. Under **Classwork**, add the topics Day 1 to Day 6. Add one assignment for each lab: Lab 1 to Lab 9 and Capstone. Hand-in: one `results_teamNN.zip` for each pair.
4. Upload the files in `program_6day/` for each day on that day. Never upload anything from `mentor/`: it holds answers.
5. Write the class code on the Lab 1 card and on the board.

Hand-in: `./cn pack` on the server, download the zip in MobaXterm, upload it in the browser. The mentor downloads all zips of a lab into `results/inbox/` and runs `./cn results`.

*GitHub instead:* one private repo for the program, participants added as members, zips handed in as uploads in a folder for each team. Each person needs a GitHub account, so allow 15 more minutes on Day 1. GitHub's own Classroom service closed in August 2026.

## 7. Monday morning check, before 11:00
- [ ] Two participant logins on two lab PCs: `./cn lab01` passes and SimVision opens
- [ ] Server address and class code ready for the board
- [ ] 30 Lab 1 cards with usernames; passwords on separate slips
- [ ] Spare logins: two (31 and 32; they come up as team16, so run `./cn setup teamNN` when one is used)
- [ ] `lab03_laptop.html` on a USB drive for the afternoon
- [ ] Mentor login: `results/mentor/` filled from this server

## If something fails
| You see | Do this |
|---|---|
| `command not found` for xrun or genus | `bash`, then `source ~/.bashrc`; else run `cds_from_csh.sh` again |
| a licence error | too many users, or the wrong port: `lmstat -a -c $CDS_LIC_FILE` |
| `sky130 missing` | `<shared-folder>/pdk/sky130A` is not readable: `chmod -R a+rX <shared-folder>` |
| `cannot open display` | tick X11-Forwarding in MobaXterm, log in again; check `X11Forwarding yes` in the server's sshd settings |
| a Python syntax error | the server's own Python must be 3.6 or newer |
| disk full | delete old runs in `~/Chip-Niyama/.cn/cds/` and `pd/work/` |
