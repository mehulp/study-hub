"""boards shared from a learning plan: is_plan, description and pack keys

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # A board can be a SHARED PLAN: a snapshot of a learning plan (its description, its InterviewPal practice packs and its
    # reading order), which the person it is shared with can copy into their own plans. Same snapshot rule as the items on
    # a board (Decision #37): copied when shared, not a live link to the plan.
    # EXPAND ONLY: three new columns with defaults, so existing boards are plain boards and the previous release still runs.
    op.add_column("boards", sa.Column("is_plan", sa.Boolean(), nullable=False, server_default=sa.false()), schema="board")
    op.add_column("boards", sa.Column("description", sa.Text(), nullable=True), schema="board")
    op.add_column(
        "boards",
        sa.Column("pack_keys", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        schema="board",
    )


def downgrade() -> None:
    op.drop_column("boards", "pack_keys", schema="board")
    op.drop_column("boards", "description", schema="board")
    op.drop_column("boards", "is_plan", schema="board")
