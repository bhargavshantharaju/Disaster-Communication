# Security and privacy review

## Implemented controls to inspect/test
- Operator login/session workflow.
- Field-node shared token header `X-NexAlert-Node-Token`.
- Request body size limit in Flask configuration.
- Local `.env` secrets and restricted file permissions from installer.
- Citizen location is user-initiated; no continuous tracking is intended.

## Known gaps
- One shared field-node token is a controlled-demo credential, not production device identity.
- Per-node credential rotation/revocation, replay protection and signed payloads are pending.
- HTTPS/TLS and local threat model need explicit deployment decisions.
- Rate limiting and audit coverage require further verification.
- Family messaging E2E encryption is a design intent, not implemented/verified.
- Operator role granularity and data retention need formal review.

Never commit `.env`, node tokens, passwords, user data or database backups.
