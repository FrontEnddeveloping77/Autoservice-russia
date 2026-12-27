import os
import tempfile
import unittest
from zoneinfo import ZoneInfo

from fastapi.testclient import TestClient

from app import create_app
from config import Config


class AdminAssignAttendanceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config = Config(
            admin_login="admin",
            admin_password="test-password",
            session_secret="test-secret",
            tz=ZoneInfo("UTC"),
            database_url="",
            db_path=os.path.join(self.temp_dir.name, "test.db"),
            host="127.0.0.1",
            port=8080,
            upload_dir=os.path.join(self.temp_dir.name, "uploads"),
            is_vercel=False,
            cron_secret="",
        )
        self.client_context = TestClient(create_app(self.config))
        self.client = self.client_context.__enter__()
        self.client.post(
            "/api/login",
            json={"login": "admin", "password": "test-password"},
        )
        self.db = self.client.app.state.db
        self.worker_id = self.client.portal.call(
            self.db.add_worker,
            "Test Worker",
            "Mechanic",
            "testworker",
            "password",
            "79001234567",
        )
        self.service_id = self.client.portal.call(
            self.db.add_service, "Test service", 1000, "RUB"
        )
        self.order = self.client.portal.call(
            self.db.create_car_order, "A123BC", [self.service_id], []
        )

    def tearDown(self):
        self.client_context.__exit__(None, None, None)
        self.temp_dir.cleanup()

    def test_worker_must_be_at_work_before_assignment(self):
        response = self.client.post(
            f"/api/admin/orders/{self.order['id']}/assign",
            json={"worker_id": self.worker_id, "item_ids": [self.order["items"][0]["id"]]},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "worker_not_at_work")
        item = self.client.portal.call(
            self.db._one,
            "SELECT worker_id FROM order_items WHERE id = ?",
            (self.order["items"][0]["id"],),
        )
        self.assertIsNone(item["worker_id"])

        self.client.portal.call(self.db.record_worker_arrival, self.worker_id)
        response = self.client.post(
            f"/api/admin/orders/{self.order['id']}/assign",
            json={"worker_id": self.worker_id, "item_ids": [self.order["items"][0]["id"]]},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])


if __name__ == "__main__":
    unittest.main()
