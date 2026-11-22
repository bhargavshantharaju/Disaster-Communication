# Deployment

## Ubuntu laptop prototype
Use `INSTALL_ON_LINUX_HOST.sh`, then `scripts/run.sh`. The app should listen on port 5000. Verify `/health` and open the portal locally before enabling AP clients.

## Raspberry Pi
Use `INSTALL_ON_PI.sh` or `scripts/install_pi.sh` after reviewing Pi OS version, Python version, network interface and service configuration. Preserve `.env` and the existing SQLite database. Back up before upgrades. Start/stop using the supplied scripts or systemd unit installed by the deployment procedure.

## Data protection
Never overwrite an existing `.env` or database during an update. Back up SQLite before schema changes. Do not commit secrets, tokens or hotspot passwords.
