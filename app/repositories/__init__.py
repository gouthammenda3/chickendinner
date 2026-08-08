"""Repository interfaces for data access."""

from app.repositories.applications import ApplicationRepository
from app.repositories.jobs import JobRepository
from app.repositories.resumes import ResumeRepository
from app.repositories.signups import SignupPendingRepository

__all__ = ["ApplicationRepository", "JobRepository", "ResumeRepository", "SignupPendingRepository"]

