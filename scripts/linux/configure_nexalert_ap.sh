#!/usr/bin/env bash
set -euo pipefail

# Configure the selected Wi-Fi interface as the isolated NexAlert AP.
# Usage: sudo AP_IFACE=wlp0s20f3 ./scripts/linux/configure_nexalert_ap.sh
AP_IFACE="${AP_IFACE:-wlp0s20f3}"
CON_NAME="${CON_NAME:-NexAlert-AP}"
SSID="${NEXALERT_SSID:-NEXALERT}"
AP_ADDR="${NEXALERT_AP_ADDR:-192.168.50.1/24}"
CHANNEL="${NEXALERT_CHANNEL:-6}"

if [[ $EUID -ne 0 ]]; then echo "Run with sudo."; exit 1; fi
if ! command -v nmcli >/dev/null; then echo "NetworkManager/nmcli is required."; exit 1; fi
if ! nmcli -t -f DEVICE device status | grep -Fxq "$AP_IFACE"; then
  echo "Interface $AP_IFACE not found. Run: nmcli device status"; exit 1
fi

read -r -s -p "Choose NexAlert AP password (8+ characters): " AP_PASS
echo
if [[ ${#AP_PASS} -lt 8 ]]; then echo "Password must be at least 8 characters."; exit 1; fi

if nmcli -t -f NAME connection show | grep -Fxq "$CON_NAME"; then
  nmcli connection delete "$CON_NAME"
fi

nmcli connection add type wifi ifname "$AP_IFACE" con-name "$CON_NAME" ssid "$SSID"
nmcli connection modify "$CON_NAME" \
  802-11-wireless.mode ap \
  802-11-wireless.band bg \
  802-11-wireless.channel "$CHANNEL" \
  wifi-sec.key-mgmt wpa-psk \
  wifi-sec.psk "$AP_PASS" \
  ipv4.method shared \
  ipv4.addresses "$AP_ADDR" \
  ipv6.method disabled \
  connection.autoconnect no
unset AP_PASS
echo "Created $CON_NAME. It has NOT been activated automatically."
echo "Review with: nmcli connection show $CON_NAME"
echo "Activate with: sudo nmcli connection up $CON_NAME"
