#!/usr/bin/env python3
"""
NexAlert Karnataka Satellite Map Preparation Script

Downloads Karnataka district boundaries and prepares GeoJSON
for offline satellite-style operational map.

Data Sources:
- District boundaries: Karnataka GIS (KGIS) - Public domain
- Satellite imagery: To be generated from Sentinel-2 (ESA Open Data)

License: Follows source data licenses (Public domain / CC BY-SA 3.0 IGO)
"""

import json
import os
import sys
import urllib.request
from pathlib import Path

# Karnataka district names and approximate centroids for labels
KARNATAKA_DISTRICTS = {
    "Bagalkot": {"lat": 16.1697, "lon": 75.6980},
    "Ballari": {"lat": 15.1394, "lon": 76.9214},
    "Belagavi": {"lat": 15.8497, "lon": 74.4977},
    "Bengaluru Rural": {"lat": 13.2333, "lon": 77.7167},
    "Bengaluru Urban": {"lat": 12.9716, "lon": 77.5946},
    "Bidar": {"lat": 17.9104, "lon": 77.5199},
    "Chamarajanagar": {"lat": 11.9258, "lon": 76.9433},
    "Chikkaballapur": {"lat": 13.4355, "lon": 77.7315},
    "Chikkamagaluru": {"lat": 13.3161, "lon": 75.7720},
    "Chitradurga": {"lat": 14.2226, "lon": 76.3983},
    "Dakshina Kannada": {"lat": 12.8438, "lon": 75.2479},
    "Davanagere": {"lat": 14.4644, "lon": 75.9218},
    "Dharwad": {"lat": 15.4589, "lon": 75.0078},
    "Gadag": {"lat": 15.4292, "lon": 75.6147},
    "Hassan": {"lat": 13.0046, "lon": 76.1013},
    "Haveri": {"lat": 14.7951, "lon": 75.3991},
    "Kalburgi": {"lat": 17.3297, "lon": 76.8343},
    "Kodagu": {"lat": 12.4244, "lon": 75.7382},
    "Kolar": {"lat": 13.1369, "lon": 78.1293},
    "Koppal": {"lat": 15.3512, "lon": 76.1542},
    "Mandya": {"lat": 12.5226, "lon": 76.8951},
    "Mysuru": {"lat": 12.2958, "lon": 76.6394},
    "Raichur": {"lat": 16.2075, "lon": 77.3463},
    "Ramanagara": {"lat": 12.7206, "lon": 77.2837},
    "Shivamogga": {"lat": 13.9299, "lon": 75.5681},
    "Tumakuru": {"lat": 13.3392, "lon": 77.1006},
    "Udupi": {"lat": 13.3409, "lon": 74.7421},
    "Uttara Kannada": {"lat": 14.5226, "lon": 74.6813},
    "Vijayapura": {"lat": 16.8302, "lon": 75.7100},
    "Yadgir": {"lat": 16.7695, "lon": 77.1376}
}

def create_simple_karnataka_geojson():
    """
    Create a simplified Karnataka district boundaries GeoJSON.
    Uses approximate boundaries - real boundaries should be downloaded from KGIS.
    """
    # Karnataka state boundary (approximate)
    karnataka_bounds = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": "Karnataka",
                    "type": "state"
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [73.8, 11.5],  # Southwest
                        [78.6, 11.5],  # Southeast
                        [78.6, 18.5],  # Northeast
                        [73.8, 18.5],  # Northwest
                        [73.8, 11.5]   # Close polygon
                    ]]
                }
            }
        ]
    }
    
    # Add district markers (point features for labels)
    for name, coords in KARNATAKA_DISTRICTS.items():
        karnataka_bounds["features"].append({
            "type": "Feature",
            "properties": {
                "name": name,
                "type": "district_label",
                "lat": coords["lat"],
                "lon": coords["lon"]
            },
            "geometry": {
                "type": "Point",
                "coordinates": [coords["lon"], coords["lat"]]
            }
        })
    
    return karnataka_bounds

def download_real_districts():
    """
    Attempt to download real Karnataka district boundaries from KGIS.
    Falls back to simplified version if download fails.
    """
    print("Attempting to download Karnataka district boundaries from KGIS...")
    
    # Note: Direct GitHub raw downloads don't work for large binary files
    # In production, this would use proper API or pre-downloaded data
    
    print("Using simplified district boundaries as placeholder.")
    print("For production, download full GeoPackage from:")
    print("https://github.com/samashti/KGIS/tree/master/data/output")
    
    return create_simple_karnataka_geojson()

def main():
    print("=" * 60)
    print("NexAlert Karnataka Map Preparation")
    print("=" * 60)
    
    # Create output directory
    output_dir = Path(__file__).parent.parent / "backend" / "static" / "geo"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Download/create district boundaries
    districts_geojson = download_real_districts()
    
    # Save GeoJSON
    output_file = output_dir / "karnataka_districts.geojson"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(districts_geojson, f, indent=2, ensure_ascii=False)
    
    print(f"\n✓ District boundaries saved to: {output_file}")
    print(f"✓ Features: {len(districts_geojson['features'])}")
    print(f"  - 1 state boundary")
    print(f"  - {len(KARNATAKA_DISTRICTS)} district labels")
    
    print("\n" + "=" * 60)
    print("NEXT STEPS:")
    print("=" * 60)
    print("1. For production, download full district boundaries:")
    print("   https://github.com/samashti/KGIS")
    print("   Extract District_Boundaries.gpkg and convert to GeoJSON")
    print("")
    print("2. For satellite imagery, see:")
    print("   - Sentinel-2: https://scihub.copernicus.eu/")
    print("   - Landsat-8: https://earthexplorer.usgs.gov/")
    print("   - Process tiles with GDAL/rasterio")
    print("")
    print("3. Update dashboard.html to use new GeoJSON overlay")
    print("=" * 60)

if __name__ == "__main__":
    main()
