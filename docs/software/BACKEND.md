# Backend

Flask application with Flask-SocketIO and SQLite. Existing application routes are retained rather than replaced with a new framework. Backend code is in `backend/app.py`; templates/static assets are under `backend/`.

Current backend includes citizen registration/session flow, SOS/alerts, messaging/contacts/directory, operator authentication/dashboard, node registry, field-node heartbeat, command polling/ACK, map status and offline raster tile route. Confirm exact request/response schemas in the source before extending. Runtime dependency pins are in `requirements.txt`.
