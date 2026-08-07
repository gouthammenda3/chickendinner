"""Tests for job source adapters."""

from datetime import datetime

from app.models.candidate import CandidateSearchProfile
from app.models.job import RawJob
from app.sources.base import JobSourceAdapter, SourceError, SourceResult


class MockSourceAdapter(JobSourceAdapter):
    """Mock adapter for testing the interface."""

    def __init__(self, jobs: list[RawJob] = None, errors: list[SourceError] = None):
        self._jobs = jobs or []
        self._errors = errors or []

    @property
    def source_name(self) -> str:
        return "mock_source"

    async def search(
        self,
        search_profile: CandidateSearchProfile,
    ) -> SourceResult[RawJob]:
        return SourceResult(
            source_name=self.source_name,
            jobs=self._jobs,
            errors=self._errors,
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )

    async def get_job(self, external_job_id: str) -> RawJob | None:
        for job in self._jobs:
            if job.source_job_id == external_job_id:
                return job
        return None


class TestSourceResult:
    """Tests for SourceResult."""

    def test_success_result(self):
        """Test a successful result with jobs."""
        jobs = [
            RawJob(source="test", source_job_id="1", title="Job 1"),
            RawJob(source="test", source_job_id="2", title="Job 2"),
        ]
        result = SourceResult(
            source_name="test",
            jobs=jobs,
            errors=[],
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )

        assert result.success is True
        assert result.partial_success is False
        assert result.job_count == 2

    def test_failure_result(self):
        """Test a failed result with errors."""
        error = SourceError(
            source_name="test",
            error_type="timeout",
            message="Request timed out",
            timestamp=datetime.utcnow(),
            retryable=True,
        )
        result = SourceResult(
            source_name="test",
            jobs=[],
            errors=[error],
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )

        assert result.success is False
        assert result.partial_success is False
        assert result.job_count == 0

    def test_partial_success_result(self):
        """Test a partial success with some jobs and some errors."""
        jobs = [RawJob(source="test", source_job_id="1", title="Job 1")]
        errors = [
            SourceError(
                source_name="test",
                error_type="parse_error",
                message="Failed to parse one job",
                timestamp=datetime.utcnow(),
            )
        ]
        result = SourceResult(
            source_name="test",
            jobs=jobs,
            errors=errors,
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow(),
        )

        assert result.success is False
        assert result.partial_success is True
        assert result.job_count == 1


class TestJobSourceAdapter:
    """Tests for JobSourceAdapter interface."""

    async def test_mock_adapter_search(self):
        """Test that mock adapter implements interface correctly."""
        jobs = [
            RawJob(
                source="mock_source",
                source_job_id="mock-001",
                title="Test Engineer",
                company="Mock Corp",
            )
        ]
        adapter = MockSourceAdapter(jobs=jobs)

        profile = CandidateSearchProfile(
            target_roles=["Engineer"],
            include_keywords=["Python"],
        )

        result = await adapter.search(profile)
        assert result.source_name == "mock_source"
        assert result.success is True
        assert len(result.jobs) == 1
        assert result.jobs[0].title == "Test Engineer"

    async def test_mock_adapter_get_job(self):
        """Test getting a specific job by ID."""
        jobs = [
            RawJob(source="mock", source_job_id="job-1", title="Job One"),
            RawJob(source="mock", source_job_id="job-2", title="Job Two"),
        ]
        adapter = MockSourceAdapter(jobs=jobs)

        found = await adapter.get_job("job-1")
        assert found is not None
        assert found.title == "Job One"

        not_found = await adapter.get_job("nonexistent")
        assert not_found is None

    async def test_mock_adapter_health_check(self):
        """Test health check default implementation."""
        adapter = MockSourceAdapter()
        assert await adapter.health_check() is True

