import pytest

from backend.agents import translator_agent as translator


def test_translation_request_validation_rejects_long_body():
    original_content = {
        "subject": "Alert",
        "body": "x" * (translator.config.AI_MAX_TRANSLATION_BODY_LENGTH + 1),
    }

    with pytest.raises(ValueError, match="Translation body is too long"):
        translator.run_translator_agent(original_content, target_langs=["vi"])


def test_translation_request_validation_rejects_too_many_languages():
    original_content = {"subject": "Alert", "body": "Test body"}
    languages = ["vi", "cn", "ko", "en", "es", "fr"]

    with pytest.raises(ValueError, match="Too many translation languages"):
        translator.run_translator_agent(original_content, target_langs=languages)
