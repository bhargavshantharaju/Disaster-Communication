# Candidate radio modules

## EBYTE E22-900M22S
SX126x-family SPI radio. The photographed SmarElex HAT exposes NSS, SCK, MOSI, MISO, RST, BUSY, DIO1 and additional controls. SPI reset/status communication has not been demonstrated. Verify HAT schematic, power path, logic levels and driver compatibility first.

## AI-Thinker RA-08H
Two modules on Elecrow Crowtail RA-08H V1.3 carriers responded to UART AT commands. At least one reported firmware v1.3.4 LoRaWAN EU868. UART responsiveness does not prove raw LoRa P2P. Read and preserve both complete configurations; do not flash without exact firmware compatibility and recovery.

## Pairing decision
Use matched pairs only: E22-to-E22 or RA-08H-to-RA-08H. Do not assume cross-family interoperability. Do not select the final radio until two-way packets and ACKs are validated under a verified India-compliant configuration.
