"""Add signup_pending table.

Revision ID: 003
Revises: 002
Create Date: 2026-08-07

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "signup_pending",
        sa.Column("signup_id", sa.String(36), primary_key=True),
        sa.Column("company_name", sa.String(255), nullable=False, index=True),
        sa.Column("portal_name", sa.String(100), nullable=False),
        sa.Column("portal_url", sa.String(2048), nullable=False),
        sa.Column("job_id", sa.String(36), nullable=True, index=True),
        sa.Column("status", sa.String(20), nullable=False, default="pending"),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )


def downgrade() -> None:
    op.drop_table("signup_pending")
