"""Add resumes and applications tables.

Revision ID: 002
Revises: 001
Create Date: 2026-08-07

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Resumes table
    op.create_table(
        "resumes",
        sa.Column("resume_id", sa.String(36), primary_key=True),
        sa.Column("version_label", sa.String(100), nullable=False, unique=True, index=True),
        sa.Column("file_name", sa.String(255), nullable=False),
        sa.Column("file_path", sa.String(500), nullable=False),
        sa.Column("extracted_text", sa.Text, nullable=True),
        sa.Column("content_hash", sa.String(64), nullable=False, unique=True, index=True),
        sa.Column("keywords", sa.Text, nullable=True),
        sa.Column("target_role", sa.String(255), nullable=True),
        sa.Column("is_active", sa.Boolean, nullable=False, default=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    # Applications table
    op.create_table(
        "applications",
        sa.Column("application_id", sa.String(36), primary_key=True),
        sa.Column("job_id", sa.String(36), nullable=False, index=True),
        sa.Column("resume_id", sa.String(36), nullable=False, index=True),
        sa.Column("status", sa.String(20), nullable=False, default="applied"),
        sa.Column("applied_at", sa.DateTime, nullable=False),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("cover_letter_path", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    op.create_index(
        "ix_applications_job_resume",
        "applications",
        ["job_id", "resume_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_applications_job_resume", table_name="applications")
    op.drop_table("applications")
    op.drop_table("resumes")
