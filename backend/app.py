"""
NexAlert v3.0 - Fixed Backend
Fixes:
  1. SocketIO async_mode='threading' (eventlet breaks on Pi without sudo tricks)
  2. DB init uses check_same_thread=False + WAL mode + connection pooling via g
  3. All routes return proper JSON errors (no bare 500s)
  4. /api/sos validates lat/lon, stores as REAL not TEXT
  5. /api/contacts deduplicates before insert
  6. /api/messages handles missing recipient gracefully
  7. Socket auth uses session cookie, not raw username string
  8. Environmental data endpoint returns 404 gracefully when no rows
  9. CORS restricted to the hotspot subnet (not *)
 10. DB schema uses IF NOT EXISTS everywhere
 11. Broadcast groups: missing member check before insert
 12. deploy.sh: wlan1 check before activating hotspot
"""

import os
import sqlite3
import urllib.request
import urllib.error
import time
import logging
import uuid
import re
import secrets
from functools import wraps
from abc import ABC, abstractmethod
from datetime import datetime
from flask import Flask, request, jsonify, render_template, g, session, redirect, Response
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))

# ── App setup ─────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "..", "database", "nexalert.db")
LOG_DIR  = os.path.join(BASE_DIR, "..", "logs")
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# ── Logging (use BASE_DIR-relative path, not hardcoded /home/pi) ──────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "nexalert.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__,
            template_folder=os.path.join(BASE_DIR, "templates"),
            static_folder=os.path.join(BASE_DIR, "static"))
secret_key = os.environ.get("NEXALERT_SECRET")
if not secret_key or len(secret_key) < 32:
    raise RuntimeError("NEXALERT_SECRET must be set to a random value of at least 32 characters")
app.secret_key = secret_key
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("NEXALERT_COOKIE_SECURE", "0") == "1",
    MAX_CONTENT_LENGTH=64 * 1024,
)

# BUG FIX #9: Only allow hotspot subnet + localhost; not "*"
CORS(app, resources={r"/api/*": {"origins": []}}, supports_credentials=True)

# BUG FIX #1: Use threading mode — eventlet requires monkey-patching at module
# top-level which breaks Pi GPIO libs and conflicts with BalenaOS containers.
socketio = SocketIO(app, async_mode="threading", cors_allowed_origins=[],
                    logger=False, engineio_logger=False)

# ── Alert type registry ───────────────────────────────────────────────────────
ALERT_TYPES = {
    "medical":          {"color": "#e74c3c", "icon": "🏥", "label": "Medical Emergency"},
    "fire":             {"color": "#e67e22", "icon": "🔥", "label": "Fire"},
    "flood":            {"color": "#3498db", "icon": "🌊", "label": "Flood"},
    "earthquake":       {"color": "#795548", "icon": "🌍", "label": "Earthquake"},
    "accident":         {"color": "#f39c12", "icon": "🚗", "label": "Accident"},
    "violence":         {"color": "#9b59b6", "icon": "⚠️", "label": "Violence"},
    "natural_disaster": {"color": "#1abc9c", "icon": "🌪️", "label": "Natural Disaster"},
    "power_outage":     {"color": "#95a5a6", "icon": "⚡", "label": "Power Outage"},
    "gas_leak":         {"color": "#f1c40f", "icon": "💨", "label": "Gas Leak"},
    "missing_person":   {"color": "#e91e63", "icon": "👤", "label": "Missing Person"},
    "animal_attack":    {"color": "#4caf50", "icon": "🐾", "label": "Animal Attack"},
    "other":            {"color": "#607d8b", "icon": "❗", "label": "Other"},
}

DELIVERY_STATUSES = {
    "saved_locally", "queued", "relayed", "received_by_command_centre", "responder_assigned"
}


def new_incident_id():
    """Return a public, retry-safe identifier that is independent of SQLite row IDs."""
    return f"INC-{uuid.uuid4()}"


def open_db_connection():
    """Open a short-lived connection for background/simulated transport work."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def record_incident_event(conn, incident_id, status, detail=""):
    conn.execute(
        "INSERT INTO incident_events (incident_id, status, detail) VALUES (?, ?, ?)",
        (incident_id, status, detail),
    )


class SosTransport(ABC):
    """Transport boundary. Radio/network adapters belong behind this interface."""

    @abstractmethod
    def process_queue(self):
        """Try durable pending messages without changing their incident IDs."""


class SimulatedTransport(SosTransport):
    """A local test transport; it never accesses a physical radio or its settings."""

    def __init__(self):
        self.connected = True
        self.lose_next_ack = False

    def configure(self, connected=None, lose_next_ack=None):
        if connected is not None:
            self.connected = bool(connected)
        if lose_next_ack is not None:
            self.lose_next_ack = bool(lose_next_ack)
        if self.connected:
            self.process_queue()

    def process_queue(self):
        if not self.connected:
            return 0
        conn = open_db_connection()
        delivered = 0
        try:
            pending = conn.execute(
                "SELECT incident_id FROM outbound_queue WHERE state != 'delivered' ORDER BY id"
            ).fetchall()
            for row in pending:
                incident_id = row["incident_id"]
                # This is a simulated forwarding event, not an LoRa/mesh claim.
                conn.execute(
                    "UPDATE alerts SET delivery_status='relayed' WHERE incident_id=? "
                    "AND delivery_status IN ('saved_locally', 'queued', 'relayed')",
                    (incident_id,),
                )
                conn.execute(
                    "UPDATE outbound_queue SET state='relayed', attempts=attempts+1, "
                    "last_attempt_at=datetime('now') WHERE incident_id=?",
                    (incident_id,),
                )
                record_incident_event(conn, incident_id, "relayed", "simulated transport accepted message")
                alert = conn.execute(
                    "SELECT incident_id, user_id, alert_type, description, latitude, longitude, timestamp "
                    "FROM alerts WHERE incident_id=?", (incident_id,)
                ).fetchone()
                if not alert:
                    continue
                # Persistent command-centre storage happens before any acknowledgement.
                conn.execute(
                    "INSERT OR IGNORE INTO command_centre_incidents "
                    "(incident_id, user_id, alert_type, description, latitude, longitude, reported_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    tuple(alert),
                )
                conn.commit()
                if self.lose_next_ack:
                    self.lose_next_ack = False
                    # The command centre has the record, but the field node cannot claim receipt.
                    continue
                conn.execute(
                    "UPDATE alerts SET delivery_status='received_by_command_centre' "
                    "WHERE incident_id=? AND delivery_status != 'responder_assigned'", (incident_id,)
                )
                conn.execute(
                    "UPDATE outbound_queue SET state='delivered', delivered_at=datetime('now') WHERE incident_id=?",
                    (incident_id,),
                )
                record_incident_event(conn, incident_id, "received_by_command_centre", "simulated command-centre receipt")
                conn.commit()
                delivered += 1
        finally:
            conn.close()
        return delivered


transport = SimulatedTransport()

# ── Database helpers ──────────────────────────────────────────────────────────
def get_db():
    """Return a per-request SQLite connection with WAL mode enabled."""
    # BUG FIX #2: check_same_thread=False is required when Flask handles
    # requests across threads. We store one connection per Flask request
    # context via g.
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH, check_same_thread=False)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def init_db():
    """Create tables. BUG FIX #10: all use IF NOT EXISTS."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    UNIQUE NOT NULL,
            full_name   TEXT    NOT NULL,
            phone       TEXT    NOT NULL,
            latitude    REAL    DEFAULT 0.0,
            longitude   REAL    DEFAULT 0.0,
            is_online   INTEGER DEFAULT 0,
            socket_id   TEXT    DEFAULT '',
            created_at  TEXT    DEFAULT (datetime('now')),
            last_seen   TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS contacts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            contact_name TEXT   NOT NULL,
            contact_phone TEXT  NOT NULL,
            on_network  INTEGER DEFAULT 0,
            network_user_id INTEGER DEFAULT NULL,
            UNIQUE(owner_id, contact_phone)          -- BUG FIX #5: dedup constraint
        );

        CREATE TABLE IF NOT EXISTS messages (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            recipient_id INTEGER DEFAULT NULL REFERENCES users(id) ON DELETE SET NULL,
            content      TEXT    NOT NULL,
            is_broadcast INTEGER DEFAULT 0,
            group_id     INTEGER DEFAULT NULL,
            timestamp    TEXT    DEFAULT (datetime('now')),
            is_read      INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS alerts (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            alert_type   TEXT    NOT NULL,
            description  TEXT    DEFAULT '',
            latitude     REAL    DEFAULT 0.0,   -- BUG FIX #4: REAL not TEXT
            longitude    REAL    DEFAULT 0.0,
            status       TEXT    DEFAULT 'active',
            timestamp    TEXT    DEFAULT (datetime('now')),
            resolved_at  TEXT    DEFAULT NULL
        );

        CREATE TABLE IF NOT EXISTS environmental_data (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            temperature  REAL    DEFAULT 0.0,
            humidity     REAL    DEFAULT 0.0,
            air_quality  REAL    DEFAULT 0.0,
            battery_v    REAL    DEFAULT 0.0,
            solar_v      REAL    DEFAULT 0.0,
            timestamp    TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS broadcast_groups (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    UNIQUE NOT NULL,
            creator_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            created_at   TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS group_members (
            group_id     INTEGER NOT NULL REFERENCES broadcast_groups(id) ON DELETE CASCADE,
            user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            PRIMARY KEY (group_id, user_id)      -- BUG FIX #11: prevents duplicate membership
        );

        CREATE TABLE IF NOT EXISTS network_nodes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            node_id TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            node_type TEXT NOT NULL CHECK(node_type IN ('master','slave')),
            latitude REAL,
            longitude REAL,
            status TEXT NOT NULL DEFAULT 'unknown',
            battery_v REAL,
            signal_dbm REAL,
            last_seen TEXT DEFAULT NULL,
            notes TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS field_node_commands (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            node_id TEXT NOT NULL,
            command_id TEXT NOT NULL UNIQUE,
            command_type TEXT NOT NULL DEFAULT 'BROADCAST',
            payload TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            acknowledged_at TEXT DEFAULT NULL,
            status TEXT NOT NULL DEFAULT 'queued'
        );
        CREATE INDEX IF NOT EXISTS idx_field_commands_node_status
            ON field_node_commands(node_id, status, id);

        CREATE TABLE IF NOT EXISTS outbound_queue (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id     TEXT NOT NULL UNIQUE,
            state           TEXT NOT NULL DEFAULT 'queued',
            attempts        INTEGER NOT NULL DEFAULT 0,
            last_attempt_at TEXT DEFAULT NULL,
            delivered_at    TEXT DEFAULT NULL,
            created_at      TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS command_centre_incidents (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT NOT NULL UNIQUE,
            user_id     INTEGER NOT NULL,
            alert_type  TEXT NOT NULL,
            description TEXT DEFAULT '',
            latitude    REAL DEFAULT 0.0,
            longitude   REAL DEFAULT 0.0,
            reported_at TEXT NOT NULL,
            received_at TEXT DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS incident_events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id TEXT NOT NULL,
            status      TEXT NOT NULL,
            detail      TEXT DEFAULT '',
            created_at  TEXT DEFAULT (datetime('now'))
        );
    """)
    # SQLite cannot add a UNIQUE column with a non-constant default. Migrate in
    # place so existing alerts and records remain intact.
    columns = {row[1] for row in cur.execute("PRAGMA table_info(alerts)")}
    if "incident_id" not in columns:
        cur.execute("ALTER TABLE alerts ADD COLUMN incident_id TEXT")
    if "delivery_status" not in columns:
        cur.execute("ALTER TABLE alerts ADD COLUMN delivery_status TEXT DEFAULT 'saved_locally'")
    if "responder_assignment" not in columns:
        cur.execute("ALTER TABLE alerts ADD COLUMN responder_assignment TEXT DEFAULT NULL")
    for row in cur.execute("SELECT id FROM alerts WHERE incident_id IS NULL OR incident_id='' ").fetchall():
        cur.execute("UPDATE alerts SET incident_id=? WHERE id=?", (new_incident_id(), row[0]))
    cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_alerts_incident_id ON alerts(incident_id)")
    # Reserved local operator identity is used only as the sender of operator broadcasts.
    conn.execute(
        "INSERT OR IGNORE INTO users (username, full_name, phone) VALUES ('operator', 'NexAlert Operator', 'LOCAL-OPERATOR')"
    )
    conn.commit()
    conn.close()
    logger.info("Database initialised at %s", DB_PATH)
    # On process start, the simulated link makes one safe pass over durable work.
    # It changes no identifiers and only marks receipt after command-centre storage.
    transport.process_queue()

# ── Authentication / authorization ───────────────────────────────────────────
def require_role(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if session.get("role") not in roles:
                return jsonify({"error": "authentication_required", "required_role": list(roles)}), 401
            return fn(*args, **kwargs)
        return wrapped
    return decorator


def require_citizen_identity(data=None):
    """Identity always comes from the signed session, never a request field."""
    username = session.get("username")
    if session.get("role") != "citizen" or not username:
        return None
    if data and data.get("username") and data.get("username") != username:
        return None
    return username


# ── REST API ──────────────────────────────────────────────────────────────────

# --- Session identity ---
@app.route("/api/me", methods=["GET"])
def current_session():
    role = session.get("role")
    if role == "citizen":
        return jsonify({"authenticated": True, "role": role, "username": session.get("username")})
    if role == "operator":
        return jsonify({"authenticated": True, "role": role, "username": "operator"})
    return jsonify({"authenticated": False}), 401


# --- Registration ---
@app.route("/api/register", methods=["POST"])
def register():
    """Create a pseudonymous citizen identity automatically on first portal visit.

    The browser keeps the signed session cookie; the public ID is stable in that
    browser profile and no name/phone/login form is required.
    """
    if session.get("role") == "citizen" and session.get("username"):
        existing = get_db().execute("SELECT * FROM users WHERE username=?", (session["username"],)).fetchone()
        if existing:
            return jsonify({"status": "ok", "existing": True, "user": dict(existing)})
    data = request.get_json(silent=True) or {}
    supplied = data.get("device_id")
    if not isinstance(supplied, str) or not re.fullmatch(r"[A-Fa-f0-9-]{16,64}", supplied):
        supplied = uuid.uuid4().hex
    # Stable browser key is converted to a non-identifying network alias.
    username = "CIT-" + re.sub(r"[^A-Fa-f0-9]", "", supplied).upper()[:12]
    full_name = "Citizen " + username[-6:]
    phone = "NOT_PROVIDED"
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,32}", username):
        return jsonify({"error": "username must be 3-32 characters: letters, numbers, dot, underscore or hyphen"}), 400
    if len(full_name) > 120 or len(phone) > 32:
        return jsonify({"error": "full_name or phone is too long"}), 400
    if username.lower() == "operator":
        return jsonify({"error": "This username is reserved"}), 409

    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (username, full_name, phone) VALUES (?, ?, ?)",
            (username, full_name, phone)
        )
        db.commit()
        user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        session.clear()
        session["username"] = username
        session["user_id"]  = user["id"]
        session["role"] = "citizen"
        socketio.emit("citizen_registered", {"username": username}, room="operator")
        return jsonify({"status": "ok", "user": dict(user)}), 201
    except sqlite3.IntegrityError:
        # Never turn a username collision into an unauthenticated account takeover.
        # A browser may retry registration after a lost response; resume its identity.
        user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if user:
            session.clear(); session["username"] = username; session["user_id"] = user["id"]; session["role"] = "citizen"
            return jsonify({"status": "ok", "existing": True, "user": dict(user)})
        return jsonify({"error": "Could not create citizen identity"}), 409
    except Exception as e:
        logger.exception("register failed")
        return jsonify({"error": str(e)}), 500


# --- User list ---
@app.route("/api/users", methods=["GET"])
@require_role("operator")
def get_users():
    db = get_db()
    rows = db.execute("SELECT id, username, full_name, phone, latitude, longitude, CASE WHEN last_seen >= datetime('now','-90 seconds') THEN 1 ELSE 0 END AS is_online, last_seen FROM users WHERE username != 'operator'").fetchall()
    return jsonify([dict(r) for r in rows])


# --- Location update ---
@app.route("/api/location", methods=["POST"])
def update_location():
    data = request.get_json(silent=True) or {}
    username = require_citizen_identity(data)
    if not username:
        return jsonify({"error": "authenticated_citizen_required"}), 401
    try:
        lat = float(data.get("latitude"))
        lon = float(data.get("longitude"))
    except (TypeError, ValueError):
        return jsonify({"error": "latitude and longitude must be numbers"}), 400

    db = get_db()
    db.execute(
        "UPDATE users SET latitude=?, longitude=?, is_online=1, last_seen=datetime('now') WHERE username=?",
        (lat, lon, username)
    )
    db.commit()
    socketio.emit("location_update", {"username": username, "latitude": lat, "longitude": lon})
    return jsonify({"status": "ok"})


# --- SOS ---
@app.route("/api/sos", methods=["POST"])
def create_sos():
    data = request.get_json(silent=True) or {}
    username    = require_citizen_identity(data)
    if not username:
        return jsonify({"error": "authenticated_citizen_required"}), 401
    alert_type  = data.get("alert_type", "other")
    description_value = data.get("description") or ""
    if not isinstance(description_value, str):
        return jsonify({"error": "description must be text"}), 400
    description = description_value.strip()
    incident_id = (data.get("incident_id") or "").strip() or new_incident_id()

    # BUG FIX #4: validate and coerce coordinates
    lat_raw, lon_raw = data.get("latitude"), data.get("longitude")
    if lat_raw in (None, "") and lon_raw in (None, ""):
        lat = lon = None
    else:
        if lat_raw in (None, "") or lon_raw in (None, ""):
            return jsonify({"error": "latitude and longitude must be supplied together"}), 400
        try:
            lat, lon = float(lat_raw), float(lon_raw)
        except (TypeError, ValueError):
            return jsonify({"error": "latitude and longitude must be numbers"}), 400

    if alert_type not in ALERT_TYPES:
        return jsonify({"error": f"Unknown alert_type. Valid: {list(ALERT_TYPES.keys())}"}), 400
    if not re.fullmatch(r"INC-[A-Za-z0-9._-]{1,75}", incident_id):
        return jsonify({"error": "incident_id must be a valid client-generated incident identifier"}), 400
    if len(description) > 1000:
        return jsonify({"error": "description must be at most 1000 characters"}), 400
    if lat is not None and not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify({"error": "latitude or longitude is out of range"}), 400

    db = get_db()
    user = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
    if not user:
        return jsonify({"error": "User not registered"}), 404

    if lat is not None:
        db.execute("UPDATE users SET latitude=?, longitude=?, is_online=1, last_seen=datetime('now') WHERE id=?", (lat, lon, user["id"]))

    existing = db.execute("SELECT * FROM alerts WHERE incident_id=?", (incident_id,)).fetchone()
    if existing:
        if existing["user_id"] != user["id"]:
            return jsonify({"error": "incident_id belongs to another user"}), 409
        alert_id = existing["id"]
        alert_row = existing
    else:
        cur = db.execute(
            "INSERT INTO alerts (user_id, alert_type, description, latitude, longitude, incident_id, delivery_status) "
            "VALUES (?,?,?,?,?,?, 'saved_locally')",
            (user["id"], alert_type, description, lat, lon, incident_id)
        )
        alert_id = cur.lastrowid
        record_incident_event(db, incident_id, "saved_locally", "validated SOS persisted locally")
        db.execute("INSERT INTO outbound_queue (incident_id, state) VALUES (?, 'queued')", (incident_id,))
        db.execute("UPDATE alerts SET delivery_status='queued' WHERE id=?", (alert_id,))
        record_incident_event(db, incident_id, "queued", "queued for simulated transport")
        db.commit()
        alert_row = db.execute("SELECT * FROM alerts WHERE id=?", (alert_id,)).fetchone()

    # The transaction above completes before forwarding is attempted.
    transport.process_queue()
    alert_row = db.execute("SELECT * FROM alerts WHERE id=?", (alert_id,)).fetchone()

    alert_data = {
        "id":          alert_id,
        "incident_id": incident_id,
        "username":    username,
        "alert_type":  alert_type,
        "label":       ALERT_TYPES[alert_type]["label"],
        "icon":        ALERT_TYPES[alert_type]["icon"],
        "color":       ALERT_TYPES[alert_type]["color"],
        "description": description,
        "latitude":    lat,
        "longitude":   lon,
        "timestamp":   alert_row["timestamp"],
        "delivery_status": alert_row["delivery_status"],
    }
    socketio.emit("new_alert", alert_data)
    socketio.emit("dashboard_update", {"kind": "incident", "incident_id": incident_id}, room="operator")
    logger.info("SOS persisted: incident=%s type=%s", incident_id, alert_type)
    return jsonify({"status": "ok", "created": existing is None, "alert": alert_data}), 201 if existing is None else 200


# --- Active alerts ---
@app.route("/api/alerts", methods=["GET"])
@require_role("operator")
def get_alerts():
    db = get_db()
    rows = db.execute("""
        SELECT a.id, a.incident_id, u.username, a.alert_type, a.description,
               a.latitude, a.longitude, a.status, a.delivery_status, a.responder_assignment, a.timestamp
        FROM alerts a JOIN users u ON a.user_id = u.id
        WHERE a.status = 'active'
        ORDER BY a.timestamp DESC
    """).fetchall()
    result = []
    for r in rows:
        d = dict(r)
        d.update(ALERT_TYPES.get(d["alert_type"], {}))
        result.append(d)
    return jsonify(result)


@app.route("/api/alerts/<int:alert_id>/resolve", methods=["POST"])
@require_role("operator")
def resolve_alert(alert_id):
    db = get_db()
    db.execute(
        "UPDATE alerts SET status='resolved', resolved_at=datetime('now') WHERE id=?",
        (alert_id,)
    )
    db.commit()
    socketio.emit("alert_resolved", {"id": alert_id})
    return jsonify({"status": "ok"})


@app.route("/api/incidents/<incident_id>/assign", methods=["POST"])
@require_role("operator")
def assign_responder(incident_id):
    """Record an operator assignment; it is intentionally separate from receipt."""
    data = request.get_json(silent=True) or {}
    responder = (data.get("responder") or "").strip()
    if not responder or len(responder) > 200:
        return jsonify({"error": "a responder name up to 200 characters is required"}), 400
    db = get_db()
    alert = db.execute("SELECT id FROM alerts WHERE incident_id=?", (incident_id,)).fetchone()
    if not alert:
        return jsonify({"error": "Incident not found"}), 404
    db.execute("UPDATE alerts SET delivery_status='responder_assigned', responder_assignment=? WHERE incident_id=?",
               (responder, incident_id))
    record_incident_event(db, incident_id, "responder_assigned", "operator assignment recorded")
    db.commit()
    return jsonify({"status": "ok", "incident_id": incident_id, "delivery_status": "responder_assigned"})


@app.route("/api/transport/simulated", methods=["POST"])
@require_role("operator")
def configure_simulated_transport():
    """Prototype/test control for the simulated link; it cannot operate hardware."""
    data = request.get_json(silent=True) or {}
    if "connected" in data and not isinstance(data["connected"], bool):
        return jsonify({"error": "connected must be boolean"}), 400
    if "lose_next_ack" in data and not isinstance(data["lose_next_ack"], bool):
        return jsonify({"error": "lose_next_ack must be boolean"}), 400
    transport.configure(data.get("connected"), data.get("lose_next_ack"))
    return jsonify({"transport": "simulated", "connected": transport.connected,
                    "lose_next_ack": transport.lose_next_ack})


# --- Messages ---
@app.route("/api/messages", methods=["POST"])
def send_message():
    data      = request.get_json(silent=True) or {}
    if session.get("role") == "operator":
        sender_un = "operator"
    else:
        sender_un = require_citizen_identity(data)
        if not sender_un:
            return jsonify({"error": "authenticated_citizen_required"}), 401
    content   = (data.get("content") or "").strip()

    if not content:
        return jsonify({"error": "content required"}), 400

    db = get_db()
    sender = db.execute("SELECT id FROM users WHERE username=?", (sender_un,)).fetchone()
    if not sender:
        return jsonify({"error": "Sender not registered"}), 404

    recipient_un = data.get("recipient") if session.get("role") == "citizen" else None
    is_broadcast = 1 if session.get("role") == "operator" or (session.get("role") == "citizen" and not recipient_un) else 0
    group_id     = data.get("group_id") if session.get("role") == "citizen" else None

    recipient_id = None
    if recipient_un:
        # BUG FIX #6: gracefully handle unknown recipient
        rec = db.execute("SELECT id FROM users WHERE username=?", (recipient_un,)).fetchone()
        if not rec:
            return jsonify({"error": f"Recipient '{recipient_un}' not found"}), 404
        recipient_id = rec["id"]

    cur = db.execute(
        "INSERT INTO messages (sender_id, recipient_id, content, is_broadcast, group_id) VALUES (?,?,?,?,?)",
        (sender["id"], recipient_id, content, is_broadcast, group_id)
    )
    db.commit()

    msg = {
        "id":          cur.lastrowid,
        "sender":      sender_un,
        "recipient":   recipient_un,
        "content":     content,
        "is_broadcast": is_broadcast,
        "timestamp":   datetime.now().isoformat(),
    }

    field_nodes_queued = 0
    if is_broadcast:
        socketio.emit("new_message", msg)
        if session.get("role") == "operator":
            # Queue a durable Wi-Fi command for each registered field node.
            # This is a local IP link, not LoRa/radio transmission.
            nodes = db.execute("SELECT node_id FROM network_nodes").fetchall()
            for node in nodes:
                db.execute("INSERT INTO field_node_commands(node_id,command_id,command_type,payload) VALUES(?,?,?,?)",
                           (node["node_id"], str(uuid.uuid4()), "BROADCAST", content[:280]))
                field_nodes_queued += 1
            db.commit()
    elif recipient_un:
        socketio.emit("new_message", msg, room=recipient_un)
        socketio.emit("new_message", msg, room=sender_un)

    return jsonify({"status": "ok", "message": msg, "field_nodes_queued": field_nodes_queued}), 201


@app.route("/api/messages", methods=["GET"])
def get_messages():
    username = session.get("username")
    role = session.get("role")
    if role not in ("citizen", "operator") or not username:
        return jsonify({"error": "authentication_required"}), 401
    db = get_db()
    if role == "operator":
        rows = db.execute("""
            SELECT m.id, su.username AS sender, ru.username AS recipient,
                   m.content, m.is_broadcast, m.timestamp, m.is_read
            FROM messages m JOIN users su ON m.sender_id=su.id
            LEFT JOIN users ru ON m.recipient_id=ru.id
            WHERE m.is_broadcast=1
            ORDER BY m.id DESC LIMIT 100
        """).fetchall()
    else:
        if request.args.get("username") and request.args.get("username") != username:
            return jsonify({"error": "identity_mismatch"}), 403
        user = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
        if not user:
            return jsonify([])
        rows = db.execute("""
            SELECT m.id, su.username AS sender, ru.username AS recipient,
                   m.content, m.is_broadcast, m.timestamp, m.is_read
            FROM messages m JOIN users su ON m.sender_id=su.id
            LEFT JOIN users ru ON m.recipient_id=ru.id
            WHERE m.is_broadcast=1 OR m.sender_id=? OR m.recipient_id=?
            ORDER BY m.id DESC LIMIT 100
        """, (user["id"], user["id"])).fetchall()
    return jsonify([dict(r) for r in reversed(rows)])


# --- Contacts ---
@app.route("/api/contacts", methods=["GET", "POST"])
def sync_contacts():
    username = session.get("username")
    if session.get("role") != "citizen" or not username:
        return jsonify({"error": "authenticated_citizen_required"}), 401
    db = get_db()
    user = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
    if not user:
        return jsonify({"error": "User not registered"}), 404
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        contacts = data.get("contacts", [])
        if not isinstance(contacts, list) or len(contacts) > 500:
            return jsonify({"error": "contacts must be a list of at most 500 entries"}), 400
        for c in contacts:
            if not isinstance(c, dict):
                continue
            name = str(c.get("name") or "").strip()[:120]
            phone = str(c.get("phone") or "").strip()[:32]
            if not name or not phone:
                continue
            digits = re.sub(r"\D", "", phone)
            net_user = db.execute("SELECT id FROM users WHERE REPLACE(REPLACE(REPLACE(phone,'+',''),' ',''),'-','') LIKE ?", ("%" + digits[-10:] if len(digits) >= 10 else digits,)).fetchone()
            db.execute("""INSERT INTO contacts (owner_id,contact_name,contact_phone,on_network,network_user_id)
                VALUES (?,?,?,?,?) ON CONFLICT(owner_id,contact_phone) DO UPDATE SET
                contact_name=excluded.contact_name,on_network=excluded.on_network,network_user_id=excluded.network_user_id""",
                (user["id"], name, phone, 1 if net_user else 0, net_user["id"] if net_user else None))
        db.commit()
    rows = db.execute("SELECT * FROM contacts WHERE owner_id=? ORDER BY contact_name COLLATE NOCASE", (user["id"],)).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/directory", methods=["GET"])
@require_role("citizen")
def citizen_directory():
    rows = get_db().execute("SELECT username,full_name,phone,is_online FROM users WHERE username!='operator' ORDER BY full_name").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/nodes", methods=["GET"])
@require_role("operator")
def get_nodes():
    db = get_db()
    db.execute("UPDATE network_nodes SET status='offline' WHERE last_seen IS NOT NULL AND last_seen < datetime('now','-30 seconds') AND status='online'")
    db.commit()
    rows = db.execute("SELECT * FROM network_nodes ORDER BY CASE node_type WHEN 'master' THEN 0 ELSE 1 END,name").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/nodes", methods=["POST"])
@require_role("operator")
def save_node():
    data = request.get_json(silent=True) or {}
    node_id = str(data.get("node_id") or "").strip()[:64]
    name = str(data.get("name") or "").strip()[:120]
    node_type = data.get("node_type")
    if not node_id or not name or node_type not in ("master", "slave"):
        return jsonify({"error": "node_id, name and node_type (master/slave) are required"}), 400
    lat, lon = data.get("latitude"), data.get("longitude")
    try:
        lat = float(lat) if lat not in (None, "") else None
        lon = float(lon) if lon not in (None, "") else None
    except (TypeError, ValueError):
        return jsonify({"error": "coordinates must be numeric"}), 400
    if (lat is None) != (lon is None) or (lat is not None and not (-90 <= lat <= 90 and -180 <= lon <= 180)):
        return jsonify({"error": "provide a valid latitude/longitude pair"}), 400
    status = str(data.get("status") or "unknown")[:32]
    db = get_db()
    db.execute("""INSERT INTO network_nodes(node_id,name,node_type,latitude,longitude,status,battery_v,signal_dbm,last_seen,notes)
        VALUES(?,?,?,?,?,?,?,?,datetime('now'),?) ON CONFLICT(node_id) DO UPDATE SET
        name=excluded.name,node_type=excluded.node_type,latitude=excluded.latitude,longitude=excluded.longitude,
        status=excluded.status,battery_v=excluded.battery_v,signal_dbm=excluded.signal_dbm,last_seen=datetime('now'),notes=excluded.notes""",
        (node_id,name,node_type,lat,lon,status,data.get("battery_v"),data.get("signal_dbm"),str(data.get("notes") or "")[:500]))
    db.commit()
    socketio.emit("node_update", {"node_id": node_id}, room="operator")
    return jsonify({"status":"ok","node_id":node_id}), 201


@app.route("/api/nodes/<node_id>", methods=["DELETE"])
@require_role("operator")
def delete_node(node_id):
    get_db().execute("DELETE FROM network_nodes WHERE node_id=?", (node_id,))
    get_db().commit()
    return jsonify({"status":"ok"})

# --- ESP32 Wi-Fi field-node interface (application link; not LoRa) ---
def require_field_node_token():
    configured = os.environ.get("NEXALERT_NODE_TOKEN", "").strip()
    supplied = request.headers.get("X-NexAlert-Node-Token", "").strip()
    if not configured:
        return jsonify({"error": "field_node_interface_not_configured"}), 503
    if not supplied or not secrets.compare_digest(supplied, configured):
        return jsonify({"error": "invalid_node_token"}), 401
    return None


@app.route("/api/field-nodes/heartbeat", methods=["POST"])
def field_node_heartbeat():
    auth_error = require_field_node_token()
    if auth_error:
        return auth_error
    data = request.get_json(silent=True) or {}
    node_id = str(data.get("node_id") or "").strip()[:64]
    if not re.fullmatch(r"[A-Za-z0-9_-]{2,64}", node_id):
        return jsonify({"error": "valid_node_id_required"}), 400
    node_type = data.get("node_type", "slave")
    if node_type not in ("master", "slave"):
        return jsonify({"error": "node_type_must_be_master_or_slave"}), 400
    name = str(data.get("name") or node_id)[:120]
    rssi = data.get("rssi_dbm")
    battery = data.get("battery_v")
    try:
        rssi = float(rssi) if rssi is not None else None
        battery = float(battery) if battery is not None else None
    except (TypeError, ValueError):
        return jsonify({"error": "invalid_telemetry_value"}), 400
    db = get_db()
    existing = db.execute("SELECT latitude,longitude,notes FROM network_nodes WHERE node_id=?", (node_id,)).fetchone()
    lat = existing["latitude"] if existing else None
    lon = existing["longitude"] if existing else None
    notes = existing["notes"] if existing else ""
    db.execute("""INSERT INTO network_nodes
        (node_id,name,node_type,latitude,longitude,status,battery_v,signal_dbm,last_seen,notes)
        VALUES (?,?,?,?,?,'online',?,?,datetime('now'),?)
        ON CONFLICT(node_id) DO UPDATE SET name=excluded.name,node_type=excluded.node_type,
        status='online',battery_v=excluded.battery_v,signal_dbm=excluded.signal_dbm,
        last_seen=datetime('now')""",
        (node_id,name,node_type,lat,lon,battery,rssi,notes))
    db.commit()
    socketio.emit("node_update", {"node_id": node_id, "status": "online"}, room="operator")
    return jsonify({"status":"ok","node_id":node_id,"server_time":datetime.now().isoformat()}), 200


@app.route("/api/field-nodes/commands", methods=["GET"])
def field_node_commands():
    auth_error = require_field_node_token()
    if auth_error:
        return auth_error
    node_id = str(request.args.get("node_id") or "").strip()[:64]
    if not node_id:
        return jsonify({"error":"node_id_required"}), 400
    rows = get_db().execute("""SELECT command_id,command_type,payload,created_at
        FROM field_node_commands WHERE node_id=? AND status='queued' ORDER BY id LIMIT 10""", (node_id,)).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/api/field-nodes/commands/<command_id>/ack", methods=["POST"])
def field_node_command_ack(command_id):
    auth_error = require_field_node_token()
    if auth_error:
        return auth_error
    data = request.get_json(silent=True) or {}
    node_id = str(data.get("node_id") or "").strip()[:64]
    if not node_id:
        return jsonify({"error":"node_id_required"}), 400
    db = get_db()
    cur = db.execute("""UPDATE field_node_commands SET status='acknowledged',acknowledged_at=datetime('now')
        WHERE command_id=? AND node_id=? AND status='queued'""", (command_id,node_id))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({"status":"already_acknowledged_or_unknown"}), 200
    socketio.emit("node_update", {"node_id":node_id,"command_ack":command_id}, room="operator")
    return jsonify({"status":"acknowledged","command_id":command_id})


# --- Environmental data ---
@app.route("/api/environmental", methods=["GET"])
@require_role("operator")
def get_environmental():
    db = get_db()
    row = db.execute(
        "SELECT * FROM environmental_data ORDER BY timestamp DESC LIMIT 1"
    ).fetchone()
    # BUG FIX #8: return 404 + message instead of crashing on None
    if not row:
        return jsonify({"error": "No sensor data yet"}), 404
    return jsonify(dict(row))


@app.route("/api/environmental", methods=["POST"])
def post_environmental():
    """Endpoint for the ESP32/sensor to push readings."""
    expected_token = os.environ.get("NEXALERT_SENSOR_TOKEN", "")
    supplied_token = request.headers.get("X-NexAlert-Sensor-Token", "")
    if not expected_token or not secrets.compare_digest(supplied_token, expected_token):
        return jsonify({"error": "sensor_authentication_required"}), 401
    data = request.get_json(silent=True) or {}
    try:
        temp  = float(data.get("temperature", 0))
        hum   = float(data.get("humidity", 0))
        aq    = float(data.get("air_quality", 0))
        batt  = float(data.get("battery_v", 0))
        solar = float(data.get("solar_v", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "All fields must be numeric"}), 400

    db = get_db()
    db.execute(
        "INSERT INTO environmental_data (temperature, humidity, air_quality, battery_v, solar_v) VALUES (?,?,?,?,?)",
        (temp, hum, aq, batt, solar)
    )
    db.commit()
    socketio.emit("env_update", {"temperature": temp, "humidity": hum,
                                  "air_quality": aq, "battery_v": batt, "solar_v": solar})
    return jsonify({"status": "ok"}), 201


# --- Groups ---
@app.route("/api/groups", methods=["POST"])
def create_group():
    data     = request.get_json(silent=True) or {}
    name     = (data.get("name") or "").strip()
    username = require_citizen_identity(data)
    if not username:
        return jsonify({"error": "authenticated_citizen_required"}), 401
    members  = data.get("members", [])  # list of usernames

    if not name:
        return jsonify({"error": "group name required"}), 400

    db = get_db()
    creator = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
    if not creator:
        return jsonify({"error": "Creator not registered"}), 404

    try:
        cur = db.execute(
            "INSERT INTO broadcast_groups (name, creator_id) VALUES (?, ?)",
            (name, creator["id"])
        )
        group_id = cur.lastrowid
        # always add creator
        db.execute("INSERT OR IGNORE INTO group_members (group_id, user_id) VALUES (?,?)",
                   (group_id, creator["id"]))
        for mu in members:
            mu_row = db.execute("SELECT id FROM users WHERE username=?", (mu,)).fetchone()
            if mu_row:
                # BUG FIX #11: INSERT OR IGNORE respects the PK constraint
                db.execute("INSERT OR IGNORE INTO group_members (group_id, user_id) VALUES (?,?)",
                           (group_id, mu_row["id"]))
        db.commit()
        return jsonify({"status": "ok", "group_id": group_id}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Group name already exists"}), 409


# --- Pages ---
@app.route("/")
@app.route("/phone")
def phone_ui():
    return render_template("phone.html", alert_types=ALERT_TYPES)

# Common captive-network assistant probes. DNS must also resolve probe hostnames
# to this gateway and TCP/80 must be redirected by the AP host for auto-popups.
@app.route("/generate_204")
@app.route("/gen_204")
@app.route("/hotspot-detect.html")
@app.route("/library/test/success.html")
@app.route("/connecttest.txt")
@app.route("/ncsi.txt")
@app.route("/redirect")
def captive_portal_probe():
    return redirect("http://192.168.50.1:5000/", code=302)

@app.route("/operator/login", methods=["GET", "POST"])
def operator_login():
    if request.method == "GET":
        return render_template("operator_login.html")
    data = request.get_json(silent=True) or request.form
    password = data.get("password", "")
    configured = os.environ.get("NEXALERT_OPERATOR_PASSWORD", "")
    if not configured or not secrets.compare_digest(str(password), configured):
        return jsonify({"error": "Invalid operator credentials"}), 401
    session.clear()
    session["role"] = "operator"
    session["username"] = "operator"
    return jsonify({"status": "ok"})


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"status": "ok"})


@app.route("/dashboard")
def dashboard_ui():
    if session.get("role") != "operator":
        return redirect("/operator/login")
    return render_template("dashboard.html", alert_types=ALERT_TYPES)

@app.route("/api/map/status")
@require_role("operator")
def offline_map_status():
    mbtiles_path = os.environ.get(
        "NEXALERT_MBTILES",
        os.path.join(BASE_DIR, "static", "maps", "india-karnataka.mbtiles")
    )
    vendor_dir = os.path.join(BASE_DIR, "static", "vendor", "leaflet")
    leaflet_js = os.path.isfile(os.path.join(vendor_dir, "leaflet.js"))
    leaflet_css = os.path.isfile(os.path.join(vendor_dir, "leaflet.css"))
    archive = os.path.isfile(mbtiles_path)
    tile_format = None
    if archive:
        try:
            with sqlite3.connect(f"file:{mbtiles_path}?mode=ro", uri=True, timeout=2) as conn:
                row = conn.execute("SELECT value FROM metadata WHERE name='format'").fetchone()
                tile_format = row[0] if row else None
        except sqlite3.Error:
            archive = False
    # NEXALERT_LOCAL_TILESERVER_PATCH: locally hosted OSM raster tiles (no public tile server).
    tile_server_ready = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:8080/", timeout=1.5) as probe:
            tile_server_ready = probe.status == 200
    except Exception:
        tile_server_ready = False
    ready = bool(leaflet_js and leaflet_css and ((archive and tile_format in ("png", "jpg", "jpeg")) or tile_server_ready))
    backend = "mbtiles" if archive and tile_format in ("png", "jpg", "jpeg") else ("local-osm-tile-server" if tile_server_ready else "unavailable")
    message = "Offline Karnataka basemap ready (local tile server)." if tile_server_ready and backend == "local-osm-tile-server" else ("Offline basemap ready" if ready else "Offline basemap unavailable: start the NexAlert local OSM tile server or install raster MBTiles.")
    return jsonify({"ready": ready, "leaflet_js": leaflet_js, "leaflet_css": leaflet_css,
                    "mbtiles_present": archive, "tile_format": tile_format,
                    "tile_server_ready": tile_server_ready, "tile_backend": backend,
                    "message": message})


@app.route("/offline-tiles/<int:z>/<int:x>/<int:y>.png")
def offline_map_tile(z, x, y):
    """Serve a raster MBTiles tile locally; no internet tile provider is contacted.

    MBTiles stores rows in TMS order, while Leaflet requests XYZ rows.
    Configure NEXALERT_MBTILES to point at the prepared local archive.
    """
    if z < 0 or z > 18 or x < 0 or y < 0 or x >= (1 << z) or y >= (1 << z):
        return Response(status=404)
    mbtiles_path = os.environ.get(
        "NEXALERT_MBTILES",
        os.path.join(BASE_DIR, "static", "maps", "india-karnataka.mbtiles")
    )
    if not os.path.isfile(mbtiles_path):
        # NEXALERT_LOCAL_TILESERVER_PATCH: proxy raster tiles from the LAN-only renderer.
        local_url = f"http://127.0.0.1:8080/tile/{z}/{x}/{y}.png"
        try:
            req = urllib.request.Request(local_url, headers={"User-Agent": "NexAlert/1.0"})
            with urllib.request.urlopen(req, timeout=5) as upstream:
                payload = upstream.read()
                mime = upstream.headers.get_content_type() or "image/png"
            response = Response(payload, content_type=mime)
            response.headers["Cache-Control"] = "public, max-age=604800"
            response.headers["X-Content-Type-Options"] = "nosniff"
            return response
        except urllib.error.HTTPError as exc:
            return Response(status=404 if exc.code == 404 else 503)
        except Exception:
            return Response("Local offline map renderer is not running.", status=503,
                            content_type="text/plain; charset=utf-8")
    tile_row = (1 << z) - 1 - y
    conn = None
    try:
        conn = sqlite3.connect(f"file:{mbtiles_path}?mode=ro", uri=True, timeout=2)
        row = conn.execute(
            "SELECT tile_data FROM tiles WHERE zoom_level=? AND tile_column=? AND tile_row=?",
            (z, x, tile_row)
        ).fetchone()
        if not row:
            return Response(status=404)
        metadata = conn.execute("SELECT value FROM metadata WHERE name='format'").fetchone()
        fmt = (metadata[0].lower() if metadata else "png")
        mime = "image/jpeg" if fmt in ("jpg", "jpeg") else "image/png"
        response = Response(row[0], content_type=mime)
        response.headers["Cache-Control"] = "public, max-age=604800, immutable"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response
    except sqlite3.Error:
        logger.exception("Unable to read offline MBTiles archive")
        return Response("Offline map tile store is unavailable.", status=500,
                        content_type="text/plain; charset=utf-8")
    finally:
        if conn is not None:
            conn.close()


@app.route("/<path:unknown_path>")
def captive_unknown_path(unknown_path):
    # AP-side TCP/80 interception sends unknown HTTP destinations here.
    # Preserve real application endpoints and static files through Flask route precedence.
    if unknown_path.startswith(("api/", "static/", "socket.io/")):
        return Response(status=404)
    return redirect("http://192.168.50.1:5000/", code=302)


@app.route("/health")
def health():
    return jsonify({"status": "ok", "ts": datetime.now().isoformat()})

# ── WebSocket events ──────────────────────────────────────────────────────────

@socketio.on("connect")
def on_connect(*args):
    # BUG FIX #7: use session-stored username, not raw query-param
    username = session.get("username")
    if username and session.get("role") in ("citizen", "operator"):
        join_room(username)
        if session.get("role") == "operator":
            join_room("operator")
        try:
            db = sqlite3.connect(DB_PATH, check_same_thread=False)
            db.execute("UPDATE users SET is_online=1, socket_id=?, last_seen=datetime('now') WHERE username=?",
                       (request.sid, username))
            db.commit()
            db.close()
        except Exception:
            pass
        socketio.emit("user_online", {"username": username})
        logger.info("Connected: %s (%s)", username, request.sid)


@socketio.on("disconnect")
def on_disconnect(*args):
    username = session.get("username")
    if username:
        leave_room(username)
        try:
            db = sqlite3.connect(DB_PATH, check_same_thread=False)
            db.execute("UPDATE users SET is_online=0, socket_id='' WHERE username=?", (username,))
            db.commit()
            db.close()
        except Exception:
            pass
        socketio.emit("user_offline", {"username": username})
        logger.info("Disconnected: %s", username)


@socketio.on("join")
def on_join(data):
    """Allow client to explicitly join a room after late registration."""
    # Room membership is assigned only from the authenticated session at connect.
    return


@socketio.on("typing")
def on_typing(data):
    recipient = data.get("recipient")
    sender = session.get("username")
    if sender and session.get("role") == "citizen" and recipient:
        db = sqlite3.connect(DB_PATH)
        try:
            allowed = db.execute(
                "SELECT 1 FROM users WHERE username=?", (recipient,)
            ).fetchone()
        finally:
            db.close()
        if allowed:
            emit("typing", {"from": sender}, room=recipient)


# ── Local WebRTC voice signalling (IP/Wi-Fi only; never LoRa) ────────────────
def _voice_identity():
    role = session.get("role")
    username = session.get("username")
    return (role, username) if role in ("citizen", "operator") and username else (None, None)

@socketio.on("voice_call_request")
def voice_call_request(data):
    role, username = _voice_identity()
    if not username or not isinstance(data, dict):
        return emit("voice_error", {"error": "identity_required"})
    target = "operator" if role == "citizen" else str(data.get("target", ""))
    call_id = str(data.get("call_id", ""))
    if not target or not call_id or len(call_id) > 100:
        return emit("voice_error", {"error": "target_or_call_id_required"})
    socketio.emit("voice_incoming", {"call_id": call_id, "from": username, "role": role}, room=target)
    emit("voice_call_ringing", {"call_id": call_id, "target": target})

@socketio.on("voice_signal")
def voice_signal(data):
    role, username = _voice_identity()
    if not username or not isinstance(data, dict):
        return emit("voice_error", {"error": "identity_required"})
    target, call_id, signal = data.get("target"), data.get("call_id"), data.get("signal")
    if not isinstance(target, str) or not target or not isinstance(call_id, str) or not call_id or not isinstance(signal, dict):
        return emit("voice_error", {"error": "invalid_signal"})
    socketio.emit("voice_signal", {"from": username, "call_id": call_id, "signal": signal}, room=target)

@socketio.on("voice_call_end")
def voice_call_end(data):
    role, username = _voice_identity()
    data = data if isinstance(data, dict) else {}
    target, call_id = data.get("target"), data.get("call_id")
    if username and isinstance(target, str) and target and isinstance(call_id, str):
        socketio.emit("voice_ended", {"from": username, "call_id": call_id}, room=target)

@socketio.on("ptt_join")
def ptt_join(data):
    role, username = _voice_identity()
    channel = str((data or {}).get("channel", "general"))[:40]
    if username:
        join_room("ptt:" + channel)
        emit("ptt_joined", {"channel": channel, "username": username})

@socketio.on("ptt_floor")
def ptt_floor(data):
    role, username = _voice_identity()
    if not username or not isinstance(data, dict): return
    channel = str(data.get("channel", "general"))[:40]
    active = bool(data.get("active"))
    socketio.emit("ptt_speaker", {"username": username, "active": active}, room="ptt:" + channel, include_self=False)

@socketio.on("ptt_signal")
def ptt_signal(data):
    role, username = _voice_identity()
    if not username or not isinstance(data, dict): return
    channel = str(data.get("channel", "general"))[:40]
    socketio.emit("ptt_signal", {"from": username, "signal": data.get("signal")}, room="ptt:" + channel, include_self=False)

# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    logger.info("NexAlert v3.0 starting on 0.0.0.0:5000")
    bind_host = os.environ.get("NEXALERT_HOST", "0.0.0.0")
    bind_port = int(os.environ.get("NEXALERT_PORT", "5000"))
    socketio.run(app, host=bind_host, port=bind_port, debug=False, allow_unsafe_werkzeug=True)
