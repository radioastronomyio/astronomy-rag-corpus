---
title: Astronomy RAG Corpus design
description: Reproducible literature lookup for magnetar catalogue curators
author: Astronomy RAG contributors
date: 2026-12-26
version: "0.5"
status: Pilot design, scientific review pending
owner: Don
repository: radioastronomyio/astronomy-rag-corpus
kind: research
tags:
  - type: design
  - domain: corpus
---

# Finding the evidence for a catalogue entry

## 1. Purpose and boundaries

A curator can discover candidate evidence or start from a known proposal and
inspect its exact printed context. Discovery and tracing have separate scores.
This project owns extraction, local search, citation integrity and proposed
locators. Scientific decisions remain with the curator. The old service
prototype, semantic search and broader literature coverage are deferred.

### Shared resources

| Resource | Owner | Access and changes |
|---|---|---|
| Editions and source archives | Authors and arXiv | Read versioned files sequentially. Any replacement needs a separate review. |
| Objects, aliases, references and timing rows | Magnetars | Read Git blobs at b5600c20926e34127cb15d8440fa2f8986465573. Refer discrepancies to the catalogue team. |
| Local runtime and storage | Operator | Use a project environment and local disk. No service changes. |
| Pilot controls | Repository maintainers | Change by reviewed commit. Don decides acceptance. |

## 2. System overview

```mermaid
flowchart LR
  A[Edition receipts] --> B[Local files]
  B --> C[Pages and TeX spans]
  C --> D[DuckDB snapshot]
  D --> E[Candidate citations]
  F[Proposed bookmarks] --> E
  G[Catalogue proposals] --> H[Trace comparison]
  E --> H
  I[Independent page inspection] --> H
```

A curator runs these steps locally on demand. A single builder closes its
snapshot before separate readers open it read-only. Only evidence enters ranking.

## 3. Data

| Location | Producer and readers | Retention |
|---|---|---|
| control/spec01/ | Curators supply manifest, bookmarks, checks and readings for validation and evaluation | Versioned metadata, digests, queries and locators only |
| data/raw/spec01/ | Acquisition stores immutable editions and local comparison inputs for rebuild | Restricted originals with separate download and verification history |
| data/processed/spec01/ | Builder writes evidence.jsonl and literature.duckdb for readers | Local and reproducible |
| outputs/spec01/ | Evaluation produces inspection material and reports for review | Local only, preserve first results |

Publish code, invented fixtures, concise findings and documentation. Keep all
paper text, images, values, generated results and operator records local.

## 4. Interfaces

The terminal separates acquisition from offline rebuild. Search takes literal
or BM25 input and optional paper, version, kind and printed label. Return up to
five ordered results with stable ID ties in JSON or Markdown. Show the edition,
coverage, excerpt, method, validation state and source. A page link requires
direct page evidence or a checked bookmark. Trace by object and field, display
the proposal and source separately and flag gaps. Compare timing names literally
against evidence. Evaluate ordered results separately from resource measures.

## 5. Invariants and constraints

- Prove every edition from the served metadata, independent identity and PDF.
  A wrong title, digest, role or version stops the seal. Retain unexpected bytes.
  Never transfer coordinates across renderings. Stop if three of P1–P5 lack
  usable TeX. Record each fallback and every unreadable page.
- Never execute TeX. Reject unsafe archive members. Address pages by kind,
  PDF digest and one-based index, spans by kind, archive digest, member and
  half-open byte range. Preserve raw text separately from matching.
- Fail closed on an ambiguous record, page conflict or invalid span. A miss,
  an unavailable source and a scientific disagreement have distinct outcomes.
  A search hit alone confers no verification.
- Freeze intent before parsing and citations before ranking. Hold out an
  independent inspection of proposal fields and page regions from the bridge.
  Every target is proposed. Unknown filters stay empty. No alias inference.

## 6. Decisions

| Date | Decision | Alternative | Reason | Authority |
|---|---|---|---|---|
| 2026-12-26 | Eight pinned papers and two evaluations | Five papers alone | Cover all proposed references | Locked by Don, Spec 01 v0.5 |
| 2026-11-07 | Files and DuckDB | Restore services | Rebuild on one machine | Locked by Don, [reassessment](reassessment-2026-11-07.md) |

### Discovery plan

These are the only filters. Page numbers are provisional until inspection.
C06 requires both anchors in a single top five. Its table target excludes
the decaying frequency offset even when the exponent matches.

| ID | Kind | Mode | Paper | Query | Extra filter | Intent |
|---|---|---|---|---|---|---|
| C01 | passage | literal | P3 | J1550-5418 | — | Astrometry summary p. 1 |
| C02 | passage | literal | P4 | J1745-2900 | — | Radio summary p. 1 |
| C03 | passage | literal | P5 | J1830-0645 | — | Outburst summary p. 1 |
| C04 | passage | BM25 | P4 | dispersion measure pulse profile | — | Dispersion analysis p. 2 |
| C05 | table | BM25 | P1 | timing properties period derivative | — | Table 2 p. 18 |
| C06 | table | BM25 | P2 | frequency derivative timing solution | — | Compare derivative in abstract p. 1 and Table 1 row p. 7 |
| C07 | table | BM25 | P3 | VLBI results proper motion | — | Table 2 p. 5 |
| C08 | equation | BM25 | P1 | scale height isothermal exponential | — | Displayed density models p. 7 |
| C09 | equation | BM25 | P4 | polarization position angle | — | Position angle relation p. 3 |
| C10 | equation | BM25 | P1 | dipole magnetic field period derivative | — | Inline field relation p. 2 |
| C11 | empty | literal | P2 | J1822.3-1606 | version 1401.6965v2 | Unavailable revision |
| C12 | empty | BM25 | P3 | proper motion | label Table 999 | Absent label |

### Proposal plan

| ID | Object | Field | Edition | Page | Required context |
|---|---|---|---|---|---|
| MR01 | ms-0033 | period | 2108.02939v1 | 13 | Table 1 / NICER |
| MR02 | ms-0033 | period_derivative | 2108.02939v1 | 13 | Table 1 / NICER |
| MR03 | ms-0033 | surface_dipole_field | 2108.02939v1 | 13 | Table 1 / NICER |
| MR04 | ms-0033 | spin_down_luminosity | 2108.02939v1 | 13 | Table 1 / NICER |
| MR05 | ms-0033 | hydrogen_column_density | 2108.02939v1 | 13 | Table 1 / joint fit / Average |
| MR06 | ms-0033 | blackbody_temperature | 2108.02939v1 | 13 | Table 1 / joint fit / Average |
| MR07 | ms-0033 | photon_index | 2108.02939v1 | 13 | Table 1 / joint fit / Average |
| MR08 | ms-0033 | unabsorbed_flux | 2108.02939v1 | 13 | Table 1 / joint fit / Average / 2 to 10 keV |
| MR09 | ms-0036 | period | 1607.04107v2 | 3 | Section 3.2 / Fig. 3 discussion / NuSTAR modulation |
| MR10 | ms-0036 | hydrogen_column_density | 1607.04107v2 | 4 | Section 3.3 / joint fit |
| MR11 | ms-0036 | blackbody_temperature | 1607.04107v2 | 4 | Section 3.3 / joint fit / kT1 |
| MR12 | ms-0036 | second_blackbody_temperature | 1607.04107v2 | 4 | Section 3.3 / joint fit / kT2 |
| MR13 | ms-0036 | photon_index | 1607.04107v2 | 4 | Section 3.3 / joint fit |
| MR14 | ms-0040 | period | 2505.04430v1 | 4 | Table 2 / measured |
| MR15 | ms-0040 | period_derivative | 2505.04430v1 | 4 | Table 2 / measured |
| MR16 | ms-0040 | surface_dipole_field | 2505.04430v1 | 4 | Table 2 / inferred |
| MR17 | ms-0040 | spin_down_luminosity | 2505.04430v1 | 4 | Table 2 / inferred |

Reject observation 3 for MR06, Chandra for MR09, kT2 for MR11, the earlier
solution for MR14 and measured status for MR16. Independently perturb unit,
scale and uncertainty. Preserve missing errors and the disputed interpretation
of the modulation. Record external studies and unsupported aliases as gaps.

## 7. Operations

Use a clean local environment, seal once and rebuild offline. Compare evidence
bytes, numeric signs, ordered results and regenerated reports. Inspect receipts
on drift. Roll back by disconnecting the environment and retaining the branch,
originals and prior checkpoints. Rebuild in an empty destination.

## 8. Risks and open questions

| Risk or question | Owner | Decision criterion |
|---|---|---|
| Candidate recall | Don | Provisional utility requires 9/10 positives, 2/2 negatives and every citation resolving |
| Shared pages | Curator | Inspect all 17 contexts, require zero false confirmations and report support separately |
| Familiarity | Curator | Compare actions and elapsed time on MR06, MR09 and MR14 descriptively only |
| Future use | Don | Review editions, targets, gaps, old issues and alias referrals before expansion |

## 9. Change history

| Date | Spec | Sections changed |
|---|---|---|
| 2026-12-26 | Spec 01, Magnetar evidence finder v0.5 | 1–9, initial pilot and frozen questions |
