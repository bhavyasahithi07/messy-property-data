import os
from collections.abc import Iterator

import pytest
from pydantic import SecretStr
from sqlalchemy import Engine

from app.database import create_database_engine
from app.settings import to_sqlalchemy_url

# The local database from compose.yaml.
LOCAL_TEST_DATABASE = "postgresql://app:app@127.0.0.1:5432/app"


@pytest.fixture
def engine() -> Iterator[Engine]:
    url = os.environ.get("TEST_DATABASE_URL", LOCAL_TEST_DATABASE)
    engine = create_database_engine(SecretStr(to_sqlalchemy_url(url)))
    yield engine
    engine.dispose()
