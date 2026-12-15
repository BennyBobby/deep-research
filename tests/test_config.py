from pathlib import Path

import pytest

from deepresearch.config import Settings


@pytest.fixture(autouse=True)
def clean_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    for name in (
        "LLM_MODEL_LARGE",
        "LLM_MODEL_SMALL",
        "SEARCH_PROVIDER",
        "ANTHROPIC_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)


def test_defaults() -> None:
    s = Settings()
    assert s.llm_model_large == "claude-sonnet-5-5"
    assert s.llm_model_small == "claude-haiku-5-5"
    assert s.search_provider == "duckduckgo"


def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LLM_MODEL_SMALL", "some-other-model")
    assert Settings().llm_model_small == "some-other-model"


def test_empty_key_is_treated_as_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    assert Settings().anthropic_api_key is None


def test_secret_is_masked(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "secret-key-test")
    s = Settings()
    assert "secret-key-test" not in repr(s)
    assert "secret-key-test" not in str(s)
    assert s.anthropic_api_key is not None
    assert s.anthropic_api_key.get_secret_value() == "secret-key-test"
