import os
import tempfile
import unittest

from db import Database, utcnow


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

    async def test_expense_can_be_added_and_edited(self):
        expense_id = await self.db.add_expense("Rent", 5000)
        self.assertTrue(await self.db.update_expense(expense_id, "Updated rent", 6000))

        expenses = await self.db.list_expenses()
        self.assertEqual(len(expenses), 1)
        self.assertEqual(expenses[0]["name"], "Updated rent")
        self.assertEqual(expenses[0]["amount"], 6000)
        self.assertFalse(await self.db.update_expense(expense_id + 1, "Missing", 1))

    async def test_report_subtracts_period_expenses_from_ruble_income(self):
        created_at = utcnow()
        order_id = await self.db._insert_id(
            "INSERT INTO orders (car_plate, status, created_at) VALUES (?, 'done', ?)",
            ("A123BC", created_at),
        )
        await self.db._exec(
            "INSERT INTO payments (order_id, amount, currency, created_at) VALUES (?, ?, ?, ?)",
            (order_id, 10000, "RUB", created_at),
        )
        await self.db.add_expense("Parts", 2500)

        report = await self.db.report(
            "1970-01-01 00:00:00",
            "2999-12-31 23:59:59",
        )

        self.assertEqual(report["expenses"], 2500)
        self.assertEqual(report["profit"], 7500)

    async def test_order_price_is_set_when_work_is_confirmed(self):
        order = await self.db.create_car_order("A123BC", [self.rub_service_id], [])
        item = order["items"][0]

        self.assertEqual(item["price_confirmed"], 0)
        self.assertEqual(item["price"], 1)

        completed = await self.db.confirm_order_item_done(item["id"], 12500)

        self.assertTrue(completed["completed_order"])
        self.assertEqual(completed["price"], 12500)
        payment = await self.db._one(
            "SELECT amount FROM payments WHERE order_id = ?",
            (order["id"],),
        )
        self.assertEqual(payment["amount"], 12500)

    async def test_debt_amount_is_created_after_final_price_is_set(self):
        park_id = await self.db.add_taxi_park("Park")
        debtor_id = await self.db.add_debtor(
            park_id,
            "Test Debtor",
            "79001234567",
            b"photo",
            "image/jpeg",
        )
        order = await self.db.create_car_order(
            "A123BC",
            [self.rub_service_id],
            [],
            payment_type="debt",
            taxi_park_id=park_id,
            debtor_id=debtor_id,
        )

        self.assertIsNone(
            await self.db._one("SELECT id FROM debts WHERE order_id = ?", (order["id"],))
        )
        await self.db.confirm_order_item_done(order["items"][0]["id"], 18000)

        debt = await self.db._one(
            "SELECT amount FROM debts WHERE order_id = ?",
            (order["id"],),
        )
        self.assertEqual(debt["amount"], 18000)


if __name__ == "__main__":
    unittest.main()
