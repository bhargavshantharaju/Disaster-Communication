# System architecture

## Logical components
- Citizen web portal: mobile-first browser UI.
- Operator dashboard: authenticated incident, node, map and broadcast UI.
- Flask application: routes, sessions, Socket.IO events and application workflows.
- SQLite: local incident, message, contact, node and command state.
- Field-node API: shared-token authentication, heartbeat, command polling and ACK.
- Transport boundary: current IP field-node path; future radio adapters must remain separate.
- Static map delivery: local Leaflet assets plus raster MBTiles endpoint.

## Data flow
SOS: phone → POST `/api/sos` → validate → persist → dashboard refresh/push.
Field heartbeat: ESP32 → POST `/api/field-nodes/heartbeat` → validate node token → update last-seen/RSSI/uptime → dashboard node state.
Broadcast: operator → POST `/api/messages` with broadcast flag → persist message and per-node queued commands → ESP32 polls `/api/field-nodes/commands` → OLED displays → ACK endpoint updates queue state.

## Boundaries
Wi-Fi/IP integration is not LoRa. The backend must not depend on E22 or RA-08H APIs. Future transport adapters should implement initialize/connect/send/receive/status/close and report SIMULATED, NOT_CONFIGURED, INITIALIZING, CONNECTED, DEGRADED, DISCONNECTED or ERROR only where supported.

## Failure behavior
The local application remains available without public internet. Missing offline MBTiles or Leaflet assets must be reported as a map readiness issue, not disguised as a working map. If a field node disconnects, its heartbeat becomes stale; commands remain queued according to the backend's queue behavior.
