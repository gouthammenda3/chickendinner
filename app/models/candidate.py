"""Candidate domain models."""

from enum import Enum

from pydantic import BaseModel, Field


class RemotePreference(str, Enum):
    """Candidate's remote work preference."""

    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"


class CandidateSearchProfile(BaseModel):
    """
    Candidate's job search preferences.

    This defines what kinds of jobs the candidate is looking for.
    All fields are configurable - no hard-coded preferences in business logic.
    """

    # Target roles
    target_roles: list[str] = Field(
        default_factory=list,
        description="Job titles the candidate is targeting",
        examples=[["Senior Data Scientist", "Machine Learning Engineer"]],
    )

    # Keywords
    include_keywords: list[str] = Field(
        default_factory=list,
        description="Keywords that should appear in relevant jobs",
        examples=[["Python", "Machine Learning", "LLM"]],
    )

    exclude_keywords: list[str] = Field(
        default_factory=list,
        description="Keywords that disqualify a job",
        examples=[["internship", "entry level"]],
    )

    # Location preferences
    locations: list[str] = Field(
        default_factory=list,
        description="Acceptable locations",
        examples=[["Remote USA", "New York", "San Francisco"]],
    )

    remote_preferences: list[RemotePreference] = Field(
        default_factory=lambda: [RemotePreference.REMOTE],
        description="Acceptable remote work arrangements",
    )

    # Compensation
    minimum_salary: float | None = Field(
        None, ge=0, description="Minimum acceptable salary"
    )
    preferred_currency: str = Field(
        default="USD", max_length=3, description="Preferred currency for salary"
    )

    # Employment type
    employment_types: list[str] = Field(
        default_factory=lambda: ["full_time"],
        description="Acceptable employment types",
    )

    # Experience
    min_years_experience: float | None = Field(
        None, ge=0, description="Minimum years of experience filter"
    )
    max_years_experience: float | None = Field(
        None, ge=0, description="Maximum years of experience filter"
    )

    # Timing
    posted_within_hours: int | None = Field(
        None, gt=0, description="Only consider jobs posted within this many hours"
    )

    # Search behavior
    max_results_per_source: int = Field(
        default=100, gt=0, description="Maximum jobs to fetch per source"
    )

