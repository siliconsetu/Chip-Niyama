#!/usr/bin/env bash
# Chip Niyama: install the open-source kit on Ubuntu 22.04/24.04 (or WSL2 Ubuntu).
# Front end: Icarus, Verilator, Yosys, GTKWave. Back end: Docker + LibreLane 3.0.17 + SKY130.
# Offline? Use the USB kit instead: setup/README.md, "No internet".
set -euo pipefail
sudo apt-get update
sudo apt-get install -y iverilog verilator yosys gtkwave python3 python3-venv python3-pip git make rsync zip unzip
python3 -m venv ~/cn-venv
~/cn-venv/bin/pip install --upgrade pip
~/cn-venv/bin/pip install "librelane==3.0.17" python-pptx
echo 'source ~/cn-venv/bin/activate' >> ~/.bashrc
if ! command -v docker >/dev/null; then
  echo "Docker is not installed. Install Docker Engine (or Docker Desktop with WSL2), then:"
  echo "  sudo usermod -aG docker \$USER   (log out and back in)"
fi
echo "Next: source ~/cn-venv/bin/activate && python3 -m librelane --dockerized --smoke-test"
echo "      (downloads the LibreLane image and SKY130 once, about 3 GB), then ./cn setup <your-id> && ./cn check"
