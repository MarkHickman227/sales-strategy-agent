#!/usr/bin/env bash
# Deploy SSEA to Avalon VPS (Ubuntu 24.04)
set -euo pipefail

TARGET=/root/ssea
REPO_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "Deploying SSEA to ${TARGET}..."
sudo mkdir -p "${TARGET}"
sudo rsync -av --exclude '.git' --exclude '.venv' --exclude '__pycache__' --exclude '.pytest_cache' \
  "${REPO_DIR}/" "${TARGET}/"

cd "${TARGET}"
python3 -m pip install --break-system-packages -r requirements.txt
python3 scripts/init_db.py

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env — edit ${TARGET}/.env before going live."
fi

sudo cp deploy/ssea.service /etc/systemd/system/ssea.service
sudo cp deploy/ssea-planner.service deploy/ssea-planner.timer /etc/systemd/system/
sudo cp deploy/ssea-execution.service deploy/ssea-execution.timer /etc/systemd/system/
sudo cp deploy/ssea-weekly.service deploy/ssea-weekly.timer /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable ssea ssea-planner.timer ssea-execution.timer ssea-weekly.timer
sudo systemctl restart ssea
sudo systemctl start ssea-planner.timer ssea-execution.timer ssea-weekly.timer

echo "SSEA dashboard running on port 5063"
echo "Add Caddy block from deploy/Caddyfile.snippet if not already present"
