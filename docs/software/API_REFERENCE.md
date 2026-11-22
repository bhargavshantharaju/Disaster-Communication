# API reference — route inventory

Routes are implemented in `backend/app.py`. Authentication/session and node-token requirements apply.

| Route | Method | Purpose |
|---|---|---|
| `/api/me` | GET | Current citizen/session identity |
| `/api/register` | POST | Citizen registration |
| `/api/users` | GET | Citizen/user inventory |
| `/api/location` | POST | Explicit location update |
| `/api/sos` | POST | Submit SOS |
| `/api/alerts` | GET | Incident/alert list |
| `/api/alerts/<alert_id>/resolve` | POST | Resolve alert |
| `/api/incidents/<incident_id>/assign` | POST | Assign incident |
| `/api/transport/simulated` | POST | Simulated transport control |
| `/api/messages` | GET/POST | Read/send messages and broadcasts |
| `/api/contacts` | GET/POST | Read/sync contacts |
| `/api/directory` | GET | Citizen directory |
| `/api/nodes` | GET/POST | Read/register nodes |
| `/api/nodes/<node_id>` | DELETE | Remove node |
| `/api/field-nodes/heartbeat` | POST | Authenticated ESP32 heartbeat |
| `/api/field-nodes/commands` | GET | Authenticated node command polling |
| `/api/field-nodes/commands/<command_id>/ack` | POST | Authenticated command ACK |
| `/api/environmental` | GET/POST | Environmental record interface |
| `/api/groups` | POST | Group workflow |
| `/api/map/status` | GET | Offline map readiness |
| `/offline-tiles/<z>/<x>/<y>.png` | GET | Raster MBTiles tile |
| `/health` | GET | Health status |

The ESP32 token header is `X-NexAlert-Node-Token`. For exact JSON fields and validation behavior, inspect each route in `backend/app.py`; do not infer an undocumented schema.
