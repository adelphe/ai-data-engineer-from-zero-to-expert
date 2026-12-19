# PLAN.md — AI Data Engineer: From Zero to Expert

Build plan approved for implementation. This document is the source of truth for APIs, module structure, and design decisions.

---

## 1. Module List

### Summary
| Level | Modules | Gates | Hours |
|-------|---------|-------|-------|
| L0 Onboarding | 0.1–0.6 | G0 | 22–28 |
| L1 Beginner | 1.1–1.5 | G1 | 25–30 |
| L2 Intermediate | 2.1–2.7 | G2 (DocChat v1) | 40–50 |
| L3 Advanced | 3.1–3.8 | G3 (DocChat v2) | 50–60 |
| L4 Expert | 4.1–4.10 | G4 (Capstone) | 50–65 |
| Appendix | A1 | — | 8–12 |
| **Total** | **36 + 1** | **5** | **195–245** |

### Full Module Table

| ID | Title | Level | Hours | Dependencies |
|----|-------|-------|-------|--------------|
| 0.1 | Your workstation | L0 | 3–4 | — |
| 0.2 | Python for data engineering | L0 | 4–5 | 0.1 |
| 0.3 | Tabular data with Polars & DuckDB | L0 | 4–5 | 0.2 |
| 0.4 | Statistics you actually need | L0 | 3–4 | 0.3 |
| 0.5 | How AI uses data | L0 | 4–5 | 0.3 |
| 0.6 | Working with AI coding assistants | L0 | 3–4 | 0.2 |
| G0 | Data Detective | L0 | 2–3 | 0.1–0.6 |
| 1.1 | Data management for AI | L1 | 4–5 | G0 |
| 1.2 | Ingestion | L1 | 5–6 | 1.1 |
| 1.3 | Cleaning & transformation | L1 | 5–6 | 1.2 |
| 1.4 | Data quality & contracts | L1 | 5–6 | 1.3 |
| 1.5 | Versioning, reproducibility & lakehouse | L1 | 5–6 | 1.4 |
| G1 | Clean Training Set | L1 | 3–4 | 1.1–1.5 |
| 2.1 | Features & training data | L2 | 5–6 | G1 |
| 2.2 | Connectors & sync | L2 | 6–8 | 2.1 |
| 2.3 | Document processing | L2 | 5–6 | 2.2 |
| 2.4 | Chunking strategies | L2 | 4–5 | 2.3 |
| 2.5 | Embeddings | L2 | 5–6 | 2.4 |
| 2.6 | Indexing & retrieval | L2 | 6–8 | 2.5 |
| 2.7 | Context & multi-turn RAG | L2 | 6–8 | 2.6 |
| G2 | DocChat v1 | L2 | 4–6 | 2.1–2.7 |
| 3.1 | Retrieval & RAG evaluation | L3 | 6–8 | G2 |
| 3.2 | Orchestration | L3 | 6–8 | 3.1 |
| 3.3 | Drift & silent failures | L3 | 6–8 | 3.2 |
| 3.4 | Lineage & freshness | L3 | 5–6 | 3.3 |
| 3.5 | Observability, cost & reliability | L3 | 6–8 | 3.4 |
| 3.6 | Streaming & CDC | L3 | 6–8 | 3.5 |
| 3.7 | Text-to-SQL & semantic layers | L3 | 6–8 | 3.6 |
| 3.8 | The context layer: serving data to agents | L3 | 6–8 | 3.7 |
| G3 | Silent Drift Incident + DocChat v2 | L3 | 6–8 | 3.1–3.8 |
| 4.1 | Scaling data processing | L4 | 5–6 | G3 |
| 4.2 | Vector search at scale | L4 | 5–6 | 4.1 |
| 4.3 | Access control, privacy, deletion & regulation | L4 | 6–8 | 4.2 |
| 4.4 | Data security for AI | L4 | 5–6 | 4.3 |
| 4.5 | Advanced evaluation | L4 | 5–6 | 4.4 |
| 4.6 | Online evaluation & data flywheel | L4 | 5–6 | 4.5 |
| 4.7 | Beyond text retrieval | L4 | 5–6 | 4.6 |
| 4.8 | System design & leadership | L4 | 5–6 | 4.7 |
| 4.9 | Agent action safety: permissions, HITL & audit | L4 | 6–8 | 4.8 |
| 4.10 | Agent observability & behavior evaluation | L4 | 5–6 | 4.9 |
| G4 | Capstone (5 tracks) | L4 | 10–15 | 4.1–4.10 |
| A1 | Deploying to the cloud | Appendix | 8–12 | G3 |

### Dependency Graph

```mermaid
flowchart TD
    subgraph L0["L0: Onboarding"]
        M01[0.1 Workstation]
        M02[0.2 Python]
        M03[0.3 Polars & DuckDB]
        M04[0.4 Statistics]
        M05[0.5 AI & Data]
        M06[0.6 AI Assistants]
        M01 --> M02 --> M03
        M03 --> M04
        M03 --> M05
        M02 --> M06
    end

    subgraph G0_gate["Gate"]
        G0[G0: Data Detective]
    end
    M04 & M05 & M06 --> G0

    subgraph L1["L1: Beginner"]
        M11[1.1 Data Management]
        M12[1.2 Ingestion]
        M13[1.3 Cleaning]
        M14[1.4 Quality & Contracts]
        M15[1.5 Versioning & Lakehouse]
        M11 --> M12 --> M13 --> M14 --> M15
    end
    G0 --> M11

    subgraph G1_gate["Gate"]
        G1[G1: Clean Training Set]
    end
    M15 --> G1

    subgraph L2["L2: Intermediate"]
        M21[2.1 Features & Training Data]
        M22[2.2 Connectors & Sync]
        M23[2.3 Document Processing]
        M24[2.4 Chunking]
        M25[2.5 Embeddings]
        M26[2.6 Indexing & Retrieval]
        M27[2.7 Multi-turn RAG]
        M21 --> M22 --> M23 --> M24 --> M25 --> M26 --> M27
    end
    G1 --> M21

    subgraph G2_gate["Gate"]
        G2[G2: DocChat v1]
    end
    M27 --> G2

    subgraph L3["L3: Advanced"]
        M31[3.1 Evaluation]
        M32[3.2 Orchestration]
        M33[3.3 Drift Detection]
        M34[3.4 Lineage & Freshness]
        M35[3.5 Observability]
        M36[3.6 Streaming & CDC]
        M37[3.7 Text-to-SQL]
        M38[3.8 Context Layer]
        M31 --> M32 --> M33 --> M34 --> M35 --> M36 --> M37 --> M38
    end
    G2 --> M31

    subgraph G3_gate["Gate"]
        G3[G3: Drift Incident + DocChat v2]
    end
    M38 --> G3

    subgraph L4["L4: Expert"]
        M41[4.1 Scaling]
        M42[4.2 Vector Scale]
        M43[4.3 Privacy & Regulation]
        M44[4.4 Data Security]
        M45[4.5 Advanced Eval]
        M46[4.6 Online Eval]
        M47[4.7 Beyond Text]
        M48[4.8 System Design]
        M49[4.9 Agent Safety]
        M410[4.10 Agent Observability]
        M41 --> M42 --> M43 --> M44 --> M45 --> M46 --> M47 --> M48 --> M49 --> M410
    end
    G3 --> M41

    subgraph G4_gate["Gate"]
        G4[G4: Capstone]
    end
    M410 --> G4

    subgraph Capstone["Capstone Tracks"]
        CA[A: Support Copilot]
        CB[B: DocChat v3]
        CC[C: Talk to Data]
        CD[D: Compliance]
        CE[E: Agent Ops]
    end
    G4 --> CA & CB & CC & CD & CE

    subgraph Appendix["Optional"]
        A1[A1: Cloud Deploy]
    end
    G3 -.-> A1
```

---

## 2. The `aide/` Package API

The `aide/` package is the shared toolkit that learners grow module by module. Each subpackage is introduced in a specific module and extended later.

### Subpackages

| Subpackage | Purpose | Introduced | Extended |
|------------|---------|------------|----------|
| `aide.io` | File I/O, encoding handling, format detection | 0.2 | 1.2, 2.3 |
| `aide.data` | DataFrames, schemas, manifests, splits | 0.3, 1.1 | 2.1 |
| `aide.stats` | Statistical utilities, drift metrics | 0.4 | 3.3 |
| `aide.embed` | Embedders (hashing, sentence-transformer) | 0.5 | 2.5 |
| `aide.ingest` | Ingestion, connectors, sync | 1.2 | 2.2 |
| `aide.clean` | Cleaning, dedup, PII | 1.3 | 2.3 |
| `aide.quality` | Validators, contracts, gates | 1.4 | 3.3 |
| `aide.version` | Content-addressed storage, DVC wrapper | 1.5 | — |
| `aide.lakehouse` | Iceberg table helpers | 1.5 | 4.1 |
| `aide.features` | Feature engineering, point-in-time joins | 2.1 | — |
| `aide.connectors` | Source connectors (wiki, chat, drive, email, tickets) | 2.2 | — |
| `aide.parse` | Document parsing (HTML, PDF, MD, DOCX) | 2.3 | — |
| `aide.chunk` | Chunking strategies | 2.4 | — |
| `aide.index` | Vector indexes, BM25, hybrid retrieval | 2.6 | 4.2 |
| `aide.rag` | RAG service, context assembly, citations | 2.7 | 3.8 |
| `aide.eval` | Evaluation harness, metrics, judges | 3.1 | 4.5, 4.6 |
| `aide.orchestrate` | DAG runner, orchestrator adapters | 3.2 | — |
| `aide.drift` | Drift detection (PSI, KS, embedding drift) | 3.3 | — |
| `aide.lineage` | OpenLineage emitter, graph queries | 3.4 | — |
| `aide.observe` | Telemetry, metrics, cost tracking | 3.5 | 4.10 |
| `aide.stream` | CDC, event processing | 3.6 | — |
| `aide.semantic` | Semantic layer, text-to-SQL | 3.7 | — |
| `aide.context` | Context layer, MCP server, tool serving | 3.8 | 4.9 |
| `aide.scale` | Partitioning, parallelism, Ray helpers | 4.1 | — |
| `aide.access` | ACL, tenant isolation, deletion propagation | 4.3 | 4.9 |
| `aide.security` | Poisoning detection, source trust | 4.4 | — |
| `aide.agent` | Action catalog, HITL, approval queues, audit | 4.9 | 4.10 |
| `aide.grade` | Grader CLI, hints, checkpoints | 0.1 | — |
| `aide.score` | Agent-ready scorer | 1.5 | all gates |

### Key Classes and Functions

```python
# aide/io/reader.py (0.2)
class RobustReader:
    def __init__(self, encoding_fallbacks: list[str] = None): ...
    def read_lines(self, path: Path) -> Iterator[tuple[int, str, list[str]]]: ...

    # yields (line_num, content, warnings)


# aide/data/manifest.py (1.1)
@dataclass
class DatasetManifest:
    name: str
    version: str
    created_at: datetime
    source_hash: str
    schema: dict
    splits: dict[str, SplitInfo]
    card: DatasetCard


class LeakageFreeSplitter:
    def split(
        self, df: pl.DataFrame, group_col: str, time_col: str, ratios: tuple[float, float, float]
    ) -> dict[str, pl.DataFrame]: ...


# aide/ingest/base.py (1.2)
class IncrementalIngester(Protocol):
    def ingest(self, source: Source, checkpoint: Checkpoint | None) -> IngestResult: ...
    def resume(self, checkpoint: Checkpoint) -> IngestResult: ...


@dataclass
class IngestResult:
    records: int
    checkpoint: Checkpoint
    ingested_at: datetime


# aide/quality/gate.py (1.4)
class QualityGate:
    def __init__(self, checks: list[Check], fail_action: FailAction = FailAction.BLOCK): ...
    def run(self, df: pl.DataFrame) -> GateResult: ...

    # GateResult: passed, failed_checks, quarantined_rows


class FreshnessCheck(Check):
    def __init__(self, max_age: timedelta, timestamp_col: str): ...


class VolumeCheck(Check):
    def __init__(self, min_rows: int, max_drop_pct: float): ...


class SchemaCheck(Check):
    def __init__(self, expected_schema: pa.Schema): ...


class BusinessRuleCheck(Check):
    def __init__(self, name: str, expr: pl.Expr): ...


# aide/version/cas.py (1.5)
class ContentAddressedStore:
    def snapshot(self, path: Path) -> str: ...  # returns content hash
    def checkout(self, hash: str, dest: Path) -> None: ...
    def diff(self, hash1: str, hash2: str) -> list[Change]: ...


# aide/embed/base.py (0.5, 2.5)
class Embedder(Protocol):
    def embed(self, texts: list[str]) -> np.ndarray: ...
    @property
    def dimension(self) -> int: ...
    @property
    def model_id(self) -> str: ...


class HashingEmbedder(Embedder):
    """Deterministic embedder for testing. No model needed."""

    def __init__(self, dimension: int = 384, seed: int = 42): ...


class SentenceTransformerEmbedder(Embedder):
    """Real embedder using sentence-transformers."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"): ...


class CachingEmbedder(Embedder):
    """Wraps any embedder with a cache; re-embeds only changed content."""

    def __init__(self, embedder: Embedder, cache_path: Path): ...


# aide/index/hybrid.py (2.6)
class HybridRetriever:
    def __init__(self, vector_index: VectorIndex, bm25_index: BM25Index, alpha: float = 0.5): ...
    def search(
        self, query: str, k: int = 10, filters: dict | None = None
    ) -> list[SearchResult]: ...
    def upsert(self, chunks: list[Chunk]) -> None: ...
    def delete(self, chunk_ids: list[str]) -> None: ...


class VectorIndex(Protocol):
    def add(self, embeddings: np.ndarray, ids: list[str], metadata: list[dict]): ...
    def search(
        self, query_embedding: np.ndarray, k: int, filters: dict | None
    ) -> list[tuple[str, float]]: ...


# aide/rag/service.py (2.7)
class RAGService:
    def __init__(self, retriever: HybridRetriever, llm: LLM, reranker: Reranker | None = None): ...
    def answer(
        self, query: str, conversation: list[Turn] | None = None, max_tokens: int = 2000
    ) -> RAGResponse: ...


@dataclass
class RAGResponse:
    answer: str
    citations: list[Citation]
    chunks_used: list[str]
    freshness: datetime
    not_found: bool


@dataclass
class Citation:
    chunk_id: str
    source_doc: str
    text_snippet: str
    start_char: int
    end_char: int


# aide/eval/harness.py (3.1)
class EvalHarness:
    def __init__(self, golden_set: GoldenSet, metrics: list[Metric]): ...
    def run(self, retriever: HybridRetriever) -> EvalReport: ...


class Metric(Protocol):
    name: str

    def compute(self, predictions: list, references: list) -> float: ...


# Included metrics: RecallAtK, MRR, NDCG, Groundedness, Faithfulness


# aide/drift/detector.py (3.3)
class DriftDetector:
    def __init__(self, baseline: DriftBaseline): ...
    def detect(self, current: pl.DataFrame) -> list[DriftAlert]: ...


def psi(expected: np.ndarray, actual: np.ndarray, bins: int = 10) -> float: ...
def ks_statistic(a: np.ndarray, b: np.ndarray) -> float: ...
def embedding_drift(baseline_centroid: np.ndarray, current_embeddings: np.ndarray) -> float: ...


# aide/lineage/emitter.py (3.4)
class LineageEmitter:
    def emit_run_start(self, job: str, inputs: list[Dataset]) -> str: ...  # returns run_id
    def emit_run_end(self, run_id: str, outputs: list[Dataset]) -> None: ...
    def query_upstream(self, dataset: str) -> list[Dataset]: ...
    def query_downstream(self, dataset: str) -> list[Dataset]: ...


# aide/context/server.py (3.8)
class ContextLayerServer:
    """MCP server exposing governed data tools to agents."""

    def __init__(self, catalog: Catalog, semantic_layer: SemanticLayer): ...
    def get_metric(self, name: str, filters: dict, as_of: datetime | None) -> MetricResponse: ...
    def get_entity(self, entity: str, id: str) -> EntityResponse: ...
    def search_docs(self, query: str, k: int) -> list[DocResult]: ...


@dataclass
class MetricResponse:
    value: float
    definition: str
    source: str
    as_of: datetime
    freshness_ok: bool
    quality_status: QualityStatus
    lineage_id: str


# aide/agent/safety.py (4.9)
@dataclass
class Action:
    name: str
    risk_tier: Literal["low", "medium", "high", "critical"]
    reversible: bool
    mode: Literal["automate", "recommend", "approve", "never"]
    required_freshness: timedelta | None
    required_permissions: list[str]


class ActionCatalog:
    def register(self, action: Action) -> None: ...
    def can_execute(self, action_name: str, context: ActionContext) -> ActionDecision: ...


class ApprovalQueue:
    def submit(self, action: str, payload: dict, timeout: timedelta) -> str: ...  # ticket_id
    def approve(self, ticket_id: str, approver: str) -> None: ...
    def reject(self, ticket_id: str, approver: str, reason: str) -> None: ...


class AuditLog:
    def log(self, event: AuditEvent) -> None: ...
    def query(self, filters: AuditFilters) -> list[AuditEvent]: ...


# aide/score/scorer.py (1.5, all gates)
class AgentReadyScorer:
    def score(self, pipeline_dir: Path) -> Scorecard: ...


@dataclass
class Scorecard:
    scores: dict[str, int]  # F1-F7 -> 0-3
    evidence: dict[str, list[str]]
    missing: dict[str, list[str]]
    overall: Literal["not_ready", "basic", "ready", "production"]


# aide/grade/cli.py (0.1)
# Typer CLI: aide-grade
# Commands: test, hint, checkpoint, progress, placement
```

---

## 3. Northpeak Generator Design

### Entities

| Entity | Key Fields | Used In |
|--------|------------|---------|
| Product | id, name, category, brand, price, cost, weight | 0.x, 1.x, 3.7 |
| Store | id, name, region (EU/UK/US), type | 0.3, 3.7 |
| Customer | id, name, email, region, created_at, tier | 0.3, 2.1, 4.3 |
| Order | id, customer_id, store_id, items, total, status, timestamps | 0.3, 1.x, 3.7 |
| OrderItem | order_id, product_id, qty, unit_price, discount | 0.3, 1.4 |
| Return | id, order_id, reason, status, refund_amount | 0.3, 4.9 |
| Shipment | id, order_id, carrier, status, timestamps | 0.3, 4.9 |
| Supplier | id, name, country, lead_time | 0.2, 1.2 |
| SupportTicket | id, customer_id, subject, body, labels, status, timestamps | 1.1, G1, 2.1 |
| ChatMessage | ticket_id, role, content, timestamp | 1.1, track A |
| Article | id, title, content, format, updated_at | 2.3, DocChat |
| WikiPage | id, title, content, author, permissions, updated_at | 2.2, track B |
| DriveFile | id, name, path, content, permissions, updated_at | 2.2, track B |
| Email | id, from, to, subject, body, timestamp | 2.2 |
| Policy | id, title, content, effective_date, version | track D, 4.3 |
| Metric | name, definition, formula, owner, authoritative_table | 3.7, 3.8 |
| PriceEvent | product_id, old_price, new_price, reason, timestamp | 4.9 |
| FraudSignal | order_id, score, signals, timestamp | 4.9 |
| ShipmentAlert | shipment_id, type, severity, timestamp | 4.9 |

### Generated Files

| File Pattern | Format | Scale Small | Scale Medium | Scale Large |
|--------------|--------|-------------|--------------|-------------|
| `products.parquet` | Parquet | 500 | 5,000 | 50,000 |
| `orders/*.parquet` | Parquet (partitioned by month) | 10K | 100K | 2M |
| `tickets/*.jsonl` | JSONL | 1K | 10K | 100K |
| `articles/*.{html,pdf,md,docx}` | Mixed | 100 | 500 | 5,000 |
| `wiki/**/*.md` | Markdown | 200 | 1,000 | 10,000 |
| `drive/**/*` | Mixed | 100 | 500 | 5,000 |
| `events/*.jsonl` | JSONL (CDC) | 5K | 50K | 500K |
| `semantic_layer.yaml` | YAML | 1 | 1 | 1 |
| `glossary_conflicts.yaml` | YAML | 1 | 1 | 1 |

### Incident Timeline (Built-in Defects)

| Week | Incident | Affects | Tests In |
|------|----------|---------|----------|
| 9 | Help-center template change → empty chunks | articles | 3.3, G3 |
| 12 | Embedding model swapped without re-index | embeddings | 3.3, 4.2 |
| 15 | Supplier feed duplicates | products | 1.3, 3.3 |
| 17 | "Net margin" definition change in finance | metrics | 3.7, 3.8 |
| 20 | Poisoned marketplace listing with injected instructions | articles | 4.4 |
| 22 | Permission change for HR drive | drive files | 4.3, 4.9 |

### Defect Catalogue

Injected defects documented in `datasets/DEFECTS.md`:

- **Data quality**: duplicates, near-duplicates, encoding errors (UTF-8/Latin-1 mix), schema drift, volume drops, business-rule violations (discount > 40%, delivery < order)
- **Content**: PII-like strings, stale docs, broken HTML, empty chunks
- **Security**: poisoned documents, indirect prompt injection, cross-tenant documents
- **Sync**: permission changes, source-side deletions, late-arriving events

### Scale Knobs

```python
# datasets/generators/config.py
@dataclass
class GeneratorConfig:
    scale: Literal["small", "medium", "large"] = "small"
    seed: int = 42
    start_date: date = date(2023, 1, 1)
    months: int = 18
    inject_defects: bool = True
    defect_rate: float = 0.02  # 2% of records have defects


SCALE_MULTIPLIERS = {
    "small": 1,
    "medium": 10,
    "large": 100,
}
```

### Determinism Strategy

1. All generators use `random.Random(seed)` and `np.random.default_rng(seed)`
2. Faker uses `Faker.seed_instance(seed)`
3. CI runs `make generate-check` which:
   - Generates with seed=42
   - Computes SHA-256 of all outputs
   - Compares against `datasets/checksums.sha256`
4. Any generator change must update checksums

---

## 4. Fake Source APIs (`fakes/`)

Local HTTP servers simulating external services. All run via `make fakes-up` on localhost ports 9001-9005.

### Endpoints

#### Wiki API (port 9001)

```
GET  /pages                    # list pages (paginated)
GET  /pages/{id}               # get page content
GET  /pages/{id}/history       # version history
GET  /pages/{id}/permissions   # ACL
POST /pages                    # create (for sync tests)
PUT  /pages/{id}               # update
DELETE /pages/{id}             # delete

Query params: ?cursor=X&limit=100&updated_since=ISO8601
```

#### Chat API (port 9002)

```
GET  /channels                 # list channels
GET  /channels/{id}/messages   # paginated messages
GET  /threads/{id}             # thread with replies

Query params: ?cursor=X&limit=100&after=ISO8601
```

#### Drive API (port 9003)

```
GET  /files                    # list files (recursive optional)
GET  /files/{id}               # metadata
GET  /files/{id}/content       # download
GET  /files/{id}/permissions   # ACL
GET  /changes                  # change log since cursor

Query params: ?cursor=X&limit=100&path_prefix=/folder
```

#### Email API (port 9004)

```
GET  /messages                 # list (paginated)
GET  /messages/{id}            # full message with attachments

Query params: ?cursor=X&limit=50&folder=inbox&after=ISO8601
```

#### Tickets API (port 9005)

```
GET  /tickets                  # list tickets
GET  /tickets/{id}             # ticket with messages
GET  /tickets/{id}/messages    # conversation history

Query params: ?cursor=X&limit=100&status=open&updated_since=ISO8601
```

### Pagination Model

All list endpoints use cursor-based pagination:
- Response includes `next_cursor` (null if last page)
- Cursors are opaque strings (base64-encoded position)
- Default limit: 100, max: 500

### Rate Limits

- 100 requests/minute per endpoint
- 429 response with `Retry-After` header
- Configurable via `FAKE_API_RATE_LIMIT` env var

### Auth Model

```
Authorization: Bearer <token>

Tokens:
- admin: full access
- user_{id}: access based on user's permissions
- service: read-only access to all public content
- expired_*: returns 401 (for error handling tests)
- invalid: returns 403
```

### Permission Model

```python
@dataclass
class Permission:
    principal: str  # user_id, group_id, or "public"
    level: Literal["read", "write", "admin"]
    inherited: bool  # from parent folder/space


# Permission changes are logged with timestamps
# Sync must track permission changes alongside content
```

### Simulated Failures

Configurable via query param `?chaos=true` or env `FAKE_API_CHAOS=1`:
- 5% chance of 500 error
- 2% chance of timeout (30s)
- 1% chance of malformed JSON

---

## 5. Competency Matrix

~25 competencies across 4 proficiency levels, mapped to modules and foundations.

### Proficiency Levels

| Level | Description |
|-------|-------------|
| Aware | Recognize and explain the concept |
| Apply | Use it in guided scenarios |
| Analyze | Debug issues, evaluate trade-offs |
| Design | Architect solutions, make decisions |

### Competencies

| ID | Competency | Aware | Apply | Analyze | Design | Foundations |
|----|------------|-------|-------|---------|--------|-------------|
| C01 | Data ingestion & incremental loading | 1.2 | 1.2, 2.2 | 3.2, 3.5 | 4.1 | F1, F5 |
| C02 | Data cleaning & transformation | 1.3 | 1.3, 2.3 | 3.3 | — | F2 |
| C03 | Data quality & validation | 1.4 | 1.4, G1 | 3.3, G3 | 4.8 | F2 |
| C04 | Data versioning & reproducibility | 1.5 | 1.5, G1 | 3.4 | — | F5 |
| C05 | Schema management & contracts | 1.1, 1.4 | 1.4, 1.5 | 3.3 | 4.8 | F2, F3 |
| C06 | Training data preparation | 1.1, 2.1 | 2.1, G1 | 3.1 | — | F2, F3 |
| C07 | Document parsing & processing | 2.3 | 2.3, 2.4 | 3.3 | — | F2 |
| C08 | Chunking strategies | 2.4 | 2.4, G2 | 3.1 | 4.7 | F2 |
| C09 | Embedding & vectorization | 0.5, 2.5 | 2.5, 2.6 | 3.3, 4.2 | 4.2 | F1 |
| C10 | Vector indexing & retrieval | 2.6 | 2.6, G2 | 4.2 | 4.2 | F1 |
| C11 | Hybrid search & ranking | 2.6 | 2.6, 2.7 | 3.1 | 4.7 | F1 |
| C12 | RAG implementation | 2.7 | 2.7, G2 | 3.1, G3 | 4.7 | F1, F3, F6 |
| C13 | Retrieval evaluation | 3.1 | 3.1, G3 | 4.5 | 4.6 | F7 |
| C14 | Pipeline orchestration | 3.2 | 3.2, G3 | 3.5 | 4.8 | F5 |
| C15 | Drift detection | 3.3 | 3.3, G3 | G3 | 4.8 | F2, F7 |
| C16 | Lineage & provenance | 1.5, 3.4 | 3.4 | G3, 4.3 | 4.9 | F5 |
| C17 | Observability & monitoring | 3.5 | 3.5, G3 | 4.10 | 4.8 | F7 |
| C18 | Streaming & real-time updates | 3.6 | 3.6 | — | 4.8 | F1 |
| C19 | Text-to-SQL & semantic layers | 3.7 | 3.7 | 3.8 | track C | F3 |
| C20 | Context layer for agents | 3.8 | 3.8, track E | 4.9 | track E | F3, F6, F7 |
| C21 | Access control & privacy | 2.2, 4.3 | 4.3 | 4.3 | 4.9 | F4 |
| C22 | Data security & poisoning defense | 4.4 | 4.4 | 4.4 | track E | F4 |
| C23 | Advanced evaluation & calibration | 4.5 | 4.5, 4.6 | 4.6 | — | F7 |
| C24 | Agent safety & HITL | 4.9 | 4.9 | 4.10 | track E | F4, F6 |
| C25 | System design & architecture | 4.8 | 4.8 | G4 | G4 | all |

### Foundation Mapping

| Foundation | Primary Competencies |
|------------|---------------------|
| F1 Freshness | C01, C09, C10, C11, C12, C18 |
| F2 Data Quality | C02, C03, C05, C06, C07, C08, C15 |
| F3 Semantic Clarity | C05, C06, C12, C19, C20 |
| F4 Access Control | C21, C22, C24 |
| F5 Lineage & Auditability | C01, C04, C14, C16 |
| F6 Human-in-the-Loop | C12, C20, C24 |
| F7 Agent Observability | C13, C15, C17, C20, C23 |

---

## 6. Grader Design

### `aide-grade` CLI

```bash
aide-grade test [MODULE]        # run tests, output grades/*.json
aide-grade hint M=<id> N=1|2|3  # show hint tier 1, 2, or 3
aide-grade checkpoint M=<id>    # install reference code for module
aide-grade progress             # generate PROGRESS_REPORT.md
aide-grade placement            # run placement test, recommend level
```

### Grading Flow

```mermaid
flowchart LR
    A[pytest modules/.../tests/] --> B[Collect results]
    B --> C[Map tests to points via LAB.md]
    C --> D[Calculate score]
    D --> E[Write grades/module_id.json]
    E --> F[Update PROGRESS_REPORT.md]
```

### Grade File Schema

```json
{
  "module": "1.4",
  "timestamp": "2024-01-15T10:30:00Z",
  "score": 85,
  "max_score": 100,
  "tests": {
    "test_gate_blocks_bad_batch": {"passed": true, "points": 20},
    "test_quarantine_reasons": {"passed": true, "points": 15},
    "test_freshness_check": {"passed": false, "points": 15, "error": "AssertionError..."}
  },
  "hints_used": [1],
  "checkpoint_used": false
}
```

### Hint System

Three-tier hints in `modules/.../hints/{1,2,3}.md`:
1. **Nudge**: Direction without solution ("Check the timestamp column...")
2. **Approach**: Strategy with pseudo-code ("Loop through batches, for each...")
3. **Near-solution**: Detailed pseudo-code, almost the answer

Hint usage tracked in grade files:
- L0–L1: No penalty
- L2: -2 points per hint tier used
- L3+: -5 points per hint tier used

### Checkpoint System

After at least one graded attempt (score > 0), learners can install reference code:

```bash
make checkpoint M=1.4
# Copies checkpoints/1.4/* to aide/
# Marks module as "completed with checkpoint" in progress
```

Checkpoint packages are per-module snapshots of the solution's `aide/` contributions.

### Progress Report

`PROGRESS_REPORT.md` structure:

```markdown
# Progress Report

Generated: 2024-01-15T10:30:00Z

## Summary
- Modules completed: 12/36
- Current level: L2
- Overall score: 847/1000

## Modules

| ID | Title | Score | Hints | Checkpoint | Date |
|----|-------|-------|-------|------------|------|
| 0.1 | Workstation | 100/100 | 0 | No | 2024-01-01 |
| ... |

## Competency Heat Map
[ASCII or link to rendered image]

## Agent-Ready Scorecard History
| Gate | F1 | F2 | F3 | F4 | F5 | F6 | F7 | Date |
|------|----|----|----|----|----|----|----|----|
| G1 | 1 | 1 | 0 | 0 | 1 | 0 | 0 | 2024-01-10 |

## Next Steps
- Complete module 2.3 to unlock 2.4
- Improve F3 (Semantic Clarity) score for G2
```

### `aide agent-ready score` Design

Inspects a pipeline directory and scores against the 7 foundations:

```bash
aide agent-ready score projects/docchat/v1/

Agent-Ready Scorecard for projects/docchat/v1/
==============================================

| Foundation | Score | Evidence | Missing |
|------------|-------|----------|---------|
| F1 Freshness | 2/3 | freshness_check.py, tests/test_freshness.py | No monitoring |
| F2 Data Quality | 1/3 | validators.py | No drift tests |
| F3 Semantic Clarity | 1/3 | glossary.yaml | No conflict handling |
| F4 Access Control | 0/3 | — | No ACL implementation |
| F5 Lineage | 2/3 | lineage_emitter.py, lineage_tests.py | No dashboard |
| F6 HITL | 1/3 | not_found_response.py | No approval flow |
| F7 Observability | 1/3 | metrics.py | No traces, no alerts |

Overall: BASIC (8/21)
Threshold for G2: F1-F5 >= 1 ✓
```

Scoring rules:
- **0**: Foundation not addressed
- **1**: Basic implementation exists
- **2**: Implementation + tests
- **3**: Implementation + tests + monitoring/docs

Evidence sources:
- File patterns (`*freshness*.py`, `*quality*.py`, etc.)
- Test coverage of foundation-related code
- Config files (`lineage.yaml`, `monitors.yaml`, etc.)
- Documentation (`docs/foundations/`)

---

## 7. ADR Candidates

Decisions requiring Architecture Decision Records in `docs/decisions/`:

| ADR | Topic | Options | Recommendation | Decide By |
|-----|-------|---------|----------------|-----------|
| ADR-001 | Orchestrator | Prefect vs Dagster | **Prefect** — simpler for beginners, good free tier, adequate for course scope | Before 3.2 |
| ADR-002 | UI framework | Streamlit vs Gradio vs plain HTML/JS | **Streamlit** — fastest to teach, sufficient for DocChat, good docs | Before G2 |
| ADR-003 | Cloud provider (appendix) | AWS vs GCP vs Azure | **GCP** — generous free tier, simpler IAM for learners, Cloud Run scale-to-zero | Before A1 |
| ADR-004 | Local LLM | Ollama + Mistral 7B vs Ollama + Llama 3.2 3B vs LM Studio | **Ollama + Llama 3.2 3B** — smaller RAM footprint (~8GB), good instruct quality | Before 2.7 |
| ADR-005 | Vector index library | FAISS vs hnswlib vs LanceDB | **LanceDB** — simpler API, built-in persistence, good for teaching; FAISS for scale lessons in 4.2 | Before 2.6 |
| ADR-006 | MCP SDK version | Official Python SDK version | **Latest stable** — pin in requirements, update quarterly | Before 3.8 |

### Recommendation Rationale

**ADR-001 Prefect over Dagster:**
- Prefect 2.x has a gentler learning curve
- Decorator-based flow definition aligns with "from scratch" DAG runner built in 3.2
- Free cloud tier for learner dashboards
- Both are good; Dagster's asset-centric model is more opinionated

**ADR-002 Streamlit:**
- Single Python file for simple UIs
- Built-in components for chat interfaces
- No frontend build step
- Gradio also valid; Streamlit has broader adoption

**ADR-003 GCP:**
- Cloud Run has true scale-to-zero (cost control for learners)
- AlloyDB/Cloud SQL with pgvector
- Simpler IAM than AWS for beginners
- All providers work; choice is about learner experience

**ADR-004 Llama 3.2 3B:**
- Runs on 8GB RAM machines (most learner laptops)
- Instruction-following quality sufficient for RAG demos
- Ollama simplifies model management
- Mistral 7B better quality but needs 16GB+ RAM

---

## 8. Risks and Open Questions

### Risks

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| Scope creep in L4 modules | High | Medium | Strict time-boxing per module; defer to "Going deeper" sections |
| Local LLM RAM requirements exclude some learners | Medium | Medium | Clear hardware requirements; MockLLM for all graded work; cloud LLM optional |
| Dependency churn (LangChain, etc.) | Medium | High | Pin versions; "In industry" boxes are optional; renovate with review |
| Generator determinism breaks on Python/library update | Medium | Low | Hash checks in CI; pin NumPy/Faker versions tightly |
| Hidden tests leak to learners | Low | Low | Encrypted folder or private repo; rotation on major versions |
| Course too long for self-paced learners | Medium | Medium | Clear level gates; placement test; "essential path" markers |

### Open Questions for You

1. **Instructor repo**: Prefer encrypted folder in main repo (simpler) or separate private repo (cleaner separation)?

2. **Cloud appendix provider**: I recommended GCP. Do you have a preference or existing cloud credits to offer learners?

3. **Local LLM baseline**: Llama 3.2 3B is my recommendation for 8GB RAM. Should we also document a "better quality" option (Mistral 7B, 16GB) as an alternative?

4. **Translation scope**: French is listed as optional. Should I include the i18n structure in the initial build, or defer entirely?

5. **Pilot cohort**: Do you have a pilot group lined up? This affects whether we build the instructor dashboard early.

6. **License confirmation**: MIT for code, CC BY 4.0 for text — correct?

7. **Community platform**: GitHub Discussions, or do you want Discord/Slack integration noted?

8. **Gate passing threshold**: 70/100 is specified. Should there be a distinction between "pass" (70) and "pass with distinction" (90)?

---

## Appendix: Build Order

Suggested implementation sequence:

1. **Phase 0**: Repo scaffolding, Makefile, CI, generators (P01-P03)
2. **Phase 1**: L0 modules + G0 (P04-P10)
3. **Phase 2**: L1 modules + G1 (P11-P16)
4. **Phase 3**: L2 modules + DocChat v1 + G2 (P17-P25)
5. **Phase 4**: L3 modules + DocChat v2 + G3 (P26-P35)
6. **Phase 5**: L4 modules + Capstone + G4 (P36-P48)
7. **Phase 6**: Career kit, instructor materials, polish (P49-P52)
8. **Phase 7**: Appendix A1, translations (optional)

Each phase ends with a tagged release and learner-template update.
