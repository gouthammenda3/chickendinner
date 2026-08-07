"""Tests for repositories."""

from uuid import uuid4

from app.models.job import EmploymentType, Job, RemoteType
from app.repositories.jobs import JobRepository


class TestJobRepository:
    """Tests for JobRepository."""

    def test_save_and_retrieve(self, test_session):
        """Test saving and retrieving a job."""
        repo = JobRepository(test_session)

        job = Job(
            source="test",
            source_job_id="test-001",
            title="Software Engineer",
            company="Test Company",
            job_url="https://example.com/jobs/test-001",
            description="Build great software",
            remote_type=RemoteType.REMOTE,
            employment_type=EmploymentType.FULL_TIME,
        )

        saved = repo.save(job)
        test_session.commit()

        # Retrieve by ID
        retrieved = repo.get_by_id(saved.job_id)
        assert retrieved is not None
        assert retrieved.title == "Software Engineer"
        assert retrieved.company == "Test Company"
        assert retrieved.remote_type == RemoteType.REMOTE

    def test_save_idempotent(self, test_session):
        """Test that saving the same job twice doesn't create duplicates."""
        repo = JobRepository(test_session)

        job1 = Job(
            source="test",
            source_job_id="test-001",
            title="Software Engineer",
            company="Test Company",
            job_url="https://example.com/jobs/test-001",
        )

        job2 = Job(
            source="different_source",  # Different source
            source_job_id="different-001",
            title="Software Engineer",  # Same normalized fields
            company="Test Company",
            job_url="https://example.com/jobs/test-001",
        )

        saved1 = repo.save(job1)
        test_session.commit()

        saved2 = repo.save(job2)
        test_session.commit()

        # Should return the same job (same fingerprint)
        assert saved1.job_id == saved2.job_id

        # Should only have one job in the database
        assert repo.count() == 1

    def test_get_by_fingerprint(self, test_session):
        """Test retrieving by fingerprint."""
        repo = JobRepository(test_session)

        job = Job(
            source="test",
            title="Developer",
            company="Acme Inc",
            job_url="https://example.com/dev",
        )

        saved = repo.save(job)
        test_session.commit()

        retrieved = repo.get_by_fingerprint(job.fingerprint)
        assert retrieved is not None
        assert retrieved.job_id == saved.job_id

    def test_get_by_source_id(self, test_session):
        """Test retrieving by source-specific ID."""
        repo = JobRepository(test_session)

        job = Job(
            source="greenhouse",
            source_job_id="gh-12345",
            title="Backend Engineer",
            company="Startup Co",
            job_url="https://greenhouse.io/jobs/12345",
        )

        repo.save(job)
        test_session.commit()

        retrieved = repo.get_by_source_id("greenhouse", "gh-12345")
        assert retrieved is not None
        assert retrieved.source_job_id == "gh-12345"

        # Non-existent source ID
        not_found = repo.get_by_source_id("greenhouse", "nonexistent")
        assert not_found is None

    def test_list_all(self, test_session):
        """Test listing all jobs."""
        repo = JobRepository(test_session)

        # Create multiple jobs
        for i in range(5):
            job = Job(
                source="test",
                source_job_id=f"test-{i:03d}",
                title=f"Position {i}",
                company=f"Company {i}",
                job_url=f"https://example.com/jobs/{i}",
            )
            repo.save(job)

        test_session.commit()

        all_jobs = repo.list_all()
        assert len(all_jobs) == 5

        # Test pagination
        page1 = repo.list_all(limit=2, offset=0)
        assert len(page1) == 2

        page2 = repo.list_all(limit=2, offset=2)
        assert len(page2) == 2

    def test_count(self, test_session):
        """Test counting jobs."""
        repo = JobRepository(test_session)

        assert repo.count() == 0

        for i in range(3):
            job = Job(
                source="test",
                title=f"Job {i}",
                company=f"Company {i}",
                job_url=f"https://example.com/{i}",
            )
            repo.save(job)

        test_session.commit()
        assert repo.count() == 3

    def test_exists_by_fingerprint(self, test_session):
        """Test checking existence by fingerprint."""
        repo = JobRepository(test_session)

        job = Job(
            source="test",
            title="Unique Job",
            company="Unique Company",
            job_url="https://example.com/unique",
        )

        assert repo.exists_by_fingerprint(job.fingerprint) is False

        repo.save(job)
        test_session.commit()

        assert repo.exists_by_fingerprint(job.fingerprint) is True

    def test_get_nonexistent_job(self, test_session):
        """Test retrieving a non-existent job."""
        repo = JobRepository(test_session)

        result = repo.get_by_id(uuid4())
        assert result is None

