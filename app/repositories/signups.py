"""Signup-pending repository for database operations."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models import SignupPendingModel
from app.models.signup import SignupPending, SignupStatus


class SignupPendingRepository:
    """Repository for SignupPending database operations."""

    def __init__(self, session: Session):
        self.session = session

    def save(self, signup: SignupPending) -> SignupPending:
        """Save a signup-pending record to the database."""
        db_signup = SignupPendingModel(
            signup_id=str(signup.signup_id),
            company_name=signup.company_name,
            portal_name=signup.portal_name,
            portal_url=signup.portal_url,
            job_id=str(signup.job_id) if signup.job_id else None,
            status=signup.status.value,
            notes=signup.notes,
            created_at=signup.created_at,
            updated_at=signup.updated_at,
        )
        self.session.add(db_signup)
        self.session.flush()

        return signup

    def get_by_id(self, signup_id: UUID) -> SignupPending | None:
        """Get a signup-pending record by its internal ID."""
        db_signup = (
            self.session.query(SignupPendingModel)
            .filter(SignupPendingModel.signup_id == str(signup_id))
            .first()
        )
        if db_signup:
            return self._to_domain(db_signup)
        return None

    def list_all(
        self,
        limit: int = 100,
        offset: int = 0,
        status: SignupStatus | None = None,
        portal_name: str | None = None,
    ) -> list[SignupPending]:
        """List signup-pending records, optionally filtered by status and/or portal."""
        query = self.session.query(SignupPendingModel)
        if status:
            query = query.filter(SignupPendingModel.status == status.value)
        if portal_name:
            query = query.filter(SignupPendingModel.portal_name == portal_name)
        db_signups = (
            query.order_by(SignupPendingModel.created_at.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return [self._to_domain(s) for s in db_signups]

    def update_status(self, signup_id: UUID, status: SignupStatus) -> SignupPending | None:
        """Update the status of a signup-pending record."""
        db_signup = (
            self.session.query(SignupPendingModel)
            .filter(SignupPendingModel.signup_id == str(signup_id))
            .first()
        )
        if not db_signup:
            return None

        db_signup.status = status.value
        self.session.flush()
        return self._to_domain(db_signup)

    def count(self, status: SignupStatus | None = None) -> int:
        """Count signup-pending records, optionally filtered by status."""
        query = self.session.query(SignupPendingModel)
        if status:
            query = query.filter(SignupPendingModel.status == status.value)
        return query.count()

    def _to_domain(self, db_signup: SignupPendingModel) -> SignupPending:
        """Convert database model to domain model."""
        return SignupPending(
            signup_id=UUID(db_signup.signup_id),
            company_name=db_signup.company_name,
            portal_name=db_signup.portal_name,
            portal_url=db_signup.portal_url,
            job_id=UUID(db_signup.job_id) if db_signup.job_id else None,
            status=SignupStatus(db_signup.status),
            notes=db_signup.notes,
            created_at=db_signup.created_at,
            updated_at=db_signup.updated_at,
        )
