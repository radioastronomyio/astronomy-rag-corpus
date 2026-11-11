---
title: Existing extraction prototype
date: 2026-11-07
status: Under reassessment
tags:
  - domain: ingestion
  - type: reference
---

# Extraction

`pipeline.py` chooses LaTeX extraction or PDF fallback. `latex_parser.py`, `pdf_extractor.py`, and `bbl_parser.py` produce the structures in `models.py`.

This is historical prototype code. LaTeX cleaning removes table and figure environments, including their contents; existing output does not provide exact artifact versions and page locations for each evidence item. Those limitations conflict with the new evidence-finder objective.

The proposed [Spec01](../../docs/spec01-evidence-finder.md) starts from original PDFs, page text, and a small set of verified table/equation bookmarks. It does not require repairing every old extraction path. Preserve originals and distinguish extracted text from visually checked evidence.

[Source overview](../README.md) · [Agent guidance](../../AGENTS.md)
