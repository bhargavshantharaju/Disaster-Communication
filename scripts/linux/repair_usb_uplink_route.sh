#!/usr/bin/env bash
set -euo pipefail

# Persistent NetworkManager repair for the observed DHCP profile whose IPv4
# address had noprefixroute and no IPv4 gateway/default route.
# Usage:
# sudo PROFILE="Bhargav 1" IFACE=wlx38a28c000533 GATEWAY=10.214.134.184 SUBNET=10.214.134.0/24 ./scripts/linux/repair_usb_uplink_route.sh
PROFILE="${PROFILE:-Bhargav 1}"
IFACE="${IFACE:-wlx38a28c000533}"
GATEWAY="${GATEWAY:-10.214.134.184}"
SUBNET="${SUBNET:-10.214.134.0/24}"

if [[ $EUID -ne 0 ]]; then echo "Run with sudo."; exit 1; fi
echo "Profile: $PROFILE"
echo "Interface: $IFACE"
echo "Gateway: $GATEWAY"
echo "Subnet route: $SUBNET"
echo "This modifies only the selected NetworkManager profile."
read -r -p "Apply persistent IPv4 gateway/route? [y/N] " answer
[[ "$answer" =~ ^[Yy]$ ]] || exit 0

nmcli connection modify "$PROFILE" ipv4.method auto ipv4.gateway "$GATEWAY" ipv4.routes "$SUBNET"
nmcli connection down "$PROFILE" || true
nmcli connection up "$PROFILE" ifname "$IFACE"
sleep 3
ip -4 route
ping -c 3 "$GATEWAY"
ping -I "$IFACE" -c 3 1.1.1.1
echo "If tests pass, the USB uplink route is active. Verify after reboot."
