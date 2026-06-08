"""Tests for AI provider layer."""
import unittest

from services.ai.providers import normalize_provider, AI_PROVIDERS, DEFAULT_AI_PROVIDER
from services.ai.faq import find_faq_answer


class TestAIProviders(unittest.TestCase):
    def test_normalize_default(self):
        self.assertEqual(normalize_provider(None), DEFAULT_AI_PROVIDER)
        self.assertEqual(normalize_provider(""), DEFAULT_AI_PROVIDER)
        self.assertEqual(normalize_provider("invalid"), DEFAULT_AI_PROVIDER)

    def test_normalize_valid(self):
        for p in AI_PROVIDERS:
            self.assertEqual(normalize_provider(p), p)
            self.assertEqual(normalize_provider(p.upper()), p)

    def test_faq_payment(self):
        self.assertIsNotNone(find_faq_answer("How to pay via PayMe?"))

    def test_faq_unknown(self):
        self.assertIsNone(find_faq_answer("What is the weather today?"))


if __name__ == "__main__":
    unittest.main()
