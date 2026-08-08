"""Tests for SignupPendingRepository."""

from uuid import uuid4

from app.models.signup import SignupPending, SignupStatus
from app.repositories.signups import SignupPendingRepository


class TestSignupPendingRepository:
    """Tests for SignupPendingRepository."""

    def test_save_and_retrieve(self, test_session):
        repo = SignupPendingRepository(test_session)

        signup = SignupPending(
            company_name="Adobe",
            portal_name="Workday",
            portal_url="https://adobe.wd5.myworkdayjobs.com/external",
            notes="Requires phone verification",
        )
        saved = repo.save(signup)
        test_session.commit()

        retrieved = repo.get_by_id(saved.signup_id)
        assert retrieved is not None
        assert retrieved.company_name == "Adobe"
        assert retrieved.portal_name == "Workday"
        assert retrieved.status == SignupStatus.PENDING
        assert retrieved.notes == "Requires phone verification"

    def test_save_with_job_link(self, test_session):
        repo = SignupPendingRepository(test_session)
        job_id = uuid4()

        signup = SignupPending(
            company_name="Acme Corp",
            portal_name="iCIMS",
            portal_url="https://acme.icims.com/jobs",
            job_id=job_id,
        )
        saved = repo.save(signup)
        test_session.commit()

        retrieved = repo.get_by_id(saved.signup_id)
        assert retrieved.job_id == job_id

    def test_list_all_and_filter_by_status(self, test_session):
        repo = SignupPendingRepository(test_session)

        for i in range(3):
            repo.save(
                SignupPending(
                    company_name=f"Company {i}",
                    portal_name="Workday",
                    portal_url=f"https://company{i}.workday.com",
                )
            )
        test_session.commit()

        all_signups = repo.list_all()
        assert len(all_signups) == 3

        pending_only = repo.list_all(status=SignupStatus.PENDING)
        assert len(pending_only) == 3

        signed_up_only = repo.list_all(status=SignupStatus.SIGNED_UP)
        assert len(signed_up_only) == 0

    def test_update_status(self, test_session):
        repo = SignupPendingRepository(test_session)

        signup = SignupPending(
            company_name="Beta Inc",
            portal_name="Greenhouse",
            portal_url="https://boards.greenhouse.io/beta",
        )
        saved = repo.save(signup)
        test_session.commit()

        updated = repo.update_status(saved.signup_id, SignupStatus.SIGNED_UP)
        test_session.commit()

        assert updated is not None
        assert updated.status == SignupStatus.SIGNED_UP

        retrieved = repo.get_by_id(saved.signup_id)
        assert retrieved.status == SignupStatus.SIGNED_UP

    def test_count_with_and_without_filter(self, test_session):
        repo = SignupPendingRepository(test_session)

        assert repo.count() == 0

        s1 = repo.save(
            SignupPending(
                company_name="Gamma LLC",
                portal_name="Lever",
                portal_url="https://jobs.lever.co/gamma",
            )
        )
        repo.save(
            SignupPending(
                company_name="Delta Co",
                portal_name="Workday",
                portal_url="https://delta.workday.com",
            )
        )
        test_session.commit()

        assert repo.count() == 2

        repo.update_status(s1.signup_id, SignupStatus.SKIPPED)
        test_session.commit()

        assert repo.count(status=SignupStatus.SKIPPED) == 1
        assert repo.count(status=SignupStatus.PENDING) == 1
