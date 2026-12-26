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
