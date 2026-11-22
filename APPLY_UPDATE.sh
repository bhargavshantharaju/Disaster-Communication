#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
STAMP=$(date +%Y%m%d-%H%M%S)
BACKUP="$ROOT/../NexAlert-backup-$STAMP"
mkdir -p "$BACKUP"
for item in backend/app.py backend/templates/phone.html backend/templates/dashboard.html; do
  mkdir -p "$BACKUP/$(dirname "$item")"
  cp -a "$item" "$BACKUP/$item"
done
for item in scripts/disable_citizen_internet.sh scripts/enable_citizen_internet.sh scripts/prepare_offline_web_assets.sh VOICE_STATUS_AND_LIMITATIONS.md IMPLEMENTATION_UPDATE_2026-11-22.md; do
  mkdir -p "$(dirname "$item")"
  test ! -e "$item" || cp -a "$item" "$BACKUP/$item"
done
chmod +x scripts/disable_citizen_internet.sh scripts/enable_citizen_internet.sh scripts/prepare_offline_web_assets.sh
python -m py_compile backend/app.py
bash -n scripts/disable_citizen_internet.sh scripts/enable_citizen_internet.sh scripts/prepare_offline_web_assets.sh
echo "Patch checks passed. Backup: $BACKUP"
echo "Next: run ./scripts/prepare_offline_web_assets.sh BEFORE disabling internet forwarding."
