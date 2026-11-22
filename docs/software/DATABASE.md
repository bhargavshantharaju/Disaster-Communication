# Database

The existing SQLite schema and initialization in `backend/app.py` are authoritative for this build. The application includes persistence for incidents/alerts, messages, contacts and node/field-command workflows. Do not replace the schema blindly. Before migration, back up the database and inspect existing tables; use additive migrations and preserve records. A future normalized schema may separate Incident, Device, Message, DeliveryAttempt, Transport and AuditEvent, but this ZIP does not claim every conceptual entity is already a dedicated table.
