#!/usr/bin/env bash
set -Eeuo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
if [[ ! -x .venv/bin/python ]]; then
  echo "Missing virtual environment. Run: ./scripts/install_pi.sh" >&2
  exit 1
fi
if [[ ! -f .env ]]; then
  echo "Missing .env. Run: ./scripts/install_pi.sh" >&2
  exit 1
fi
exec .venv/bin/python backend/app.py
