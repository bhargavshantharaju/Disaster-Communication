# NexAlert Offline Geographical Map

## Target configuration

- India overview: zoom levels 3–6.
- Karnataka and nearby southern region: zoom levels 7–14.
- Raster MBTiles archive stored on the Raspberry Pi at:
  `backend/static/maps/india-karnataka.mbtiles`
- Leaflet JavaScript/CSS served locally by Flask from:
  `backend/static/vendor/leaflet/`
- Browser tile URL:
  `/offline-tiles/{z}/{x}/{y}.png`
- No browser request is made to an external basemap tile server.

## Important: map data is a separate asset

The software update contains the local MBTiles reader and offline Leaflet wiring. It does **not** contain the large geographical tile database. A genuine detailed basemap must be prepared/downloaded before the demo and copied to the Pi. Do not claim the basemap is ready until the archive is installed and tested with the Pi disconnected from the internet.

The application endpoint in this update expects **raster MBTiles** (`metadata.format` = `png`, `jpg`, or `jpeg`) with a standard `metadata` table and `tiles` table. Vector MBTiles/PMTiles are not compatible with this raster endpoint.

## Recommended coverage request

Request or generate a single raster MBTiles archive with:

- India-wide overview, zoom 3–6.
- Karnataka plus a practical surrounding buffer into Goa, Maharashtra, Telangana, Andhra Pradesh, Tamil Nadu and Kerala, zoom 7–14.
- OSM/road-map style, 256px tiles, PNG or JPEG.
- Geographic extent that includes the whole Indian mainland and the surrounding southern-region buffer.
- Attribution text: `© OpenStreetMap contributors`.

Geofabrik explicitly offers pre-generated raster/vector offline tile packages in ZIP, MBTiles or individual PNG formats, and says they can be hosted on an intranet server. Ask for a custom **raster MBTiles** package with the zoom ranges above. Its published examples indicate that tile packages can become large quickly; agree on the quote and size before ordering.

BBBike provides free custom OSM extracts and supports MBTiles/PMTiles, but its documented MBTiles output is vector tiles. That is a different format and cannot be dropped into this Leaflet raster endpoint without changing the renderer to MapLibre/VectorGrid. Do not download a vector MBTiles package for this installer.

## Install procedure

1. Obtain the prepared raster archive and copy it to the Pi, for example:
   `~/Downloads/india-karnataka-raster.mbtiles`
2. Run from the extracted NexAlert update directory:

   ```bash
   bash PREPARE_OFFLINE_MAP.sh ~/Downloads/india-karnataka-raster.mbtiles
   ```

3. The script installs Debian's Leaflet package while internet is available, copies Leaflet JS/CSS/images into NexAlert, validates the MBTiles schema and raster format, installs the archive, and restarts `nexalert.service`.
4. Open the operator dashboard, verify India overview and zoom into Karnataka. Register a test master/slave node with known coordinates and confirm the marker aligns with the correct location.
5. Disconnect the Pi's internet uplink. Keep the phone/laptop connected to the NexAlert hotspot. Reload the dashboard and verify that the basemap still renders and markers remain visible.

## Storage and performance

- Keep the MBTiles file on the Pi's local storage, not in RAM.
- Leave several hundred MB of free disk space for SQLite temporary operations and future updates.
- The Flask endpoint opens the archive read-only for each tile request; SQLite's page cache and OS cache reduce repeated disk reads.
- The tile route converts Leaflet XYZ row coordinates to MBTiles TMS row coordinates.
- If the archive uses a different scheme or a non-standard MBTiles schema, it must be converted before installation.

## Attribution and licensing

OpenStreetMap data is licensed under ODbL 1.0 and requires attribution. Keep the attribution visible in the map UI. Follow the tile/data provider's terms for any pre-generated tile package. Never bulk-prefetch tiles from `tile.openstreetmap.org`; its public tile policy prohibits offline/bulk downloading.

## Troubleshooting

- `503`: no map archive found at the configured path.
- `404` for an individual tile: that tile is outside the archive's zoom/area coverage; verify the requested view is within the selected extent.
- Blank map with browser console 404 for `leaflet.js`: run the update script again while internet is available, or check `backend/static/vendor/leaflet/`.
- Map visible online but blank offline: inspect the browser Network tab; every tile request must go to the Pi's `/offline-tiles/...` endpoint, never to an external host.
- `500` from tile route: inspect `journalctl -u nexalert -n 100 --no-pager` and run `sqlite3 <archive> 'PRAGMA quick_check;'`.
