"""The five tables. The database refuses anything that breaks their rules.

A change here also needs a new file in app/migrations/versions.
"""

from collections.abc import Iterable
from datetime import date, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Numeric,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.rules.merge import Question, Rule, Status


class RowResult(StrEnum):
    USED = "used"
    REJECTED = "rejected"
    # It may be another house, so its values aren't used until a person answers.
    WAITING = "waiting"


# The rules give the first three. Only a person can reject a house.
PROPERTY_STATUSES = (*Status, "rejected")


# How a review can end. A later file can answer one too.
REVIEW_DECISIONS = (
    "approved",
    "edited",
    "rejected",
    "same house",
    "different houses",
    Rule.CLOSED_LATER,
)


def one_of(column: str, words: Iterable[str]) -> str:
    return f"{column} IN ({', '.join(f"'{word}'" for word in words)})"


class Base(DeclarativeBase):
    type_annotation_map = {
        str: Text,
        Decimal: Numeric,
        datetime: DateTime(timezone=True),
    }


class Import(Base):
    """One upload. The counts stay as they were on the day."""

    __tablename__ = "imports"
    __table_args__ = (
        CheckConstraint(
            "rows_arrived = houses_added + rows_merged + rows_waiting"
            " + rows_rejected + rows_known",
            name="imports_rows_add_up",
        ),
        CheckConstraint(
            "LEAST(rows_arrived, houses_added, rows_merged, rows_waiting,"
            " rows_rejected, rows_known, rows_blank) >= 0",
            name="imports_counts_not_negative",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    file_name: Mapped[str]
    imported_at: Mapped[datetime] = mapped_column(server_default=func.now())
    # The day the rules used to decide which listed dates are in the future.
    import_date: Mapped[date]
    rows_arrived: Mapped[int]
    houses_added: Mapped[int]
    rows_merged: Mapped[int]
    rows_waiting: Mapped[int]
    rows_rejected: Mapped[int]
    rows_known: Mapped[int]
    # Blank lines didn't arrive, so they aren't part of the sum.
    rows_blank: Mapped[int]
    details: Mapped[dict[str, object]] = mapped_column(JSONB)


class Property(Base):
    """One clean record per house."""

    __tablename__ = "properties"
    __table_args__ = (
        UniqueConstraint(
            "street",
            "unit",
            "city",
            "state",
            "building_number",
            name="properties_address_key",
            # Without this, two houses with no unit would never be duplicates.
            postgresql_nulls_not_distinct=True,
        ),
        CheckConstraint(
            one_of("status", PROPERTY_STATUSES), name="properties_status_check"
        ),
        CheckConstraint("building_number >= 1", name="properties_building_number"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    street: Mapped[str]
    unit: Mapped[str | None]
    city: Mapped[str]
    state: Mapped[str]
    # Above 1 only when a person says one address has different houses.
    building_number: Mapped[int] = mapped_column(server_default=text("1"))
    status: Mapped[str]
    zip: Mapped[str | None]
    property_type: Mapped[str | None]
    beds: Mapped[int | None]
    baths: Mapped[Decimal | None]
    sqft: Mapped[Decimal | None]
    year_built: Mapped[int | None]
    lot_sqft: Mapped[Decimal | None]
    list_price: Mapped[Decimal | None]
    arv_estimate: Mapped[Decimal | None]
    repair_estimate: Mapped[Decimal | None]
    rent_estimate_monthly: Mapped[Decimal | None]
    days_listed: Mapped[Decimal | None]
    # The CSV calls this "status", which here means our own status.
    listing_status: Mapped[str | None]
    listed_date: Mapped[date | None]


class RawRow(Base):
    """A new row exactly as it arrived. Known rows are only counted."""

    __tablename__ = "raw_rows"
    __table_args__ = (
        UniqueConstraint("fingerprint", name="raw_rows_fingerprint_key"),
        UniqueConstraint(
            "import_id", "row_number", name="raw_rows_import_id_row_number_key"
        ),
        CheckConstraint(one_of("result", RowResult), name="raw_rows_result_check"),
        CheckConstraint(
            "(result = 'rejected' AND property_id IS NULL AND reason IS NOT NULL)"
            " OR (result <> 'rejected' AND property_id IS NOT NULL)",
            name="raw_rows_rejected_check",
        ),
        Index("raw_rows_property_id_idx", "property_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    import_id: Mapped[int] = mapped_column(
        ForeignKey("imports.id", name="raw_rows_import_id_fkey")
    )
    row_number: Mapped[int]
    name: Mapped[str]
    original: Mapped[dict[str, object]] = mapped_column(JSONB)
    fingerprint: Mapped[str]
    result: Mapped[str]
    reason: Mapped[str | None]
    property_id: Mapped[int | None] = mapped_column(
        ForeignKey("properties.id", name="raw_rows_property_id_fkey")
    )


class Review(Base):
    """One question for a person, and later the answer."""

    __tablename__ = "reviews"
    __table_args__ = (
        CheckConstraint(one_of("question", Question), name="reviews_question_check"),
        CheckConstraint(
            f"(question = '{Question.SAME_HOUSE}') = (field IS NULL)",
            name="reviews_field_check",
        ),
        CheckConstraint(
            "(suggested_value IS NULL) = (suggestion_reason IS NULL)",
            name="reviews_suggestion_check",
        ),
        CheckConstraint(
            "(decision IS NULL) = (decided_at IS NULL)", name="reviews_decided_check"
        ),
        CheckConstraint(
            one_of("decision", REVIEW_DECISIONS), name="reviews_decision_check"
        ),
        Index(
            "reviews_one_open_idx",
            "property_id",
            "field",
            unique=True,
            postgresql_where=text("decision IS NULL"),
            # The same-house question has no field, and also needs this rule.
            postgresql_nulls_not_distinct=True,
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    property_id: Mapped[int] = mapped_column(
        ForeignKey("properties.id", name="reviews_property_id_fkey")
    )
    question: Mapped[str]
    field: Mapped[str | None]
    reason: Mapped[str]
    options: Mapped[list[dict[str, object]]] = mapped_column(JSONB)
    suggested_value: Mapped[str | None]
    suggestion_reason: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    decision: Mapped[str | None]
    decided_value: Mapped[str | None]
    decided_by: Mapped[str | None]
    note: Mapped[str | None]
    decided_at: Mapped[datetime | None]


class Change(Base):
    """One line of history. Lines are added, never edited."""

    __tablename__ = "changes"
    __table_args__ = (
        CheckConstraint("num_nonnulls(rule, person) = 1", name="changes_made_by_check"),
        Index("changes_property_id_idx", "property_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    property_id: Mapped[int] = mapped_column(
        ForeignKey("properties.id", name="changes_property_id_fkey")
    )
    raw_row_id: Mapped[int | None] = mapped_column(
        ForeignKey("raw_rows.id", name="changes_raw_row_id_fkey")
    )
    field: Mapped[str]
    from_value: Mapped[str | None]
    to_value: Mapped[str | None]
    rule: Mapped[str | None]
    person: Mapped[str | None]
    reason: Mapped[str]
    changed_at: Mapped[datetime] = mapped_column(server_default=func.now())
