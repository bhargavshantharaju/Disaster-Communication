# ESP32 ↔ gateway firmware interface

Transport is local Wi-Fi/HTTP, not LoRa. Firmware source: `firmware/esp32_wifi_node/esp32_wifi_node.ino`.

- Heartbeat: POST `/api/field-nodes/heartbeat`, authenticated by `X-NexAlert-Node-Token`.
- Command poll: GET `/api/field-nodes/commands?node_id=<NODE_ID>`, same token.
- Acknowledgement: POST `/api/field-nodes/commands/<command_id>/ack`, same token.
- Heartbeat cadence: 8 seconds.
- Command poll cadence: 1.8 seconds.
- OLED: SSD1306 I²C, SDA 21, SCL 22, address 0x3C.
- Firmware uses HTTP timeout 2.5 seconds and Wi-Fi reconnect.

Payload currently reports node ID/name/type, firmware version, uptime, IP and Wi-Fi RSSI. It does not report GPS, battery, temperature or air quality. Operator-entered coordinates are retained separately.
