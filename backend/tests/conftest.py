import os
from collections.abc import Iterator

import pytest
from pydantic import SecretStr
from sqlalchemy import Connection, Engine, make_url, text

from app.database import create_database_engine
from app.migrate import migrate
from app.settings import to_sqlalchemy_url

# The local database from compose.yaml.
LOCAL_TEST_DATABASE = "postgresql://app:app@127.0.0.1:5432/app"


def database_url() -> str:
    return to_sqlalchemy_url(os.environ.get("TEST_DATABASE_URL", LOCAL_TEST_DATABASE))


@pytest.fixture
def engine() -> Iterator[Engine]:
    engine = create_database_engine(SecretStr(database_url()))
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def test_database() -> Iterator[Engine]:
    """A database only for tests, so they never touch your local data."""
    server = create_database_engine(SecretStr(database_url()))
    autocommit = server.execution_options(isolation_level="AUTOCOMMIT")
    with autocommit.connect() as connection:
        connection.execute(text("DROP DATABASE IF EXISTS app_test WITH (FORCE)"))
        connection.execute(text("CREATE DATABASE app_test"))
    url = make_url(database_url()).set(database="app_test")
    engine = create_database_engine(
        SecretStr(url.render_as_string(hide_password=False))
    )
    yield engine
    engine.dispose()
    with autocommit.connect() as connection:
        connection.execute(text("DROP DATABASE app_test WITH (FORCE)"))
    server.dispose()


def empty(database: Engine) -> None:
    with database.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))


@pytest.fixture
def empty_database(test_database: Engine) -> Iterator[Engine]:
    empty(test_database)
    yield test_database
    empty(test_database)


@pytest.fixture
def database(test_database: Engine) -> Iterator[Engine]:
    """All five tables, empty. For code that saves by itself."""
    migrate(test_database)
    yield test_database
    with test_database.begin() as connection:
        connection.execute(
            text("TRUNCATE imports, raw_rows, properties, reviews, changes")
        )


@pytest.fixture
def connection(test_database: Engine) -> Iterator[Connection]:
    """All five tables, empty. Whatever a test saves is undone after it."""
    migrate(test_database)
    with test_database.connect() as connection:
        yield connection
        connection.rollback()
