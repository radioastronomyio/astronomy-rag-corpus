---
title: Evidence finder package
date: 2026-12-26
tags: [type/reference, domain/corpus]
---
# Evidence finder package

Run from the repository root. Only acquisition uses the network.
`python -m src.spec01.seal` obtains missing artifacts and verifies the
[edition controls](../../control/spec01/README.md). The transport limits
response sizes and retries. The validator checks metadata, page identity
and archive members without extracting them to disk.

`python -m src.spec01.extract` rebuilds the local JSONL from checked bytes.
The scanner covers the observed environments, bracket and dollar displays,
and inline assignments with a simple alphabetic left side. Inline records
are candidates, including numeric assignments. The scanner keeps intervening
comments and exact byte offsets. Section spans end at the next top-level
heading or document end and may overlap other evidence.

Run `python -m src.spec01.controls` after extraction to check the four
frozen inputs against the evidence and local review material. The comparison
module binds proposals by object and field, then checks independently
observed regions, scales and uncertainty conventions.

## Commands

Use the pinned interpreter from the repository root. Supply the comparison
blobs and local inspection input described in the review before rebuilding.

```bash
.venv/bin/python -m src.spec01 acquire
.venv/bin/python -m src.spec01 rebuild
.venv/bin/python -m src.spec01 search J0901-4046 --paper P8
.venv/bin/python -m src.spec01 --format md search 'pulse profile' --mode bm25 --kind page
.venv/bin/python -m src.spec01 trace ms-0033 period
.venv/bin/python -m src.spec01 join
.venv/bin/python -m src.spec01 evaluate --out outputs/spec01/evaluation
.venv/bin/python -m src.spec01 report outputs/spec01/evaluation/report.json
```

Use `--version` and `--label` for exact constraints. The global
`--derived` option selects a separate snapshot directory. Use a fresh
report directory each time. Literal matching scans original records with
designation normalization. BM25 includes nearby source text for equations.
The terminal shows the full local page for a trace so linked headers and
neighboring cells remain visible. Keep terminal output local.
