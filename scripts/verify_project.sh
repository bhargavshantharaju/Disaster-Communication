#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
echo "[1/3] Python syntax check"
python3 -m compileall -q backend tests
echo "[2/3] Test suite"
python3 -m pytest -q
echo "[3/3] Verification complete"
