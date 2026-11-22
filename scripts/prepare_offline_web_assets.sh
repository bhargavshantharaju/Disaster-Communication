#!/usr/bin/env bash
# Run WHILE the gateway still has its temporary internet uplink.
# Downloads browser libraries locally so citizen/operator pages do not need a CDN.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V="$ROOT/backend/static/vendor"
mkdir -p "$V/leaflet"
fetch(){ local url="$1" out="$2"; echo "Downloading $(basename "$out")"; curl -fL --retry 3 --connect-timeout 10 "$url" -o "$out"; test -s "$out"; }
fetch https://cdn.socket.io/4.7.5/socket.io.min.js "$V/socket.io.min.js"
fetch https://unpkg.com/leaflet@1.9.4/dist/leaflet.js "$V/leaflet/leaflet.js"
fetch https://unpkg.com/leaflet@1.9.4/dist/leaflet.css "$V/leaflet/leaflet.css"
echo "Browser libraries cached locally. Verify:"
ls -lh "$V/socket.io.min.js" "$V/leaflet/leaflet.js" "$V/leaflet/leaflet.css"
echo "NOTE: This does not download MBTiles. A real regional offline map archive is still required."
