# ESP32 pinout

## Verified existing baseline
- OLED SDA: GPIO21
- OLED SCL: GPIO22
- OLED I²C address: 0x3C
- GPIO loopback baseline: GPIO25 output to GPIO26 input (test only)

## Firmware use
`firmware/esp32_wifi_node/esp32_wifi_node.ino` uses GPIO21/22 for I²C OLED. Wi-Fi uses the ESP32 radio internally. No LoRa pins are used.

## Provisional E22 HAT mapping — NOT approved for wiring
| HAT signal | Proposed ESP32 GPIO |
|---|---|
| NSS | GPIO5 |
| SCK | GPIO18 |
| MOSI | GPIO23 |
| MISO | GPIO19 |
| RST | GPIO26 |
| BUSY | GPIO27 |
| DIO1 | GPIO25 |

Confirm exact carrier schematic, voltage selector, regulator path and logic levels before connecting. Leave RXEN, TXEN, DIO2 and power rails disconnected until confirmed. Do not power the module from an ESP32 3V3 pin without a current-budget and carrier check.
