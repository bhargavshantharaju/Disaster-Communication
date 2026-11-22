# Security and local configuration

The backend requires `NEXALERT_SECRET` with at least 32 characters and reads operator and node credentials from environment configuration. Copy `.env.example` to `.env`, replace all placeholders with unique random values, and keep `.env` private.

Do not commit credentials, Wi-Fi passwords, provisioned device tokens, local databases, logs, or private keys. The firmware must be provisioned for the target network; do not embed shared production secrets in public firmware builds. Use HTTPS and secure cookies when deploying beyond an isolated development network. Restrict network access to trusted interfaces and operators.

This project is a prototype. Complete a deployment-specific security review before operational emergency use.
