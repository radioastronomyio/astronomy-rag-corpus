---
title: Astronomy RAG Corpus
description: A small astronomy literature evidence finder for the research triad
date: 2026-11-07
status: Pre-Spec01 design review
tags:
  - domain: corpus
  - type: reference
---

# Astronomy RAG Corpus

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Repository banner](assets/repo-banner.jpg)

An early astronomy literature project being reconsidered with the research triad. The first useful outcome is to **find passages, tables, and equations with verifiable citations** in a small selection of arXiv papers.

The selected direction is **files plus DuckDB**, with local evidence artifacts and rebuildable search indexes. Spec01 is being designed for five papers, starting with the retained DESIVAST seed. Five is a proposed size for the requested small pilot. The design is ready for discussion; implementation has not started.

## Start here

- [Spec01 draft: small astronomy evidence finder](docs/spec01-evidence-finder.md)
- [November reassessment and relevant RAG research](docs/reassessment-2026-11-07.md)
- [Agent instructions](AGENTS.md)
- [Documentation index](docs/README.md)

## What exists today

| Component | Verified state on November 7, 2026 |
|---|---|
| Acquisition | arXiv PDF/source download and archive extraction code exists |
| Extraction | LaTeX/PDF extraction exists; the LaTeX cleaner deletes tables and needs a different evidence policy |
| Storage/retrieval | PostgreSQL prototype exists, with confirmed chunking, query, and ranking defects |
| Retained seed | Ignored local files include the DESIVAST PDF, TeX, bibliography, and extracted JSON for arXiv `2411.00148` |
| Live corpus database | Existing pgsql01 database is reachable through a separate read-only service; it has zero papers and chunks |
| Files/DuckDB prototype | Selected direction, not yet implemented |
| Bulk harvesting, graph, agent, application MCP, website | Not implemented in this repository |

The old phase-completion claims are superseded by this assessment. The source is a collection of reusable candidates and historical experiments, not a validated end-to-end service.

## Proposed Spec01 boundary

Start with five public arXiv astronomy papers and a dozen manually checked retrieval questions. Keep original files and exact versions. Return source passages or table/equation locations with enough context to verify them against the PDF.

Use keyword search, identifiers, and metadata filters first. A local command should return a readable evidence list and a machine-readable result. Dense embeddings, reranking, Neo4j, PostgreSQL migration, answer generation, autonomous agents, and a website are outside this first pilot.

The draft distinguishes source artifacts from derived text and indexes. A successful search must lead back to the exact document version and location; plausible extracted text alone is insufficient.

## Working locally

The active checkout is on **ML01a**, at `/opt/agents/repos/astronomy-rag-corpus`. The shared environment currently provides Python 3.14.4 and DuckDB 1.5.6; a qualified project environment is still to be defined in Spec01. The legacy `requirements.txt` mixes implemented and aspirational dependencies and is not the new installation contract.

The November assessment found 11 test-collection errors from missing legacy dependencies. No full application test pass is claimed. Some retrieval tests also turn failures into skips. Follow [AGENTS.md](AGENTS.md) before running tests, downloading models, or accessing databases.

There is no identified nginx site to restore. The existing database-reader MCP service is infrastructure, not this project's planned search interface.

## Repository map

| Path | Purpose |
|---|---|
| `src/acquisition/` | Existing arXiv acquisition and archive handling |
| `src/extraction/` | Existing LaTeX/PDF extraction and data models |
| `src/storage/` | Existing PostgreSQL, embedding, chunking, and retrieval prototype |
| `tests/` | Existing extraction/storage tests |
| `docs/` | Current review documents, draft Spec01, and documentation standards |
| `work-logs/` | Historical milestones; not current completion evidence |
| `assets/` | Project artwork, including historical architecture illustrations |
| `spec/`, `test_output/` | Ignored local session notes and retained seed artifacts; absent from a clean clone |

## History and research scope

The original design proposed PostgreSQL/pgvector, Neo4j, SMB storage, and ADS bibcodes for a DESI research portfolio: [void galaxies](https://github.com/radioastronomyio/desi-cosmic-void-galaxies), [QSO anomalies](https://github.com/radioastronomyio/desi-qso-anomaly-detection), and [quasar outflows](https://github.com/radioastronomyio/desi-quasar-outflows). Those service and identity choices are historical proposals, not requirements for Spec01.

A local October review explored a broader QSO/COSMOS/magnetar evaluation. Preserve it as research input. Its 30-question study is not the scope of this small restart, and its reference answers were not accepted as scientific ground truth.

## License and acknowledgments

Code is licensed under [MIT](LICENSE). Literature and other data retain their own terms; see [LICENSE-DATA](LICENSE-DATA). Project code licensing does not grant permission to republish paper artifacts.

The project uses and acknowledges arXiv, NASA ADS, and the DESI scientific literature. Prior development also acknowledged CodeRabbit and Atlassian support; current program membership was not reassessed.
