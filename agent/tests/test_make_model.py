"""make_model: Gemini 4 models get thinking_level="low", others get none. No API."""
import pytest
from langchain import chat_models

import common


@pytest.fixture
def seen(monkeypatch):
    calls = []
    monkeypatch.setattr(chat_models, "init_chat_model",
                        lambda name, **kw: calls.append((name, kw)))
    monkeypatch.delenv("LC_MODEL", raising=False)
    return calls


@pytest.mark.parametrize("name", ["gemini-4-hydrogen", "google_genai:gemini-4-hydrogen"])
def test_gemini_4_thinks_low(seen, name):
    common.make_model(name)
    assert seen == [("google_genai:gemini-4-hydrogen",
                     {"timeout": 15, "max_retries": 3, "thinking_level": "low"})]


def test_default_model_sets_no_thinking_level(seen):
    common.make_model()
    assert seen == [(common.MODEL, {"timeout": 15, "max_retries": 3})]


def test_lc_model_env_is_covered(seen, monkeypatch):
    monkeypatch.setenv("LC_MODEL", "gemini-4-hydrogen")
    common.make_model()
    assert seen[0][1]["thinking_level"] == "low"
