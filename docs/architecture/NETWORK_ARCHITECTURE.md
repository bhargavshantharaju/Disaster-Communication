# Network architecture

## Laptop prototype topology
- Internal Intel AX201: NexAlert AP, observed interface `wlp0s20f3`.
- USB Realtek 8821CU: optional client uplink, observed interface `wlx38a28c000533`.
- NexAlert AP address: `192.168.50.1/24`.
- NexAlert SSID: `NEXALERT`.
- Backend: TCP 5000; portal `http://192.168.50.1:5000/`.
- Optional uplink hotspot observed as SSID `Bhargav`; credentials are not stored in this repository.

The user-provided diagnostic log shows USB client address `10.214.134.158/24`, gateway `10.214.134.184`, and successful gateway/internet pings after manually adding a connected route and default route. This proves that temporary route repair worked at that moment. It does not prove the persistent NetworkManager profile is fixed or that the SSID is definitely the user's phone hotspot.

## Separation
The AP is its own `192.168.50.0/24` subnet. Do not bridge it into the phone/home uplink. Use NetworkManager shared mode for controlled NAT only if client internet access is needed. Local citizen-to-gateway traffic must not rely on NAT or external internet.

## Laptop setup
See `docs/deployment/LINUX_LAPTOP_DUAL_WIFI.md` and `scripts/linux/`. Scripts default to the interfaces observed in the latest logs but accept environment overrides. Confirm interface mapping with `nmcli device status` before executing.
