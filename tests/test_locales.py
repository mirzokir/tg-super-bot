"""All user-facing TEXTS keys must exist for UZ, RU, EN."""
import unittest

from database.models import Language
from locales.texts import TEXTS, t, get_status_text
from database.models import ApplicationStatus


class TestLocales(unittest.TestCase):
    def test_all_text_keys_have_three_languages(self):
        missing = []
        for key, translations in TEXTS.items():
            for lang in (Language.UZ, Language.RU, Language.EN):
                if lang not in translations or not str(translations[lang]).strip():
                    missing.append(f"{key}/{lang.value}")
        self.assertEqual(missing, [], f"Missing translations: {missing[:20]}")

    def test_t_returns_string_for_menu_buttons(self):
        self.assertIn("Ro'yxat", t("btn_register", Language.UZ))
        self.assertIn("заяв", t("btn_register", Language.RU).lower())
        for lang in Language:
            self.assertTrue(len(t("btn_faq", lang)) > 0)

    def test_staff_admin_keys_three_langs(self):
        staff_keys = [
            "admin_panel_title", "adm_btn_all_apps", "sa_panel_title",
            "team_title", "notify_operator_assigned", "user_blocked",
        ]
        for key in staff_keys:
            for lang in (Language.UZ, Language.RU, Language.EN):
                text = t(key, lang)
                self.assertTrue(len(text) > 0, f"{key}/{lang.value}")

    def test_status_texts_all_statuses_three_langs(self):
        for status in ApplicationStatus:
            for lang in (Language.UZ, Language.RU, Language.EN):
                text = get_status_text(status.value, lang)
                self.assertTrue(len(text) > 0, f"{status.value}/{lang}")


if __name__ == "__main__":
    unittest.main()
