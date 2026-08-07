"""Command-line interface for Job Assistant."""

import click

from app import __version__
from app.config import get_settings
from app.db import get_db, init_db
from app.logging import configure_logging, get_logger
from app.repositories import JobRepository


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
def jobs():
    """List jobs in the database."""
    with get_db() as session:
        repo = JobRepository(session)
        count = repo.count()
        jobs_list = repo.list_all(limit=20)

    click.echo(f"Total jobs: {count}")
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


if __name__ == "__main__":
    cli()

