from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, text

MIGRATIONS = Path(__file__).parent / "migrations"
# Any fixed number works, as long as nothing else uses it for another lock.
MIGRATION_LOCK = 1


def migrate(engine: Engine) -> None:
    """Bring the tables up to date, or change nothing if that fails.

    There is no alembic.ini, so the database URL is never written to a file.
    """
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS))
    with engine.begin() as connection:
        # Two containers can start at once during a deploy. One waits here.
        connection.execute(
            text("SELECT pg_advisory_xact_lock(:lock)"), {"lock": MIGRATION_LOCK}
        )
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
