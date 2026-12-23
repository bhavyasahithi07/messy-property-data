from pydantic import SecretStr
from sqlalchemy import Engine, create_engine

CONNECT_TIMEOUT_SECONDS = 5


def create_database_engine(url: SecretStr) -> Engine:
    """Nothing connects here, so the app can start while the database is down."""
    return create_engine(
        url.get_secret_value(),
        # Render drops idle connections. This replaces a dead one before use.
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )
