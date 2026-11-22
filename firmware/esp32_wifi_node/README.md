# NexAlert ESP32 Wi-Fi Field Node

This firmware connects an ESP32 DevKit to the NexAlert Raspberry Pi access point and exchanges application messages with the Pi over local HTTP. It is not LoRa firmware and does not transmit RF through RA-08H or E22 modules.

## Hardware

- ESP32 DevKit (verified working board)
- SSD1306 0.96-inch 128x64 OLED, I2C address `0x3C`
- SDA GPIO21, SCL GPIO22, GND to GND, supply according to the OLED breakout specification

## Arduino IDE setup

Install/select:
- Board package: **esp32 by Espressif Systems**
- Board: **ESP32 Dev Module**
- Libraries: **Adafruit GFX Library**, **Adafruit SSD1306**, **ArduinoJson**
- Serial monitor: 115200 baud

## Configure each node

Edit the constants at the top of `esp32_wifi_node.ino`:

- `WIFI_SSID`: exact Raspberry Pi hotspot SSID
- `WIFI_PASSWORD`: hotspot password
- `NODE_ID`: unique ID (`NODE-01`, `NODE-02`)
- `NODE_NAME`: display name
- `NODE_TYPE`: `master` or `slave` according to the role assigned in the dashboard
- `NODE_TOKEN`: value of `NEXALERT_NODE_TOKEN` in the Pi's `.env`
- `PI_BASE_URL`: Pi hotspot address and port, normally `http://192.168.50.1:5000`

Do not paste the node token into public repositories or screenshots. Use a different token if the shared token is compromised.

## Behavior

- Connects to the Pi AP.
- Posts heartbeat every 8 seconds with node ID, firmware version, uptime, IP and Wi-Fi RSSI.
- Polls for commands every 1.8 seconds.
- Displays link state and received broadcast on OLED.
- Acknowledges a command to the Pi after displaying it.

GPS coordinates are not inferred from Wi-Fi. Register exact node coordinates in the operator dashboard; heartbeat updates status and signal without overwriting the saved coordinates.

## Acceptance test

1. Start NexAlert service and AP on Pi.
2. Register `NODE-01` and `NODE-02` in the operator dashboard with actual GPS coordinates.
3. Flash one board with `NODE_ID="NODE-01"`; flash the other with `NODE_ID="NODE-02"`.
4. Join both ESP32s to the Pi SSID.
5. Confirm OLED displays `ONLINE` and the dashboard node state changes to online.
6. Send an operator broadcast. Confirm the text appears on both OLEDs and command acknowledgements appear in server logs/database.
7. Turn off the AP briefly. Confirm node reports/reconnects after AP returns.

The current node interface is a shared-token prototype suitable for a controlled demo network, not production device identity or secure OTA provisioning.
