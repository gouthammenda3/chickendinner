"""Resume domain models."""

import hashlib
from datetime import datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Resume(BaseModel):
    """
    A version of the candidate's resume.

    The actual file (PDF/docx) lives on disk; this model stores
    metadata about it plus extracted text for future agent use.
    """

    # Identity
    resume_id: UUID = Field(default_factory=uuid4, description="Internal unique identifier")
    version_label: str = Field(..., description="Human-readable label, e.g. 'ML-focused-v1'")

    # File location (local path today, could become a URL later)
    file_name: str = Field(..., description="Original file name")
    file_path: str = Field(..., description="Path where the file is stored")

    # Content
    extracted_text: str | None = Field(
        None, description="Plain text extracted from the resume file"
    )
    content_hash: str = Field(..., description="SHA256 hash of file contents, for dedup")

    # Tagging
    keywords: list[str] = Field(
        default_factory=list, description="Tags describing this resume version"
    )
    target_role: str | None = Field(
        None, description="Role this resume version is tailored for"
    )

    # Status
    is_active: bool = Field(default=True, description="Whether this version is still in use")

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    @staticmethod
    def hash_file(content: bytes) -> str:
        """Compute a deterministic hash of file bytes for dedup."""
        return hashlib.sha256(content).hexdigest()

    def model_dump_db(self) -> dict[str, Any]:
        """Serialize for database storage."""
        data = self.model_dump()
        data["resume_id"] = str(self.resume_id)
        return data
