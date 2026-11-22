"""Regression tests for operator node inventory and citizen collaboration APIs."""
import importlib.util
import os
import sys
import tempfile
import unittest

os.environ.setdefault("NEXALERT_SECRET", "test-only-secret-that-is-at-least-32-bytes-long")
os.environ.setdefault("NEXALERT_OPERATOR_PASSWORD", "test-operator-password")
os.environ.setdefault("NEXALERT_SENSOR_TOKEN", "test-sensor-token")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location(
    "nexalert_dashboard_app",
    os.path.join(ROOT, "backend", "app.py"))
module = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = module
SPEC.loader.exec_module(module)

_DEVICE_FIELD = "ccddee1122334455"


class DashboardFeatureTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db = module.DB_PATH
        module.DB_PATH = os.path.join(self.tmp.name, "dashboard.db")
        module.transport = module.SimulatedTransport()
        module.init_db()
        module.app.config.update(TESTING=True)
        self.operator = module.app.test_client()
        self.citizen = module.app.test_client()
        # Register the citizen
        r = self.citizen.post("/api/register", json={"device_id": _DEVICE_FIELD})
        self.assertIn(r.status_code, (200, 201))
        self.citizen_username = r.get_json()["user"]["username"]
        # Log the operator in
        self.operator.post("/operator/login", json={"password": os.environ["NEXALERT_OPERATOR_PASSWORD"]})

    def tearDown(self):
        module.DB_PATH = self.old_db
        self.tmp.cleanup()

    def test_operator_can_register_and_list_master_and_slave_nodes(self):
        master = self.operator.post("/api/nodes", json={
            "node_id": "MASTER-01", "name": "Command Node",
            "node_type": "master", "latitude": 12.9, "longitude": 77.5})
        slave = self.operator.post("/api/nodes", json={
            "node_id": "SLAVE-01", "name": "Field Node 1",
            "node_type": "slave", "latitude": 12.91, "longitude": 77.51})
        self.assertEqual(master.status_code, 201)
        self.assertEqual(slave.status_code, 201)
        nodes = self.operator.get("/api/nodes").get_json()
        self.assertEqual([n["node_type"] for n in nodes], ["master", "slave"])

    def test_node_routes_require_operator_session(self):
        self.assertEqual(self.citizen.get("/api/nodes").status_code, 401)
        self.assertEqual(self.citizen.post("/api/nodes", json={}).status_code, 401)

    def test_citizen_contacts_are_persisted_and_deduplicated(self):
        payload = {"contacts": [{"name": "Emergency Contact", "phone": "+919876543211"}]}
        self.assertEqual(self.citizen.post("/api/contacts", json=payload).status_code, 200)
        self.citizen.post("/api/contacts", json=payload)
        rows = self.citizen.get("/api/contacts").get_json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["contact_name"], "Emergency Contact")

    def test_citizen_directory_requires_citizen_and_lists_registered_citizens(self):
        rows = self.citizen.get("/api/directory").get_json()
        # The registered citizen should appear in the directory
        usernames = [r["username"] for r in rows]
        self.assertIn(self.citizen_username, usernames)
        # Operator cannot access the citizen directory
        self.assertEqual(self.operator.get("/api/directory").status_code, 401)

    def test_operator_broadcast_is_visible_in_citizen_message_feed(self):
        response = self.operator.post("/api/messages", json={"content": "Test field broadcast"})
        self.assertEqual(response.status_code, 201)
        messages = self.citizen.get("/api/messages").get_json()
        self.assertTrue(any(m["content"] == "Test field broadcast" for m in messages))


if __name__ == "__main__":
    unittest.main()
