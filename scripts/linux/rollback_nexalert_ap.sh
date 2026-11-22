#!/usr/bin/env bash
set -euo pipefail
CON_NAME="${CON_NAME:-NexAlert-AP}"
if nmcli -t -f NAME connection show | grep -Fxq "$CON_NAME"; then
  sudo nmcli connection down "$CON_NAME" 2>/dev/null || true
  sudo nmcli connection delete "$CON_NAME"
  echo "Removed $CON_NAME."
else
  echo "No $CON_NAME profile exists."
fi
