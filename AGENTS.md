---
title: Astronomy RAG agent guidance
date: 2026-11-07
status: Pre-Spec01 design review
tags:
  - domain: documentation
  - type: guide
---

# AGENTS.md

Instructions for coding and research agents working on Astronomy RAG Corpus.

## Current intent

This older prototype predates the triad and is being reassessed. Don selected two directions on November 7, 2026:

1. The first useful result is **finding passages, tables, and equations with verifiable citations**.
2. Use **files plus DuckDB**, with a local evidence store and rebuildable search indexes.

Don then narrowed the scope: a small selection of arXiv astronomy papers; keep it simple. The current draft proposes five papers and twelve checks. These numbers and the remaining design details are proposals, not an approved implementation spec.

Do not resume the old phase plan automatically. PostgreSQL, Neo4j, embeddings, autonomous research agents, and a web application are not prerequisites for this pilot. Preserve existing source as candidates; repair or replace only what the selected Spec01 actually needs.

## Session orientation

1. Read `spec/current-state.md` if it exists. It is an ignored, host-local session pointer and may be absent in a clean clone.
2. Read [README.md](README.md), [the reassessment](docs/reassessment-2026-11-07.md), and [the Spec01 draft](docs/spec01-evidence-finder.md).
3. Read additional source and documentation only as needed.
4. Update the local session pointer before ending a work session; update tracked guidance when project facts or decisions change.

The old `spec/architecture.md`, `phases.md`, `tech-stack.md`, and `landscape.md` were removed in local commit `5c959af`; their canonical migrated destination has not been established. Do not invent those files or treat dangling old references as current instructions.

The local `docs/restart-2026-10-04/` package is uncommitted historical research with proposed scientific references and evaluation tasks. Preserve it. It is not an approved Spec01 and its larger three-domain study does not override Don's small-pilot scope.

## Environment and data

- Active host: **ML01a**. Checkout: `/opt/agents/repos/astronomy-rag-corpus`.
- Host/workspace rules live at `/opt/agents/AGENTS.md` and `/opt/agents/repos/AGENTS.md`; current runtime guidance is `/opt/agents/repos/docs/environments/ml01a-project-work.md` when those paths exist.
- The inspected shared runtime provides Python 3.14.4 and DuckDB 1.5.6. Spec01 must qualify and pin its own minimal dependencies. Do not install the old broad requirements into the shared environment automatically.
- No NVIDIA adapter was listed in the November inspection. Do not assume ML01's former A4000 is available or require a GPU for the pilot.
- Configure artifact locations explicitly. Keep original papers, derived evidence, and disposable indexes distinct. Treat paper versions and hashes as provenance; ADS bibcode and DOI are optional cross-references, not acquisition prerequisites.
- Preserve manually reviewed manifests, bookmarks, and check definitions as versioned control inputs. They must survive deleting/rebuilding derived files; do not hide them only in ignored runtime storage.
- Use a single process to build a local DuckDB snapshot, then close it before separate read-only consumers open it. Do not have triad processes write a shared database file concurrently.
- Keep a working DuckDB file on local storage. Archive/copy completed snapshots as files; do not assume a live SMB-hosted database is appropriate.
- Never print or commit credentials. Legacy `PGSQL01_*` admin variables and `/opt/global-env/research.env` are not the new runtime contract.

## Existing implementation and verification

The repository contains acquisition, extraction, and PostgreSQL storage/retrieval code. The November assessment confirmed a long-paragraph chunking loop, invalid dense-search SQL, ranking/fusion errors, and table deletion during LaTeX cleaning. Retrieval tests catch exceptions including assertion failures and skip; a skip is not evidence of correctness.

`python -m pytest --collect-only -q -p no:cacheprovider` produced 11 import errors in the inspected shared environment. Some tests require retained seed artifacts, a populated database, or model downloads. Inspect tests and use bounded, appropriate checks before running them. Report exactly what was exercised and distinguish missing dependencies, skipped tests, failed checks, and scientific validation.

The existing database-reader service can inspect the pgsql01 corpus through a dedicated read-only role. It is separate from this application; zero papers and chunks were observed November 7. The files/DuckDB pilot does not require changing that database or service. No nginx site was identified for this repo.

## Working conventions

- Use feature branches off main and PRs for integration; use the `codex/` prefix for new Codex branches. Preserve pre-existing local commits, untracked files, stashes, and unrelated changes.
- Commits follow Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`.
- Python signatures have type hints and NumPy-style docstrings; handle network, file, and database failures explicitly.
- Documentation uses YAML frontmatter and the vocabulary in [tagging-strategy.md](docs/documentation-standards/tagging-strategy.md). Each directory should have an interior README.
- Keep observed facts, user decisions, proposals, and historical claims distinguishable. Research examples and model agreement do not constitute accepted scientific reference answers.
- Do not publish copyrighted artifacts, generated caches, credentials, or machine settings as part of code/documentation publication. Preserve the existing local research package until its inclusion is reviewed.
