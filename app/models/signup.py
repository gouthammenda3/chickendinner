"""Signup-pending domain model.

Tracks companies/portals that require creating an account before you
can apply, so you have a queue to work through manually (no automated
account creation or email access involved).
"""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class SignupStatus(str, Enum):
    """Status of a pending signup."""

    PENDING = "pending"
    SIGNED_UP = "signed_up"
    SKIPPED = "skipped"


class SignupPending(BaseModel):
    """A company/portal that requires manual account signup before applying."""

    # Identity
    signup_id: UUID = Field(default_factory=uuid4, description="Internal unique identifier")

    # What needs signup
    company_name: str = Field(..., description="Company name")
    portal_name: str = Field(..., description="Portal name, e.g. 'Workday', 'iCIMS'")
    portal_url: str = Field(..., description="Direct link to the signup/application page")

    # Optional link back to the job that triggered this
    job_id: UUID | None = Field(None, description="The job that requires this signup, if any")

    # Status tracking
    status: SignupStatus = Field(default=SignupStatus.PENDING)
    notes: str | None = Field(None, description="Free-form notes, e.g. requirements")

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def model_dump_db(self) -> dict[str, Any]:
        """Serialize for database storage."""
        data = self.model_dump()
        data["signup_id"] = str(self.signup_id)
        data["job_id"] = str(self.job_id) if self.job_id else None
        data["status"] = self.status.value
        return data
