"""Application (job application record) domain models."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class ApplicationStatus(str, Enum):
    """Status of a job application."""

    APPLIED = "applied"
    SCREENING = "screening"
    INTERVIEW = "interview"
    OFFER = "offer"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class Application(BaseModel):
    """
    A record of applying to a job with a specific resume version.

    This links a Job to the exact Resume version used, so you can
    always answer "which resume did I send for this job?"
    """

    # Identity
    application_id: UUID = Field(default_factory=uuid4, description="Internal unique identifier")

    # Links
    job_id: UUID = Field(..., description="The job applied to")
    resume_id: UUID = Field(..., description="The resume version used for this application")

    # Status tracking
    status: ApplicationStatus = Field(
        default=ApplicationStatus.APPLIED, description="Current application status"
    )

    # Timing
    applied_at: datetime = Field(default_factory=datetime.utcnow)

    # Notes
    notes: str | None = Field(None, description="Free-form notes about this application")
    cover_letter_path: str | None = Field(
        None, description="Path to cover letter file, if any"
    )

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def model_dump_db(self) -> dict[str, Any]:
        """Serialize for database storage."""
        data = self.model_dump()
        data["application_id"] = str(self.application_id)
        data["job_id"] = str(self.job_id)
        data["resume_id"] = str(self.resume_id)
        data["status"] = self.status.value
        return data
