# NexAlert ESP32 ↔ Raspberry Pi Wi-Fi integration

## Scope

This stage integrates two ESP32 DevKit field nodes with the Pi-hosted NexAlert application over the same local Wi-Fi network. The data path is:

`ESP32 NODE-01 / NODE-02 → Pi hotspot → HTTP API → SQLite node/command tables → operator dashboard`

Operator broadcasts are stored in the existing message table and additionally placed in a durable per-node command queue. Each ESP32 polls the queue, displays a message on its OLED, and acknowledges the command. Heartbeats update node online status, RSSI and last-seen time without overwriting the GPS coordinates manually registered by the operator.

**This is Wi-Fi/IP integration. It is not LoRa, not a mesh link, and not evidence of long-range RF delivery.** The RA-08H and E22 radio modules are not used by this firmware.

## Pi preparation

The consolidated installer creates `NEXALERT_NODE_TOKEN` in the existing Pi `.env` if one does not already exist. On the Pi, retrieve it locally for provisioning (do not post it in chat or commit it):

```bash
cd ~/Downloads/NexAlert-testfix2/NexAlert-main
grep '^NEXALERT_NODE_TOKEN=' .env
```

Confirm the Pi's AP address:

```bash
ip -4 addr show wlan0
```

Confirm the exact hotspot SSID (credentials vary by the Pi's current AP configuration):

```bash
nmcli -t -f NAME,TYPE connection show --active
```

Use the AP SSID and password already configured on your Pi. Do not change the AP configuration just to match the sample firmware.

## Firmware provisioning

Open `firmware/esp32_wifi_node/esp32_wifi_node.ino` in Arduino IDE. Install the exact libraries listed in the firmware README. Configure and flash:

| Board | NODE_ID | NODE_NAME | NODE_TYPE |
|---|---|---|---|
| ESP32 #1 | NODE-01 | Field Node 01 | slave |
| ESP32 #2 | NODE-02 | Field Node 02 | slave |

Set `WIFI_SSID`, `WIFI_PASSWORD`, `NODE_TOKEN`, and `PI_BASE_URL`. Use the same token on both boards; keep it private. Do not configure a node as `master` unless the physical topology and role have actually been assigned that way.

## Dashboard registration

Register both nodes in the operator dashboard before or after first heartbeat. Enter actual GPS coordinates for the physical installation locations. Wi-Fi does not provide a reliable GPS coordinate; the firmware deliberately does not invent coordinates.

## Acceptance criteria

1. Both nodes associate with the Pi AP.
2. OLED displays `ONLINE` and the assigned IP.
3. Dashboard reports both nodes online and refreshes RSSI/last-seen.
4. An operator broadcast is visible on both OLEDs.
5. Each node acknowledges its command; the durable command queue no longer returns the acknowledged command.
6. After AP interruption and restoration, both nodes reconnect and heartbeat again.

Do not claim this milestone passed until serial logs and dashboard evidence are captured from the actual boards.

## Security boundary

The initial prototype uses one shared node token for both nodes. It is suitable only for a controlled demo hotspot. A production deployment should use per-device credentials, signed payloads, rotation/revocation, TLS or a documented local trust boundary, rate limiting and replay protection.
