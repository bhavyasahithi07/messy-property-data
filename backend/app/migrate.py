from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine

from app.database import Lock, wait_for_lock

MIGRATIONS = Path(__file__).parent / "migrations"


def migrate(engine: Engine) -> None:
    """Bring the tables up to date, or change nothing if that fails.

    There is no alembic.ini, so the database URL is never written to a file.
    """
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS))
    with engine.begin() as connection:
        # Two containers can start at once during a deploy. One waits here.
        wait_for_lock(connection, Lock.MIGRATION)
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
