#!/usr/bin/env bash
# Build the zips that go on the USB drive and on lab servers without internet.
#   bash tools/make_release.sh          -> dist/Chip-Niyama_student.zip, dist/Chip-Niyama_mentor.zip
#   bash tools/make_release.sh --usb    -> also the LibreLane image, SKY130, Python wheels, Ubuntu packages
# The student zip is the repo without mentor/ (solutions, seeded bugs, answer keys).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
mkdir -p dist
git archive --format=zip --prefix=Chip-Niyama/ -o dist/Chip-Niyama_mentor.zip HEAD
TMP="$(mktemp -d)"; git archive --format=tar --prefix=Chip-Niyama/ HEAD | tar -x -C "$TMP"
rm -rf "$TMP/Chip-Niyama/mentor" "$TMP/Chip-Niyama/results/mentor"
( cd "$TMP" && zip -qr "$ROOT/dist/Chip-Niyama_student.zip" Chip-Niyama )
rm -rf "$TMP"
echo "dist/Chip-Niyama_student.zip and dist/Chip-Niyama_mentor.zip from commit $(git rev-parse --short HEAD)"
if [ "${1:-}" = "--usb" ]; then
  U=dist/usb; mkdir -p "$U/wheels" "$U/apt-debs"
  cp dist/Chip-Niyama_student.zip "$U/"
  docker save ghcr.io/librelane/librelane:3.0.17 -o "$U/librelane-3.0.17-image.tar"
  tar czf "$U/sky130-ciel.tar.gz" -C "$HOME" .ciel
  pip download -d "$U/wheels" "librelane==3.0.17" python-pptx
  ( cd "$U/apt-debs" && apt-get download $(apt-cache depends --recurse --no-recommends --no-suggests \
      --no-conflicts --no-breaks --no-replaces --no-enhances iverilog verilator yosys gtkwave | grep "^\w" | sort -u) )
  cp setup/README.md "$U/README_OFFLINE.md"
  du -sh "$U"; echo "Copy dist/usb/ to each USB drive."
fi
