---
title: Spec01 draft — small astronomy evidence finder
date: 2026-11-07
status: Historical proposal superseded by the eight-paper pilot
version: 0.1
tags:
  - domain: corpus
  - type: specification
---

# Spec01: Small astronomy evidence finder

## Purpose and decisions

Help the triad find **passages, tables, and equations with verifiable citations** in a small set of arXiv astronomy papers. Don selected files plus DuckDB and explicitly requested a small, simple start. The proposed pilot size is **five papers and twelve retrieval checks**. This document is a review draft, not authorization to implement or a claim of functioning software.

The first result is a local search command producing source excerpts/bookmarks and an exact route back to the PDF. It does not generate research answers.

## Approaches considered

| Approach | Tradeoff | Decision |
|---|---|---|
| Plain files/literal search | Smallest setup; useful control, weaker ranking and structured filtering | Retain as a baseline |
| Files plus DuckDB | Inspectable artifacts, compact inventory and keyword ranking, rebuildable locally | Selected by Don |
| Restore PostgreSQL now | Existing code and schema; adds connection/runtime work before scientific utility is established | Defer |

## Corpus and storage

Start with DESIVAST, arXiv `2411.00148`, and four topical astronomy neighbors selected from its bibliography or related arXiv literature. Choose readable PDFs that collectively contain useful prose, tables, and numbered equations. Keep a single topic neighborhood so near matches are meaningful. No QSO/COSMOS/magnetar quota or broad harvester is required.

The implementer proposes the exact five versioned IDs and metadata in a reviewable manifest before acquisition. Fix each revision, source URL, retrieval timestamp, SHA-256, and artifact path. Reuse the retained seed only if its revision can be established; otherwise preserve it and acquire a versioned copy. Do not silently label old bytes as the latest revision. ADS lookup is optional.

Keep three small, versioned control inputs in Git: the reviewed paper manifest, manually verified bookmark/review inventory, and retrieval-check definitions. Use JSON for these inputs so the existing blanket CSV ignore rule cannot silently exclude them. Store bibliographic facts, hashes, locators, and authored review metadata there; original paper content remains in the artifact store. These inputs are durable human work, not disposable extraction output. The builder may choose their filenames and simple schemas.

Use the already ignored local directories `data/raw/spec01/` for original artifacts, `data/processed/spec01/` for derived page/evidence JSONL, CSV inventory exports, and the DuckDB file, and `outputs/spec01/` for search/review reports. These are proposed local paths, configurable together through one data-root setting in the implementation. Keep raw artifacts out of Git; reusable code and synthetic test fixtures may be tracked. A fresh clone must be able to reacquire the pinned papers and rebuild from the committed control inputs without the transferred `test_output/` tree or repeated manual annotation.

## Evidence handling

Use a minimal PDF text/page-rendering path first; PyMuPDF is an existing dependency candidate. Keep page boundaries and original reading order. Do not route through the old cleaner that deletes tables, and do not import the old storage package just to search files.

For this small corpus, manually verify a limited inventory of table/equation bookmarks. Each bookmark includes its printed label when present, caption or adjacent explanatory prose, and its source page or page range. Optional cropped images or TeX transcriptions must remain linked to that PDF. Numerical cells or formulas must not be presented as verified transcriptions unless checked against the page. Uncertain OCR or text is labeled accordingly; opening the original page remains the verification route.

Each page/evidence record has a stable ID, artifact hash, versioned paper ID, evidence type (`page`, `table`, `equation`), one-based PDF page/range, source file, searchable source text/context, optional label/bounding box, extraction method, and review status. Keep source-derived search fields separate from reviewer judgments and query answer keys. Record which tables/equations are bookmarked; do not claim exhaustive structural extraction.

## Search behavior

Build a local DuckDB inventory and BM25 full-text index from the frozen files. Provide literal search and explicit paper/version/type/label filters alongside ranked keyword search. Scientific identifiers and numbers must have an exact lookup path independent of FTS tokenization.

Return up to five candidates, with title, versioned ID, evidence type, source excerpt/context, printed label when available, and a path or link that opens the exact PDF page. Preserve separate provenance for every matched page or bookmark. A page alone may be a useful candidate, but a table/equation check counts as a hit only when its target bookmark is returned. Provide machine-readable JSON and a readable Markdown result. Nearby-page navigation is sufficient; no web server is required.

Results are candidate evidence, not generated answers or assertions that a scientific claim is established. Missing exact identifiers/labels return no matching item. Never invent a citation, page, table, or equation to satisfy a query.

Use a single builder process. Close the database before other processes read its completed snapshot. Rebuilding must not modify raw artifacts and must produce equivalent records/results for identical pinned inputs. No live shared-file writes or background indexing service.

## Small build sequence

1. **Seal five inputs and qualify the minimal runtime.** Review the manifest, lock compatible dependencies, acquire exact revisions, and verify checksums. Do not install the legacy broad dependency set or upgrade the shared environment.
2. **Make evidence inspectable.** Extract page text, render the needed pages, record the small table/equation inventory, and inspect labels, units, signs, and surrounding context against originals.
3. **Add local lookup.** Implement literal/metadata search and DuckDB BM25 over the same evidence inventory; return Markdown/JSON with resolvable citations.
4. **Run twelve checks and report.** Compare keyword and literal results, record failures and retrieval time, prove rebuild/reopen behavior, and decide whether the next step should improve evidence coverage or retrieval.

This is the proposed work sequence. A task-level implementation plan follows approval of this design.

## Verification and acceptance proposal

Create twelve source-checked examples: four passages, three tables, three equations, and two negative exact lookups (an unavailable version and a nonexistent label). Select them before tuning ranking. A triad member validates the expected source locations; model agreement alone is insufficient. This is a small, visible smoke set, not a held-out benchmark or evidence of broad astronomy accuracy.

For each positive query, record whether the correct evidence appears in the first five candidates and whether its locator resolves. For negative lookups, record that the absent item was not fabricated or substituted with another version/label. The proposed usefulness target is at least **9 of 10 positive hits**, all returned citation locators resolving, and **both negative checks passing**. Report all misses and critical transcription/identity errors individually; do not hide them in an average or convert them to skips. These targets are proposed for triad review.

Verify that originals and committed control inputs retain their hashes, a rebuild yields the same records and deterministic result ordering (stable evidence ID as tie-break), a closed database reopens, and deleted derived files can be regenerated without losing manually reviewed bookmarks. Tests should use small synthetic fixtures for parser/search contracts; scientific examples require the pinned corpus. Report measured latency and memory, without promising hardware performance in advance.

Completion means a reproducible pilot and an honest result report, including a failed usefulness target if that is what happens. Calling the finder ready for routine triad use requires the acceptance checks to pass and review of the scientific evidence. Failed checks lead to a bounded correction or a revised proposal, not automatic expansion of the project.

## Explicit exclusions

No embeddings, reranker, model download, generated scientific answers, autonomous agent, Neo4j, PostgreSQL migration, ADS-dependent identity, bulk crawling, website/nginx work, or full repair of the old prototype. Do not run the October 30-question evaluation as part of this pilot.

If keyword retrieval later misses useful evidence, first inspect extraction and metadata. Only then propose one measured retrieval change. The [reassessment](reassessment-2026-11-07.md) records the research and version-specific DuckDB considerations behind this scope.
