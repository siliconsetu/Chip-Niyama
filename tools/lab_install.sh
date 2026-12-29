#!/usr/bin/env bash
# Chip Niyama: install the kit on a lab server from the USB kit folder. No internet needed. No root needed.
#
# Step 1, once per server, by the mentor (or the admin), into a folder every participant can read:
#   bash lab_install.sh shared <kit-folder> <install-folder>
#   e.g.  bash ~/kit/lab_install.sh shared ~/kit /opt/chip-niyama      (needs write access there)
#   or    bash ~/kit/lab_install.sh shared ~/kit ~/cn-shared            (no root: the mentor's home, made readable)
#   It unpacks the SKY130 PDK and, if Icarus/Verilator 5/Yosys/g++ are missing or too old (or CN_FORCE_CONDA=1),
#   the portable tools pack,
#   loads the LibreLane image if Docker or Podman works, and writes <install-folder>/cn_env.sh.
#
# Step 2, once per login (each participant, or the mentor for them):
#   bash <install-folder>/lab_install.sh user <install-folder> <team-id> [mentor]
#   Unpacks the repo into ~/Chip-Niyama, adds cn_env.sh to ~/.bashrc, runs ./cn setup and ./cn check.
#
# Kit folder contents (built by tools/make_release.sh --usb): Chip-Niyama_student.zip, Chip-Niyama_mentor.zip,
# sky130-hd-pdk.tar.gz, cn-tools-conda.tar.gz, librelane-3.0.17-image.tar.gz, lab_install.sh, lab_probe.sh.
set -euo pipefail
say() { printf '\n== %s\n' "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

shared() {
  KIT="$(cd "$1" && pwd)"; DEST="$2"; mkdir -p "$DEST"; DEST="$(cd "$DEST" && pwd)"
  df -h "$DEST" | awk 'NR==2{print "   free space at destination: "$4}'
  say "PDK (SKY130A with sky130_fd_sc_hd)"
  if [ -d "$DEST/pdk/sky130A" ]; then echo "   already there: $DEST/pdk/sky130A"
  else
    T=$(ls "$KIT"/sky130-hd-pdk.tar.gz "$KIT"/sky130-ciel.tar.gz 2>/dev/null | head -1 || true)
    [ -n "$T" ] || { echo "   No PDK tarball in $KIT"; exit 1; }
    mkdir -p "$DEST/pdk"; echo "   unpacking $(basename "$T") (a few minutes)"; tar xzf "$T" -C "$DEST/pdk"
    S=$(find "$DEST/pdk" -maxdepth 5 -type d -name sky130A | head -1)
    [ "$S" = "$DEST/pdk/sky130A" ] || ln -sfn "$S" "$DEST/pdk/sky130A"
  fi
  say "Front-end tools (Icarus, Verilator with a C++ compiler, Yosys)"
  FE=native
  VMAJ=$(verilator --version 2>/dev/null | grep -o -m1 '[0-9]*' | head -1); VMAJ=${VMAJ:-0}
  if [ -z "${CN_FORCE_CONDA:-}" ] && have iverilog && have yosys && have g++ && [ "$VMAJ" -ge 5 ]; then
    echo "   already installed on this server: $(iverilog -V 2>&1 | head -1 | cut -c1-40), $(verilator --version), $(yosys -V | cut -c1-12)"
  elif [ -f "$KIT/cn-tools-conda.tar.gz" ]; then
    FE=conda
    if [ ! -x "$DEST/cntools/bin/iverilog" ]; then
      mkdir -p "$DEST/cntools"; echo "   unpacking the portable tools pack (about 2 minutes)"
      tar xzf "$KIT/cn-tools-conda.tar.gz" -C "$DEST/cntools"; "$DEST/cntools/bin/conda-unpack"
    fi
    ( set +u; . "$DEST/cntools/bin/activate" && echo "   $(iverilog -V 2>&1 | head -1 | cut -c1-40), $(verilator --version), $(yosys -V | cut -c1-12), $(g++ --version | head -1)" )
  else
    FE=missing; echo "   MISSING and no cn-tools-conda.tar.gz in the kit: Labs 1 to 6 will need the container (no Verilator C++ build) or Cadence"
  fi
  say "Labs 7 to 9: LibreLane container"
  BE=none
  for E in docker podman; do
    if have $E && $E info >/dev/null 2>&1; then
      BE=$E
      if $E image inspect ghcr.io/librelane/librelane:3.0.17 >/dev/null 2>&1; then echo "   $E: image already loaded"
      elif [ -f "$KIT/librelane-3.0.17-image.tar.gz" ]; then echo "   $E: loading the image (5 to 10 minutes)"; $E load -i "$KIT/librelane-3.0.17-image.tar.gz"
      else echo "   $E: no image tar in the kit; it will be pulled from ghcr.io on first use (if the network allows)"; fi
      break
    fi
  done
  [ "$BE" = none ] && echo "   No usable Docker or Podman for $(id -un): Labs 7 to 9 run on Cadence (./cn flow cadence), or ask the admin for Docker"
  [ "$BE" = docker ] && echo "   Note: Docker images are per server, so one load serves every user; each user must be in the 'docker' group"
  [ "$BE" = podman ] && echo "   Note: Podman images are per user: each participant loads the image once (bash tools/cn_shell.sh does it)"
  cp "$KIT"/lab_install.sh "$KIT"/lab_probe.sh "$DEST/" 2>/dev/null || true
  cp "$KIT"/Chip-Niyama_*.zip "$DEST/" 2>/dev/null || true
  [ -f "$KIT/librelane-3.0.17-image.tar.gz" ] && [ "$BE" = podman ] && cp "$KIT/librelane-3.0.17-image.tar.gz" "$DEST/"
  {
    echo "# Chip Niyama environment, written by lab_install.sh on $(hostname) $(date '+%Y-%m-%d %H:%M')"
    echo "export PDK_ROOT=$DEST/pdk"
    echo "export CN_MANUAL_PDK_ROOT=$DEST/pdk"
    [ -f "$DEST/librelane-3.0.17-image.tar.gz" ] && echo "export CN_IMAGE_TAR=$DEST/librelane-3.0.17-image.tar.gz"
    [ "$FE" = conda ] && echo ". $DEST/cntools/bin/activate"
    echo "[ -f \$HOME/Chip-Niyama/commercial/cadence/cadence_env.sh ] && . \$HOME/Chip-Niyama/commercial/cadence/cadence_env.sh"
    echo "true"
  } > "$DEST/cn_env.sh"
  chmod -R a+rX "$DEST" 2>/dev/null || true
  case "$DEST" in "$HOME"/*) chmod a+x "$HOME"; echo "   Made $HOME traversable so other logins can read $DEST";; esac
  say "Shared install done: $DEST (front end: $FE, layout labs: $BE)"
  echo "   Next, for each login:  bash $DEST/lab_install.sh user $DEST <team-id>"
}

user() {
  DEST="$(cd "$1" && pwd)"; ID="$2"; KIND="${3:-student}"
  ZIP="$DEST/Chip-Niyama_${KIND}.zip"; [ -f "$ZIP" ] || ZIP=$(ls "$DEST"/Chip-Niyama_${KIND}*.zip 2>/dev/null | head -1)
  say "Repo for $(id -un) ($ID)"
  if [ -d "$HOME/Chip-Niyama" ]; then echo "   ~/Chip-Niyama already exists: left as it is"
  else [ -n "$ZIP" ] || { echo "   No Chip-Niyama_${KIND}.zip in $DEST"; exit 1; }; unzip -q "$ZIP" -d "$HOME"; echo "   unpacked $(basename "$ZIP")"; fi
  grep -q "$DEST/cn_env.sh" "$HOME/.bashrc" 2>/dev/null || echo ". $DEST/cn_env.sh" >> "$HOME/.bashrc"
  set +u; . "$DEST/cn_env.sh"; set -u
  cd "$HOME/Chip-Niyama" && chmod +x cn tools/*.sh 2>/dev/null || true
  ./cn setup "$ID"
  ./cn check || true
  say "Ready. Open a new terminal (or: source ~/.bashrc), then: cd ~/Chip-Niyama && ./cn lab01"
}

case "${1:-}" in
  shared) [ $# -ge 3 ] || { sed -n 2,20p "$0"; exit 1; }; shared "$2" "$3";;
  user)   [ $# -ge 3 ] || { sed -n 2,20p "$0"; exit 1; }; user "$2" "$3" "${4:-student}";;
  *) sed -n 2,20p "$0"; exit 1;;
esac
