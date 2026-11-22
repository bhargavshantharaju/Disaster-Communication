# NexAlert data flow

## SOS
1. Citizen intentionally opens SOS workflow.
2. Browser obtains location only if user grants/chooses it.
3. Portal sends SOS payload to local Flask endpoint.
4. Backend validates and stores the incident in SQLite.
5. Operator UI refreshes via polling/Socket.IO.
6. Current gateway delivery state is local application acceptance; it must not be described as radio-delivered.

## ESP32 heartbeat
1. ESP32 associates with NexAlert AP.
2. Every 8 seconds it posts node ID, name/type, firmware version, uptime, local IP and Wi-Fi RSSI with `X-NexAlert-Node-Token`.
3. Backend updates node health and last-seen.
4. Operator dashboard shows online/stale state.

## Operator broadcast
1. Operator sends broadcast.
2. Backend stores message and queues a command for registered nodes.
3. Each ESP32 polls every 1.8 seconds.
4. Node displays command on OLED and posts command ACK.
5. Backend updates the durable command state.

## Map
Browser requests local Leaflet assets and `/offline-tiles/{z}/{x}/{y}.png`. Flask reads raster MBTiles. The tile database and vendor Leaflet assets are separate deployment dependencies and are not bundled in this ZIP.
