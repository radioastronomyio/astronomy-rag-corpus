---
title: Existing storage and retrieval prototype
date: 2026-11-07
status: Historical implementation under reassessment
tags:
  - domain: retrieval
  - type: reference
---

# Storage and retrieval

`db.py` and `schema.sql` target PostgreSQL/pgvector. `chunker.py`, `embedder.py`, `ingest.py`, and `retrieval.py` implement the original storage/search path.

The November assessment confirmed nontermination on a long single paragraph, invalid dense-search SQL, an index/operator mismatch, reversed lexical ranking, and lost contributions during rank fusion. Ingestion repeatability and embedding configuration remain unqualified. The existing corpus database was empty.

The selected files/DuckDB direction does not yet have an implementation here. [Spec01](../../docs/spec01-evidence-finder.md) proposes a small local keyword-search pilot; restoring this entire PostgreSQL/model stack is outside its scope.

[Source overview](../README.md) · [Agent guidance](../../AGENTS.md)
