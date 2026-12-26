---
title: Astronomy RAG Corpus
description: Find and inspect evidence in eight versioned astronomy papers
date: 2026-12-26
status: Pilot awaiting independent review
tags:
  - domain: corpus
  - type: reference
---

# Astronomy RAG Corpus

A local command-line tool for checking literature behind magnetar catalogue
proposals. Search by designation or keywords, follow a known field to the
source, or compare literal names with a timing catalogue.

**[Read the pilot review](docs/spec01-pilot-review.md)** before using the
results. All 17 field contexts were located. Discovery found 7 of 10 positive
targets in the first five results, below the target of 9. Both empty tests
passed. The tool makes no scientific adoption decisions.

## Start locally

Use Python 3.14.4. The synthetic tests run without any papers.

```bash
python -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements-spec01.txt
.venv/bin/python -m unittest discover -s tests/spec01 -v
```

For the full run see [inputs and reproduction](docs/spec01-pilot-review.md#reproduction).
The local review packet is required. Once the snapshot exists, try

```bash
.venv/bin/python -m src.spec01 search J1550-5418 --paper P3
.venv/bin/python -m src.spec01 --format md trace ms-0036 period
```

## Navigate

- [Commands and package](src/spec01/README.md) and [synthetic tests](tests/spec01/README.md)
- [Design and questions](docs/design.md) and [versioned controls](control/spec01/README.md)
- [Documentation](docs/README.md) and [agent guidance](AGENTS.md)
- [Earlier prototype](src/README.md) and [historical work logs](work-logs/README.md)

The pilot uses local files and a disposable DuckDB snapshot. Legacy service,
model and database dependencies are outside this workflow. Original code
uses the [MIT license](LICENSE). See [data licensing](LICENSE-DATA).
Authors retain rights to literature and third-party data. Keep paper files,
transcriptions, catalogue values and generated reports out of Git.
