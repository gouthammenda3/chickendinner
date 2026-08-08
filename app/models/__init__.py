"""Domain models for Job Assistant."""

from app.models.application import Application, ApplicationStatus
from app.models.candidate import CandidateSearchProfile, RemotePreference
from app.models.job import (
    EmploymentType,
    Job,
    RawJob,
    RemoteType,
)
from app.models.resume import Resume
from app.models.signup import SignupPending, SignupStatus

__all__ = [
    "Application",
    "ApplicationStatus",
    "CandidateSearchProfile",
    "RemotePreference",
    "EmploymentType",
    "Job",
    "RawJob",
    "RemoteType",
    "Resume",
    "SignupPending",
    "SignupStatus",
]

