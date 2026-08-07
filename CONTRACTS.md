# Contracts

This document defines the stable interfaces that must be maintained for backward compatibility.

## Database Contracts

### Table: jobs

| Column | Type | Nullable | Notes |
|--------|------|----------|-------|
| job_id | VARCHAR(36) | NO | Primary key, UUID |
| source | VARCHAR(50) | NO | Source adapter name |
| source_job_id | VARCHAR(255) | YES | ID from source system |
| title | VARCHAR(500) | NO | Job title |
| normalized_title | VARCHAR(500) | YES | Standardized title |
| company | VARCHAR(255) | NO | Company name |
| normalized_company | VARCHAR(255) | YES | Standardized company |
| location | VARCHAR(255) | YES | Location string |
| remote_type | VARCHAR(20) | NO | remote/hybrid/onsite/unknown |
| salary_min | FLOAT | YES | Minimum salary |
| salary_max | FLOAT | YES | Maximum salary |
| currency | VARCHAR(3) | YES | ISO currency code |
| employment_type | VARCHAR(20) | NO | full_time/part_time/contract/etc |
| posted_at | DATETIME | YES | Posting date |
| discovered_at | DATETIME | NO | Discovery timestamp |
| job_url | VARCHAR(2048) | NO | Job posting URL |
| description | TEXT | YES | Full description |
| seniority | VARCHAR(50) | YES | Seniority level |
| required_years_experience | FLOAT | YES | Years required |
| fingerprint | VARCHAR(32) | NO | Deduplication hash |
| metadata | TEXT | YES | JSON additional data |
| schema_version | VARCHAR(10) | NO | Schema version |
| created_at | DATETIME | NO | Record creation |
| updated_at | DATETIME | NO | Last update |

### Table: job_source_occurrences

| Column | Type | Nullable |
|--------|------|----------|
| id | VARCHAR(36) | NO |
| job_id | VARCHAR(36) | NO |
| source | VARCHAR(50) | NO |
| source_job_id | VARCHAR(255) | YES |
| source_url | VARCHAR(2048) | NO |
| discovered_at | DATETIME | NO |

## Pydantic Model Contracts

### Job

Required fields:
- `source: str`
- `title: str`
- `company: str`
- `job_url: str`

Optional fields must remain optional.
Default values must remain stable.

### CandidateSearchProfile

All fields optional with defaults.
Adding new optional fields is allowed.
Removing or renaming fields requires migration.

## Source Adapter Contract

```python
class JobSourceAdapter(ABC):
    @property
    @abstractmethod
    def source_name(self) -> str: ...

    @abstractmethod
    async def search(
        self,
        search_profile: CandidateSearchProfile,
    ) -> SourceResult[RawJob]: ...

    @abstractmethod
    async def get_job(
        self,
        external_job_id: str,
    ) -> RawJob | None: ...
```

## Repository Contract

```python
class JobRepository:
    def save(self, job: Job) -> Job: ...
    def get_by_id(self, job_id: UUID) -> Job | None: ...
    def get_by_fingerprint(self, fingerprint: str) -> Job | None: ...
    def get_by_source_id(self, source: str, source_job_id: str) -> Job | None: ...
    def list_all(self, limit: int = 100, offset: int = 0) -> list[Job]: ...
    def count(self) -> int: ...
    def exists_by_fingerprint(self, fingerprint: str) -> bool: ...
```

## CLI Commands Contract

| Command | Description |
|---------|-------------|
| `info` | Display configuration |
| `init-db` | Initialize database |
| `test-db` | Test database connection |
| `jobs` | List discovered jobs |
| `discover` | Run job discovery |

## Change Protocol

To modify any contract:
1. Document the justification
2. Create a migration strategy
3. Implement compatibility layer
4. Update all tests
5. Update this document

