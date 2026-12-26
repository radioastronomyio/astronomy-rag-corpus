---
title: Existing source code
date: 2026-12-26
status: Pilot available for review
tags:
  - domain: corpus
  - type: reference
---

# Source code

Use [spec01](spec01/README.md) for the local evidence finder and [pilot tests](../tests/spec01/README.md) for offline regressions. The packages below and their dated assessments belong to the earlier prototype.

| Path | Existing responsibility | Restart assessment |
|---|---|---|
| [acquisition](acquisition/README.md) | arXiv downloads, PDF validation, archive extraction | Candidate for reuse after focused verification |
| [extraction](extraction/README.md) | LaTeX/PDF extraction and structured models | Existing LaTeX cleaning deletes tables; output lacks the new evidence-location contract |
| [storage](storage/README.md) | PostgreSQL connections, chunking, embeddings, ingestion, hybrid search | Known defects; not a prerequisite for the files/DuckDB pilot |
| `logging_config.py` | Shared logging | Existing utility |
| `__init__.py` | Package initialization | Existing utility |

Do not infer a working pipeline from the presence of these modules. The shared ML01a environment cannot currently collect the old tests because project dependencies are missing. Model and database checks need separate, explicit inputs; broad exception-to-skip handlers do not establish successful retrieval.

See [Pilot review](../docs/spec01-pilot-review.md), [the reassessment](../docs/reassessment-2026-11-07.md), and [agent guidance](../AGENTS.md).
