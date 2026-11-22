#!/usr/bin/env bash
set -euo pipefail
sudo nft delete table inet nexalert_isolation 2>/dev/null || true
echo "NexAlert isolation rule removed. NetworkManager shared-mode forwarding policy is restored."
