# Acknowledgement and retry policy

The current ESP32 node polls commands and posts an ACK after displaying each command. The dashboard must distinguish node heartbeat freshness from command acknowledgement. For future radio delivery, use stable message IDs, bounded retries/backoff, duplicate suppression, expiry and explicit queued/sent/ACK/failed states. A Wi-Fi HTTP ACK is not a LoRa ACK or proof of rescue-team receipt.
