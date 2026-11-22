# NexAlert voice status

## Implemented in the current-source integration pass
- Authenticated Socket.IO signalling for citizen-to-control-room and citizen-to-citizen calls.
- One call ID is shared across call request, SDP and ICE events.
- Early ICE candidates are buffered by the browser until a remote description is set.
- Citizen UI has incoming Accept/Reject controls; the existing operator UI accepts incoming citizen calls.
- Media is direct WebRTC peer-to-peer over the same Wi-Fi/LAN. Flask/Socket.IO carries signalling, not audio.

## Requirements and limits
- Microphone access requires HTTPS with a trusted certificate and explicit browser permission.
- `iceServers: []` means there is no STUN/TURN relay. Peers must be directly reachable on the same LAN; AP client isolation or restrictive firewall rules can prevent media connectivity.
- This integration has not been verified with a real two-device microphone call in the current execution environment.
- PTT is still floor-control signalling only. It does not currently transmit or relay audio. Do not treat the PTT control as a working voice channel yet.
- Voice uses Wi-Fi/IP only; it is not transported over LoRa.
