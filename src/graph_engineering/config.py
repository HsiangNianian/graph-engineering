"""Environment-backed application settings."""

from typing import Any

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings loaded from process environment variables and an optional .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: SecretStr | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-5.6", validation_alias="OPENAI_MODEL")
    openai_base_url: str | None = Field(default=None, validation_alias="OPENAI_BASEURL")

    @field_validator("openai_base_url", mode="before")
    @classmethod
    def normalize_openai_base_url(cls, value: Any) -> Any:
        """Treat an empty base URL like an unset environment variable."""

        if isinstance(value, str):
            normalized = value.strip()
            return normalized or None
        return value

    def require_openai_api_key(self) -> str:
        """Return the API key or fail only when an OpenAI-backed operation needs it."""

        if self.openai_api_key is None:
            message = "OPENAI_API_KEY is required for graph generation"
            raise ValueError(message)
        return self.openai_api_key.get_secret_value()
