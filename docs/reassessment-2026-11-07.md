---
title: Astronomy RAG reassessment for a small Spec01
date: 2026-11-07
status: Research note; design awaiting triad review
tags:
  - domain: retrieval
  - type: decision-record
---

# Reassessment for a small Spec01

## Decisions and scope

Don described the repository as an older project that never really got off the ground, predating the triad. The restart should reconsider the design and relevant RAG developments before Spec01, rather than restore the former architecture by default.

On November 7 Don selected:

- Finding passages, tables, and equations with verifiable citations as the first useful result.
- Files plus DuckDB, using local evidence artifacts and rebuildable search indexes.
- A small selection of arXiv astronomy papers; keep it simple.

The [draft Spec01](spec01-evidence-finder.md) proposes five papers and twelve checks. Those counts, detailed acceptance criteria, and implementation choices remain proposed. There is no approved implementation plan or new running application.

## Repository evidence

The assessed application source is `5c959af`, with storage introduced at `5ec383d`. The local commit ahead of GitHub only removes obsolete specs. Existing acquisition/extraction/storage code is available for selective reuse, but tests cannot collect in the inspected shared environment and bounded checks reproduce chunking, SQL, ranking, and table-loss defects. The existing pgsql01 corpus has zero papers and chunks. No project nginx site was found.

The migrated ignored seed artifacts contain the DESIVAST paper `2411.00148`, PDF, source, and extracted JSON. That is a practical first input, not a validated new extraction. The exact arXiv revision of retained unversioned filenames still needs verification. The old PostgreSQL implementation need not be repaired to conduct a files/DuckDB pilot.

The prior local October review proposed 30 questions across QSO, COSMOS, and magnetars. Its literature and failure analysis remain useful, but that evaluation is substantially larger than the current request. Preserve the package rather than silently converting it into Spec01.

## What current research changes

This is a targeted review of sources available November 7, not an exhaustive survey or an astronomy benchmark. Some relevant work predates the old implementation; its significance is that the original prototype did not test these alternatives.

| Evidence | Implication for this project |
|---|---|
| **SAGE, February 2026:** this scientific retrieval study reports that BM25 outperformed the compared neural retrievers inside its keyword-oriented agent setup. This is a setup-specific finding, not universal superiority. [Paper, v2](https://arxiv.org/abs/2602.05975v2) | Establish a keyword baseline. Embeddings and agents should have to demonstrate a benefit on our questions. |
| **Stronger Baselines, EMNLP 2025:** a simple retrieve/read method preserving document order matched or exceeded more elaborate methods on the evaluated long-context tasks. [Paper](https://aclanthology.org/2025.emnlp-main.1656/) | Keep original page order and allow reading adjacent pages. Do not introduce recursive summaries or a graph first. |
| **Docling's current document format** supports structured tables, hierarchy, layout information when available, and provenance; formula enrichment is a separate processing option. [Document model](https://docling-project.github.io/docling/concepts/docling_document/), [enrichment documentation](https://docling-project.github.io/docling/usage/enrichments/) | Modern extraction offers more than plain text. For five papers, retain PDFs and verify bookmarks manually; consider a structured parser only if this becomes burdensome. No parser evaluation or installation occurred here. |
| **PureDocBench, September 2026 revision:** controlled document-rendering conditions still expose significant differences and failure modes across parsers. [Paper, v2](https://arxiv.org/abs/2605.07492v2) | A parser's general benchmark score cannot validate an astronomy table or equation. Check the actual source page and retain unresolved transcription status. |

These sources support a smaller experiment with stronger evidence handling. They do not establish a winning parser, embedding model, or retrieval architecture for astronomy.

## Why files plus DuckDB fits

The alternatives considered were plain files with keyword search, files plus DuckDB, and immediate restoration of PostgreSQL. Don chose files plus DuckDB. It supplies a queryable inventory and reproducible local retrieval while keeping source artifacts inspectable. Plain-file/literal search remains the baseline; PostgreSQL remains a possible later serving choice, not an implementation task now.

Keep reviewed paper, bookmark, and check definitions as small committed JSON control files; export CSV inventory/review views for inspection. Use JSONL for derived page/evidence records, original PDFs/TeX for source truth, and a derived DuckDB file for search. Manual review inputs must survive deletion of generated files. No Parquet or vector files are needed in the first keyword-only pilot. Store identifiers explicitly as strings, not inferred floating-point numbers. A source hash identifies exact bytes; DOI, bibcode, and arXiv revision provide separate bibliographic links.

The inspected shared runtime has **DuckDB 1.5.6**, PyArrow 26.0.0, and pandas 3.0.6. Presence is not project qualification. No dependencies were installed or upgraded during this review.

| Constraint from official documentation | Proposed handling |
|---|---|
| DuckDB 1.5 FTS supplies BM25 but does not maintain the index automatically. Its default tokenization removes numbers and punctuation. [1.5 FTS](https://duckdb.org/docs/1.5/core_extensions/full_text_search) | Rebuild from a sealed artifact snapshot. Add literal/identifier lookup for arXiv IDs, table/equation labels, and scientific notation; retain original text. |
| DuckDB 2.0 documentation adds an optional incremental FTS mode. [2.0 FTS](https://duckdb.org/docs/2.0/core_extensions/full_text_search) | Do not assume the installed 1.5.6 supports a feature found in current-version docs. This pilot does not need an upgrade or incremental indexing. |
| In-process database-file access permits one read/write process, or multiple read-only processes without a concurrent writer. [Concurrency](https://duckdb.org/docs/1.5/connect/concurrency) | One builder closes the database before readers open the completed snapshot. Keep the live file local. Newer server modes are unnecessary here. |
| Exact vector-distance functions exist, while persistent VSS/HNSW indexes remain experimental in the reviewed current docs. [Array functions](https://duckdb.org/docs/1.5/sql/functions/array), [VSS](https://duckdb.org/docs/2.0/core_extensions/vss) | If keyword retrieval later proves insufficient, compare one embedding model using an exact scan first. Neither embeddings nor persistent vector indexing belongs in initial Spec01. |

## Disposition

Refresh the entry-point guidance now. Keep the old source and October research intact. Review a small Spec01 covering five papers, page/evidence preservation, local keyword lookup, and a dozen source-checked examples. Defer general corpus harvesting, agent orchestration, hosted services, graph databases, and broad model comparisons.
