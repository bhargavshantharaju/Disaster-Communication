# NexAlert (BITS2WAVE)

NexAlert is an emergency incident reporting and coordination prototype for a local response network. Citizens submit SOS reports from a mobile web portal; operators review incidents in a dashboard and coordinate field nodes through the Flask API.

## Included modules

- `backend/`: Flask application, API routes, templates, static CSS/JS, vendored Leaflet, and Karnataka geographic data.
- `frontend/`: standalone frontend assets used by the application.
- `firmware/esp32_wifi_node/`: ESP32 Wi-Fi node sketch and setup notes.
- `database/`: schema and database support files (local databases are intentionally excluded).
- `hardware/`, `docs/`: hardware, protocol, software, deployment, and test documentation.
- `scripts/`, `tests/`: setup/verification utilities and automated tests.

## Quick start

Python 3.10+ is recommended. Create a virtual environment, install dependencies, and configure secrets before starting:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Replace every placeholder with a unique random value before running.
python backend/app.py
```

The app listens on port 5000 by default. Open `/` for the citizen portal, `/operator/login` for the operator login, and `/health` for the health endpoint. The login password must be set locally as `NEXALERT_OPERATOR_PASSWORD`; there are no published demo credentials.

See [docs/deployment/DEPLOYMENT.md](docs/deployment/DEPLOYMENT.md), [OPERATOR_GUIDE.md](OPERATOR_GUIDE.md), and [ESP32_WIFI_INTEGRATION.md](ESP32_WIFI_INTEGRATION.md) for deployment and operation notes.

## Map status

The operator map uses locally served Leaflet and the included GADM 4.1 Karnataka GeoJSON: 30 district multipolygons plus a Vijayanagara reference point. The data predates the district split that created Vijayanagara, so it is not a complete current 31-district boundary set. The map remains usable offline with vector boundaries and valid incident markers when raster tiles are missing. No satellite imagery or offline raster archive is included. `scripts/install_offline_tiles.sh` documents the optional local tile-server setup. The dashboard does not contact public tile services.

See [docs/MAP_STATUS.md](docs/MAP_STATUS.md) for verification and data attribution details.

## Verification

Run the existing test suite from this folder:

```sh
python -m pytest tests/
```

Hardware operation has not been independently verified as part of this package preparation. See [docs/testing/TEST_RESULTS.md](docs/testing/TEST_RESULTS.md) for the repository's recorded test status and scope.

## Security

Never commit `.env`, local database files, logs, or provisioned firmware credentials. Set unique random secrets on each installation. Review `SECURITY.md` before deployment beyond a trusted test network.

## License

No redistribution license has been declared for this project. See `LICENSE` before reuse. Geographic data and bundled third-party libraries retain their own license terms and attribution requirements.
