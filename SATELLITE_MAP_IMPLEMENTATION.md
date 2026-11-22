# NexAlert Satellite Map Implementation Guide

**Status:** ⚠️ AWAITING REFERENCE PHOTOGRAPH FOR FINAL STYLING

**Date:** 2026-11-22

---

## Overview

This document outlines the implementation of a satellite-style operational map for NexAlert, similar to ISRO Bhuvan and Karnataka SUJALA, with:

- Real satellite imagery basemap
- White Karnataka district boundaries
- District labels
- Offline capability
- Real GPS markers for nodes and incidents

---

## Current Implementation

### What's Done ✅

1. **District Boundary Data**
   - Created `backend/static/geo/karnataka_districts.geojson`
   - Contains 30 district label points with coordinates
   - Placeholder state boundary (needs real KGIS data for production)

2. **Infrastructure Ready**
   - Leaflet already integrated
   - Map container in dashboard.html
   - Marker system working (nodes, citizens, incidents)

### What's Missing ⚠️

1. **Reference Photograph**
   - User mentioned "my attached NexAlert photograph" but **NO IMAGE WAS UPLOADED**
   - Cannot match exact styling without seeing desired appearance
   - Need to see:
     * Satellite imagery color grading
     * District boundary line style (width, opacity, glow effects)
     * Label fonts and sizes
     * Overall visual treatment

2. **Satellite Imagery Tiles**
   - Need to generate/obtain from Sentinel-2 or Landsat
   - Requires processing raw satellite data into web tiles
   - Large data volume (8-50 GB for Karnataka coverage)

3. **Real District Boundaries**
   - Current GeoJSON is simplified placeholder
   - Need actual boundary polygons from KGIS

---

## Data Sources (Verified)

### Karnataka District Boundaries
**Source:** Karnataka Geographic Information System (KGIS)  
**License:** Public domain (Government of Karnataka open data)  
**URL:** https://github.com/samashti/KGIS  
**File:** `District_Boundaries.gpkg.zip` (4.1 MB)  
**Format:** GeoPackage → Convert to GeoJSON

**How to obtain:**
```bash
# Download
wget https://github.com/samashti/KGIS/raw/master/data/output/District_Boundaries.gpkg.zip

# Extract
unzip District_Boundaries.gpkg.zip

# Convert to GeoJSON (requires GDAL/ogr2ogr)
ogr2ogr -f GeoJSON \
  backend/static/geo/karnataka_districts_full.geojson \
  District_Boundaries.gpkg \
  -simplify 0.001
```

### Satellite Imagery Options

#### Option 1: Sentinel-2 (RECOMMENDED)
**Provider:** European Space Agency (ESA) Copernicus Programme  
**License:** CC BY-SA 3.0 IGO (Free and open, requires attribution)  
**Resolution:** 10m per pixel  
**Coverage:** Global, updated every 5 days  
**Bands:** True color RGB + infrared

**Access:**
- Copernicus Open Access Hub: https://scihub.copernicus.eu/
- AWS Open Data: `s3://sentinel-s2-l2a/`
- Google Earth Engine: `COPERNICUS/S2_SR`

**Attribution Required:** "Contains modified Copernicus Sentinel data [Year]"

#### Option 2: Landsat-8
**Provider:** USGS / NASA  
**License:** Public domain (US Government data)  
**Resolution:** 30m per pixel  
**Coverage:** Global, updated every 16 days

**Access:**
- EarthExplorer: https://earthexplorer.usgs.gov/
- AWS Open Data: `s3://usgs-landsat/`

**No attribution required** (public domain)

#### Option 3: Pre-Tiled Satellite Layers

**OpenAerialMap**
- https://global.imagery.hotosm.org/
- CC BY 4.0 licensed drone/aerial imagery
- Limited Karnataka coverage (45 local images only)
- **NOT suitable for state-wide basemap**

**Esri World Imagery**
- High-resolution commercial satellite imagery
- **Requires Esri ArcGIS Online subscription**
- **Cannot be redistributed offline**
- Not suitable for offline emergency system

---

## Implementation Steps

### Phase 1: District Boundaries (READY TO IMPLEMENT)

**1. Download real boundaries:**
```bash
cd /home/venom/projects/nexalert
mkdir -p temp_geo_data
cd temp_geo_data

# Download from KGIS
wget https://github.com/samashti/KGIS/raw/master/data/output/District_Boundaries.gpkg.zip
unzip District_Boundaries.gpkg.zip
```

**2. Convert to GeoJSON:**
```bash
# Install GDAL if not present
sudo apt install gdal-bin

# Convert
ogr2ogr -f GeoJSON \
  ../backend/static/geo/karnataka_districts_full.geojson \
  District_Boundaries.gpkg \
  -simplify 0.0005 \
  -t_srs EPSG:4326
```

**3. Update dashboard.html:**

Replace current map initialization (around line 541) with:

```javascript
function initMap() {
  if (!window.L || state.map) return;
  
  const container = $('map-container');
  container.innerHTML = '';
  
  // Initialize map centered on Karnataka
  state.map = L.map(container, { 
    zoomControl: true, 
    preferCanvas: true 
  }).setView([15.3, 76.2], 7);
  
  // Add satellite tile layer (placeholder until tiles ready)
  const satelliteLayer = L.tileLayer('/offline-tiles/{z}/{x}/{y}.png', {
    attribution: 'Contains modified Copernicus Sentinel data 2026',
    maxZoom: 14,
    minZoom: 7
  }).addTo(state.map);
  
  // Load and style district boundaries
  fetch('/static/geo/karnataka_districts_full.geojson')
    .then(r => r.json())
    .then(data => {
      // Add district boundaries with white styling
      L.geoJSON(data, {
        style: {
          color: '#ffffff',        // White boundaries
          weight: 2,               // Line thickness
          opacity: 0.9,            // Slightly transparent
          fillOpacity: 0,          // No fill (transparent)
          dashArray: null          // Solid line
        },
        onEachFeature: (feature, layer) => {
          if (feature.properties.name) {
            // Add district label
            const center = layer.getBounds().getCenter();
            L.marker(center, {
              icon: L.divIcon({
                html: `<div style="
                  color: white;
                  font-size: 11px;
                  font-weight: 600;
                  text-shadow: 
                    -1px -1px 0 #000,  
                     1px -1px 0 #000,
                    -1px  1px 0 #000,
                     1px  1px 0 #000,
                     0 0 3px #000;
                  white-space: nowrap;
                ">${feature.properties.name}</div>`,
                className: 'district-label',
                iconSize: [100, 20]
              })
            }).addTo(state.map);
          }
        }
      }).addTo(state.map);
    });
  
  // Initialize marker layer
  state.markers = L.layerGroup().addTo(state.map);
  
  setTimeout(() => state.map.invalidateSize(), 250);
  updateMapMarkers();
}
```

### Phase 2: Satellite Imagery Tiles (REQUIRES DATA ACQUISITION)

**Process Overview:**

1. **Download Karnataka satellite scenes**
   ```bash
   # Example using Sentinel-2 (requires Copernicus account)
   # Bounding box: Karnataka approximately 73.8-78.6°E, 11.5-18.5°N
   
   # Tiles covering Karnataka:
   # 43PFT, 43PGT, 43PGU, 43PHU, 43PJU, 43PKU
   # 43QDB, 43QDC, 43QEB, 43QEC, 43QFB, 43QFC
   # (and more - Karnataka spans ~12 Sentinel-2 tiles)
   ```

2. **Process into web tiles**
   ```bash
   # Install processing tools
   pip install rasterio gdal2tiles.py

   # Merge scenes, clip to Karnataka, generate tiles
   gdal_merge.py -o karnataka_merged.tif scene1.tif scene2.tif ...
   gdalwarp -cutline karnataka_boundary.geojson -crop_to_cutline \
     karnataka_merged.tif karnataka_clipped.tif
   gdal2tiles.py -z 7-14 karnataka_clipped.tif backend/static/tiles/
   ```

3. **OR: Use MBTiles**
   ```bash
   # Generate MBTiles instead of file tree
   rio mbtiles karnataka_clipped.tif karnataka.mbtiles \
     --zoom-levels 7..14 \
     --format PNG
   
   # Place in backend/static/maps/karnataka-satellite.mbtiles
   ```

4. **Update Flask backend tile endpoint**

Add to `backend/app.py`:

```python
import sqlite3
from flask import send_file
from io import BytesIO

@app.route('/offline-tiles/<int:z>/<int:x>/<int:y>.png')
def serve_tile(z, x, y):
    """
    Serve satellite imagery tiles from MBTiles archive.
    Falls back to blank tile if not available.
    """
    try:
        mbtiles_path = Path('backend/static/maps/karnataka-satellite.mbtiles')
        
        if not mbtiles_path.exists():
            # Return blank tile if satellite imagery not installed
            return send_file(
                'static/maps/blank_tile.png',
                mimetype='image/png',
                max_age=86400
            )
        
        # MBTiles uses TMS scheme (Y axis inverted from XYZ)
        tms_y = (2 ** z) - 1 - y
        
        conn = sqlite3.connect(mbtiles_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",
            (z, x, tms_y)
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return send_file(
                BytesIO(row[0]),
                mimetype='image/png',
                max_age=86400
            )
        else:
            # Tile outside coverage area
            return send_file(
                'static/maps/blank_tile.png',
                mimetype='image/png',
                max_age=86400
            ), 404
    
    except Exception as e:
        logger.error(f"Tile error {z}/{x}/{y}: {e}")
        return "Tile error", 500
```

### Phase 3: Styling (BLOCKED - NEEDS REFERENCE PHOTO)

**Cannot proceed without user's reference photograph.**

Styling questions that need visual reference:
- Satellite imagery color enhancement (natural color? infrared composite? enhanced contrast?)
- District boundary line: 
  * Exact width in pixels?
  * Glow/shadow effect?
  * Dashed or solid?
  * Opacity level?
- District labels:
  * Font family?
  * Font size?
  * Text shadow/glow?
  * All caps or title case?
- Background when zoomed out?
- Legend styling?

---

## Offline Testing Procedure

Once satellite tiles are installed:

1. **Start NexAlert backend**
   ```bash
   .venv/bin/python backend/app.py
   ```

2. **Open dashboard**
   ```
   http://127.0.0.1:5000/dashboard
   ```

3. **Verify satellite imagery loads**
   - Check browser DevTools Network tab
   - All tiles should load from `/offline-tiles/...`
   - No external requests

4. **Disconnect internet**
   ```bash
   sudo ifconfig wlan0 down  # Or equivalent
   ```

5. **Reload dashboard**
   - Map should still render
   - District boundaries visible
   - Node markers at correct positions

6. **Reconnect internet**
   ```bash
   sudo ifconfig wlan0 up
   ```

---

## Data Volume Estimates

**Karnataka Satellite Tiles:**
- Zoom 7-10 (regional): ~200 MB
- Zoom 11-12 (district): ~2 GB
- Zoom 13-14 (local): ~15 GB
- **Total for full coverage: ~17 GB**

**District Boundaries:**
- GeoJSON: ~5 MB (uncompressed)
- Simplified: ~500 KB

**Recommended Storage:**
- Raspberry Pi 5: 64 GB microSD (leaves 40+ GB free)
- Keep tiles on SD card, not in RAM

---

## Alternative: Hybrid Approach

If full satellite coverage is too large:

**Option A: District-Level Tiles**
- Generate tiles only for inhabited areas
- Use simplified view for rural/forest areas
- Reduces to ~5-8 GB

**Option B: On-Demand Tile Generation**
- Store processed satellite imagery
- Generate tiles on first request
- Cache generated tiles
- Slower initial load, smaller storage

**Option C: Progressive Enhancement**
- Start with simplified vector boundaries
- Load satellite imagery layer when available
- Graceful degradation if tiles missing

---

## License & Attribution

**Required Attribution:**

If using Sentinel-2:
```html
<div class="map-attribution">
  Contains modified Copernicus Sentinel data 2026 |
  District boundaries: Karnataka GIS (Public Domain) |
  © OpenStreetMap contributors
</div>
```

If using Landsat-8:
```html
<div class="map-attribution">
  Landsat-8 imagery courtesy USGS |
  District boundaries: Karnataka GIS (Public Domain)
</div>
```

**Add to dashboard.css:**
```css
.map-attribution {
  position: absolute;
  bottom: 5px;
  right: 5px;
  background: rgba(0, 0, 0, 0.7);
  color: white;
  padding: 3px 8px;
  font-size: 10px;
  border-radius: 3px;
  z-index: 1000;
}
```

---

## Next Actions

### IMMEDIATE (User Action Required):
1. **UPLOAD REFERENCE PHOTOGRAPH** showing desired map appearance
   - Satellite imagery style
   - District boundary styling
   - Label appearance
   - Overall visual treatment

### ONCE PHOTO PROVIDED:
2. Download full Karnataka district boundaries from KGIS
3. Convert to GeoJSON
4. Style boundaries to match reference
5. Add district labels with matching fonts

### FOR PRODUCTION:
6. Acquire Sentinel-2 or Landsat imagery for Karnataka
7. Process into web tiles (zoom 7-14)
8. Package as MBTiles
9. Implement tile server endpoint
10. Test offline functionality

---

## Troubleshooting

**Map shows SVG reference instead of satellite:**
- Satellite tiles not installed at `/offline-tiles/` endpoint
- Check backend logs for tile errors
- Verify MBTiles file exists

**District boundaries not visible:**
- GeoJSON file missing or malformed
- Check browser console for fetch errors
- Verify file at `/static/geo/karnataka_districts_full.geojson`

**White boundaries hard to see:**
- Adjust boundary styling in initMap()
- Try adding glow effect:
  ```javascript
  style: {
    color: '#ffffff',
    weight: 3,
    opacity: 1,
    shadowBlur: 10,
    shadowColor: '#000000'
  }
  ```

**Labels overlap or unreadable:**
- Reduce font size for higher zoom levels
- Add collision detection
- Use Leaflet.markercluster for label management

---

**Document Status:** DRAFT - Awaiting reference photograph  
**Last Updated:** 2026-11-22  
**Maintained By:** NexAlert Engineering Team
