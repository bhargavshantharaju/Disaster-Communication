#!/usr/bin/env bash
set -Eeuo pipefail
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"
echo "[1/3] Python syntax"
.venv/bin/python -m compileall -q backend tests
echo "[2/3] JavaScript syntax"
command -v node >/dev/null 2>&1 || { echo "Node.js unavailable; skipping JS syntax check"; }
if command -v node >/dev/null 2>&1; then
  for html in backend/templates/phone.html backend/templates/dashboard.html backend/templates/operator_login.html; do
    .venv/bin/python - "$html" <<'PY' | while IFS= read -r script; do
import re,sys,pathlib
content=pathlib.Path(sys.argv[1]).read_text()
for i,s in enumerate(re.findall(r"<script[^>]*>(.*?)</script>",content,re.S|re.I)):
    p=pathlib.Path("/tmp") / f"nexalert-check-{pathlib.Path(sys.argv[1]).stem}-{i}.js"
    p.write_text(s)
    print(str(p))
PY
      node --check "$script"
    done
  done
fi
echo "[3/3] Unit/integration tests"
.venv/bin/python -m pytest -q
echo "Static checks and pytest completed."
