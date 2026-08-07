"""Initial schema with jobs tables.

Revision ID: 001
Revises:
Create Date: 2026-08-07

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Jobs table
    op.create_table(
        "jobs",
        sa.Column("job_id", sa.String(36), primary_key=True),
        sa.Column("source", sa.String(50), nullable=False, index=True),
        sa.Column("source_job_id", sa.String(255), nullable=True, index=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("normalized_title", sa.String(500), nullable=True),
        sa.Column("company", sa.String(255), nullable=False, index=True),
        sa.Column("normalized_company", sa.String(255), nullable=True, index=True),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("remote_type", sa.String(20), nullable=False, default="unknown"),
        sa.Column("salary_min", sa.Float, nullable=True),
        sa.Column("salary_max", sa.Float, nullable=True),
        sa.Column("currency", sa.String(3), nullable=True),
        sa.Column("employment_type", sa.String(20), nullable=False, default="unknown"),
        sa.Column("posted_at", sa.DateTime, nullable=True),
        sa.Column("discovered_at", sa.DateTime, nullable=False),
        sa.Column("job_url", sa.String(2048), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("seniority", sa.String(50), nullable=True),
        sa.Column("required_years_experience", sa.Float, nullable=True),
        sa.Column("fingerprint", sa.String(32), nullable=False, unique=True, index=True),
        sa.Column("metadata", sa.Text, nullable=True),
        sa.Column("schema_version", sa.String(10), nullable=False, default="1.0"),
        sa.Column("created_at", sa.DateTime, nullable=False),
        sa.Column("updated_at", sa.DateTime, nullable=False),
    )

    # Composite indexes
    op.create_index(
        "ix_jobs_source_source_job_id",
        "jobs",
        ["source", "source_job_id"],
    )
    op.create_index(
        "ix_jobs_company_title",
        "jobs",
        ["normalized_company", "normalized_title"],
    )

    # Job source occurrences table
    op.create_table(
        "job_source_occurrences",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("job_id", sa.String(36), nullable=False, index=True),
        sa.Column("source", sa.String(50), nullable=False),
        sa.Column("source_job_id", sa.String(255), nullable=True),
        sa.Column("source_url", sa.String(2048), nullable=False),
        sa.Column("discovered_at", sa.DateTime, nullable=False),
    )

    op.create_index(
        "ix_source_occurrences_job_source",
        "job_source_occurrences",
        ["job_id", "source"],
    )

    # Job discovery runs table
    op.create_table(
        "job_discovery_runs",
        sa.Column("run_id", sa.String(36), primary_key=True),
        sa.Column("started_at", sa.DateTime, nullable=False),
        sa.Column("completed_at", sa.DateTime, nullable=True),
        sa.Column("status", sa.String(20), nullable=False, default="running"),
        sa.Column("search_profile", sa.Text, nullable=False),
        sa.Column("sources_queried", sa.Text, nullable=True),
        sa.Column("jobs_discovered", sa.Float, nullable=True, default=0),
        sa.Column("jobs_new", sa.Float, nullable=True, default=0),
        sa.Column("jobs_duplicate", sa.Float, nullable=True, default=0),
        sa.Column("errors", sa.Text, nullable=True),
    )


def downgrade() -> None:
    op.drop_table("job_discovery_runs")
    op.drop_index("ix_source_occurrences_job_source", table_name="job_source_occurrences")
    op.drop_table("job_source_occurrences")
    op.drop_index("ix_jobs_company_title", table_name="jobs")
    op.drop_index("ix_jobs_source_source_job_id", table_name="jobs")
    op.drop_table("jobs")

