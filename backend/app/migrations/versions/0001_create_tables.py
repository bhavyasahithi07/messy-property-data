"""Create the five tables.

This file never changes once it is live. The words are written out here, so a
later change to the rules can't change what an old migration does.
"""

from datetime import datetime

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0001"
down_revision = None


def id_column() -> sa.Column[int]:
    return sa.Column("id", sa.BigInteger, sa.Identity(always=True), primary_key=True)


def time_column(name: str) -> sa.Column[datetime]:
    return sa.Column(
        name,
        sa.DateTime(timezone=True),
        server_default=sa.func.now(),
        nullable=False,
    )


def link(table: str, column: str, target: str, nullable: bool) -> sa.Column[int]:
    return sa.Column(
        column,
        sa.BigInteger,
        sa.ForeignKey(f"{target}.id", name=f"{table}_{column}_fkey"),
        nullable=nullable,
    )


def upgrade() -> None:
    create_imports()
    create_properties()
    create_raw_rows()
    create_reviews()
    create_changes()


def create_imports() -> None:
    op.create_table(
        "imports",
        id_column(),
        sa.Column("file_name", sa.Text, nullable=False),
        time_column("imported_at"),
        sa.Column("import_date", sa.Date, nullable=False),
        sa.Column("rows_arrived", sa.Integer, nullable=False),
        sa.Column("houses_added", sa.Integer, nullable=False),
        sa.Column("rows_merged", sa.Integer, nullable=False),
        sa.Column("rows_waiting", sa.Integer, nullable=False),
        sa.Column("rows_rejected", sa.Integer, nullable=False),
        sa.Column("rows_known", sa.Integer, nullable=False),
        sa.Column("rows_blank", sa.Integer, nullable=False),
        sa.Column("details", JSONB, nullable=False),
        sa.CheckConstraint(
            "rows_arrived = houses_added + rows_merged + rows_waiting"
            " + rows_rejected + rows_known",
            name="imports_rows_add_up",
        ),
        sa.CheckConstraint(
            "LEAST(rows_arrived, houses_added, rows_merged, rows_waiting,"
            " rows_rejected, rows_known, rows_blank) >= 0",
            name="imports_counts_not_negative",
        ),
    )


def create_properties() -> None:
    op.create_table(
        "properties",
        id_column(),
        sa.Column("street", sa.Text, nullable=False),
        sa.Column("unit", sa.Text),
        sa.Column("city", sa.Text, nullable=False),
        sa.Column("state", sa.Text, nullable=False),
        sa.Column("building_number", sa.Integer, server_default="1", nullable=False),
        sa.Column("status", sa.Text, nullable=False),
        sa.Column("zip", sa.Text),
        sa.Column("property_type", sa.Text),
        sa.Column("beds", sa.Integer),
        sa.Column("baths", sa.Numeric),
        sa.Column("sqft", sa.Numeric),
        sa.Column("year_built", sa.Integer),
        sa.Column("lot_sqft", sa.Numeric),
        sa.Column("list_price", sa.Numeric),
        sa.Column("arv_estimate", sa.Numeric),
        sa.Column("repair_estimate", sa.Numeric),
        sa.Column("rent_estimate_monthly", sa.Numeric),
        sa.Column("days_listed", sa.Numeric),
        sa.Column("listing_status", sa.Text),
        sa.Column("listed_date", sa.Date),
        sa.UniqueConstraint(
            "street",
            "unit",
            "city",
            "state",
            "building_number",
            name="properties_address_key",
            postgresql_nulls_not_distinct=True,
        ),
        sa.CheckConstraint(
            "status IN ('complete', 'has gaps', 'waiting for review', 'rejected')",
            name="properties_status_check",
        ),
        sa.CheckConstraint("building_number >= 1", name="properties_building_number"),
    )


def create_raw_rows() -> None:
    op.create_table(
        "raw_rows",
        id_column(),
        link("raw_rows", "import_id", "imports", nullable=False),
        sa.Column("row_number", sa.Integer, nullable=False),
        sa.Column("name", sa.Text, nullable=False),
        sa.Column("original", JSONB, nullable=False),
        sa.Column("fingerprint", sa.Text, nullable=False),
        sa.Column("result", sa.Text, nullable=False),
        sa.Column("reason", sa.Text),
        link("raw_rows", "property_id", "properties", nullable=True),
        sa.UniqueConstraint("fingerprint", name="raw_rows_fingerprint_key"),
        sa.UniqueConstraint(
            "import_id", "row_number", name="raw_rows_import_id_row_number_key"
        ),
        sa.CheckConstraint(
            "result IN ('used', 'rejected', 'waiting')", name="raw_rows_result_check"
        ),
        sa.CheckConstraint(
            "(result = 'rejected' AND property_id IS NULL AND reason IS NOT NULL)"
            " OR (result <> 'rejected' AND property_id IS NOT NULL)",
            name="raw_rows_rejected_check",
        ),
    )
    op.create_index("raw_rows_property_id_idx", "raw_rows", ["property_id"])


def create_reviews() -> None:
    op.create_table(
        "reviews",
        id_column(),
        link("reviews", "property_id", "properties", nullable=False),
        sa.Column("question", sa.Text, nullable=False),
        sa.Column("field", sa.Text),
        sa.Column("reason", sa.Text, nullable=False),
        sa.Column("options", JSONB, nullable=False),
        sa.Column("suggested_value", sa.Text),
        sa.Column("suggestion_reason", sa.Text),
        time_column("created_at"),
        sa.Column("decision", sa.Text),
        sa.Column("decided_value", sa.Text),
        sa.Column("decided_by", sa.Text),
        sa.Column("note", sa.Text),
        sa.Column("decided_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint(
            "question IN ('Which value is right?', 'Is this the same house?')",
            name="reviews_question_check",
        ),
        sa.CheckConstraint(
            "(question = 'Is this the same house?') = (field IS NULL)",
            name="reviews_field_check",
        ),
        sa.CheckConstraint(
            "(suggested_value IS NULL) = (suggestion_reason IS NULL)",
            name="reviews_suggestion_check",
        ),
        sa.CheckConstraint(
            "(decision IS NULL) = (decided_at IS NULL)", name="reviews_decided_check"
        ),
    )
    op.create_index(
        "reviews_one_open_idx",
        "reviews",
        ["property_id", "field"],
        unique=True,
        postgresql_where=sa.text("decision IS NULL"),
        postgresql_nulls_not_distinct=True,
    )


def create_changes() -> None:
    op.create_table(
        "changes",
        id_column(),
        link("changes", "property_id", "properties", nullable=False),
        link("changes", "raw_row_id", "raw_rows", nullable=True),
        sa.Column("field", sa.Text, nullable=False),
        sa.Column("from_value", sa.Text),
        sa.Column("to_value", sa.Text),
        sa.Column("rule", sa.Text),
        sa.Column("person", sa.Text),
        sa.Column("reason", sa.Text, nullable=False),
        time_column("changed_at"),
        sa.CheckConstraint(
            "num_nonnulls(rule, person) = 1", name="changes_made_by_check"
        ),
    )
    op.create_index("changes_property_id_idx", "changes", ["property_id"])
