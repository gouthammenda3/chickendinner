"""Tests for resume and application repositories."""

from uuid import uuid4

from app.models.application import Application, ApplicationStatus
from app.models.resume import Resume
from app.repositories.applications import ApplicationRepository
from app.repositories.resumes import ResumeRepository


def _make_resume(label="v1", content=b"resume content v1", **kwargs) -> Resume:
    return Resume(
        version_label=label,
        file_name="resume.pdf",
        file_path=f"resumes/{label}.pdf",
        content_hash=Resume.hash_file(content),
        **kwargs,
    )


class TestResumeRepository:
    """Tests for ResumeRepository."""

    def test_save_and_retrieve(self, test_session):
        repo = ResumeRepository(test_session)

        resume = _make_resume(
            label="ML-focused-v1",
            content=b"unique resume bytes 1",
            keywords=["python", "ml"],
            target_role="Data Scientist",
        )

        saved = repo.save(resume)
        test_session.commit()

        retrieved = repo.get_by_id(saved.resume_id)
        assert retrieved is not None
        assert retrieved.version_label == "ML-focused-v1"
        assert retrieved.keywords == ["python", "ml"]
        assert retrieved.target_role == "Data Scientist"

    def test_save_idempotent_by_content_hash(self, test_session):
        """Uploading the exact same file content twice should not duplicate."""
        repo = ResumeRepository(test_session)

        content = b"identical resume bytes"
        resume1 = _make_resume(label="v1", content=content)
        resume2 = Resume(
            version_label="v1-retry",
            file_name="resume.pdf",
            file_path="resumes/v1-retry.pdf",
            content_hash=Resume.hash_file(content),
        )

        saved1 = repo.save(resume1)
        test_session.commit()

        saved2 = repo.save(resume2)
        test_session.commit()

        assert saved1.resume_id == saved2.resume_id
        assert repo.count() == 1

    def test_get_by_version_label(self, test_session):
        repo = ResumeRepository(test_session)
        resume = _make_resume(label="general-v1", content=b"general resume bytes")
        repo.save(resume)
        test_session.commit()

        retrieved = repo.get_by_version_label("general-v1")
        assert retrieved is not None
        assert retrieved.file_name == "resume.pdf"

        assert repo.get_by_version_label("nonexistent") is None

    def test_list_all_and_active_filter(self, test_session):
        repo = ResumeRepository(test_session)

        for i in range(3):
            resume = _make_resume(label=f"v{i}", content=f"resume bytes {i}".encode())
            repo.save(resume)
        repo.save(_make_resume(label="archived", content=b"archived", is_active=False))
        test_session.commit()

        all_resumes = repo.list_all()
        assert len(all_resumes) == 4

        active_resumes = repo.list_all(active_only=True)
        assert len(active_resumes) == 3
        assert all(resume.is_active for resume in active_resumes)

    def test_exists_by_content_hash(self, test_session):
        repo = ResumeRepository(test_session)
        content_hash = Resume.hash_file(b"some resume bytes")

        assert repo.exists_by_content_hash(content_hash) is False

        resume = _make_resume(label="v1", content=b"some resume bytes")
        repo.save(resume)
        test_session.commit()

        assert repo.exists_by_content_hash(content_hash) is True


class TestApplicationRepository:
    """Tests for ApplicationRepository."""

    def test_save_and_retrieve(self, test_session):
        resume_repo = ResumeRepository(test_session)
        app_repo = ApplicationRepository(test_session)

        resume = _make_resume(label="v1", content=b"resume for application test")
        saved_resume = resume_repo.save(resume)
        test_session.commit()

        job_id = uuid4()
        application = Application(
            job_id=job_id,
            resume_id=saved_resume.resume_id,
            status=ApplicationStatus.APPLIED,
            notes="Applied via company website",
        )
        saved_app = app_repo.save(application)
        test_session.commit()

        retrieved = app_repo.get_by_id(saved_app.application_id)
        assert retrieved is not None
        assert retrieved.job_id == job_id
        assert retrieved.resume_id == saved_resume.resume_id
        assert retrieved.status == ApplicationStatus.APPLIED
        assert retrieved.notes == "Applied via company website"

    def test_list_by_resume(self, test_session):
        resume_repo = ResumeRepository(test_session)
        app_repo = ApplicationRepository(test_session)

        resume = _make_resume(label="v1", content=b"resume for list by resume test")
        saved_resume = resume_repo.save(resume)
        test_session.commit()

        for _ in range(2):
            app_repo.save(
                Application(job_id=uuid4(), resume_id=saved_resume.resume_id)
            )
        test_session.commit()

        apps = app_repo.list_by_resume(saved_resume.resume_id)
        assert len(apps) == 2

    def test_update_status(self, test_session):
        resume_repo = ResumeRepository(test_session)
        app_repo = ApplicationRepository(test_session)

        resume = _make_resume(label="v1", content=b"resume for status update test")
        saved_resume = resume_repo.save(resume)
        test_session.commit()

        application = Application(job_id=uuid4(), resume_id=saved_resume.resume_id)
        saved_app = app_repo.save(application)
        test_session.commit()

        updated = app_repo.update_status(saved_app.application_id, ApplicationStatus.INTERVIEW)
        test_session.commit()

        assert updated is not None
        assert updated.status == ApplicationStatus.INTERVIEW

        retrieved = app_repo.get_by_id(saved_app.application_id)
        assert retrieved.status == ApplicationStatus.INTERVIEW

    def test_count(self, test_session):
        resume_repo = ResumeRepository(test_session)
        app_repo = ApplicationRepository(test_session)

        resume = _make_resume(label="v1", content=b"resume for count test")
        saved_resume = resume_repo.save(resume)
        test_session.commit()

        assert app_repo.count() == 0

        for _ in range(3):
            app_repo.save(Application(job_id=uuid4(), resume_id=saved_resume.resume_id))
        test_session.commit()

        assert app_repo.count() == 3
