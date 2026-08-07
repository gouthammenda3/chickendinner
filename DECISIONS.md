# Architecture Decision Records

## ADR-001: Deterministic Operations Before LLM

**Status**: Accepted

**Context**: 
The system processes many jobs but only a few will be relevant enough for expensive LLM analysis.

**Decision**: 
Use deterministic filtering and ranking before any LLM operations.

**Pipeline**:
1. Hard filters (location, salary, keywords) - deterministic
2. Basic scoring (title match, keyword overlap) - deterministic
3. Semantic similarity (embeddings) - cheap ML
4. LLM evaluation - only for top candidates

**Consequences**:
- Reduced LLM costs
- Lower latency for irrelevant jobs
- Fewer hallucination opportunities
- Easier debugging of filtering logic

---

## ADR-002: Evidence-Based Resume Generation

**Status**: Accepted

**Context**:
AI systems can fabricate impressive but false claims. The system must present the candidate's REAL experience truthfully.

**Decision**:
Every generated resume bullet must reference valid evidence IDs from the candidate knowledge base.

**Implementation**:
```python
class ResumeBullet:
    text: str
    source_evidence_ids: list[str]  # Required, non-empty
    target_requirements: list[str]
    metric_source_ids: list[str]    # If metrics used
```

**Validation Rules**:
- Bullets without evidence IDs are rejected
- Metrics require explicit source evidence
- Judge agent flags unsupported claims

**Consequences**:
- Audit trail for every claim
- No fabricated metrics
- Recruiters can trust the resume
- Candidate can verify accuracy

---

## ADR-003: Source Failure Isolation

**Status**: Accepted

**Context**:
Multiple job sources are queried. One failing source should not block others.

**Decision**:
Each source adapter returns `SourceResult` with partial results and structured errors.

**Implementation**:
```python
@dataclass
class SourceResult:
    source_name: str
    jobs: list[RawJob]
    errors: list[SourceError]
    
    @property
    def partial_success(self) -> bool:
        return len(self.jobs) > 0 and len(self.errors) > 0
```

**Consequences**:
- Discovery completes even with source failures
- Errors are recorded and auditable
- User sees which sources failed
- Retry logic can target failed sources

---

## ADR-004: Fingerprint-Based Deduplication

**Status**: Accepted

**Context**:
Jobs appear on multiple boards (company site, Greenhouse, LinkedIn). Need stable deduplication.

**Decision**:
Generate deterministic fingerprint from normalized job attributes.

**Algorithm**:
```python
fingerprint = SHA256(
    normalized_company.lower() +
    normalized_title.lower() +
    normalized_location.lower() +
    canonical_url
)[:32]
```

**Deduplication Levels**:
1. Exact source_job_id match
2. Canonical URL match
3. Fingerprint match
4. Description similarity (future)

**Consequences**:
- Same job from different sources creates one canonical record
- Source occurrences tracked for provenance
- Re-running discovery is idempotent

---

## ADR-005: Immutable Agent Outputs

**Status**: Accepted

**Context**:
Debugging agent behavior requires understanding what each iteration produced.

**Decision**:
Store agent outputs as immutable versioned records.

**Implementation**:
```python
class JobApplicationState:
    resume_versions: list[ResumeVersion]  # Not overwritten
    judge_results: list[JudgeResult]      # Not overwritten
    current_resume: ResumeVersion         # Points to latest
```

**Consequences**:
- Complete audit trail
- Easy debugging of revision loops
- Can compare versions
- Supports rollback

---

## ADR-006: Typed Structured LLM Outputs

**Status**: Accepted

**Context**:
LLM outputs control workflow routing. Free-text parsing is fragile.

**Decision**:
All machine-consumed LLM outputs use provider-supported structured outputs with Pydantic validation.

**Implementation**:
- Use OpenAI's `response_format` with JSON schema
- Validate with Pydantic before use
- Retry once on validation failure
- Record AgentExecutionError if still invalid

**Consequences**:
- Routing decisions based on typed fields
- No regex parsing of markdown
- Validation catches malformed outputs
- Schema changes are explicit

---

## ADR-007: Alembic From Day One

**Status**: Accepted

**Context**:
Database schema will evolve. Manual SQL changes are error-prone.

**Decision**:
Use Alembic migrations from the start. Never instruct users to delete the database.

**Implementation**:
- All schema changes through migrations
- Prefer additive changes
- Maintain backward compatibility
- Migration command: `alembic upgrade head`

**Consequences**:
- Clean upgrade path
- Schema history tracked
- Rollback capability
- No data loss on schema changes

