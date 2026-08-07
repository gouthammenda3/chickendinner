# Architecture

## System Overview

The Job Application Assistant is a multi-agent system designed to automate and optimize job searching and resume tailoring.

## Architectural Boundaries

The system maintains strict separation between these domains:

| Domain | Responsibility |
|--------|---------------|
| **Job Acquisition** | Discovering and collecting jobs from sources |
| **Job Intelligence** | Analyzing job descriptions |
| **Candidate Intelligence** | Managing candidate profile and history |
| **Resume Generation** | Creating tailored resumes |
| **Quality Control** | Evaluating resume quality |
| **Application Management** | Tracking application status |
| **LLM Infrastructure** | Abstracting LLM provider interactions |
| **Persistence** | Database operations |
| **Web/API Layer** | External interfaces |

## Data Flow

```
USER SEARCH PROFILE
        │
        ▼
JOB SOURCE ADAPTERS ──► Multiple sources queried in parallel
        │
        ▼
NORMALIZATION ──► RawJob → Job
        │
        ▼
DEDUPLICATION ──► Fingerprint-based
        │
        ▼
HARD FILTERS ──► Deterministic rules
        │
        ▼
RANKING ──► Staged: deterministic → semantic → LLM
        │
        ▼
JD INTELLIGENCE ──► LLM analysis of requirements
        │
        ▼
CANDIDATE MATCH ──► Evidence-based matching
        │
        ▼
RESUME GENERATION ──► Strategy → Writing → Judge loop
        │
        ▼
APPLICATION PACKAGE
```

## Key Design Decisions

### 1. Deterministic vs LLM Operations

LLMs are used ONLY where semantic reasoning adds value:
- JD analysis
- Candidate matching
- Resume writing
- Resume evaluation

Deterministic operations:
- Deduplication
- Filtering
- Basic scoring
- Database operations

### 2. Source Adapter Pattern

All job sources implement `JobSourceAdapter`:
- Unified interface for search and retrieval
- Source-specific failures isolated
- Partial results supported

### 3. Idempotency

Discovery is idempotent:
- Jobs deduplicated by fingerprint
- Re-running produces same results
- Source occurrences tracked separately

### 4. Evidence-Based Generation

All resume content must be traceable:
- Every bullet links to evidence IDs
- No fabrication of metrics or claims
- Audit trail maintained

## Module Structure

```
app/
├── agents/          # LLM-powered agents (Phase 4+)
├── config/          # Settings and configuration
├── db/              # Database models and session
├── graph/           # LangGraph workflow (Phase 8+)
├── llm/             # LLM client abstraction (Phase 4+)
├── models/          # Domain models (Pydantic)
├── repositories/    # Data access layer
├── services/        # Business logic
└── sources/         # Job source adapters
```

## Database Design

Current tables (Phase 0):
- `jobs` - Normalized job postings
- `job_source_occurrences` - Provenance tracking
- `job_discovery_runs` - Discovery audit log

Future tables:
- `candidate_profiles`
- `candidate_experiences`
- `jd_analyses`
- `candidate_matches`
- `resume_versions`
- `judge_results`
- `applications`

## Error Handling

Typed errors for different failure modes:
- `SourceUnavailableError` - Source unreachable
- `JobNormalizationError` - Invalid job data
- `SchemaValidationError` - Invalid structured output
- `LLMExecutionError` - LLM call failure

## Configuration Hierarchy

1. Environment variables (secrets, infrastructure)
2. Configuration files (business preferences)
3. Code defaults (sensible fallbacks)

No candidate preferences hard-coded in business logic.

