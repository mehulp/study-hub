"""items.plan_practice: InterviewPal practice sessions recorded against a plan

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # One row per InterviewPal session finished from a plan's Practise button (sent back with "Back to study plan"). Only
    # counts are kept, never answers. EXPAND ONLY: a new table, so the previous release still runs against this schema.
    # (plan_id, session_ref) is unique so returning to the plan twice from the same session records it once.
    op.create_table(
        "plan_practice",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column(
            "plan_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("items.learning_plans.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("pack_key", sa.Text(), nullable=False),
        sa.Column("session_ref", sa.Text(), nullable=False),
        sa.Column("practised_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("questions", sa.Integer(), nullable=False),
        sa.Column("answered", sa.Integer(), nullable=False),
        sa.Column("got", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("partly", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("missed", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("plan_id", "session_ref", name="uq_plan_practice_plan_session"),
        schema="items",
    )
    op.create_index("ix_plan_practice_plan_id", "plan_practice", ["plan_id"], schema="items")


def downgrade() -> None:
    op.drop_index("ix_plan_practice_plan_id", table_name="plan_practice", schema="items")
    op.drop_table("plan_practice", schema="items")
