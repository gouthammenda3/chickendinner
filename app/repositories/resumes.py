"""Resume repository for database operations."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import ResumeModel
from app.models.resume import Resume


class ResumeRepository:
    """Repository for Resume database operations."""

    def __init__(self, session: Session):
        self.session = session

    def save(self, resume: Resume) -> Resume:
        """
        Save a resume to the database.

        If a resume with the same content hash already exists, returns
        the existing record instead of creating a duplicate (idempotency,
        same pattern as JobRepository.save with fingerprints).
        """
        existing = self.get_by_content_hash(resume.content_hash)
        if existing:
            return existing

        db_resume = ResumeModel(
            resume_id=str(resume.resume_id),
            version_label=resume.version_label,
            file_name=resume.file_name,
            file_path=resume.file_path,
            extracted_text=resume.extracted_text,
            content_hash=resume.content_hash,
            keywords=resume.keywords,
            target_role=resume.target_role,
            is_active=resume.is_active,
            created_at=resume.created_at,
            updated_at=resume.updated_at,
        )
        self.session.add(db_resume)
        self.session.flush()

        return resume

    def get_by_id(self, resume_id: UUID) -> Resume | None:
        """Get a resume by its internal ID."""
        db_resume = (
            self.session.query(ResumeModel)
            .filter(ResumeModel.resume_id == str(resume_id))
            .first()
        )
        if db_resume:
            return self._to_domain(db_resume)
        return None

    def get_by_version_label(self, version_label: str) -> Resume | None:
        """Get a resume by its unique version label."""
        db_resume = (
            self.session.query(ResumeModel)
            .filter(ResumeModel.version_label == version_label)
            .first()
        )
        if db_resume:
            return self._to_domain(db_resume)
        return None

    def get_by_content_hash(self, content_hash: str) -> Resume | None:
        """Get a resume by its content hash (dedup lookup)."""
        db_resume = (
            self.session.query(ResumeModel)
            .filter(ResumeModel.content_hash == content_hash)
            .first()
        )
        if db_resume:
            return self._to_domain(db_resume)
        return None

    def list_all(self, limit: int = 100, offset: int = 0, active_only: bool = False) -> list[Resume]:
        """List all resumes with pagination."""
        query = self.session.query(ResumeModel)
        if active_only:
            query = query.filter(ResumeModel.is_active.is_(True))
        db_resumes = (
            query.order_by(ResumeModel.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_domain(r) for r in db_resumes]

    def count(self) -> int:
        """Count total resumes in database."""
        return self.session.query(ResumeModel).count()

    def exists_by_content_hash(self, content_hash: str) -> bool:
        """Check if a resume with this content hash already exists."""
        return (
            self.session.query(ResumeModel)
            .filter(ResumeModel.content_hash == content_hash)
            .first()
            is not None
        )

    def _to_domain(self, db_resume: ResumeModel) -> Resume:
        """Convert database model to domain model."""
        return Resume(
            resume_id=UUID(db_resume.resume_id),
            version_label=db_resume.version_label,
            file_name=db_resume.file_name,
            file_path=db_resume.file_path,
            extracted_text=db_resume.extracted_text,
            content_hash=db_resume.content_hash,
            keywords=db_resume.keywords or [],
            target_role=db_resume.target_role,
            is_active=db_resume.is_active,
            created_at=db_resume.created_at,
            updated_at=db_resume.updated_at,
        )
