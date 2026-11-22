# Hardware inventory and status

| Item | Quantity / role | Evidence and status |
|---|---|---|
| Raspberry Pi 5, 4 GB | intended central gateway | Target hardware; current laptop is interim host |
| ESP32 DevKit | 3 working boards recorded; 2 field nodes + spare | OLED/GPIO/Wi-Fi baseline passed in prior hardware test; not same as Pi AP integration |
| SSD1306 OLED 0.96-inch 128×64, I²C 0x3C | 3 | Existing verified baseline; SDA 21, SCL 22 |
| AI-Thinker RA-08H + Elecrow Crowtail V1.3 | 2 | UART AT response observed; firmware reports LoRaWAN EU868 on at least one; raw P2P/RF unverified |
| EBYTE E22-900M22S + SmarElex SX126X HAT | 2 | Visual identification; SPI/RF unverified |
| EBYTE E220-900T22D | excluded/set aside | Earlier configuration query did not respond |
| USB Wi-Fi Realtek 8821CU | laptop uplink | Associated to SSID Bhargav; IPv4 route manually repaired and internet ping passed |
| Intel AX201 | laptop AP | Intended NexAlert AP adapter; activation still needs on-device test |

No LoRa range, mesh, RF ACK, sensor telemetry, battery runtime or 48-hour autonomy is verified.
