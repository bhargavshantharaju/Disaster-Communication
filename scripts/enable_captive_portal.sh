#!/usr/bin/env bash
set -Eeuo pipefail
AP_IF="${AP_IF:-wlp0s20f3}"
AP_IP="${AP_IP:-192.168.50.1}"
AP_CON="${AP_CON:-NexAlert-AP}"
DNS_DIR=/etc/NetworkManager/dnsmasq-shared.d
sudo mkdir -p "$DNS_DIR"
printf 'address=/#/%s\n' "$AP_IP" | sudo tee "$DNS_DIR/nexalert-captive-portal.conf" >/dev/null
sudo tee /usr/local/sbin/nexalert-portal-nft.sh >/dev/null <<EOF
#!/usr/bin/env bash
set -e
nft delete table ip nexalert_portal 2>/dev/null || true
nft add table ip nexalert_portal
nft 'add chain ip nexalert_portal prerouting { type nat hook prerouting priority dstnat; policy accept; }'
nft add rule ip nexalert_portal prerouting iifname "$AP_IF" tcp dport 80 redirect to :5000
EOF
sudo chmod +x /usr/local/sbin/nexalert-portal-nft.sh
sudo tee /etc/systemd/system/nexalert-portal.service >/dev/null <<'EOF'
[Unit]
Description=NexAlert captive portal HTTP interception
After=NetworkManager.service
Wants=NetworkManager.service
[Service]
Type=oneshot
ExecStart=/usr/local/sbin/nexalert-portal-nft.sh
RemainAfterExit=yes
[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable nexalert-portal.service
sudo systemctl restart NetworkManager
sleep 4
nmcli connection up "$AP_CON" || true
sleep 3
sudo systemctl restart nexalert-portal.service
printf '\nCaptive portal rules installed. Test by forgetting NEXALERT on the phone, reconnecting, then opening http://neverssl.com\n'
