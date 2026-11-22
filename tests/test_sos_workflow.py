"""Integration tests for NexAlert's durable simulated SOS workflow.

These use Flask's test client and temporary SQLite files; no physical transport
or radio configuration is involved.

NOTE: The backend uses pseudonymous identity derived from device_id, not a
supplied username. Tests use register_citizen() which calls /api/register with
a fixed device_id so the resulting username is deterministic (CIT-AABBCCDD1234).
The session cookie is kept by the test client automatically.
"""

import importlib.util
import os
import sys
import tempfile
import unittest

os.environ.setdefault("NEXALERT_SECRET", "test-only-secret-that-is-at-least-32-bytes-long")
os.environ.setdefault("NEXALERT_OPERATOR_PASSWORD", "test-operator-password")
os.environ.setdefault("NEXALERT_SENSOR_TOKEN", "test-sensor-token")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_PATH = os.path.join(ROOT, "backend", "app.py")
SPEC = importlib.util.spec_from_file_location("nexalert_app", APP_PATH)
appmod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = appmod
SPEC.loader.exec_module(appmod)

# Deterministic device IDs for reproducible pseudonymous usernames
_DEVICE_A = "aabbccdd12345678"  # → CIT-AABBCCDD1234
_DEVICE_B = "bbccddee23456789"  # → CIT-BBCCDDEE2345


class SosWorkflowTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db_path = appmod.DB_PATH
        appmod.DB_PATH = os.path.join(self.tmp.name, "nexalert.db")
        appmod.transport = appmod.SimulatedTransport()
        appmod.init_db()
        appmod.app.config.update(TESTING=True)
        self.client = appmod.app.test_client()
        # Register citizen A and remember the generated username
        r = self.client.post("/api/register", json={"device_id": _DEVICE_A})
        self.assertIn(r.status_code, (200, 201))
        self.citizen_username = r.get_json()["user"]["username"]

    def tearDown(self):
        appmod.DB_PATH = self.old_db_path
        self.tmp.cleanup()

    def sos(self, incident_id="INC-test-incident", **extra):
        """Submit an SOS using the established session. Session cookie is on self.client."""
        payload = {
            "incident_id": incident_id,
            "alert_type": extra.pop("alert_type", "medical"),
            "description": extra.pop("description", "Needs help"),
            "latitude": extra.pop("latitude", 12.9),
            "longitude": extra.pop("longitude", 77.5),
        }
        payload.update(extra)
        return self.client.post("/api/sos", json=payload)

    def db_rows(self, sql, params=()):
        conn = appmod.open_db_connection()
        try:
            return conn.execute(sql, params).fetchall()
        finally:
            conn.close()

    # ── Core SOS workflow ──────────────────────────────────────────────────────

    def test_valid_sos_is_persisted_before_delivery(self):
        appmod.transport.configure(connected=False)
        response = self.sos()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["alert"]["delivery_status"], "queued")
        self.assertEqual(len(self.db_rows("SELECT * FROM alerts WHERE username!='operator' OR username IS NULL"
                                         .replace("WHERE username!='operator' OR username IS NULL", ""))), 1)
        self.assertEqual(len(self.db_rows("SELECT * FROM outbound_queue")), 1)

    def test_invalid_input_is_rejected(self):
        self.assertEqual(self.sos(alert_type="not-real").status_code, 400)
        self.assertEqual(self.sos(latitude=100).status_code, 400)
        self.assertEqual(len(self.db_rows("SELECT * FROM alerts")), 0)

    def test_queueing_while_transport_is_disconnected(self):
        appmod.transport.configure(connected=False)
        self.sos()
        self.assertEqual(self.db_rows("SELECT state FROM outbound_queue")[0][0], "queued")
        self.assertEqual(self.db_rows("SELECT delivery_status FROM alerts")[0][0], "queued")

    def test_delivery_after_transport_reconnection(self):
        appmod.transport.configure(connected=False)
        self.sos()
        appmod.transport.configure(connected=True)
        self.assertEqual(self.db_rows("SELECT state FROM outbound_queue")[0][0], "delivered")
        self.assertEqual(self.db_rows("SELECT delivery_status FROM alerts")[0][0], "received_by_command_centre")

    def test_incident_id_is_stable_across_retries(self):
        appmod.transport.configure(connected=False)
        first = self.sos("INC-stable-retry")
        second = self.sos("INC-stable-retry")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.get_json()["alert"]["incident_id"], "INC-stable-retry")
        self.assertEqual(len(self.db_rows("SELECT * FROM alerts")), 1)

    def test_duplicate_delivery_is_suppressed(self):
        self.sos("INC-deduplicate")
        appmod.transport.process_queue()
        self.assertEqual(len(self.db_rows(
            "SELECT * FROM command_centre_incidents WHERE incident_id=?", ("INC-deduplicate",))), 1)
        self.assertEqual(len(self.db_rows(
            "SELECT * FROM alerts WHERE incident_id=?", ("INC-deduplicate",))), 1)

    def test_no_false_receipt_before_command_centre_storage(self):
        appmod.transport.configure(lose_next_ack=True)
        response = self.sos("INC-lost-ack")
        self.assertEqual(response.get_json()["alert"]["delivery_status"], "relayed")
        self.assertEqual(len(self.db_rows(
            "SELECT * FROM command_centre_incidents WHERE incident_id=?", ("INC-lost-ack",))), 1)
        self.assertEqual(
            self.db_rows("SELECT state FROM outbound_queue WHERE incident_id=?", ("INC-lost-ack",))[0][0],
            "relayed")

    def test_retry_after_lost_acknowledgement(self):
        appmod.transport.configure(lose_next_ack=True)
        self.sos("INC-retry-ack")
        appmod.transport.process_queue()
        self.assertEqual(
            self.db_rows("SELECT delivery_status FROM alerts WHERE incident_id=?", ("INC-retry-ack",))[0][0],
            "received_by_command_centre")
        self.assertEqual(len(self.db_rows(
            "SELECT * FROM command_centre_incidents WHERE incident_id=?", ("INC-retry-ack",))), 1)

    def test_queue_and_incident_survive_application_restart(self):
        appmod.transport.configure(connected=False)
        self.sos("INC-restart")
        # Simulate restart by creating a fresh transport and re-running init_db
        appmod.transport = appmod.SimulatedTransport()
        appmod.init_db()
        self.assertEqual(
            self.db_rows("SELECT state FROM outbound_queue WHERE incident_id=?", ("INC-restart",))[0][0],
            "delivered")
        self.assertEqual(
            self.db_rows("SELECT delivery_status FROM alerts WHERE incident_id=?", ("INC-restart",))[0][0],
            "received_by_command_centre")

    def test_responder_assignment_is_distinct_from_receipt(self):
        self.sos("INC-assignment")
        before = self.db_rows("SELECT delivery_status FROM alerts WHERE incident_id=?", ("INC-assignment",))[0][0]
        self.assertEqual(before, "received_by_command_centre")
        # Operator login (using the same client is fine; session replaces the citizen session)
        # Use a separate operator client to avoid kicking the citizen session
        op_client = appmod.app.test_client()
        login = op_client.post("/operator/login", json={"password": os.environ["NEXALERT_OPERATOR_PASSWORD"]})
        self.assertEqual(login.status_code, 200)
        response = op_client.post("/api/incidents/INC-assignment/assign", json={"responder": "Unit 7"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.db_rows("SELECT delivery_status FROM alerts WHERE incident_id=?", ("INC-assignment",))[0][0],
            "responder_assigned")

    # ── Idempotency and edge cases ─────────────────────────────────────────────

    def test_exact_duplicate_retry(self):
        """Same incident_id, same user, same payload → 200 (existing incident)."""
        self.sos("INC-dup-retry")
        response = self.sos("INC-dup-retry")
        self.assertEqual(response.status_code, 200)
        rows = self.db_rows("SELECT * FROM alerts WHERE incident_id=?", ("INC-dup-retry",))
        self.assertEqual(len(rows), 1)

    def test_duplicate_id_with_different_user_causes_conflict(self):
        """Same incident_id from a different citizen session → 409 conflict."""
        # Submit as citizen A (self.client already has the citizen A session)
        self.sos("INC-conflict")
        # Create a new test client for citizen B
        client_b = appmod.app.test_client()
        client_b.post("/api/register", json={"device_id": _DEVICE_B})
        response = client_b.post("/api/sos", json={
            "incident_id": "INC-conflict",
            "alert_type": "fire",
            "description": "Different user same ID",
            "latitude": 13.0,
            "longitude": 77.6,
        })
        self.assertEqual(response.status_code, 409)

    def test_response_lost_after_persistence_then_retry(self):
        """Lost response after persistence → retry returns 200 with same incident."""
        appmod.transport.configure(connected=False)
        response = self.sos("INC-lost-persist")
        self.assertEqual(response.status_code, 201)
        appmod.transport.configure(connected=True)
        response = self.sos("INC-lost-persist")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["alert"]["incident_id"], "INC-lost-persist")

    def test_duplicate_queue_prevention(self):
        """Same incident_id must not create duplicate queue entries."""
        self.sos("INC-queue-test")
        self.sos("INC-queue-test")
        rows = self.db_rows("SELECT * FROM outbound_queue WHERE incident_id=?", ("INC-queue-test",))
        self.assertLessEqual(len(rows), 1)

    def test_invalid_alert_type(self):
        self.assertEqual(self.sos(alert_type="not-real").status_code, 400)

    def test_invalid_latitude(self):
        self.assertEqual(self.sos(latitude=100).status_code, 400)

    def test_sos_without_gps_coordinates(self):
        """SOS should work without GPS coordinates (lat=None, lon=None)."""
        response = self.client.post("/api/sos", json={
            "incident_id": "INC-no-gps",
            "alert_type": "medical",
            "description": "No GPS",
        })
        self.assertEqual(response.status_code, 201)
        alert = response.get_json()["alert"]
        self.assertIsNone(alert["latitude"])
        self.assertIsNone(alert["longitude"])
        self.assertIn(alert["delivery_status"], ("queued", "received_by_command_centre"))

    def test_sos_without_coordinate_fields_is_accepted(self):
        response = self.client.post("/api/sos", json={
            "incident_id": "INC-no-location-fields",
            "alert_type": "medical",
            "description": "No GPS permission",
        })
        self.assertEqual(response.status_code, 201)
        alert = response.get_json()["alert"]
        self.assertIsNone(alert["latitude"])
        self.assertIsNone(alert["longitude"])


if __name__ == "__main__":
    unittest.main()
