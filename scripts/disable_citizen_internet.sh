#!/usr/bin/env bash
# Block forwarding from the NexAlert AP to every other interface.
# Local traffic to the gateway itself (192.168.50.1:5000/DNS) remains allowed.
set -euo pipefail
AP_IF="${NEXALERT_AP_IF:-wlp0s20f3}"
AP_NET="${NEXALERT_AP_NET:-192.168.50.0/24}"
if ! ip link show "$AP_IF" >/dev/null 2>&1; then echo "ERROR: AP interface $AP_IF not found" >&2; exit 1; fi
if ! command -v nft >/dev/null 2>&1; then echo "ERROR: nftables is required (install package nftables)" >&2; exit 1; fi
sudo nft list table inet nexalert_isolation >/dev/null 2>&1 && sudo nft delete table inet nexalert_isolation || true
sudo nft -f - <<EOF
table inet nexalert_isolation {
  chain forward {
    type filter hook forward priority -5; policy accept;
    iifname "$AP_IF" ip saddr $AP_NET counter drop comment "NexAlert citizens have no routed internet/uplink access"
  }
}
EOF
echo "Citizen internet forwarding BLOCKED on $AP_IF ($AP_NET). Local gateway services remain reachable."
echo "Verify from a connected phone: portal should load; public sites should fail."
