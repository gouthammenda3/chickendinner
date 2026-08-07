"""Tests for domain models."""

from datetime import datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.models.candidate import CandidateSearchProfile, RemotePreference
from app.models.job import EmploymentType, Job, RawJob, RemoteType


class TestRawJob:
    """Tests for RawJob model."""

    def test_raw_job_minimal(self):
        """Test RawJob with minimal required fields."""
        raw = RawJob(source="test_source")
        assert raw.source == "test_source"
        assert raw.source_job_id is None
        assert raw.raw_data == {}

    def test_raw_job_full(self):
        """Test RawJob with all fields."""
        raw = RawJob(
            source="greenhouse",
            source_job_id="12345",
            raw_data={"custom_field": "value"},
            title="Software Engineer",
            company="Acme Corp",
            location="San Francisco, CA",
            description="Build great software",
            job_url="https://example.com/jobs/12345",
            posted_at=datetime(2026, 8, 1),
        )
        assert raw.source == "greenhouse"
        assert raw.source_job_id == "12345"
        assert raw.title == "Software Engineer"
        assert raw.fetched_at is not None


class TestJob:
    """Tests for normalized Job model."""

    def test_job_minimal(self):
        """Test Job with minimal required fields."""
        job = Job(
            source="test",
            title="Developer",
            company="Test Inc",
            job_url="https://example.com/job",
        )
        assert job.source == "test"
        assert job.title == "Developer"
        assert job.company == "Test Inc"
        assert job.job_id is not None
        assert job.remote_type == RemoteType.UNKNOWN
        assert job.employment_type == EmploymentType.UNKNOWN
        assert job.schema_version == "1.0"

    def test_job_full(self):
        """Test Job with all fields."""
        job_id = uuid4()
        posted = datetime(2026, 8, 1)
        job = Job(
            job_id=job_id,
            source="greenhouse",
            source_job_id="gh-123",
            title="Senior Software Engineer",
            normalized_title="senior software engineer",
            company="Acme Corporation",
            normalized_company="acme corporation",
            location="Remote, USA",
            remote_type=RemoteType.REMOTE,
            salary_min=150000,
            salary_max=200000,
            currency="USD",
            employment_type=EmploymentType.FULL_TIME,
            posted_at=posted,
            job_url="https://boards.greenhouse.io/acme/jobs/123",
            description="We are looking for...",
            seniority="Senior",
            required_years_experience=5.0,
            metadata={"department": "Engineering"},
        )
        assert job.job_id == job_id
        assert job.salary_min == 150000
        assert job.remote_type == RemoteType.REMOTE

    def test_job_fingerprint_stability(self):
        """Test that fingerprint is deterministic."""
        job1 = Job(
            source="test",
            title="Developer",
            company="Test Inc",
            job_url="https://example.com/job",
        )
        job2 = Job(
            source="other",  # Different source
            title="Developer",
            company="Test Inc",
            job_url="https://example.com/job",
        )
        # Same normalized fields should produce same fingerprint
        assert job1.fingerprint == job2.fingerprint

    def test_job_fingerprint_differs_for_different_jobs(self):
        """Test that different jobs have different fingerprints."""
        job1 = Job(
            source="test",
            title="Developer",
            company="Test Inc",
            job_url="https://example.com/job/1",
        )
        job2 = Job(
            source="test",
            title="Developer",
            company="Different Inc",
            job_url="https://example.com/job/2",
        )
        assert job1.fingerprint != job2.fingerprint

    def test_job_fingerprint_url_normalization(self):
        """Test URL normalization in fingerprint."""
        job1 = Job(
            source="test",
            title="Developer",
            company="Test Inc",
            job_url="https://example.com/job/",
        )
        job2 = Job(
            source="test",
            title="Developer",
            company="Test Inc",
            job_url="https://example.com/job?utm_source=linkedin",
        )
        # Trailing slash and query params should be normalized
        assert job1.fingerprint == job2.fingerprint

    def test_job_salary_validation(self):
        """Test salary validation."""
        with pytest.raises(ValidationError):
            Job(
                source="test",
                title="Dev",
                company="Test",
                job_url="https://example.com",
                salary_min=-1000,  # Invalid: negative
            )

    def test_job_model_dump_db(self):
        """Test database serialization."""
        job = Job(
            source="test",
            title="Developer",
            company="Test Inc",
            job_url="https://example.com/job",
            remote_type=RemoteType.HYBRID,
        )
        data = job.model_dump_db()
        assert isinstance(data["job_id"], str)
        assert data["remote_type"] == "hybrid"


class TestCandidateSearchProfile:
    """Tests for CandidateSearchProfile model."""

    def test_search_profile_defaults(self):
        """Test default values."""
        profile = CandidateSearchProfile()
        assert profile.target_roles == []
        assert profile.include_keywords == []
        assert profile.exclude_keywords == []
        assert profile.remote_preferences == [RemotePreference.REMOTE]
        assert profile.preferred_currency == "USD"
        assert profile.max_results_per_source == 100

    def test_search_profile_full(self):
        """Test full search profile."""
        profile = CandidateSearchProfile(
            target_roles=["Senior Data Scientist", "ML Engineer"],
            include_keywords=["Python", "Machine Learning", "LLM"],
            exclude_keywords=["internship", "junior"],
            locations=["Remote USA", "New York"],
            remote_preferences=[RemotePreference.REMOTE, RemotePreference.HYBRID],
            minimum_salary=150000,
            employment_types=["full_time", "contract"],
            posted_within_hours=168,
        )
        assert "ML Engineer" in profile.target_roles
        assert profile.minimum_salary == 150000
        assert profile.posted_within_hours == 168

    def test_search_profile_salary_validation(self):
        """Test salary validation."""
        with pytest.raises(ValidationError):
            CandidateSearchProfile(minimum_salary=-50000)

    def test_search_profile_experience_validation(self):
        """Test experience validation."""
        with pytest.raises(ValidationError):
            CandidateSearchProfile(min_years_experience=-1)

