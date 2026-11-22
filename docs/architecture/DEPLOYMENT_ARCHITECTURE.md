# Deployment architecture

## Development host
Ubuntu laptop, two Wi-Fi adapters. USB adapter is optional uplink client; internal adapter hosts NexAlert AP. Flask app binds to all interfaces and listens on port 5000.

## Field gateway target
Raspberry Pi 5 4 GB, local storage for SQLite and MBTiles, Wi-Fi AP, DHCP/local DNS/captive portal integration as a deployment stage. Use Pi-specific interface discovery; do not copy laptop interface names. Service startup should be managed by systemd on the Pi.

## Offline behavior
Core SOS, local dashboard, SQLite persistence and ESP32 Wi-Fi path operate on the local subnet. Optional uplink loss must not disable the AP or local API. Map availability depends on local Leaflet and MBTiles assets.
