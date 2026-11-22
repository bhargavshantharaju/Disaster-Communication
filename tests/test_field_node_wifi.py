"""Tests for the authenticated ESP32-to-Pi Wi-Fi application interface."""
import importlib.util
import os
import tempfile
import unittest
import sys

os.environ.setdefault("NEXALERT_SECRET", "test-only-secret-that-is-at-least-32-bytes")
os.environ.setdefault("NEXALERT_OPERATOR_PASSWORD", "test-operator-password")
os.environ.setdefault("NEXALERT_SENSOR_TOKEN", "test-sensor-token")
os.environ["NEXALERT_NODE_TOKEN"] = "test-node-token-123456789"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = importlib.util.spec_from_file_location("nexalert_wifi_node_app", os.path.join(ROOT, "backend", "app.py"))
module = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = module
SPEC.loader.exec_module(module)


class FieldNodeWifiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old_db = module.DB_PATH
        module.DB_PATH = os.path.join(self.tmp.name, "field-node.db")
        module.transport = module.SimulatedTransport()
        module.init_db()
        module.app.config.update(TESTING=True)
        self.operator = module.app.test_client()
        self.node = module.app.test_client()
        self.operator.post("/operator/login", json={"password": os.environ["NEXALERT_OPERATOR_PASSWORD"]})
        self.headers = {"X-NexAlert-Node-Token": os.environ["NEXALERT_NODE_TOKEN"]}

    def tearDown(self):
        module.DB_PATH = self.old_db
        self.tmp.cleanup()

    def test_heartbeat_registers_and_updates_node_without_overwriting_gps(self):
        self.operator.post("/api/nodes", json={"node_id":"NODE-01","name":"Field 1","node_type":"slave","latitude":12.9716,"longitude":77.5946})
        response = self.node.post("/api/field-nodes/heartbeat", headers=self.headers,
            json={"node_id":"NODE-01","name":"Field 1","node_type":"slave","rssi_dbm":-48,"uptime_s":22})
        self.assertEqual(response.status_code, 200)
        rows = self.operator.get("/api/nodes").get_json()
        self.assertEqual(rows[0]["status"], "online")
        self.assertAlmostEqual(rows[0]["latitude"], 12.9716)
        self.assertAlmostEqual(rows[0]["longitude"], 77.5946)
        self.assertEqual(rows[0]["signal_dbm"], -48)

    def test_node_token_is_required(self):
        self.assertEqual(self.node.post("/api/field-nodes/heartbeat", json={"node_id":"NODE-02"}).status_code, 401)

    def test_operator_broadcast_is_queued_for_each_field_node_and_acknowledged(self):
        self.operator.post("/api/nodes", json={"node_id":"NODE-01","name":"Field 1","node_type":"slave"})
        sent = self.operator.post("/api/messages", json={"content":"Evacuate the low-lying area"})
        self.assertEqual(sent.status_code, 201)
        commands = self.node.get("/api/field-nodes/commands?node_id=NODE-01", headers=self.headers)
        self.assertEqual(commands.status_code, 200)
        command = commands.get_json()[0]
        self.assertEqual(command["payload"], "Evacuate the low-lying area")
        ack = self.node.post(f"/api/field-nodes/commands/{command['command_id']}/ack", headers=self.headers,
                             json={"node_id":"NODE-01"})
        self.assertEqual(ack.status_code, 200)
        self.assertEqual(self.node.get("/api/field-nodes/commands?node_id=NODE-01", headers=self.headers).get_json(), [])


if __name__ == "__main__":
    unittest.main()
