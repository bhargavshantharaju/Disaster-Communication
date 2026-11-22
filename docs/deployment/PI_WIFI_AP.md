# Raspberry Pi Wi-Fi AP deployment

The Pi is the intended field gateway. Before changing networking, save current NetworkManager/hostapd configuration and ensure SSH/console rollback access. Identify actual Wi-Fi interface names with `nmcli device status` and `iw dev`. Do not use the laptop's `wlp0s20f3`/`wlx38a28c000533` names on the Pi.

Required behavior:
- Dedicated NexAlert SSID and WPA2 password.
- Gateway address `192.168.50.1/24`.
- DHCP leases for citizen phones and ESP32s.
- Local DNS/captive portal behavior where supported by the deployment image.
- Flask service bound to `0.0.0.0:5000`.
- Local assets and database on Pi storage.
- Optional uplink routed/NATed only if needed; no L2 bridge.
- AP and local application recover after reboot and uplink loss.

The existing installer/service scripts should be reviewed against the Pi's actual OS and interface setup before field deployment. Use a staged change and rollback; do not run a laptop AP script blindly on the Pi.
