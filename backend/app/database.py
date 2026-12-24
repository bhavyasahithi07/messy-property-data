from enum import IntEnum

import psycopg
from pydantic import SecretStr
from sqlalchemy import (
    Connection,
    Engine,
    ExceptionContext,
    create_engine,
    event,
    text,
)

CONNECT_TIMEOUT_SECONDS = 5


class Lock(IntEnum):
    """Postgres knows a lock only by its number, so each needs its own."""

    MIGRATION = 1
    IMPORT = 2


def create_database_engine(url: SecretStr) -> Engine:
    """Nothing connects here. The first query does."""
    engine = create_engine(
        url.get_secret_value(),
        # Render drops idle connections. This replaces a dead one before use.
        pool_pre_ping=True,
        # Without this, an error would copy uploaded rows into the log.
        hide_parameters=True,
        connect_args={"connect_timeout": CONNECT_TIMEOUT_SECONDS},
    )
    event.listen(engine, "handle_error", hide_row_values)
    return engine


def hide_row_values(context: ExceptionContext) -> None:
    """Keep the main message, which names the table and the rule.

    Postgres adds the whole failing row below it, and errors are logged.
    """
    error = context.original_exception
    if not isinstance(error, psycopg.Error) or not error.diag.message_detail:
        return
    error.args = (error.diag.message_primary,)
    if context.sqlalchemy_exception:
        context.sqlalchemy_exception.args = (
            f"{type(error).__name__}: {error.diag.message_primary}",
        )


def wait_for_lock(connection: Connection, lock: Lock) -> None:
    """Postgres lets go of it when the transaction ends, even after a crash."""
    connection.execute(
        text("SELECT pg_advisory_xact_lock(:lock)"), {"lock": lock.value}
    )
