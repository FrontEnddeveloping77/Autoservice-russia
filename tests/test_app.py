import os
import tempfile
import unittest
from dataclasses import replace
from unittest.mock import AsyncMock, Mock, patch
from zoneinfo import ZoneInfo

import httpx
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

    def test_vercel_api_fails_closed_without_contabo_url(self):
        config = replace(self.config, is_vercel=True)

        with TestClient(create_app(config)) as client:
            response = client.get("/api/health")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["error"], "contabo_api_not_configured")

    def test_vercel_api_forwards_request_and_session_cookie_to_contabo(self):
        config = replace(
            self.config,
            is_vercel=True,
            contabo_api_url="https://api.example.com",
        )
        upstream_response = httpx.Response(
            200,
            json={"ok": True},
            headers=[("set-cookie", "ekonom_session=token; Secure; HttpOnly")],
        )
        proxy_client = Mock()
        proxy_client.request = AsyncMock(return_value=upstream_response)
        proxy_client.aclose = AsyncMock()

        with patch("app.httpx.AsyncClient", return_value=proxy_client):
            with TestClient(create_app(config)) as client:
                response = client.get(
                    "/api/health?detail=1",
                    headers={"Accept-Encoding": "gzip, deflate, br, zstd"},
                )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"ok": True})
        self.assertIn("ekonom_session=token", response.headers["set-cookie"])
        proxy_client.request.assert_awaited_once()
        args, kwargs = proxy_client.request.await_args
        self.assertEqual(args[:2], ("GET", "https://api.example.com/api/health?detail=1"))
        request_headers = {key.lower(): value for key, value in kwargs["headers"]}
        self.assertEqual(request_headers["accept-encoding"], "identity")

    def test_vercel_contabo_proxy_does_not_connect_configured_database(self):
        config = replace(
            self.config,
            is_vercel=True,
            database_url="postgresql://legacy.invalid/not-used",
            contabo_api_url="https://api.example.com",
        )
        database = Mock()
        database.connect = AsyncMock()
        database.seed_default_services = AsyncMock(return_value=0)
        database.maybe_run_periodic_cleanup = AsyncMock()
        database.close = AsyncMock()
        proxy_client = Mock()
        proxy_client.aclose = AsyncMock()

        with patch("app.Database", return_value=database):
            with patch("app.httpx.AsyncClient", return_value=proxy_client):
                with TestClient(create_app(config)):
                    pass

        database.connect.assert_not_awaited()
        database.seed_default_services.assert_not_awaited()
        database.maybe_run_periodic_cleanup.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
