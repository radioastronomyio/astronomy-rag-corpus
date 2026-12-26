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
