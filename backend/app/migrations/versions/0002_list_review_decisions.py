"""Allow only the answers the app knows."""

from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade() -> None:
    op.create_check_constraint(
        "reviews_decision_check",
        "reviews",
        "decision IN ('approved', 'edited', 'rejected', 'same house',"
        " 'different houses', 'review closed by a later file')",
    )
