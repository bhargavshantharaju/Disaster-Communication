# Message protocol status

The current ESP32 application contract is JSON over local HTTP. Heartbeat and command/ACK payloads are implemented in the firmware and Flask routes. The radio-independent binary packet envelope for future LoRa (version, stable message ID, source/destination, type, sequence, TTL, payload length, payload and integrity check) remains a design requirement, not a validated radio protocol. ACKs must refer to the original stable message ID. Do not carry voice, images or map tiles over LoRa.
