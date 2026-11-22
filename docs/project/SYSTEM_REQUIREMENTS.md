# System requirements

## Minimum prototype host
- Ubuntu/Debian Linux with Python 3 and NetworkManager.
- Two independent Wi-Fi interfaces for the current laptop dual-adapter topology.
- Flask application dependencies from `requirements.txt`.
- Local writable storage for SQLite and logs.
- Optional internet only for package installation/map asset preparation.

## Field gateway target
- Raspberry Pi 5, 4 GB.
- Dedicated Wi-Fi AP, DHCP and local DNS/captive portal configuration.
- Persistent local database and offline map storage.
- Stable power supply and measured battery backup.

## Field node
- ESP32 DevKit.
- SSD1306 128×64 I²C OLED at 0x3C.
- 2.4 GHz Wi-Fi coverage from gateway AP.
- USB serial for flashing and diagnostic logs.

## Radio candidates
E22-900M22S/SX126x SPI and RA-08H UART carriers remain pending validation. Do not power or transmit until carrier electrical requirements and Indian RF compliance are verified.
