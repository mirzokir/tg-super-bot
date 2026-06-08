"""Registration input validation (mirrors handlers/registration.py rules)."""
import re
import unittest


FULL_NAME_RE = re.compile(r"^[A-Za-zʻʼ'\u0400-\u04FF ]{3,50}$")
PHONE_RE = re.compile(r"^\+998\d{9}$")
PASSPORT_RE = re.compile(r"^[A-Z]{2}[0-9]{7}$")
EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def valid_full_name(text: str) -> bool:
    text = (text or "").strip()
    return bool(FULL_NAME_RE.match(text)) and len(text.split()) >= 2


def valid_phone(text: str) -> bool:
    return bool(PHONE_RE.match((text or "").strip()))


def valid_age(text: str) -> bool:
    try:
        age = int((text or "").strip())
        return 16 <= age <= 35
    except ValueError:
        return False


def valid_passport_number(text: str) -> bool:
    return bool(PASSPORT_RE.match((text or "").strip().upper()))


def valid_email(text: str) -> bool:
    return bool(EMAIL_RE.match((text or "").strip().lower()))


class TestRegistrationValidation(unittest.TestCase):
    def test_full_name_valid(self):
        self.assertTrue(valid_full_name("Ivan Petrov"))
        self.assertTrue(valid_full_name("Иван Петров"))

    def test_full_name_invalid(self):
        self.assertFalse(valid_full_name("Ivan"))
        self.assertFalse(valid_full_name("123 456"))
        self.assertFalse(valid_full_name("A"))

    def test_phone_valid(self):
        self.assertTrue(valid_phone("+998901234567"))

    def test_phone_invalid(self):
        self.assertFalse(valid_phone("998901234567"))
        self.assertFalse(valid_phone("+79991234567"))

    def test_age_valid(self):
        self.assertTrue(valid_age("16"))
        self.assertTrue(valid_age("35"))

    def test_age_invalid(self):
        self.assertFalse(valid_age("15"))
        self.assertFalse(valid_age("36"))
        self.assertFalse(valid_age("abc"))

    def test_passport_number(self):
        self.assertTrue(valid_passport_number("aa1234567"))
        self.assertFalse(valid_passport_number("A1234567"))
        self.assertFalse(valid_passport_number("AB12345678"))

    def test_email(self):
        self.assertTrue(valid_email("user@example.com"))
        self.assertTrue(valid_email("Ali.Valiyev@mail.ru"))
        self.assertFalse(valid_email("not-an-email"))
        self.assertFalse(valid_email("@missing.com"))


if __name__ == "__main__":
    unittest.main()
