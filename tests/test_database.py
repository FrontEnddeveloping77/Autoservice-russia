import os
import tempfile
import unittest

from db import Database


class RussianCurrencyServiceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db = Database(
            os.path.join(self.temp_dir.name, "test.db"),
            os.path.join(self.temp_dir.name, "uploads"),
        )
        await self.db.connect()
        self.rub_service_id = await self.db.add_service("RUB service", 1000, "RUB")
        self.uzs_service_id = await self.db.add_service("UZS service", 1000, "UZS")

    async def asyncTearDown(self):
        await self.db.close()
        self.temp_dir.cleanup()

    async def test_only_ruble_services_are_listed(self):
        services = await self.db.list_services()
        self.assertEqual([service["currency"] for service in services], ["RUB"])

    async def test_uzs_service_cannot_be_used_for_new_orders(self):
        self.assertIsNone(await self.db.get_service(self.uzs_service_id))


if __name__ == "__main__":
    unittest.main()
