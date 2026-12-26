---
title: Astronomy RAG agent guidance
date: 2026-12-26
status: Spec 01 pilot awaiting review
tags:
  - domain: documentation
  - type: guide
---

# Astronomy RAG Corpus

Read the ignored local session pointer if present, then the [README](README.md),
[design](docs/design.md), [decision packet](docs/spec01-pilot-review.md)
and [commands](src/spec01/README.md). Update only the local session pointer
for the active checkout. Preserve the October research notes, other attempts,
stashes and unrelated work. Follow the host and workspace authoring guidance.

## Pilot workflow

Use Python 3.14.4, the project environment from the README and Poppler
26.01.0. Check the [input requirements](docs/spec01-pilot-review.md#reproduction)
first. Run from the root.

```bash
.venv/bin/python -m unittest discover -s tests/spec01 -v
.venv/bin/python -m src.spec01 acquire
.venv/bin/python -m src.spec01 rebuild
.venv/bin/python -m src.spec01 search J1550-5418 --paper P3
.venv/bin/python -m src.spec01 trace ms-0036 period
.venv/bin/python -m src.spec01 evaluate --out outputs/spec01/review
```

Choose a new report directory for each evaluation. Preserve the first run.
Keep one local writer, close before opening read-only readers, and explicitly
load FTS. No live network database, GPU, embeddings or service is required.
Do not install legacy requirements into the shared environment. Keep the
old prototype separate. The [November reassessment](docs/reassessment-2026-11-07.md)
records failed collection and unreliable skips in legacy tests.

## Evidence and publication

- Keep versioned originals and inspection material in ignored
  `data/raw/spec01/`, derived evidence and DuckDB in `data/processed/spec01/`,
  local reports in `outputs/spec01/`. Never execute paper TeX or send paper
  files to another service.
- Keep [controls](control/spec01/README.md) in Git. Recheck edition identity,
  hashes, offsets, rendered pages, schema closure and independent proposal
  evidence before any reviewed change. Retain conflicting support and missing
  uncertainties. Never infer an alias, silently replace an edition or tune
  retrieval to the measured set.
- Discovery fell below target. All 17 contexts remain proposed. Only human
  review can accept a reading. Report missed, failed, skipped and untested
  checks separately.
- Before publication inspect the entire diff for paper material, copied
  equations, transcriptions, raw values, credentials, local settings, caches
  and generated artifacts. Exclude all of them.
- Use feature branches from main, the codex/ prefix for Codex, conventional
  commits and PRs. Keep the pilot in draft until Don reviews it. Preserve
  existing permissions and history.
- Type Python signatures, document interfaces in NumPy style and handle I/O
  failures explicitly. Use YAML frontmatter, interior READMEs and the
  [tagging strategy](docs/documentation-standards/tagging-strategy.md).
