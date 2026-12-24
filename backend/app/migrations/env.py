"""Alembic runs this file. app/migrate.py gives it the connection."""

from alembic import context

from app.tables import Base

context.configure(
    connection=context.config.attributes["connection"], target_metadata=Base.metadata
)
with context.begin_transaction():
    context.run_migrations()
