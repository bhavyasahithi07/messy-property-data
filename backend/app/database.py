from enum import IntEnum

from pydantic import SecretStr
from sqlalchemy import Connection, Engine, create_engine, text

CONNECT_TIMEOUT_SECONDS = 5


class Lock(IntEnum):
    """Postgres knows a lock only by its number, so each needs its own."""

    MIGRATION = 1
    IMPORT = 2


def create_database_engine(url: SecretStr) -> Engine:
    """Nothing connects here. The first query does."""
    return create_engine(
        url.get_secret_value(),
        # Render drops idle connections. This replaces a dead one before use.
        pool_pre_ping=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )


def wait_for_lock(connection: Connection, lock: Lock) -> None:
    """Postgres lets go of it when the transaction ends, even after a crash."""
    connection.execute(
        text("SELECT pg_advisory_xact_lock(:lock)"), {"lock": lock.value}
    )
