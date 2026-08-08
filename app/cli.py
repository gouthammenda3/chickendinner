"""Command-line interface for Job Assistant."""

import shutil
from pathlib import Path
from uuid import UUID

import click

from app import __version__
from app.config import get_settings
from app.db import get_db, init_db
from app.logging import configure_logging, get_logger
from app.models.application import Application, ApplicationStatus
from app.models.resume import Resume
from app.models.signup import SignupPending, SignupStatus
from app.repositories import (
    ApplicationRepository,
    JobRepository,
    ResumeRepository,
    SignupPendingRepository,
)


@click.group()
@click.version_option(version=__version__, prog_name="job-assistant")
def cli():
    """Job Application Assistant - AI-powered job search and resume tailoring."""
    configure_logging()


@cli.command()
def info():
    """Display configuration and system information."""
    settings = get_settings()
    logger = get_logger()

    click.echo("Job Assistant Configuration")
    click.echo("=" * 40)
    click.echo(f"Version: {__version__}")
    click.echo(f"Database: {settings.database_url}")
    click.echo(f"Log Level: {settings.log_level}")
    click.echo(f"Max Concurrent Sources: {settings.max_concurrent_source_requests}")
    click.echo(f"Request Timeout: {settings.request_timeout_seconds}s")
    click.echo("")
    click.echo("Feature Flags:")
    click.echo(f"  Semantic Ranking: {settings.enable_semantic_ranking}")
    click.echo(f"  LLM Ranking: {settings.enable_llm_ranking}")
    click.echo(f"  Cover Letter: {settings.enable_cover_letter}")

    logger.info("config_displayed", version=__version__)


@cli.command("init-db")
def init_database():
    """Initialize the database (creates tables)."""
    logger = get_logger()
    click.echo("Initializing database...")

    try:
        init_db()
        click.echo("Database initialized successfully.")
        logger.info("database_initialized")
    except Exception as e:
        click.echo(f"Error initializing database: {e}", err=True)
        logger.error("database_init_failed", error=str(e))
        raise click.Abort()


@cli.command()
@click.option("--source", default=None, help="Filter by source site, e.g. 'remoteok', 'greenhouse'.")
def jobs(source: str | None):
    """List jobs in the database, optionally filtered by source site."""
    with get_db() as session:
        repo = JobRepository(session)
        count = repo.count(source=source)
        jobs_list = repo.list_all(limit=20, source=source)

    click.echo(f"Total jobs{f' from {source}' if source else ''}: {count}")
    click.echo("-" * 60)

    if not jobs_list:
        click.echo("No jobs found. Run 'discover' to find jobs.")
        return

    for job in jobs_list:
        remote = f"[{job.remote_type.value}]" if job.remote_type.value != "unknown" else ""
        click.echo(f"{job.title} @ {job.company} {remote}")
        click.echo(f"  Source: {job.source} | ID: {str(job.job_id)[:8]}...")
        click.echo(f"  URL: {job.job_url[:60]}...")
        click.echo()


@cli.command("job-sources")
def job_sources():
    """Show a breakdown of how many jobs were discovered from each source site."""
    with get_db() as session:
        repo = JobRepository(session)
        sources = repo.list_sources()

    if not sources:
        click.echo("No jobs found yet. Run 'discover' to find jobs.")
        return

    click.echo("Jobs by source:")
    click.echo("-" * 40)
    for source_name, count in sources:
        click.echo(f"  {source_name:<20} {count}")


@cli.command()
def discover():
    """Discover jobs from configured sources."""
    click.echo("Job discovery not yet implemented.")
    click.echo("This will be available in Phase 1.")
    click.echo("")
    click.echo("Use 'job-assistant info' to view current configuration.")


@cli.command("test-db")
def test_database():
    """Test database connectivity and operations."""
    from uuid import uuid4

    from app.models.job import Job

    logger = get_logger()
    click.echo("Testing database connection...")

    try:
        with get_db() as session:
            repo = JobRepository(session)

            # Create a test job
            test_job = Job(
                job_id=uuid4(),
                source="test",
                source_job_id="test-001",
                title="Test Software Engineer",
                company="Test Company Inc",
                job_url="https://example.com/jobs/test-001",
                description="This is a test job posting.",
            )

            # Check if it already exists
            if repo.exists_by_fingerprint(test_job.fingerprint):
                click.echo("Test job already exists (idempotency working).")
            else:
                saved = repo.save(test_job)
                click.echo(f"Test job saved: {saved.job_id}")

            # Read it back
            count = repo.count()
            click.echo(f"Total jobs in database: {count}")

        click.echo("Database test completed successfully!")
        logger.info("database_test_passed")

    except Exception as e:
        click.echo(f"Database test failed: {e}", err=True)
        logger.error("database_test_failed", error=str(e))
        raise click.Abort()


@cli.command("upload-resume")
@click.argument("file_path", type=click.Path(exists=True, dir_okay=False))
@click.option("--label", required=True, help="A unique label for this resume version, e.g. 'ML-focused-v1'.")
@click.option("--keywords", default="", help="Comma-separated tags, e.g. 'python,ml,leadership'.")
@click.option("--target-role", default=None, help="Role this resume version targets, e.g. 'Data Scientist'.")
def upload_resume(file_path: str, label: str, keywords: str, target_role: str | None):
    """Register a resume file: copies it into local storage and saves a DB record."""
    logger = get_logger()
    settings = get_settings()
    src = Path(file_path)

    content = src.read_bytes()
    content_hash = Resume.hash_file(content)

    storage_dir = Path(settings.resume_storage_dir)
    storage_dir.mkdir(parents=True, exist_ok=True)
    dest = storage_dir / f"{content_hash[:12]}_{src.name}"

    keyword_list = [k.strip() for k in keywords.split(",") if k.strip()]

    with get_db() as session:
        repo = ResumeRepository(session)

        if repo.exists_by_content_hash(content_hash):
            existing = repo.get_by_content_hash(content_hash)
            click.echo(f"This exact file is already registered as '{existing.version_label}' (no duplicate created).")
            return

        if not dest.exists():
            shutil.copy2(src, dest)

        resume = Resume(
            version_label=label,
            file_name=src.name,
            file_path=str(dest),
            content_hash=content_hash,
            keywords=keyword_list,
            target_role=target_role,
        )
        saved = repo.save(resume)

    click.echo(f"Resume registered: {saved.version_label} ({saved.resume_id})")
    click.echo(f"Stored at: {dest}")
    logger.info("resume_uploaded", resume_id=str(saved.resume_id), label=label)


@cli.command("resumes")
def list_resumes():
    """List all registered resume versions."""
    with get_db() as session:
        repo = ResumeRepository(session)
        count = repo.count()
        resumes_list = repo.list_all(limit=50)

    click.echo(f"Total resumes: {count}")
    click.echo("-" * 60)

    if not resumes_list:
        click.echo("No resumes found. Use 'upload-resume' to add one.")
        return

    for r in resumes_list:
        status = "active" if r.is_active else "archived"
        click.echo(f"{r.version_label} [{status}]")
        click.echo(f"  ID: {r.resume_id}")
        click.echo(f"  File: {r.file_path}")
        if r.keywords:
            click.echo(f"  Keywords: {', '.join(r.keywords)}")
        if r.target_role:
            click.echo(f"  Target role: {r.target_role}")
        click.echo()


@cli.command("log-application")
@click.option("--job-id", required=True, help="ID of the job applied to.")
@click.option("--resume-label", required=True, help="Version label of the resume used.")
@click.option(
    "--status",
    "status_str",
    default="applied",
    type=click.Choice([status.value for status in ApplicationStatus]),
    help="Application status.",
)
@click.option("--notes", default=None, help="Optional notes about this application.")
def log_application(job_id: str, resume_label: str, status_str: str, notes: str | None):
    """Record that you applied to a job with a specific resume version."""
    logger = get_logger()

    with get_db() as session:
        job_repo = JobRepository(session)
        resume_repo = ResumeRepository(session)
        app_repo = ApplicationRepository(session)

        try:
            parsed_job_id = UUID(job_id)
        except ValueError as exc:
            raise click.BadParameter("must be a valid UUID", param_hint="--job-id") from exc
        job = job_repo.get_by_id(parsed_job_id)
        if not job:
            click.echo(f"No job found with ID: {job_id}", err=True)
            raise click.Abort()

        resume = resume_repo.get_by_version_label(resume_label)
        if not resume:
            click.echo(f"No resume found with label: {resume_label}", err=True)
            raise click.Abort()

        application = Application(
            job_id=job.job_id,
            resume_id=resume.resume_id,
            status=ApplicationStatus(status_str),
            notes=notes,
        )
        saved = app_repo.save(application)

    click.echo(f"Application logged: {job.title} @ {job.company} (resume: {resume_label})")
    click.echo(f"Application ID: {saved.application_id}")
    logger.info("application_logged", application_id=str(saved.application_id))


@cli.command("applications")
def list_applications():
    """List all logged job applications."""
    with get_db() as session:
        app_repo = ApplicationRepository(session)
        job_repo = JobRepository(session)
        resume_repo = ResumeRepository(session)

        count = app_repo.count()
        apps_list = app_repo.list_all(limit=50)

        click.echo(f"Total applications: {count}")
        click.echo("-" * 60)

        if not apps_list:
            click.echo("No applications found. Use 'log-application' to add one.")
            return

        for a in apps_list:
            job = job_repo.get_by_id(a.job_id)
            resume = resume_repo.get_by_id(a.resume_id)
            job_desc = f"{job.title} @ {job.company}" if job else "(job not found)"
            resume_desc = resume.version_label if resume else "(resume not found)"
            click.echo(f"{job_desc}")
            click.echo(f"  Status: {a.status.value} | Resume: {resume_desc}")
            click.echo(f"  Applied: {a.applied_at} | ID: {a.application_id}")
            if a.notes:
                click.echo(f"  Notes: {a.notes}")
            click.echo()


@cli.command("log-signup")
@click.option("--company", required=True, help="Company name.")
@click.option("--portal", required=True, help="Portal name, e.g. 'Workday', 'iCIMS'.")
@click.option("--url", required=True, help="Direct link to the signup/application page.")
@click.option("--job-id", default=None, help="Related job ID, if discovered via a job posting.")
@click.option("--notes", default=None, help="Optional notes, e.g. requirements.")
def log_signup(company: str, portal: str, url: str, job_id: str | None, notes: str | None):
    """Log a company/portal that requires manual account signup before you can apply."""
    logger = get_logger()

    with get_db() as session:
        repo = SignupPendingRepository(session)
        signup = SignupPending(
            company_name=company,
            portal_name=portal,
            portal_url=url,
            job_id=UUID(job_id) if job_id else None,
            notes=notes,
        )
        saved = repo.save(signup)

    click.echo(f"Signup queued: {saved.company_name} via {saved.portal_name}")
    click.echo(f"URL: {saved.portal_url}")
    click.echo(f"Signup ID: {saved.signup_id}")
    logger.info("signup_pending_logged", signup_id=str(saved.signup_id))


@cli.command("signups")
@click.option(
    "--status",
    "status_str",
    default=None,
    type=click.Choice(["pending", "signed_up", "skipped"]),
    help="Filter by status.",
)
@click.option("--portal", default=None, help="Filter by portal name, e.g. 'Workday', 'iCIMS'.")
def list_signups(status_str: str | None, portal: str | None):
    """List companies/portals that require manual account signup."""
    status_filter = SignupStatus(status_str) if status_str else None

    with get_db() as session:
        repo = SignupPendingRepository(session)
        count = repo.count(status=status_filter)
        signups_list = repo.list_all(limit=50, status=status_filter, portal_name=portal)

    click.echo(f"Total signups ({status_str or 'all'}){f' via {portal}' if portal else ''}: {count}")
    click.echo("-" * 60)

    if not signups_list:
        click.echo("No signup-pending entries found. Use 'log-signup' to add one.")
        return

    for s in signups_list:
        click.echo(f"{s.company_name} via {s.portal_name} [{s.status.value}]")
        click.echo(f"  URL: {s.portal_url}")
        click.echo(f"  ID: {s.signup_id}")
        if s.notes:
            click.echo(f"  Notes: {s.notes}")
        click.echo()


@cli.command("mark-signup")
@click.argument("signup_id")
@click.option(
    "--status",
    "status_str",
    required=True,
    type=click.Choice(["pending", "signed_up", "skipped"]),
)
def mark_signup(signup_id: str, status_str: str):
    """Update the status of a signup-pending entry."""
    with get_db() as session:
        repo = SignupPendingRepository(session)
        try:
            parsed_signup_id = UUID(signup_id)
        except ValueError as exc:
            raise click.BadParameter("must be a valid UUID", param_hint="signup_id") from exc
        updated = repo.update_status(parsed_signup_id, SignupStatus(status_str))

        if not updated:
            click.echo(f"No signup entry found with ID: {signup_id}", err=True)
            raise click.Abort()

    click.echo(f"Updated: {updated.company_name} -> {updated.status.value}")


if __name__ == "__main__":
    cli()

