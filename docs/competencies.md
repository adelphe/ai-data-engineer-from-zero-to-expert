# Competency Matrix

The course develops ~25 competencies across four proficiency levels.

## Proficiency Levels

| Level | Description |
|-------|-------------|
| **Aware** | Recognize and explain the concept |
| **Apply** | Use it in guided scenarios |
| **Analyze** | Debug issues, evaluate trade-offs |
| **Design** | Architect solutions, make decisions |

## Competency Map

| ID | Competency | Aware | Apply | Analyze | Design |
|----|------------|-------|-------|---------|--------|
| C01 | Data ingestion & incremental loading | 1.2 | 1.2, 2.2 | 3.2, 3.5 | 4.1 |
| C02 | Data cleaning & transformation | 1.3 | 1.3, 2.3 | 3.3 | — |
| C03 | Data quality & validation | 1.4 | 1.4, G1 | 3.3, G3 | 4.8 |
| C04 | Data versioning & reproducibility | 1.5 | 1.5, G1 | 3.4 | — |
| C05 | Schema management & contracts | 1.1, 1.4 | 1.4, 1.5 | 3.3 | 4.8 |
| C06 | Training data preparation | 1.1, 2.1 | 2.1, G1 | 3.1 | — |
| C07 | Document parsing & processing | 2.3 | 2.3, 2.4 | 3.3 | — |
| C08 | Chunking strategies | 2.4 | 2.4, G2 | 3.1 | 4.7 |
| C09 | Embedding & vectorization | 0.5, 2.5 | 2.5, 2.6 | 3.3, 4.2 | 4.2 |
| C10 | Vector indexing & retrieval | 2.6 | 2.6, G2 | 4.2 | 4.2 |
| C11 | Hybrid search & ranking | 2.6 | 2.6, 2.7 | 3.1 | 4.7 |
| C12 | RAG implementation | 2.7 | 2.7, G2 | 3.1, G3 | 4.7 |
| C13 | Retrieval evaluation | 3.1 | 3.1, G3 | 4.5 | 4.6 |
| C14 | Pipeline orchestration | 3.2 | 3.2, G3 | 3.5 | 4.8 |
| C15 | Drift detection | 3.3 | 3.3, G3 | G3 | 4.8 |
| C16 | Lineage & provenance | 1.5, 3.4 | 3.4 | G3, 4.3 | 4.9 |
| C17 | Observability & monitoring | 3.5 | 3.5, G3 | 4.10 | 4.8 |
| C18 | Streaming & real-time updates | 3.6 | 3.6 | — | 4.8 |
| C19 | Text-to-SQL & semantic layers | 3.7 | 3.7 | 3.8 | Track C |
| C20 | Context layer for agents | 3.8 | 3.8, Track E | 4.9 | Track E |
| C21 | Access control & privacy | 2.2, 4.3 | 4.3 | 4.3 | 4.9 |
| C22 | Data security & poisoning defense | 4.4 | 4.4 | 4.4 | Track E |
| C23 | Advanced evaluation & calibration | 4.5 | 4.5, 4.6 | 4.6 | — |
| C24 | Agent safety & HITL | 4.9 | 4.9 | 4.10 | Track E |
| C25 | System design & architecture | 4.8 | 4.8 | G4 | G4 |

## Foundation Coverage

Each competency connects to one or more of the seven agent-ready foundations:

| Foundation | Competencies |
|------------|--------------|
| F1 Freshness | C01, C09, C10, C11, C12, C18 |
| F2 Data Quality | C02, C03, C05, C06, C07, C08, C15 |
| F3 Semantic Clarity | C05, C06, C12, C19, C20 |
| F4 Access Control | C21, C22, C24 |
| F5 Lineage | C01, C04, C14, C16 |
| F6 Human-in-the-Loop | C12, C20, C24 |
| F7 Observability | C13, C15, C17, C20, C23 |
