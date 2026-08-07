# Job Application Assistant

Personal AI-powered multi-agent job application platform.

## Overview

This system helps you:
- Discover relevant jobs from multiple sources
- Normalize and deduplicate job postings
- Rank jobs against your search profile
- Generate tailored, ATS-optimized resumes
- Track applications and outcomes

## Installation

### Requirements

- Python 3.11+
- pip or uv

### Setup

```bash
# Clone and enter directory
cd job_assistant

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Unix)
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Copy environment configuration
copy .env.example .env  # Windows
cp .env.example .env    # Unix
```

### Database Setup

```bash
# Run migrations
alembic upgrade head

# Or initialize directly (development only)
python -m app.cli init-db
```

## Usage

### CLI Commands

```bash
# Show help
python -m app.cli --help

# Display configuration
python -m app.cli info

# Initialize database
python -m app.cli init-db

# Test database connection
python -m app.cli test-db

# List jobs
python -m app.cli jobs

# Discover jobs (Phase 1+)
python -m app.cli discover
```

## Development

### Running Tests

```bash
# Run all tests
pytest -q

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/unit/test_models.py
```

### Code Quality

```bash
# Lint check
ruff check .

# Auto-fix lint issues
ruff check --fix .
```

### Database Migrations

```bash
# Create a new migration
alembic revision -m "description"

# Apply migrations
alembic upgrade head

# Rollback one version
alembic downgrade -1
```

## Configuration

Configuration is managed through environment variables. See `.env.example` for all options.

Key settings:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite:///./job_assistant.db` |
| `LOG_LEVEL` | Logging verbosity | `INFO` |
| `MAX_CONCURRENT_SOURCE_REQUESTS` | Parallel source queries | `5` |
| `REQUEST_TIMEOUT_SECONDS` | HTTP request timeout | `30` |

## Project Structure

```
job_assistant/
├── app/
│   ├── config/       # Settings management
│   ├── db/           # Database models and session
│   ├── models/       # Domain models (Pydantic)
│   ├── repositories/ # Data access layer
│   ├── sources/      # Job source adapters
│   └── cli.py        # Command-line interface
├── migrations/       # Alembic migrations
├── tests/            # Test suite
└── pyproject.toml    # Project configuration
```

## Phase Status

- [x] **Phase 0**: Foundation (config, db, models, CLI)
- [ ] **Phase 1**: Job Discovery
- [ ] **Phase 2**: Filtering & Ranking
- [ ] **Phase 3**: Candidate Knowledge Base
- [ ] **Phase 4**: JD Intelligence
- [ ] **Phase 5**: Candidate Match
- [ ] **Phase 6**: Resume Generation
- [ ] **Phase 7**: Judge Agent
- [ ] **Phase 8**: LangGraph Orchestration
- [ ] **Phase 9**: Application Package
- [ ] **Phase 10**: API/UI

## License

MIT

