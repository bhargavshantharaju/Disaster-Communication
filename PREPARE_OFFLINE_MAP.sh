#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ $# -ne 1 ]]; then
  echo "Usage: $0 /path/to/india-karnataka-raster.mbtiles"
  exit 2
fi
"$ROOT/scripts/setup_offline_map.sh" "$1"
if systemctl list-unit-files nexalert.service >/dev/null 2>&1 && systemctl is-active --quiet nexalert.service; then
  sudo systemctl restart nexalert.service
  echo "Restarted nexalert.service"
else
  echo "NexAlert service is not active; restart the app manually after map setup."
fi
