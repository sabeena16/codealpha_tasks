"""Unit tests for translator_service.py."""

import unittest
from unittest.mock import MagicMock, patch

import requests
from deep_translator.exceptions import RequestError, TooManyRequests

from translator_service import (
    MAX_CHARACTERS,
    SOURCE_LANGUAGES,
    SUPPORTED_LANGUAGES,
    TranslationError,
    translate_text,
)


class TestTranslatorService(unittest.TestCase):
    """Tests validation, language coverage, fallback, and error handling."""

    def test_required_languages_are_supported(self) -> None:
        required = ["English", "Tamil", "Hindi", "French", "German", "Spanish"]
        for lang in required:
            self.assertIn(lang, SUPPORTED_LANGUAGES)
            self.assertIn(lang, SOURCE_LANGUAGES)
        self.assertIn("Auto Detect", SOURCE_LANGUAGES)

    def test_empty_text_raises_translation_error(self) -> None:
        for invalid in ("", "   ", "\n\t"):
            with self.assertRaises(TranslationError):
                translate_text(invalid, "English", "Tamil")

    def test_text_exceeding_max_length_raises_error(self) -> None:
        long_text = "a" * (MAX_CHARACTERS + 1)
        with self.assertRaises(TranslationError) as ctx:
            translate_text(long_text, "English", "French")
        self.assertIn(str(MAX_CHARACTERS), str(ctx.exception))

    def test_unsupported_languages_raise_error(self) -> None:
        with self.assertRaises(TranslationError):
            translate_text("Hello", "Klingon", "English")
        with self.assertRaises(TranslationError):
            translate_text("Hello", "English", "Auto Detect")

    def test_identical_source_and_target_returns_cleaned_text(self) -> None:
        result = translate_text("  Hello world  ", "English", "English")
        self.assertEqual(result, "Hello world")

    @patch("translator_service.GoogleTranslator")
    def test_successful_translation_calls_google_translator(
        self, mock_translator_cls: MagicMock
    ) -> None:
        mock_instance = mock_translator_cls.return_value
        mock_instance.translate.return_value = "Bonjour"

        result = translate_text("Hello", "English", "French")

        mock_translator_cls.assert_called_once_with(source="en", target="fr")
        mock_instance.translate.assert_called_once_with("Hello")
        self.assertEqual(result, "Bonjour")

    @patch("translator_service.requests.get")
    @patch("translator_service.GoogleTranslator")
    def test_rate_limit_falls_back_to_google_api(
        self, mock_translator_cls: MagicMock, mock_get: MagicMock
    ) -> None:
        mock_translator_cls.return_value.translate.side_effect = TooManyRequests()
        mock_response = MagicMock(status_code=200)
        mock_response.json.return_value = [[["வணக்கம்", "Hello"]]]
        mock_get.return_value = mock_response

        result = translate_text("Hello", "English", "Tamil")

        self.assertEqual(result, "வணக்கம்")
        mock_get.assert_called_once()

    @patch("translator_service.requests.get")
    @patch("translator_service.GoogleTranslator")
    def test_rate_limit_error_is_wrapped_when_fallback_also_429(
        self, mock_translator_cls: MagicMock, mock_get: MagicMock
    ) -> None:
        mock_translator_cls.return_value.translate.side_effect = TooManyRequests()
        mock_get.return_value = MagicMock(status_code=429)

        with self.assertRaises(TranslationError) as ctx:
            translate_text("Hello", "English", "Spanish")
        self.assertIn("Too many translation requests", str(ctx.exception))

    @patch(
        "translator_service.requests.get",
        side_effect=requests.exceptions.ConnectionError("DNS failed"),
    )
    @patch("translator_service.GoogleTranslator")
    def test_network_error_is_wrapped_when_fallback_unreachable(
        self, mock_translator_cls: MagicMock, _mock_get: MagicMock
    ) -> None:
        mock_translator_cls.return_value.translate.side_effect = RequestError()
        with self.assertRaises(TranslationError) as ctx:
            translate_text("Hello", "English", "German")
        self.assertIn("internet connection", str(ctx.exception))

    @patch("translator_service.GoogleTranslator")
    def test_empty_translator_response_raises_error(
        self, mock_translator_cls: MagicMock
    ) -> None:
        mock_translator_cls.return_value.translate.return_value = ""
        with self.assertRaises(TranslationError):
            translate_text("Hello", "English", "Hindi")


if __name__ == "__main__":
    unittest.main()
