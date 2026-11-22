# NexAlert project overview

NexAlert is an offline-first emergency incident reporting and local communications system for disaster response. Initial operating context is coastal Karnataka, with a broader disaster-response mission.

## Intended deployment
One central gateway (Raspberry Pi 5, 4 GB target) creates a local Wi-Fi access point and hosts the application. Citizens connect using ordinary phones and a browser. Operators use an authenticated dashboard. Two ESP32 DevKit field nodes join the same local network for health reporting and operator-command acknowledgement. Optional internet is an uplink, not a dependency for local SOS persistence.

## Current prototype split
1. Citizen-to-gateway: Wi-Fi + local HTTP/Socket.IO.
2. Operator-to-gateway: browser + local HTTP/Socket.IO.
3. Gateway-to-field-node: Wi-Fi + authenticated HTTP heartbeat/command poll/ACK.
4. Gateway-to-radio-controller: not yet implemented/validated.
5. Field radio link: candidate E22 pair or RA-08H pair; not validated.

## Citizen workflow
Connect to NexAlert AP → open local portal → submit SOS and optional category/urgency/description/location → receive incident reference and truthful local acceptance state. Location must be user-submitted for SOS or explicit sharing; no continuous tracking.

## Operator workflow
Authenticate → inspect incidents and map → review citizen/node records → register nodes with verified coordinates → acknowledge/resolve incidents → broadcast instructions → review node heartbeats and command acknowledgements.

## Non-functional goals
Offline-first operation, durable SQLite records, privacy-preserving location, bounded retry and duplicate suppression, two field nodes, English/Kannada, 48-hour runtime target, ~100 citizens target and two concurrent IP voice calls target. These are not performance claims.

## Definition of a credible demo
Citizen SOS is stored locally and appears on the operator dashboard; a Wi-Fi field node reports heartbeat; operator broadcast reaches node OLED and is acknowledged; restart preserves records. Any radio simulation is labelled simulated. Physical LoRa is claimed only after approved two-way RF evidence.
