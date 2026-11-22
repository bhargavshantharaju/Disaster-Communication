"""Security regression tests for session-bound citizen identity and operator routes.

The backend uses pseudonymous registration (device_id → CIT-XXXXXXXXXXXX).
Tests no longer pass a 'username' field to /api/register; they use device_id.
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
SPEC = importlib.util.spec_from_file_location("nexalert_security_app", APP_PATH)
module = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = module
SPEC.loader.exec_module(module)

_DEVICE_A = "aabbccdd12345678"
_DEVICE_B = "bbccddee23456789"


class SecurityRegressionTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db = module.DB_PATH
        module.DB_PATH = os.path.join(self.tmp.name, "security.db")
        module.transport = module.SimulatedTransport()
        module.init_db()
        module.app.config.update(TESTING=True)
        self.client = module.app.test_client()

    def tearDown(self):
        module.DB_PATH = self.old_db
        self.tmp.cleanup()

    def register(self, device_id=_DEVICE_A, client=None):
        c = client or self.client
        return c.post("/api/register", json={"device_id": device_id})

    def test_same_device_re_registers_as_same_identity(self):
        """Registering the same device_id twice returns the same username."""
        r1 = self.register()
        r2 = self.register()
        self.assertIn(r1.status_code, (200, 201))
        self.assertIn(r2.status_code, (200, 201))
        self.assertEqual(r1.get_json()["user"]["username"],
                         r2.get_json()["user"]["username"])

    def test_different_device_ids_produce_different_usernames(self):
        client_a = module.app.test_client()
        client_b = module.app.test_client()
        ra = self.register(_DEVICE_A, client_a)
        rb = self.register(_DEVICE_B, client_b)
        self.assertIn(ra.status_code, (200, 201))
        self.assertIn(rb.status_code, (200, 201))
        self.assertNotEqual(
            ra.get_json()["user"]["username"],
            rb.get_json()["user"]["username"])

    def test_duplicate_device_does_not_create_new_account(self):
        """A second client using the same device_id resumes the existing account
        rather than creating a new one (the first client's session is not taken over)."""
        client_a = module.app.test_client()
        client_b = module.app.test_client()
        r1 = self.register(_DEVICE_A, client_a)
        self.assertIn(r1.status_code, (200, 201))
        # Same device_id on a fresh client
        r2 = self.register(_DEVICE_A, client_b)
        # Must resume existing identity — not create a second record
        self.assertIn(r2.status_code, (200, 201))
        self.assertEqual(
            r1.get_json()["user"]["username"],
            r2.get_json()["user"]["username"])
        # Only one citizen record in db
        import sqlite3
        conn = sqlite3.connect(module.DB_PATH)
        count = conn.execute("SELECT COUNT(*) FROM users WHERE username != 'operator'").fetchone()[0]
        conn.close()
        self.assertEqual(count, 1)

    def test_sos_rejects_spoofed_username_in_body(self):
        """If the JSON body includes a 'username' that does not match the session,
        the SOS endpoint rejects the request (401) rather than silently ignoring
        the field. This is the documented security contract in require_citizen_identity().
        Citizens must not supply a 'username' field that differs from their session identity."""
        self.register()
        # Supplying a mismatched username in the body is treated as a spoofing attempt → 401
        response = self.client.post("/api/sos", json={
            "username": "someone_else",
            "alert_type": "medical",
            "description": "test",
            "latitude": 12.9,
            "longitude": 77.5,
        })
        self.assertEqual(response.status_code, 401)

    def test_sos_works_without_username_field_in_body(self):
        """When no username is present in the body, only the session is used → succeeds."""
        self.register()
        response = self.client.post("/api/sos", json={
            "alert_type": "medical",
            "description": "test",
            "latitude": 12.9,
            "longitude": 77.5,
        })
        self.assertEqual(response.status_code, 201)
        # The stored username is the session user (CIT-AABBCCDD1234), not "someone_else"
        import sqlite3
        conn = sqlite3.connect(module.DB_PATH)
        row = conn.execute(
            "SELECT u.username FROM alerts a JOIN users u ON a.user_id=u.id"
        ).fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertTrue(row[0].startswith("CIT-"))

    def test_sos_requires_citizen_session(self):
        """An unauthenticated client cannot submit an SOS."""
        response = module.app.test_client().post("/api/sos", json={
            "alert_type": "medical",
            "description": "test",
            "latitude": 12.9,
            "longitude": 77.5,
        })
        self.assertEqual(response.status_code, 401)

    def test_operator_endpoints_require_operator_login(self):
        self.assertEqual(self.client.get("/api/alerts").status_code, 401)
        self.assertEqual(self.client.get("/api/users").status_code, 401)
        login = self.client.post("/operator/login", json={"password": "test-operator-password"})
        self.assertEqual(login.status_code, 200)
        self.assertEqual(self.client.get("/api/alerts").status_code, 200)
        self.assertEqual(self.client.get("/api/users").status_code, 200)

    def test_wrong_operator_password_is_rejected(self):
        response = self.client.post("/operator/login", json={"password": "wrong"})
        self.assertEqual(response.status_code, 401)

    def test_operator_can_broadcast_without_client_sender_impersonation(self):
        login = self.client.post("/operator/login", json={"password": "test-operator-password"})
        self.assertEqual(login.status_code, 200)
        response = self.client.post("/api/messages", json={
            "sender": "pretend_citizen", "content": "Test broadcast", "is_broadcast": 1
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["message"]["sender"], "operator")


if __name__ == "__main__":
    unittest.main()
