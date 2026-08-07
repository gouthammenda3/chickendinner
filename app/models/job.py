"""Job domain models."""

import hashlib
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, computed_field


class RemoteType(str, Enum):
    """Remote work classification."""

    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"
    UNKNOWN = "unknown"


class EmploymentType(str, Enum):
    """Employment type classification."""

    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    TEMPORARY = "temporary"
    UNKNOWN = "unknown"


class RawJob(BaseModel):
    """
    Raw job data from a source before normalization.

    This model preserves source-specific fields and structure.
    Each source adapter converts its response into this format.
    """

    source: str = Field(..., description="Name of the job source (e.g., 'greenhouse', 'lever')")
    source_job_id: str | None = Field(None, description="Job ID from the source system")
    raw_data: dict[str, Any] = Field(
        default_factory=dict, description="Original source-specific data"
    )

    # Common fields extracted from source
    title: str | None = None
    company: str | None = None
    location: str | None = None
    description: str | None = None
    job_url: str | None = None
    posted_at: datetime | None = None

    # Source metadata
    fetched_at: datetime = Field(default_factory=datetime.utcnow)


class Job(BaseModel):
    """
    Canonical normalized job model.

    This is the internal representation used throughout the application.
    All source-specific details are normalized into this schema.
    """

    # Identity
    job_id: UUID = Field(default_factory=uuid4, description="Internal unique identifier")
    source: str = Field(..., description="Original source name")
    source_job_id: str | None = Field(None, description="ID from the source system")

    # Core information
    title: str = Field(..., description="Job title")
    normalized_title: str | None = Field(None, description="Standardized job title")

    company: str = Field(..., description="Company name")
    normalized_company: str | None = Field(None, description="Standardized company name")

    # Location
    location: str | None = Field(None, description="Location string from source")
    remote_type: RemoteType = Field(RemoteType.UNKNOWN, description="Remote work classification")

    # Compensation
    salary_min: float | None = Field(None, ge=0, description="Minimum salary")
    salary_max: float | None = Field(None, ge=0, description="Maximum salary")
    currency: str | None = Field(None, max_length=3, description="ISO currency code")

    # Employment details
    employment_type: EmploymentType = Field(
        EmploymentType.UNKNOWN, description="Type of employment"
    )

    # Timing
    posted_at: datetime | None = Field(None, description="When the job was posted")
    discovered_at: datetime = Field(
        default_factory=datetime.utcnow, description="When we discovered this job"
    )

    # Content
    job_url: str = Field(..., description="URL to the job posting")
    description: str | None = Field(None, description="Full job description text")

    # Experience
    seniority: str | None = Field(None, description="Seniority level (e.g., 'Senior', 'Lead')")
    required_years_experience: float | None = Field(
        None, ge=0, description="Minimum years of experience required"
    )

    # Metadata
    metadata: dict[str, Any] = Field(
        default_factory=dict, description="Additional source-specific metadata"
    )

    # Schema versioning for backward compatibility
    schema_version: str = Field(default="1.0", description="Schema version for migrations")

    @computed_field
    @property
    def fingerprint(self) -> str:
        """
        Generate a deterministic fingerprint for deduplication.

        Uses normalized company + title + location + URL components.
        """
        components = [
            (self.normalized_company or self.company).lower().strip(),
            (self.normalized_title or self.title).lower().strip(),
            (self.location or "").lower().strip(),
            self._normalize_url(self.job_url),
        ]
        content = "|".join(components)
        return hashlib.sha256(content.encode()).hexdigest()[:32]

    @staticmethod
    def _normalize_url(url: str) -> str:
        """Normalize URL for fingerprinting by removing query params and trailing slashes."""
        # Simple normalization - strip query params and fragments
        url = url.split("?")[0].split("#")[0]
        return url.rstrip("/").lower()

    def model_dump_db(self) -> dict[str, Any]:
        """Serialize for database storage, converting enums and UUIDs."""
        data = self.model_dump()
        data["job_id"] = str(self.job_id)
        data["remote_type"] = self.remote_type.value
        data["employment_type"] = self.employment_type.value
        return data


class JobFilterResult(BaseModel):
    """Result of filtering a job with reason tracking."""

    job_id: UUID
    passed: bool
    filter_reasons: list[str] = Field(default_factory=list)

