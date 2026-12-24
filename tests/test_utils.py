import unittest

from utils import normalize_phone, parse_custom_services


class NormalizePhoneTests(unittest.TestCase):
    def test_accepts_russian_international_format(self):
        self.assertEqual(normalize_phone("+7 900 123-45-67"), "79001234567")

    def test_adds_country_code_to_ten_digit_number(self):
        self.assertEqual(normalize_phone("900 123-45-67"), "79001234567")

    def test_converts_russian_trunk_prefix(self):
        self.assertEqual(normalize_phone("8 (900) 123-45-67"), "79001234567")

    def test_rejects_uzbek_phone_number(self):
        self.assertIsNone(normalize_phone("+998 90 123 45 67"))

    def test_rejects_incomplete_phone_number(self):
        self.assertIsNone(normalize_phone("900 123 45"))

    def test_rejects_custom_price_in_uzs(self):
        self.assertIsNone(parse_custom_services("Ремонт 500 сум"))


if __name__ == "__main__":
    unittest.main()
