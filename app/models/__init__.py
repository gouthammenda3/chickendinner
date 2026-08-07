"""Domain models for Job Assistant."""

from app.models.candidate import CandidateSearchProfile, RemotePreference
from app.models.job import (
    EmploymentType,
    Job,
    RawJob,
    RemoteType,
)

__all__ = [
    "CandidateSearchProfile",
    "RemotePreference",
    "EmploymentType",
    "Job",
    "RawJob",
    "RemoteType",
]

