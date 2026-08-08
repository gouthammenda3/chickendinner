"""Application repository for database operations."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import ApplicationModel
from app.models.application import Application, ApplicationStatus


class ApplicationRepository:
    """Repository for Application database operations."""

    def __init__(self, session: Session):
        self.session = session

    def save(self, application: Application) -> Application:
        """Save an application record to the database."""
        db_application = ApplicationModel(
            application_id=str(application.application_id),
            job_id=str(application.job_id),
            resume_id=str(application.resume_id),
            status=application.status.value,
            applied_at=application.applied_at,
            notes=application.notes,
            cover_letter_path=application.cover_letter_path,
            created_at=application.created_at,
            updated_at=application.updated_at,
        )
        self.session.add(db_application)
        self.session.flush()

        return application

    def get_by_id(self, application_id: UUID) -> Application | None:
        """Get an application by its internal ID."""
        db_application = (
            self.session.query(ApplicationModel)
            .filter(ApplicationModel.application_id == str(application_id))
            .first()
        )
        if db_application:
            return self._to_domain(db_application)
        return None

    def list_by_job(self, job_id: UUID) -> list[Application]:
        """List all applications for a given job."""
        db_applications = (
            self.session.query(ApplicationModel)
            .filter(ApplicationModel.job_id == str(job_id))
            .order_by(ApplicationModel.applied_at.desc())
            .all()
        )
        return [self._to_domain(a) for a in db_applications]

    def list_by_resume(self, resume_id: UUID) -> list[Application]:
        """List all applications that used a given resume version."""
        db_applications = (
            self.session.query(ApplicationModel)
            .filter(ApplicationModel.resume_id == str(resume_id))
            .order_by(ApplicationModel.applied_at.desc())
            .all()
        )
        return [self._to_domain(a) for a in db_applications]

    def list_all(self, limit: int = 100, offset: int = 0) -> list[Application]:
        """List all applications with pagination."""
        db_applications = (
            self.session.query(ApplicationModel)
            .order_by(ApplicationModel.applied_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_domain(a) for a in db_applications]

    def update_status(self, application_id: UUID, status: ApplicationStatus) -> Application | None:
        """Update the status of an application."""
        db_application = (
            self.session.query(ApplicationModel)
            .filter(ApplicationModel.application_id == str(application_id))
            .first()
        )
        if not db_application:
            return None

        db_application.status = status.value
        self.session.flush()
        return self._to_domain(db_application)

    def count(self) -> int:
        """Count total applications in database."""
        return self.session.query(ApplicationModel).count()

    def _to_domain(self, db_application: ApplicationModel) -> Application:
        """Convert database model to domain model."""
        return Application(
            application_id=UUID(db_application.application_id),
            job_id=UUID(db_application.job_id),
            resume_id=UUID(db_application.resume_id),
            status=ApplicationStatus(db_application.status),
            applied_at=db_application.applied_at,
            notes=db_application.notes,
            cover_letter_path=db_application.cover_letter_path,
            created_at=db_application.created_at,
            updated_at=db_application.updated_at,
        )
