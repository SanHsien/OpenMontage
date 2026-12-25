"""OpenAI removes its speech models on 2027-01-06; the tool must step aside by itself."""

from __future__ import annotations

from datetime import date

import pytest

from tools.audio import openai_tts
from tools.audio.openai_tts import OpenAITTS
from tools.base_tool import ToolStatus


@pytest.fixture(autouse=True)
def _key(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.delenv("OPENAI_BASE_URL", raising=False)


def _on(monkeypatch, day: date) -> None:
    monkeypatch.setattr(openai_tts, "_today", lambda: day)


def test_available_until_the_day_before(monkeypatch):
    _on(monkeypatch, date(2027, 1, 5))
    assert OpenAITTS().get_status() == ToolStatus.AVAILABLE


@pytest.mark.parametrize("base_url", ["", "https://api.openai.com/v1", "https://eu.api.openai.com/v1"])
def test_unavailable_from_the_shutdown_day(monkeypatch, base_url):
    monkeypatch.setenv("OPENAI_BASE_URL", base_url)
    _on(monkeypatch, date(2027, 1, 6))
    assert OpenAITTS().get_status() == ToolStatus.UNAVAILABLE


def test_execute_explains_instead_of_calling_the_api(monkeypatch):
    _on(monkeypatch, date(2027, 1, 6))

    def _no_call(self, inputs):
        raise AssertionError("must not reach the API after the shutdown")

    monkeypatch.setattr(OpenAITTS, "_generate", _no_call)
    result = OpenAITTS().execute({"text": "hi", "model": "tts-1"})
    assert not result.success
    assert "2027-01-06" in result.error
    assert "tts_selector" in result.error


def test_compatible_server_keeps_working(monkeypatch):
    monkeypatch.setenv("OPENAI_BASE_URL", "http://localhost:8000/v1")
    _on(monkeypatch, date(2027, 6, 1))
    assert OpenAITTS().get_status() == ToolStatus.AVAILABLE
