"""Translation service module using deep-translator with a reliable fallback."""

import requests
from deep_translator import GoogleTranslator
from deep_translator.exceptions import (
    LanguageNotSupportedException,
    NotValidLength,
    NotValidPayload,
    RequestError,
    TooManyRequests,
    TranslationNotFound,
)

MAX_CHARACTERS = 5000
GOOGLE_API_ENDPOINT = "https://translate.googleapis.com/translate_a/single"

SUPPORTED_LANGUAGES: dict[str, str] = {
    "English": "en",
    "Tamil": "ta",
    "Hindi": "hi",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Arabic": "ar",
    "Chinese (Simplified)": "zh-CN",
    "Italian": "it",
    "Japanese": "ja",
    "Korean": "ko",
    "Malayalam": "ml",
    "Portuguese": "pt",
    "Russian": "ru",
    "Telugu": "te",
}

SOURCE_LANGUAGES: dict[str, str] = {
    "Auto Detect": "auto",
    **SUPPORTED_LANGUAGES,
}


class TranslationError(Exception):
    """Raised when input validation or translation fails."""


def _translate_via_google_api(text: str, source_code: str, target_code: str) -> str:
    """Fallback translation via Google Translate's public JSON endpoint."""
    try:
        response = requests.get(
            GOOGLE_API_ENDPOINT,
            params={
                "client": "gtx",
                "sl": source_code,
                "tl": target_code,
                "dt": "t",
                "q": text,
            },
            timeout=10,
        )
    except requests.exceptions.RequestException as exc:
        raise TranslationError(
            "Could not reach the translation service. Check your internet connection and try again."
        ) from exc

    if response.status_code == 429:
        raise TranslationError(
            "Too many translation requests right now. Please wait a moment and try again."
        )

    try:
        response.raise_for_status()
        payload = response.json()
    except (requests.exceptions.RequestException, ValueError) as exc:
        raise TranslationError(
            "The translation service returned an unexpected response. Please try again."
        ) from exc

    if not isinstance(payload, list) or not payload or not isinstance(payload[0], list):
        raise TranslationError("No translation could be found for the provided text.")

    segments = [seg[0] for seg in payload[0] if isinstance(seg, list) and seg and seg[0]]
    translated = "".join(segments).strip()
    if not translated:
        raise TranslationError("The translation service returned an empty result.")
    return translated


def translate_text(text: str, source_lang: str, target_lang: str) -> str:
    """Translate text from source_lang to target_lang.

    Uses ``deep_translator.GoogleTranslator`` as the primary backend and falls
    back to Google's public JSON translation endpoint if the primary scraper
    endpoint is rate-limited or unreachable.

    Args:
        text: The input text to translate.
        source_lang: Display name from SOURCE_LANGUAGES (e.g., "English", "Auto Detect").
        target_lang: Display name from SUPPORTED_LANGUAGES (e.g., "Tamil", "French").

    Returns:
        The translated text string.

    Raises:
        TranslationError: If validation fails or the translation service errors.
    """
    if not isinstance(text, str) or not text.strip():
        raise TranslationError("Please enter some text to translate.")

    cleaned_text = text.strip()
    if len(cleaned_text) > MAX_CHARACTERS:
        raise TranslationError(
            f"Input text exceeds the {MAX_CHARACTERS}-character limit "
            f"({len(cleaned_text)} characters entered)."
        )

    if source_lang not in SOURCE_LANGUAGES:
        raise TranslationError(f"Unsupported source language: {source_lang}")

    if target_lang not in SUPPORTED_LANGUAGES:
        raise TranslationError(f"Unsupported target language: {target_lang}")

    source_code = SOURCE_LANGUAGES[source_lang]
    target_code = SUPPORTED_LANGUAGES[target_lang]

    if source_code != "auto" and source_code == target_code:
        return cleaned_text

    try:
        translator = GoogleTranslator(source=source_code, target=target_code)
        translated = translator.translate(cleaned_text)
    except (NotValidPayload, NotValidLength) as exc:
        raise TranslationError(f"Invalid text input: {exc}") from exc
    except LanguageNotSupportedException as exc:
        raise TranslationError(f"Selected language is not supported: {exc}") from exc
    except (
        TooManyRequests,
        RequestError,
        TranslationNotFound,
        requests.exceptions.RequestException,
    ):
        return _translate_via_google_api(cleaned_text, source_code, target_code)
    except Exception as exc:
        raise TranslationError(
            f"An unexpected error occurred while translating: {exc}"
        ) from exc

    if not translated:
        raise TranslationError("The translation service returned an empty result.")

    return translated
