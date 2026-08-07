"""Base job source adapter protocol and types."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel

from app.models.candidate import CandidateSearchProfile
from app.models.job import RawJob

T = TypeVar("T")


class SourceError(BaseModel):
    """Structured error from a job source."""

    source_name: str
    error_type: str
    message: str
    timestamp: datetime
    retryable: bool = False
    details: dict | None = None


@dataclass
class SourceResult(Generic[T]):
    """
    Result from a source operation.

    Allows partial success - some jobs may be fetched even if errors occur.
    """

    source_name: str
    jobs: list[T]
    errors: list[SourceError]
    started_at: datetime
    completed_at: datetime

    @property
    def success(self) -> bool:
        """True if no errors occurred."""
        return len(self.errors) == 0

    @property
    def partial_success(self) -> bool:
        """True if some jobs were fetched despite errors."""
        return len(self.jobs) > 0 and len(self.errors) > 0

    @property
    def job_count(self) -> int:
        """Number of jobs fetched."""
        return len(self.jobs)


class JobSourceAdapter(ABC):
    """
    Abstract base class for job source adapters.

    Each adapter converts source-specific job data into the common RawJob format.
    Implementations must handle:
    - Request timeouts
    - Retry with exponential backoff
    - Rate limiting
    - Structured error reporting
    - Graceful failure (partial results)
    """

    @property
    @abstractmethod
    def source_name(self) -> str:
        """Unique identifier for this source."""
        ...

    @abstractmethod
    async def search(
        self,
        search_profile: CandidateSearchProfile,
    ) -> SourceResult[RawJob]:
        """
        Search for jobs matching the candidate's profile.

        Args:
            search_profile: Candidate's search preferences

        Returns:
            SourceResult containing found jobs and any errors

        The implementation must:
        - Not raise exceptions for recoverable errors
        - Return partial results when possible
        - Record errors in the SourceResult
        """
        ...

    @abstractmethod
    async def get_job(
        self,
        external_job_id: str,
    ) -> RawJob | None:
        """
        Fetch a specific job by its source-specific ID.

        Args:
            external_job_id: The job ID from this source

        Returns:
            RawJob if found, None otherwise
        """
        ...

    async def health_check(self) -> bool:
        """
        Check if the source is accessible.

        Returns:
            True if the source is reachable and responding
        """
        return True

