from pathlib import Path

import pytest

from graph_engineering.config import Settings


def test_settings_load_dotenv_and_keep_the_key_secret(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    monkeypatch.delenv("OPENAI_BASEURL", raising=False)
    (tmp_path / ".env").write_text(
        (
            "OPENAI_API_KEY=test-secret\n"
            "OPENAI_MODEL=test-model\n"
            "OPENAI_BASEURL=https://gateway.example.test/v1\n"
        ),
        encoding="utf-8",
    )

    settings = Settings()

    assert settings.require_openai_api_key() == "test-secret"
    assert settings.openai_model == "test-model"
    assert settings.openai_base_url == "https://gateway.example.test/v1"
    assert "test-secret" not in repr(settings)


def test_default_model_and_deferred_key_requirement(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    monkeypatch.delenv("OPENAI_BASEURL", raising=False)
    settings = Settings(_env_file=None)

    assert settings.openai_model == "gpt-5.6"
    assert settings.openai_base_url is None
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        settings.require_openai_api_key()


def test_blank_base_url_is_treated_as_unset() -> None:
    settings = Settings(OPENAI_BASEURL="  \t ", _env_file=None)

    assert settings.openai_base_url is None
