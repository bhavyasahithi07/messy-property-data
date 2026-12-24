from pydantic import Field, SecretStr, ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

RENDER_PREFIX = "postgresql://"
SQLALCHEMY_PREFIX = "postgresql+psycopg://"


class SettingsError(Exception):
    """A setting is missing or wrong. The message never contains its value."""


def to_sqlalchemy_url(url: str) -> str:
    if url.startswith(RENDER_PREFIX):
        url = SQLALCHEMY_PREFIX + url.removeprefix(RENDER_PREFIX)
    if not url.startswith(SQLALCHEMY_PREFIX):
        raise ValueError(f"must start with {RENDER_PREFIX}")
    try:
        make_url(url)
    except (ArgumentError, ValueError):
        # The original error can quote part of the URL, so it is dropped.
        raise ValueError("is not a valid database URL") from None
    return url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )

    port: int = Field(default=8000, ge=1, le=65535)
    database_url: SecretStr

    @field_validator("database_url")
    @classmethod
    def convert_database_url(cls, value: SecretStr) -> SecretStr:
        return SecretStr(to_sqlalchemy_url(value.get_secret_value()))


def load_settings() -> Settings:
    try:
        return Settings()
    except ValidationError as error:
        problems = [
            f"{str(item['loc'][0]).upper()}: {item['msg']}"
            for item in error.errors(include_input=False, include_context=False)
        ]
    raise SettingsError(
        "Check these environment variables. " + "; ".join(problems)
    ) from None
