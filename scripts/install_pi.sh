#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SERVICE_NAME="nexalert"
RUN_USER="${SUDO_USER:-$USER}"
PYTHON_BIN="${PYTHON_BIN:-python3}"

echo "NexAlert Raspberry Pi installer"
echo "Project: ${PROJECT_DIR}"
echo "Service user: ${RUN_USER}"

if [[ "$(uname -m)" != "aarch64" && "$(uname -m)" != "armv7l" ]]; then
  echo "WARNING: This is not a typical Raspberry Pi ARM environment ($(uname -m)). Continuing."
fi

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "ERROR: ${PYTHON_BIN} is required." >&2; exit 1
fi

if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y python3-venv python3-pip
fi

cd "$PROJECT_DIR"
if [[ ! -d .venv ]]; then
  "$PYTHON_BIN" -m venv .venv
fi
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

if [[ ! -f .env ]]; then
  SECRET="$("$PYTHON_BIN" -c 'import secrets; print(secrets.token_hex(32))')"
  OPERATOR_PASSWORD="$("$PYTHON_BIN" -c 'import secrets; print(secrets.token_urlsafe(18))')"
  SENSOR_TOKEN="$("$PYTHON_BIN" -c 'import secrets; print(secrets.token_urlsafe(32))')"
  NODE_TOKEN="$("$PYTHON_BIN" -c 'import secrets; print(secrets.token_urlsafe(32))')"
  umask 077
  cat > .env <<EOF
NEXALERT_SECRET=${SECRET}
NEXALERT_OPERATOR_PASSWORD=${OPERATOR_PASSWORD}
NEXALERT_SENSOR_TOKEN=${SENSOR_TOKEN}
NEXALERT_NODE_TOKEN=${NODE_TOKEN}
NEXALERT_COOKIE_SECURE=0
NEXALERT_HOST=0.0.0.0
NEXALERT_PORT=5000
EOF
  chmod 600 .env
  echo
  echo "============================================================"
  echo "SAVE THIS OPERATOR PASSWORD NOW:"
  echo "${OPERATOR_PASSWORD}"
  echo "============================================================"
  echo "The password is stored in ${PROJECT_DIR}/.env (mode 600)."
  echo "ESP32 node token (keep private): ${NODE_TOKEN}"
else
  echo ".env already exists; preserving existing credentials."
  if ! grep -q '^NEXALERT_NODE_TOKEN=' .env; then
    NODE_TOKEN="$("$PYTHON_BIN" -c 'import secrets; print(secrets.token_urlsafe(32))')"
    printf '\\nNEXALERT_NODE_TOKEN=%s\\n' "$NODE_TOKEN" >> .env
    chmod 600 .env
    echo "Generated NEXALERT_NODE_TOKEN; retrieve locally from .env for ESP32 provisioning."
  fi
fi

mkdir -p database logs
.venv/bin/python -m pip install pytest
.venv/bin/python -m compileall -q backend tests
.venv/bin/python -m pytest -q

if [[ "${1:-}" == "--service" ]]; then
  SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
  sudo tee "$SERVICE_FILE" >/dev/null <<EOF
[Unit]
Description=NexAlert Local Emergency Communication Backend
After=network.target

[Service]
Type=simple
User=${RUN_USER}
WorkingDirectory=${PROJECT_DIR}
EnvironmentFile=${PROJECT_DIR}/.env
ExecStart=${PROJECT_DIR}/.venv/bin/python ${PROJECT_DIR}/backend/app.py
Restart=on-failure
RestartSec=5
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=full
ReadWritePaths=${PROJECT_DIR}/database ${PROJECT_DIR}/logs

[Install]
WantedBy=multi-user.target
EOF
  sudo systemctl daemon-reload
  sudo systemctl enable --now "${SERVICE_NAME}"
  echo
  echo "Service status:"
  sudo systemctl --no-pager --full status "${SERVICE_NAME}" || true
fi

echo
echo "Install complete."
echo "Citizen portal: http://<PI-AP-IP>:5000/"
echo "Operator login: http://<PI-AP-IP>:5000/operator/login"
echo "Operator dashboard: http://<PI-AP-IP>:5000/dashboard"
echo "Health: http://127.0.0.1:5000/health"
echo "Start manually: ${PROJECT_DIR}/scripts/run.sh"
