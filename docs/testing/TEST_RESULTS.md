# Test results — packaging build 22 November 2026

## Executed
- `python3 -m compileall -q backend tests` — exit code 0.
- `bash -n` on all 12 shell scripts — no syntax failures.
- `node --check` on dashboard inline JavaScript — pass.
- `node --check` on operator login inline JavaScript — pass.
- Citizen portal inline JavaScript — pass after substituting the expected Jinja server-side expression `{{ alert_types|tojson }}` with `[]` for static parsing.
- `pytest -q` — attempted; collection stopped with `ModuleNotFoundError: No module named 'flask'`. No test cases executed.
- `arduino-cli` — not installed; firmware compile/upload not run.
- No `.mbtiles`, `leaflet.js` or `leaflet.css` assets were present in supplied files; no map tile rendering test could be performed.

## Target-host commands after installation
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt pytest
python -m compileall -q backend tests
python -m pytest -q
./scripts/verify.sh
```

## Hardware acceptance still required
Connect a phone to the NexAlert AP; verify DHCP and portal access. Flash NODE-01 and NODE-02; verify heartbeat, operator broadcast on OLED, ACK and reconnect. Install raster MBTiles and local Leaflet assets; disconnect internet and verify map. No RF test until electrical and regulatory gates are satisfied.

A blocked test collection is not a passing test result.
