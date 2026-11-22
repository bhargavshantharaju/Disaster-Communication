#!/usr/bin/env bash
set -Eeuo pipefail
"$(cd "$(dirname "$0")" && pwd)/scripts/install_pi.sh" --service
