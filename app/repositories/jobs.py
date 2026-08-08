"""Job repository for database operations."""

from datetime import datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import JobModel, JobSourceOccurrenceModel
from app.models.job import EmploymentType, Job, RemoteType


class JobRepository:
    """Repository for Job database operations."""

    def __init__(self, session: Session):
        self.session = session

    def save(self, job: Job) -> Job:
        """
        Save a job to the database.

        If a job with the same fingerprint exists, returns the existing job.
        This ensures idempotency.
        """
        # Check for existing job by fingerprint
        existing = self.get_by_fingerprint(job.fingerprint)
        if existing:
            # Add source occurrence if from different source
            self._add_source_occurrence(existing.job_id, job)
            return existing

        # Create new job
        db_job = JobModel(
            job_id=str(job.job_id),
            source=job.source,
            source_job_id=job.source_job_id,
            title=job.title,
            normalized_title=job.normalized_title,
            company=job.company,
            normalized_company=job.normalized_company,
            location=job.location,
            remote_type=job.remote_type.value,
            salary_min=job.salary_min,
            salary_max=job.salary_max,
            currency=job.currency,
            employment_type=job.employment_type.value,
            posted_at=job.posted_at,
            discovered_at=job.discovered_at,
            job_url=job.job_url,
            description=job.description,
            seniority=job.seniority,
            required_years_experience=job.required_years_experience,
            fingerprint=job.fingerprint,
            extra_data=job.metadata,
            schema_version=job.schema_version,
        )
        self.session.add(db_job)
        self.session.flush()

        # Add initial source occurrence
        self._add_source_occurrence(job.job_id, job)

        return job

    def _add_source_occurrence(self, job_id: UUID, job: Job) -> None:
        """Add a source occurrence record for provenance tracking."""
        # Check if this source occurrence already exists
        existing = (
            self.session.query(JobSourceOccurrenceModel)
            .filter(
                JobSourceOccurrenceModel.job_id == str(job_id),
                JobSourceOccurrenceModel.source == job.source,
                JobSourceOccurrenceModel.source_url == job.job_url,
            )
            .first()
        )
        if existing:
            return

        occurrence = JobSourceOccurrenceModel(
            job_id=str(job_id),
            source=job.source,
            source_job_id=job.source_job_id,
            source_url=job.job_url,
            discovered_at=datetime.utcnow(),
        )
        self.session.add(occurrence)

    def get_by_id(self, job_id: UUID) -> Job | None:
        """Get a job by its internal ID."""
        db_job = (
            self.session.query(JobModel)
            .filter(JobModel.job_id == str(job_id))
            .first()
        )
        if db_job:
            return self._to_domain(db_job)
        return None

    def get_by_fingerprint(self, fingerprint: str) -> Job | None:
        """Get a job by its deduplication fingerprint."""
        db_job = (
            self.session.query(JobModel)
            .filter(JobModel.fingerprint == fingerprint)
            .first()
        )
        if db_job:
            return self._to_domain(db_job)
        return None

    def get_by_source_id(self, source: str, source_job_id: str) -> Job | None:
        """Get a job by its source-specific ID."""
        db_job = (
            self.session.query(JobModel)
            .filter(
                JobModel.source == source,
                JobModel.source_job_id == source_job_id,
            )
            .first()
        )
        if db_job:
            return self._to_domain(db_job)
        return None

    def list_all(self, limit: int = 100, offset: int = 0, source: str | None = None) -> list[Job]:
        """List all jobs with pagination, optionally filtered by source site."""
        query = self.session.query(JobModel)
        if source:
            query = query.filter(
                self.session.query(JobSourceOccurrenceModel.id)
                .filter(
                    JobSourceOccurrenceModel.job_id == JobModel.job_id,
                    JobSourceOccurrenceModel.source == source,
                )
                .exists()
            )
        db_jobs = (
            query.order_by(JobModel.discovered_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_domain(j) for j in db_jobs]

    def list_sources(self) -> list[tuple[str, int]]:
        """List distinct source sites with a count of jobs from each."""
        from sqlalchemy import func

        rows = (
            self.session.query(
                JobSourceOccurrenceModel.source,
                func.count(func.distinct(JobSourceOccurrenceModel.job_id)),
            )
            .group_by(JobSourceOccurrenceModel.source)
            .order_by(func.count(func.distinct(JobSourceOccurrenceModel.job_id)).desc())
            .all()
        )
        return [(source, count) for source, count in rows]

    def count(self, source: str | None = None) -> int:
        """Count total jobs in database, optionally filtered by source site."""
        query = self.session.query(JobModel)
        if source:
            query = query.filter(
                self.session.query(JobSourceOccurrenceModel.id)
                .filter(
                    JobSourceOccurrenceModel.job_id == JobModel.job_id,
                    JobSourceOccurrenceModel.source == source,
                )
                .exists()
            )
        return query.count()

    def exists_by_fingerprint(self, fingerprint: str) -> bool:
        """Check if a job with this fingerprint already exists."""
        return (
            self.session.query(JobModel)
            .filter(JobModel.fingerprint == fingerprint)
            .first()
            is not None
        )

    def _to_domain(self, db_job: JobModel) -> Job:
        """Convert database model to domain model."""
        return Job(
            job_id=UUID(db_job.job_id),
            source=db_job.source,
            source_job_id=db_job.source_job_id,
            title=db_job.title,
            normalized_title=db_job.normalized_title,
            company=db_job.company,
            normalized_company=db_job.normalized_company,
            location=db_job.location,
            remote_type=RemoteType(db_job.remote_type),
            salary_min=db_job.salary_min,
            salary_max=db_job.salary_max,
            currency=db_job.currency,
            employment_type=EmploymentType(db_job.employment_type),
            posted_at=db_job.posted_at,
            discovered_at=db_job.discovered_at,
            job_url=db_job.job_url,
            description=db_job.description,
            seniority=db_job.seniority,
            required_years_experience=db_job.required_years_experience,
            metadata=db_job.extra_data or {},
            schema_version=db_job.schema_version,
        )
