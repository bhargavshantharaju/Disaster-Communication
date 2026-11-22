# Hardware validation status

## Completed evidence (historical logs)
- Three ESP32 DevKit boards passed combined OLED initialization, GPIO loopback and Wi-Fi association tests.
- GPIO loopback was GPIO25 output → GPIO26 input.
- NODE-01 was previously recorded at 10.214.134.229, RSSI -49 dBm during that test.
- Both RA-08H modules responded to UART AT commands.
- Laptop USB Realtek adapter connected to SSID Bhargav; after adding temporary IPv4 routes, gateway 10.214.134.184 and 1.1.1.1 responded to ping.

## Pending
- ESP32 association to NexAlert AP and heartbeat.
- Operator broadcast displayed and ACKed on both OLEDs.
- E22 power-path validation, SPI reset/status and BUSY/DIO1.
- RA-08H firmware capability and raw P2P.
- Approved India RF profile and two-way RF/ACK.
- Sensor integration, power budget, field deployment and soak testing.
