#!/usr/bin/env bash
#
# NexAlert Offline Tile Server Installation
# 
# This script sets up a local OpenStreetMap tile renderer using Docker.
# The tile server runs on 127.0.0.1:8080 and serves Karnataka + surrounding regions.
#
# Requirements:
#   - Docker installed and running
#   - ~2 GB free disk space for India PBF
#   - ~15-20 GB for tile database
#   - Internet connection for initial setup only
#
# After setup, the system operates fully offline.
#

set -Eeuo pipefail

PROJ_ROOT="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
DATA_DIR="$HOME/.local/share/nexalert-osm"
PBF="$DATA_DIR/india-latest.osm.pbf"
PBF_URL='https://download.geofabrik.de/asia/india/india-latest.osm.pbf'
IMAGE="overv/openstreetmap-tile-server:latest"
CONTAINER="nexalert-karnataka-tiles"
VOLUME="nexalert-karnataka-osm-data"

fail() {
    echo "❌ ERROR: $*" >&2
    exit 1
}

echo "═══════════════════════════════════════════════════════════════════════"
echo "  NexAlert Offline Map Tile Server Installation"
echo "═══════════════════════════════════════════════════════════════════════"
echo

# ── Preflight checks ──────────────────────────────────────────────────────────
[[ -d "$PROJ_ROOT/backend" ]] || fail "NexAlert project not found at: $PROJ_ROOT"

command -v docker >/dev/null 2>&1 || fail "Docker is required. Install Docker Engine first."

docker info >/dev/null 2>&1 || fail "Docker daemon is not running or user lacks access. Start Docker and try again."

mkdir -p "$DATA_DIR"

# ── Download OSM source data ──────────────────────────────────────────────────
if [[ ! -s "$PBF" ]]; then
    echo "[1/5] Downloading OpenStreetMap India data (~1.6 GB) …"
    echo "      Source: Geofabrik India extract"
    echo "      This may take 10-30 minutes depending on your connection."
    echo
    
    # Check if Geofabrik URL is reachable
    if ! curl --fail --head --silent --show-error --connect-timeout 30 "$PBF_URL" >/dev/null 2>&1; then
        echo "⚠ WARNING: Geofabrik server may be temporarily unavailable."
        echo "   You can manually download the PBF file from:"
        echo "   https://download.geofabrik.de/asia/india.html"
        echo "   Save it as: $PBF"
        echo
        read -p "   Press Enter to retry automatic download, or Ctrl+C to abort: "
    fi
    
    rm -f "$PBF.part"
    if ! curl --fail --location --show-error --retry 3 --retry-delay 10 \
         --connect-timeout 60 --max-time 3600 --progress-bar \
         "$PBF_URL" -o "$PBF.part"; then
        fail "Download failed. Check your internet connection and try again, or download manually."
    fi
    
    [[ -s "$PBF.part" ]] || fail "Download produced an empty file."
    mv "$PBF.part" "$PBF"
    echo "✓ Download complete: $(du -h "$PBF" | cut -f1)"
else
    echo "[1/5] Using cached OSM data: $PBF"
fi

# ── Pull Docker image ─────────────────────────────────────────────────────────
echo
echo "[2/5] Pulling OpenStreetMap tile server Docker image …"
docker pull "$IMAGE" || fail "Failed to pull Docker image."

# ── Create persistent volume ──────────────────────────────────────────────────
echo
echo "[3/5] Creating persistent tile database volume …"
docker volume create "$VOLUME" >/dev/null || true

# ── Import OSM data ───────────────────────────────────────────────────────────
echo
echo "[4/5] Importing OSM data into tile database …"
echo "      This is CPU and I/O intensive and may take 20-60 minutes."
echo "      The tile database will be ~15-20 GB."
echo

if ! docker run --rm \
    -v "$VOLUME:/data/database" \
    -v "$PBF:/data/region.osm.pbf:ro" \
    -e THREADS="$(nproc)" \
    -e UPDATES="disabled" \
    "$IMAGE" import; then
    fail "OSM import failed. Check Docker logs. Data files are retained; fix the error and rerun."
fi

echo "✓ Import complete"

# ── Start tile server ─────────────────────────────────────────────────────────
echo
echo "[5/5] Starting local tile server on 127.0.0.1:8080 …"

# Stop any existing container
docker rm -f "$CONTAINER" >/dev/null 2>&1 || true

# Start the tile server
docker run -d \
    --name "$CONTAINER" \
    --restart unless-stopped \
    -p 127.0.0.1:8080:80 \
    -v "$VOLUME:/data/database" \
    -e THREADS="$(nproc)" \
    -e UPDATES="disabled" \
    "$IMAGE" run >/dev/null

# Wait for server to become ready
echo "   Waiting for tile server to start …"
for i in $(seq 1 90); do
    if curl -fsS --max-time 2 http://127.0.0.1:8080/ >/dev/null 2>&1; then
        echo "✓ Tile server is running"
        break
    fi
    sleep 2
    [[ $i -lt 90 ]] || {
        echo "❌ Tile server did not start within 3 minutes."
        echo "   Container logs:"
        docker logs --tail 100 "$CONTAINER" || true
        fail "Tile server startup failed. Container and data are retained for debugging."
    }
done

# ── Verify NexAlert backend is patched ───────────────────────────────────────
echo
if grep -q "NEXALERT_LOCAL_TILESERVER_PATCH" "$PROJ_ROOT/backend/app.py"; then
    echo "✓ NexAlert backend already configured for local tile server"
else
    echo "⚠ NexAlert backend needs patching to use local tiles"
    echo "   The backend's /offline-tiles/ endpoint must proxy to http://127.0.0.1:8080/tile/"
    echo "   This should have been applied automatically. Check backend/app.py line ~1090."
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo
echo "═══════════════════════════════════════════════════════════════════════"
echo "  ✓ Offline tile server installation complete"
echo "═══════════════════════════════════════════════════════════════════════"
echo
echo "Tile endpoint:       http://127.0.0.1:8080/tile/{z}/{x}/{y}.png"
echo "NexAlert proxy:      /offline-tiles/{z}/{x}/{y}.png"
echo "OSM source:          Geofabrik India extract (includes Karnataka + context)"
echo "Attribution:         © OpenStreetMap contributors"
echo "Docker container:    $CONTAINER"
echo "Persistent volume:   $VOLUME"
echo
echo "Next steps:"
echo "  1. Restart NexAlert backend:   cd $PROJ_ROOT && .venv/bin/python backend/app.py"
echo "  2. Open operator dashboard:    http://localhost:5000/dashboard"
echo "  3. Verify map loads with Karnataka district boundaries"
echo "  4. Test offline: disable internet, reload dashboard, confirm tiles still load"
echo
echo "To stop the tile server:    docker stop $CONTAINER"
echo "To restart it:              docker start $CONTAINER"
echo "To remove everything:       docker rm -f $CONTAINER && docker volume rm $VOLUME"
echo
