import logging
from concurrent.futures import ThreadPoolExecutor

import pytest
from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from sqlalchemy import Engine, inspect, text

from app import __main__ as start
from app.migrate import migrate
from app.tables import Base

TABLES = {"imports", "raw_rows", "properties", "reviews", "changes"}


def read_schema(engine: Engine) -> list[tuple[str, ...]]:
    """Every column, rule and index, as Postgres describes them."""
    query = text("""
        SELECT table_name, column_name, data_type, is_nullable
        FROM information_schema.columns WHERE table_schema = 'public'
        UNION ALL
        SELECT conrelid::regclass::text, conname, pg_get_constraintdef(oid), ''
        FROM pg_constraint WHERE connamespace = 'public'::regnamespace
        UNION ALL
        SELECT tablename, indexname, indexdef, ''
        FROM pg_indexes WHERE schemaname = 'public'
        ORDER BY 1, 2, 3
    """)
    with engine.connect() as connection:
        return [tuple(row) for row in connection.execute(query)]


def test_it_creates_the_five_tables(empty_database: Engine) -> None:
    migrate(empty_database)
    names = set(inspect(empty_database).get_table_names())
    assert names == TABLES | {"alembic_version"}


def test_running_it_again_changes_nothing(empty_database: Engine) -> None:
    migrate(empty_database)
    with empty_database.begin() as connection:
        connection.execute(
            text("""
                INSERT INTO properties (street, city, state, status)
                VALUES ('12 Oak St', 'Dallas', 'TX', 'complete')
            """)
        )
    before = read_schema(empty_database)

    migrate(empty_database)

    assert read_schema(empty_database) == before
    with empty_database.connect() as connection:
        streets = connection.execute(text("SELECT street FROM properties")).scalars()
        assert streets.all() == ["12 Oak St"]


def test_two_containers_can_start_at_once(empty_database: Engine) -> None:
    with ThreadPoolExecutor() as pool:
        runs = [pool.submit(migrate, empty_database) for _ in range(2)]
        for run in runs:
            run.result()
    assert set(inspect(empty_database).get_table_names()) >= TABLES


def test_the_migration_matches_the_table_classes(empty_database: Engine) -> None:
    migrate(empty_database)
    from_migration = read_schema(empty_database)
    with empty_database.connect() as connection:
        context = MigrationContext.configure(connection)
        assert compare_metadata(context, Base.metadata) == []

    # Alembic doesn't compare checks, so build the tables from the classes too.
    with empty_database.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
        Base.metadata.create_all(connection)
    from_classes = read_schema(empty_database)
    assert [row for row in from_migration if row[0] != "alembic_version"] == (
        from_classes
    )


def test_the_app_does_not_start_without_its_tables(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    # Nothing listens on port 1, so connecting is refused.
    monkeypatch.setenv("DATABASE_URL", "postgresql://someone:hunter2@127.0.0.1:1/homes")
    # The real one would replace the log handler this test reads.
    monkeypatch.setattr(start, "set_up_logging", lambda: None)

    with pytest.raises(SystemExit) as stopped:
        start.main()

    assert stopped.value.code == 1
    errors = [r for r in caplog.records if r.levelno >= logging.ERROR]
    assert len(errors) == 1
    assert "tables could not be prepared" in errors[0].getMessage()
    assert "hunter2" not in caplog.text
