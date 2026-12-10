"""UI integration tests for app.py using Streamlit's AppTest."""

from pathlib import Path
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from translator_service import TranslationError

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


class TestStreamlitApp(unittest.TestCase):
    """Tests key Streamlit UI workflows without external network calls."""

    def test_empty_input_shows_warning(self) -> None:
        at = AppTest.from_file(APP_PATH).run()
        self.assertFalse(at.exception)
        translate_btn = next(b for b in at.button if b.label == "Translate")
        translate_btn.click().run()
        self.assertEqual(len(at.warning), 1)
        self.assertIn("Please enter some text", at.warning[0].value)

    @patch("translator_service.translate_text", return_value="வணக்கம்")
    def test_translate_and_clear_workflow(self, mock_translate) -> None:
        at = AppTest.from_file(APP_PATH).run()
        at.text_area[0].input("Hello").run()
        translate_btn = next(b for b in at.button if b.label == "Translate")
        translate_btn.click().run()

        self.assertFalse(at.exception)
        mock_translate.assert_called_once_with("Hello", "English", "Tamil")
        self.assertEqual(at.session_state["translated_text"], "வணக்கம்")
        self.assertTrue(any("Translated Output" in s.value for s in at.subheader))

        clear_btn = next(b for b in at.button if b.label == "Clear")
        clear_btn.click().run()
        self.assertEqual(at.session_state["source_text"], "")
        self.assertEqual(at.session_state["translated_text"], "")

    @patch(
        "translator_service.translate_text",
        side_effect=TranslationError("Network unavailable"),
    )
    def test_translation_error_displays_error_alert(self, _mock_translate) -> None:
        at = AppTest.from_file(APP_PATH).run()
        at.text_area[0].input("Hello").run()
        translate_btn = next(b for b in at.button if b.label == "Translate")
        translate_btn.click().run()

        self.assertEqual(len(at.error), 1)
        self.assertIn("Network unavailable", at.error[0].value)

    def test_swap_languages_swaps_source_and_target(self) -> None:
        at = AppTest.from_file(APP_PATH).run()
        self.assertEqual(at.session_state["source_lang"], "English")
        self.assertEqual(at.session_state["target_lang"], "Tamil")

        swap_btn = next(b for b in at.button if b.label == "⇄")
        swap_btn.click().run()

        self.assertEqual(at.session_state["source_lang"], "Tamil")
        self.assertEqual(at.session_state["target_lang"], "English")


if __name__ == "__main__":
    unittest.main()
