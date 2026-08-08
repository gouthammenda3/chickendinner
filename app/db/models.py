"""SQLAlchemy database models."""

import json
from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, Column, DateTime, Float, Index, String, Text
from sqlalchemy.types import TypeDecorator

from app.db.session import Base


class JSONType(TypeDecorator):
    """Custom JSON type for SQLite compatibility."""

    impl = Text
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is not None:
            return json.dumps(value)
        return None

    def process_result_value(self, value, dialect):
        if value is not None:
            return json.loads(value)
        return None


class JobModel(Base):
    """Database model for normalized jobs."""

    __tablename__ = "jobs"

    # Primary key
    job_id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))

    # Source information
    source = Column(String(50), nullable=False, index=True)
    source_job_id = Column(String(255), nullable=True, index=True)

    # Core information
    title = Column(String(500), nullable=False)
    normalized_title = Column(String(500), nullable=True)
    company = Column(String(255), nullable=False, index=True)
    normalized_company = Column(String(255), nullable=True, index=True)

    # Location
    location = Column(String(255), nullable=True)
    remote_type = Column(String(20), nullable=False, default="unknown")

    # Compensation
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    currency = Column(String(3), nullable=True)

    # Employment
    employment_type = Column(String(20), nullable=False, default="unknown")

    # Timing
    posted_at = Column(DateTime, nullable=True)
    discovered_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Content
    job_url = Column(String(2048), nullable=False)
    description = Column(Text, nullable=True)

    # Experience
    seniority = Column(String(50), nullable=True)
    required_years_experience = Column(Float, nullable=True)

    # Deduplication
    fingerprint = Column(String(32), nullable=False, index=True, unique=True)

    # Metadata - renamed to avoid SQLAlchemy reserved name conflict
    extra_data = Column("metadata", JSONType, nullable=True)
    schema_version = Column(String(10), nullable=False, default="1.0")

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("ix_jobs_source_source_job_id", "source", "source_job_id"),
        Index("ix_jobs_company_title", "normalized_company", "normalized_title"),
    )


class JobSourceOccurrenceModel(Base):
    """
    Track where a job was discovered.

    A canonical job may appear in multiple sources.
    This table maintains provenance.
    """

    __tablename__ = "job_source_occurrences"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    job_id = Column(String(36), nullable=False, index=True)
    source = Column(String(50), nullable=False)
    source_job_id = Column(String(255), nullable=True)
    source_url = Column(String(2048), nullable=False)
    discovered_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_source_occurrences_job_source", "job_id", "source"),
    )


class JobDiscoveryRunModel(Base):
    """Track discovery run executions."""

    __tablename__ = "job_discovery_runs"

    run_id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))
    started_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String(20), nullable=False, default="running")
    search_profile = Column(JSONType, nullable=False)
    sources_queried = Column(JSONType, nullable=True)
    jobs_discovered = Column(Float, nullable=True, default=0)
    jobs_new = Column(Float, nullable=True, default=0)
    jobs_duplicate = Column(Float, nullable=True, default=0)
    errors = Column(JSONType, nullable=True)


class ResumeModel(Base):
    """Database model for resume versions."""

    __tablename__ = "resumes"

    # Primary key
    resume_id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))

    # Identity
    version_label = Column(String(100), nullable=False, unique=True, index=True)

    # File location
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)

    # Content
    extracted_text = Column(Text, nullable=True)
    content_hash = Column(String(64), nullable=False, index=True, unique=True)

    # Tagging
    keywords = Column(JSONType, nullable=True)
    target_role = Column(String(255), nullable=True)

    # Status
    is_active = Column(Boolean, nullable=False, default=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)


class ApplicationModel(Base):
    """Database model for job application records."""

    __tablename__ = "applications"

    # Primary key
    application_id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))

    # Links
    job_id = Column(String(36), nullable=False, index=True)
    resume_id = Column(String(36), nullable=False, index=True)

    # Status tracking
    status = Column(String(20), nullable=False, default="applied")

    # Timing
    applied_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Notes
    notes = Column(Text, nullable=True)
    cover_letter_path = Column(String(500), nullable=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("ix_applications_job_resume", "job_id", "resume_id"),
    )


class SignupPendingModel(Base):
    """Database model for portals/companies that require manual account signup."""

    __tablename__ = "signup_pending"

    # Primary key
    signup_id = Column(String(36), primary_key=True, default=lambda: str(uuid4()))

    # What needs signup
    company_name = Column(String(255), nullable=False, index=True)
    portal_name = Column(String(100), nullable=False)
    portal_url = Column(String(2048), nullable=False)

    # Optional link back to the job that triggered this
    job_id = Column(String(36), nullable=True, index=True)

    # Status tracking
    status = Column(String(20), nullable=False, default="pending")
    notes = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
