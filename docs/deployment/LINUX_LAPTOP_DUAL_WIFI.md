# Ubuntu laptop: dual Wi-Fi configuration

## Intended topology
- USB Realtek 8821CU (`wlx38a28c000533` in the latest log): client to the phone hotspot as optional internet uplink.
- Internal Intel AX201 (`wlp0s20f3`): broadcasts the isolated NexAlert AP.
- NexAlert gateway: `192.168.50.1/24`, app port 5000.
- Phone/ESP32 clients join `NEXALERT`; they do not join the uplink hotspot.

## Evidence from the latest owner log
USB Realtek connected to SSID `Bhargav` and received `10.214.134.158/24`. NetworkManager reported no IPv4 gateway and `ip addr` marked the address `noprefixroute`. The owner temporarily added:
- `10.214.134.0/24 dev wlx38a28c000533 src 10.214.134.158`
- default via `10.214.134.184`

After that, ping to gateway `10.214.134.184` and `1.1.1.1` succeeded. This proves the temporary route correction worked in that session. It does not prove the route persists after reconnect/reboot.

## Step 1 — identify adapters
```bash
nmcli device status
iw dev
ip -4 addr
```
Confirm the actual adapters before running scripts. Do not assume names if the USB dongle or laptop changes.

## Step 2 — repair USB uplink route
The current observed profile was `Bhargav 1`, interface `wlx38a28c000533`, gateway `10.214.134.184`, subnet `10.214.134.0/24`. To persist the observed route:
```bash
sudo PROFILE="Bhargav 1" IFACE=wlx38a28c000533 GATEWAY=10.214.134.184 SUBNET=10.214.134.0/24 ./scripts/linux/repair_usb_uplink_route.sh
```
Only use those values if they still match `nmcli` and `ip addr`. The script changes that one NetworkManager profile and reconnects it. It does not save hotspot credentials in the repository.

## Step 3 — configure Intel as NexAlert AP
```bash
sudo AP_IFACE=wlp0s20f3 ./scripts/linux/configure_nexalert_ap.sh
```
Enter a new AP password interactively. Do not reuse a phone hotspot password. Review the profile and activate:
```bash
nmcli connection show NexAlert-AP
sudo nmcli connection up NexAlert-AP
```
Check:
```bash
nmcli device status
ip -4 addr show wlp0s20f3
```
Expected gateway address: `192.168.50.1/24`. Connect a phone to `NEXALERT`, verify it receives a `192.168.50.x` address, then open `http://192.168.50.1:5000/`.

## Rollback
```bash
sudo nmcli connection down NexAlert-AP
sudo nmcli connection delete NexAlert-AP
```
Or run `scripts/linux/rollback_nexalert_ap.sh`. This does not delete the USB uplink profile.

## Safety notes
- NetworkManager shared mode is used for the AP. Do not bridge the AP to the uplink.
- Local portal and ESP32 communication must continue if the phone hotspot/internet is off.
- Do not disable the active USB uplink while creating the AP.
- The AP profile defaults to autoconnect off to avoid surprise network changes.
