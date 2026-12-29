#!/usr/bin/env bash
# Chip Niyama: run every lab inside the LibreLane container. Needs only Docker or Podman, no root, no apt.
# Use this on a server where Icarus, Verilator or Yosys cannot be installed (for example a RHEL/CentOS
# Cadence server): the LibreLane 3.0.17 image already contains Icarus, Verilator, Yosys, OpenROAD,
# KLayout, Magic, Netgen and LibreLane itself.
#
#   bash tools/cn_shell.sh                 # a shell inside the container, in ~/Chip-Niyama; then ./cn lab01 ...
#   bash tools/cn_shell.sh ./cn lab01      # run one command and come back
#
# Offline: put librelane-3.0.17-image.tar.gz next to the repo or in ~ (or set CN_IMAGE_TAR) and it is loaded once.
# PDK: uses CN_MANUAL_PDK_ROOT, else PDK_ROOT, else ~/.ciel (the folder that contains sky130A).
# Note: tool versions inside the image differ from Ubuntu 24.04 (Verilator 5.044, Yosys 0.62), so Lab 3
# area numbers can differ by a few percent from the mentor's reference; pass/fail results do not.
set -euo pipefail
IMG=ghcr.io/librelane/librelane:3.0.17
REPO="$(cd "$(dirname "$0")/.." && pwd)"

if docker info >/dev/null 2>&1; then ENGINE=docker
elif command -v podman >/dev/null 2>&1; then ENGINE=podman
else
  echo "Neither Docker (usable by you) nor Podman found."
  echo "  Docker installed but 'permission denied'? Ask the admin: sudo usermod -aG docker $USER, then log in again."
  echo "  No container tool at all: use the Cadence flow for Labs 7 to 9 (./cn flow cadence), see the lab visit runbook."
  exit 1
fi

if ! $ENGINE image inspect "$IMG" >/dev/null 2>&1; then
  TAR="${CN_IMAGE_TAR:-}"
  for t in "$REPO/../librelane-3.0.17-image.tar.gz" "$HOME/librelane-3.0.17-image.tar.gz" /tmp/librelane-3.0.17-image.tar.gz; do
    [ -z "$TAR" ] && [ -f "$t" ] && TAR="$t"
  done
  if [ -n "$TAR" ]; then echo "Loading $TAR (one time, a few minutes)"; $ENGINE load -i "$TAR"
  else echo "Pulling $IMG (about 3 GB, needs access to ghcr.io)"; $ENGINE pull "$IMG"; fi
fi

PDK="${CN_MANUAL_PDK_ROOT:-${PDK_ROOT:-}}"
if [ -z "$PDK" ] || [ ! -d "$PDK/sky130A" ]; then
  S=$(find -L "$HOME/.ciel" "$HOME/pdk" /cad/pdk /opt/pdk -maxdepth 5 -type d -name sky130A 2>/dev/null | head -1 || true)
  [ -n "$S" ] && PDK="$(dirname "$S")"
fi
[ -n "$PDK" ] && [ -d "$PDK/sky130A" ] || { echo "SKY130 not found: untar sky130-ciel.tar.gz into ~ (creates ~/.ciel), or set CN_MANUAL_PDK_ROOT"; exit 1; }
PDK="$(cd "$PDK" && pwd -P)"

MOUNTS=(-v "$HOME:$HOME")
case "$PDK/" in "$HOME"/*) ;; *) MOUNTS+=(-v "$PDK:$PDK");; esac
case "$REPO/" in "$HOME"/*) ;; *) MOUNTS+=(-v "$REPO:$REPO");; esac
if [ "$ENGINE" = podman ]; then USEROPT=(--userns=keep-id); else USEROPT=(--user "$(id -u):$(id -g)"); fi
TTY=(-i); [ -t 0 ] && [ -t 1 ] && TTY=(-it)

ENVS=(-e HOME="$HOME" -e USER="${USER:-$(id -un)}" -e CN_IN_CONTAINER=1 -e PDK_ROOT="$PDK"
      -e CN_MANUAL_PDK_ROOT="$PDK" -e TERM="${TERM:-xterm}" -e PS1='[cn-container \W]\$ ')
if [ $# -eq 0 ]; then set -- bash --norc; echo "Inside the LibreLane container. ./cn check, ./cn lab01 ... Type exit to leave."; fi
exec $ENGINE run --rm "${TTY[@]}" "${USEROPT[@]}" "${MOUNTS[@]}" "${ENVS[@]}" -w "$REPO" "$IMG" "$@"
