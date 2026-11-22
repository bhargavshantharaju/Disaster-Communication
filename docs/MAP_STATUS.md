# Map status

The dashboard includes locally served Leaflet, verified GeoJSON geometry, and incident markers derived from backend records. Zoom and pan are provided by Leaflet. Missing and zero coordinates are skipped when markers are built.

## Local geographic data

`backend/static/geo/karnataka_districts.geojson` parses as a FeatureCollection with 32 features: one state Polygon, 30 district MultiPolygons, and one Vijayanagara Point note. Geometry is WGS 84 longitude/latitude. District geometry originates from GADM 4.1, which predates the 2020 creation of Vijayanagara; the included point is a reference only and is not a district polygon. Do not treat this as a complete current administrative boundary set. GADM terms restrict use; review https://gadm.org/license.html before non-academic or commercial deployment.

## Basemap availability

No MBTiles archive or satellite imagery is packaged. The app's `/api/map/status` reports raster tile availability. The dashboard still initializes its local vector map if raster tiles are absent, shows an offline vector map status, and does not contact a public tile provider. Boundaries and incident markers remain visible, but a street/raster basemap is unavailable until a suitable licensed local tile archive or tile server is configured.

Optional local tile setup: `scripts/install_offline_tiles.sh` and `OFFLINE_MAP_SETUP.md`. The dataset itself is intentionally not included.

## Verification performed during packaging

- GeoJSON parsed successfully; feature and geometry types/counts verified.
- Local Leaflet JavaScript and CSS are present.
- Dashboard reads incidents from `/api/alerts` and skips missing/invalid coordinate values.
- Tile endpoint `/offline-tiles/{z}/{x}/{y}.png` serves configured local MBTiles or a localhost tile server; it does not itself request a public service.
- Browser rendering was not automated in this environment. Backend/dashboard route checks are listed in the final execution report.
