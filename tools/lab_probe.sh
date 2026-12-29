#!/usr/bin/env bash
# Chip Niyama: lab probe. Run FIRST on each lab server (and on one lab client), as a normal user.
# Read-only: it installs nothing and changes nothing. About 1 minute.
#   bash lab_probe.sh                  # writes lab_probe_<host>_<time>.txt in the current folder
# Bring the report back (MobaXterm: download it, or photograph the screen).
set -u
OUT="lab_probe_$(hostname -s 2>/dev/null || echo host)_$(date +%Y%m%d_%H%M).txt"
exec > >(tee "$OUT") 2>&1
hr() { printf '\n== %s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }
ver() { if have "$1"; then printf '   %-12s %s\n' "$1" "$( ("${@:2}") 2>&1 | grep -m1 -E '[0-9]+\.[0-9]+' | cut -c1-90)"; else printf '   %-12s missing\n' "$1"; fi; }

hr "Machine"
echo "   host       $(hostname -f 2>/dev/null || hostname)"
echo "   user       $(id -un)  groups: $(id -Gn)"
echo "   os         $( (. /etc/os-release && echo "$PRETTY_NAME") 2>/dev/null || uname -s)"
echo "   kernel     $(uname -r)   arch $(uname -m)"
echo "   glibc      $(ldd --version 2>&1 | head -1)"
echo "   cpus       $(nproc)    load: $(cut -d' ' -f1-3 /proc/loadavg)"
echo "   memory     $(free -g | awk '/Mem:/{print $2" GB total, "$7" GB available"}')"
echo "   swap       $(free -g | awk '/Swap:/{print $2" GB"}')"
echo "   home       $HOME  ($(df -h "$HOME" | awk 'NR==2{print $4" free of "$2", on "$1}'))"
echo "   /tmp       $(df -h /tmp | awk 'NR==2{print $4" free of "$2}')"
echo "   home NFS?  $(df -T "$HOME" 2>/dev/null | awk 'NR==2{print $2}')"
echo "   users now  $(who | awk '{print $1}' | sort -u | tr '\n' ' ')"
echo "   IP         $(hostname -I 2>/dev/null || ip -4 -o addr show 2>/dev/null | awk '{print $4}' | tr '\n' ' ')"

hr "Root and containers"
if sudo -n true 2>/dev/null; then echo "   sudo       yes, without password"; elif have sudo; then echo "   sudo       installed (password or not allowed: ask the admin)"; else echo "   sudo       not installed"; fi
if have docker; then
  echo "   docker     $(docker --version 2>&1)"
  if docker info >/dev/null 2>&1; then echo "   docker use OK for this user"; else echo "   docker use NO: $(docker info 2>&1 | grep -m1 -i -E 'permission|denied|cannot|error')"; fi
  docker image ls 2>/dev/null | grep -i librelane | sed 's/^/   image      /'
else echo "   docker     missing"; fi
if have podman; then echo "   podman     $(podman --version 2>&1)"; podman info >/dev/null 2>&1 && echo "   podman use OK (rootless)" || echo "   podman use NO"; else echo "   podman     missing"; fi
echo "   subuid     $(grep -c "^$(id -un):" /etc/subuid 2>/dev/null || echo 0) entries (podman rootless needs 1)"
echo "   pkg tool   $(for p in apt-get dnf yum zypper; do have $p && printf '%s ' $p; done)"

hr "Open-source tools on PATH"
ver iverilog iverilog -V; ver verilator verilator --version; ver yosys yosys -V; ver gtkwave gtkwave --version
ver python3 python3 --version; ver pip3 pip3 --version; ver git git --version; ver make make --version; ver g++ g++ --version
ver klayout klayout -v; ver magic true; ver openroad openroad -version
python3 -c "import venv" 2>/dev/null && echo "   python venv OK" || echo "   python venv missing (python3-venv)"
echo "   PDK        $(ls -d ~/.ciel/*/sky130A ~/.ciel/sky130A /cad/pdk/sky130A /opt/pdk/sky130A 2>/dev/null | head -1 || true)"

hr "Cadence"
for t in xrun imc simvision genus innovus tempus lec pegasus quantus voltus virtuoso; do
  if have $t; then printf '   %-10s %s\n' $t "$(command -v $t)"; else printf '   %-10s not on PATH\n' $t; fi
done
echo "   CDS_LIC_FILE=${CDS_LIC_FILE:-}  LM_LICENSE_FILE=${LM_LICENSE_FILE:-}"
have module && { echo "   environment modules: yes"; module avail 2>&1 | grep -i -E 'cadence|genus|innovus|xcelium|ddi|ssv|pegasus' | head -10 | sed 's/^/   module /'; }
echo "   install folders (first match each):"
for d in /cad /tools /eda /opt/cadence /opt/tools /home/cadence /usr/local/cadence /apps /software; do
  [ -d "$d" ] && echo "     $d: $(ls "$d" 2>/dev/null | head -12 | tr '\n' ' ')"
done
for t in genus innovus xrun tempus lec pegasus; do
  p=$(find /cad /tools /eda /opt /apps /software /home/cadence /usr/local -maxdepth 6 -type f -name "$t" -perm -u+x 2>/dev/null | head -2 | tr '\n' ' ')
  [ -n "$p" ] && echo "     $t: $p"
done
grep -l -i -E 'cadence|cds|genus|innovus' ~/.bashrc ~/.cshrc ~/.tcshrc /etc/profile.d/* 2>/dev/null | sed 's/^/   set up in: /'
have lmstat && echo "   lmstat: $(lmstat -a 2>&1 | grep -m3 -i -E 'up|down|users of' | tr '\n' ' ')"
echo "   shell      $SHELL"

hr "Network (each site the kit downloads from; 'blocked' means no answer in 8 s)"
env | grep -i -E '^(https?|no)_proxy=' | sed 's/^/   /'
for u in https://github.com https://codeload.github.com https://objects.githubusercontent.com https://ghcr.io/v2/ \
         https://pkg-containers.githubusercontent.com https://pypi.org/simple/ https://files.pythonhosted.org \
         https://conda.anaconda.org https://registry-1.docker.io/v2/ http://archive.ubuntu.com https://mirrors.rockylinux.org \
         https://download.docker.com https://wavedrom.com https://app.diagrams.net; do
  code=$(curl -s -o /dev/null -m 8 -w '%{http_code}' "$u" 2>/dev/null || true)
  case "$code" in 000|"") s="blocked";; *) s="reachable (HTTP $code)";; esac
  printf '   %-46s %s\n' "$u" "$s"
done

hr "Display (for GTKWave, KLayout, Innovus GUI)"
echo "   DISPLAY=${DISPLAY:-not set}   (MobaXterm sets it when X11 forwarding is on)"
have xauth && echo "   xauth present" || echo "   xauth missing (X11 forwarding will fail)"
have vncserver && echo "   vncserver present" || echo "   vncserver missing"
grep -i -E '^\s*X11Forwarding' /etc/ssh/sshd_config 2>/dev/null | sed 's/^/   sshd: /'

hr "Done"
echo "   Report: $PWD/$OUT"
