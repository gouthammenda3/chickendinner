# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [0.1.0] - 2026-08-07

### Added - Phase 0: Foundation

#### Project Structure
- Python 3.11+ project with pyproject.toml
- Development dependencies: pytest, ruff, pytest-asyncio

#### Configuration
- Pydantic Settings for environment-based configuration
- `.env.example` with all configurable options
- Feature flags for experimental functionality

#### Database
- SQLAlchemy 2.0 setup with SQLite
- Alembic migrations configured
- Initial schema migration (001)
- Tables: jobs, job_source_occurrences, job_discovery_runs

#### Domain Models
- `Job` - Canonical normalized job model with fingerprinting
- `RawJob` - Source-specific job data
- `CandidateSearchProfile` - Search preferences
- `RemoteType`, `EmploymentType` enums

#### Source Adapters
- `JobSourceAdapter` abstract base class
- `SourceResult` for partial success handling
- `SourceError` for structured error reporting

#### Repositories
- `JobRepository` with CRUD operations
- Idempotent save with fingerprint deduplication
- Source occurrence tracking

#### CLI
- `info` - Display configuration
- `init-db` - Initialize database
- `test-db` - Test database operations
- `jobs` - List discovered jobs
- `discover` - Placeholder for Phase 1

#### Logging
- Structured logging with structlog
- Configurable log level and format

#### Testing
- pytest configuration
- Unit tests for models, config, repository, sources
- Test fixtures with in-memory SQLite

#### Documentation
- README.md with setup instructions
- ARCHITECTURE.md with system design
- CONTRACTS.md with interface definitions
- DECISIONS.md with ADRs
- CHANGELOG.md (this file)

### Technical Decisions
- ADR-001: Deterministic operations before LLM
- ADR-002: Evidence-based resume generation
- ADR-003: Source failure isolation
- ADR-004: Fingerprint-based deduplication
- ADR-005: Immutable agent outputs
- ADR-006: Typed structured LLM outputs
- ADR-007: Alembic from day one

