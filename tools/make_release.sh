#!/usr/bin/env bash
# Build the zips that go on the USB drive and on lab servers without internet.
#   bash tools/make_release.sh          -> dist/Chip-Niyama_student.zip, dist/Chip-Niyama_mentor.zip
#   bash tools/make_release.sh --usb    -> also the LibreLane image, SKY130, Python wheels, Ubuntu packages
# The student zip is the repo without mentor/ (solutions, seeded bugs, answer keys).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
mkdir -p dist; rm -f dist/Chip-Niyama_student.zip   # zip adds to an old file, so deleted files would stay in it
git archive --format=zip --prefix=Chip-Niyama/ -o dist/Chip-Niyama_mentor.zip HEAD
TMP="$(mktemp -d)"; git archive --format=tar --prefix=Chip-Niyama/ HEAD | tar -x -C "$TMP"
rm -rf "$TMP/Chip-Niyama/mentor" "$TMP/Chip-Niyama/results/mentor"
( cd "$TMP" && zip -qr "$ROOT/dist/Chip-Niyama_student.zip" Chip-Niyama )
rm -rf "$TMP"
echo "dist/Chip-Niyama_student.zip and dist/Chip-Niyama_mentor.zip from commit $(git rev-parse --short HEAD)"
if [ "${1:-}" = "--usb" ]; then
  # The lab kit: everything a server with no internet needs. Run on an Ubuntu machine with internet and
  # Docker (the VPS). About 5 GB; every file is under 4 GB, so a FAT32 USB drive works too.
  U=dist/usb; mkdir -p "$U"
  cp dist/Chip-Niyama_student.zip dist/Chip-Niyama_mentor.zip "$U/"
  cp tools/lab_install.sh tools/lab_probe.sh "$U/"; cp setup/README.md "$U/README_OFFLINE.md"
  echo "== LibreLane image (pulls once, then saves compressed: 10 to 20 minutes)"
  docker image inspect ghcr.io/librelane/librelane:3.0.17 >/dev/null 2>&1 || docker pull ghcr.io/librelane/librelane:3.0.17
  [ -f "$U/librelane-3.0.17-image.tar.gz" ] || docker save ghcr.io/librelane/librelane:3.0.17 | gzip -1 > "$U/librelane-3.0.17-image.tar.gz"
  echo "== SKY130A, trimmed to what the labs use (sky130_fd_sc_hd, devices, tech files)"
  S=$(find -L "${PDK_ROOT:-$HOME/.ciel}" -maxdepth 6 -type d -name sky130A 2>/dev/null | head -1)
  [ -n "$S" ] || { echo "No sky130A under ${PDK_ROOT:-~/.ciel}: run python3 -m librelane --dockerized --smoke-test once"; exit 1; }
  tar czf "$U/sky130-hd-pdk.tar.gz" -C "$(dirname "$S")" \
      --exclude='sky130A/libs.ref/sky130_fd_sc_hdll' --exclude='sky130A/libs.ref/sky130_fd_sc_hs' \
      --exclude='sky130A/libs.ref/sky130_fd_sc_hvl' --exclude='sky130A/libs.ref/sky130_fd_sc_lp' \
      --exclude='sky130A/libs.ref/sky130_fd_sc_ls' --exclude='sky130A/libs.ref/sky130_fd_sc_ms' sky130A
  echo "== Portable tools pack: Icarus, Verilator + g++, Yosys, Python (runs on any x86-64 Linux, no root)"
  MM=dist/mm; mkdir -p "$MM"
  [ -x "$MM/bin/micromamba" ] || curl -sSL https://github.com/mamba-org/micromamba-releases/releases/latest/download/micromamba-linux-64.tar.bz2 | tar xj -C "$MM" bin/micromamba
  rm -rf "$MM/env"
  MAMBA_ROOT_PREFIX="$MM/root" "$MM/bin/micromamba" create -y -q -p "$MM/env" -c conda-forge -c litex-hub \
      iverilog verilator yosys gxx gcc make python=3.12 python-pptx conda-pack "sysroot_linux-64=2.17"
  # sysroot 2.17: simulators that Verilator builds then run on any glibc 2.17+ (RHEL/CentOS 7 and later);
  # the default sysroot (2.39) would build programs that fail on RHEL 8 and 9
  rm -f "$U/cn-tools-conda.tar.gz"; "$MM/env/bin/conda-pack" -p "$MM/env" -o "$U/cn-tools-conda.tar.gz" -q
  ( cd "$U" && sha256sum * > SHA256SUMS )
  du -sh "$U"; ls -lh "$U"; echo "Copy dist/usb/ to the USB drive (or the laptop) as one folder."
fi
