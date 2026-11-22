# Store-and-forward status

SQLite is the local persistence boundary. Operator broadcasts are queued for registered field nodes and are polled by each node. The current implementation is a Wi-Fi/IP command queue; it is not a multi-hop mesh. Verify queue survival across restart and failure cases using `tests/test_field_node_wifi.py`. Future radio queues must be durable, priority-aware, idempotent and expiry-aware, with transport delivery kept separate from operator incident acknowledgement.
