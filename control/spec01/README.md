---
title: Edition controls
date: 2026-12-26
tags: [type/reference, domain/corpus]
---
# Edition controls

The ordered [manifest](manifest.json) binds each edition to a versioned
abstract, PDF and source role. The validator reconstructs the closed record
from those bytes and independent bibliographic pins. Source URLs use the
current versioned download endpoint. The first five sources originally used
the equivalent e-print endpoint. Null retrieval time means unknown.
Verification time records the initial seal. Subsequent runs retain their own
receipts locally. Treat changed bytes as a review event.

Inventory counts include possible delimiters in definitions and adjacent
inline math. PDF heading candidates can include affiliations and miss
second-column headings. These are diagnostics only.

[Checks](checks.json) follow the [design](../../docs/design.md) in order.
[Bookmarks](bookmarks.json) bind each target to one record. Boxes are
left, top, right, bottom in displayed PDF points, including rotation.
Spans are absolute half-open source offsets. C06b selects the derivative
row in inverse seconds squared, above the recovery subsection.

[Readings](readings.json) use distinct IDs even on a shared page. Each
point locates the first value token in top-left Poppler coordinates, rounded
to points. The field and context identify the row, column or passage.
Average denotes the combined NICER and NuSTAR fit. The joint fit on P7
combines NuSTAR and Chandra. MR09 concerns modulation only.

The executable [schemas](../../src/spec01/controls.py) reject unknown
fields and pin the complete reviewed serialization, including nested
values. A reviewed correction requires updating the fingerprint. The
[comparison](../../src/spec01/review.py) reads separate local inspection
notes and pinned catalogue blobs. All locators remain proposed.

B01 (PSR J1550-5418) and B02 (PSR J1745-2900) are blocked as registry
aliases. B03 covers external interpretations of MR09, B04 the earlier
timing study for MR14. These cases are outside both scores.
