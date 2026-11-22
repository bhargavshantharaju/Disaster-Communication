#!/usr/bin/env bash
set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "=================================================="
echo " NEXALERT - UBUNTU / DEBIAN LINUX HOST INSTALLER"
echo "=================================================="
echo "Project directory: $ROOT"
echo "This installer configures the application only."
echo "It does NOT change Wi-Fi, NetworkManager, firewall,"
echo "hotspot, routing, or internet settings."
echo

if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 is missing." >&2
  exit 1
fi

if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y python3-venv python3-pip
fi

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt

if [[ ! -f .env ]]; then
  SECRET="$(.venv/bin/python -c 'import secrets; print(secrets.token_hex(32))')"
  OPERATOR_PASSWORD="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(18))')"
  SENSOR_TOKEN="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')"
  NODE_TOKEN="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')"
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
  echo "IMPORTANT - SAVE THIS OPERATOR PASSWORD:"
  echo "${OPERATOR_PASSWORD}"
  echo "It is also stored in $ROOT/.env"
  echo "ESP32 node token (keep private):"
  echo "${NODE_TOKEN}"
else
  echo ".env already exists; preserving existing credentials."
  if ! grep -q '^NEXALERT_NODE_TOKEN=' .env; then
    NODE_TOKEN="$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(32))')"
    printf '\\nNEXALERT_NODE_TOKEN=%s\\n' "$NODE_TOKEN" >> .env
    chmod 600 .env
    echo "Generated NEXALERT_NODE_TOKEN and appended it to .env."
    echo "Retrieve it locally for ESP32 provisioning with: grep '^NEXALERT_NODE_TOKEN=' .env"
  fi
fi

mkdir -p database logs backups
.venv/bin/python -m pip install pytest
.venv/bin/python -m compileall -q backend tests

echo
echo "Running the project's automated tests..."
.venv/bin/python -m pytest -q

echo
echo "=================================================="
echo " APPLICATION INSTALLATION COMPLETE"
echo "=================================================="
echo "Start:    $ROOT/scripts/run.sh"
echo "Health:   http://127.0.0.1:5000/health"
echo "Citizen:  http://127.0.0.1:5000/"
echo "Operator: http://127.0.0.1:5000/operator/login"
echo "Dashboard:http://127.0.0.1:5000/dashboard"
echo
echo "Do not run the Raspberry Pi installer on this laptop."
