#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCHIVE="${1:-}"
if [[ -z "$ARCHIVE" || ! -f "$ARCHIVE" ]]; then
  echo "Usage: $0 /path/to/india-karnataka-raster.mbtiles"; exit 2
fi
python3 - "$ARCHIVE" "$ROOT" <<'PY'
import sqlite3, sys, os, shutil
src, root = sys.argv[1], sys.argv[2]
db=sqlite3.connect(f"file:{src}?mode=ro", uri=True)
tables={r[0] for r in db.execute("select name from sqlite_master where type='table'")}
if not {'metadata','tiles'} <= tables:
    raise SystemExit("Invalid MBTiles: expected metadata and tiles tables")
meta=dict(db.execute("select name,value from metadata"))
fmt=meta.get("format","").lower()
if fmt not in {"png","jpg","jpeg"}:
    raise SystemExit(f"Unsupported MBTiles format {fmt!r}; raster PNG/JPEG required")
count=db.execute("select count(*) from tiles").fetchone()[0]
if not count:
    raise SystemExit("MBTiles contains no tiles")
dest=os.path.join(root,"backend","static","maps","india-karnataka.mbtiles")
os.makedirs(os.path.dirname(dest),exist_ok=True)
shutil.copy2(src,dest)
print(f"Installed {count} {fmt} tiles at {dest}")
print("Metadata:",meta)
PY

# Local Leaflet asset install: Debian/Ubuntu package, if available.
if command -v apt-get >/dev/null; then
  sudo apt-get update
  sudo apt-get install -y libjs-leaflet
  VENDOR="$ROOT/backend/static/vendor/leaflet"
  sudo mkdir -p "$VENDOR"
  if [[ -d /usr/share/javascript/leaflet ]]; then
    sudo cp -a /usr/share/javascript/leaflet/. "$VENDOR/"
  elif [[ -d /usr/share/leaflet ]]; then
    sudo cp -a /usr/share/leaflet/. "$VENDOR/"
  else
    echo "Leaflet package installed but asset directory not found; locate leaflet.js and copy its distribution into $VENDOR."
    exit 1
  fi
fi
echo "Map assets staged. Restart NexAlert and verify with internet disconnected."
