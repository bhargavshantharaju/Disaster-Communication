# Test plan

1. Static checks: Python compileall, shellcheck where installed, firmware compile in Arduino IDE.
2. Backend: valid/malformed/oversized SOS, persistence, duplicate handling, status transition, auth boundaries.
3. Field-node Wi-Fi: token required, heartbeat updates status, stale node handling, command poll, ACK removes/updates pending command.
4. Dashboard: incident queue, node list, broadcast status, map status, offline/error states.
5. Network: AP association, DHCP lease, portal reachability, uplink loss does not break local AP/API.
6. Map: local Leaflet assets, valid raster MBTiles, XYZ→TMS tile conversion, no external tile requests, offline reload.
7. Hardware: ESP32 OLED, Wi-Fi reconnect, serial logs, two-node broadcast/ACK; then separate E22 or RA-08H electrical/RF bring-up.
8. Reliability: backend restart, AP interruption, command retry/expiry, database backup/restore.
