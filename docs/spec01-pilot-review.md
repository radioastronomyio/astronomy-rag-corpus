---
title: Magnetar evidence finder pilot review
description: Decisions on edition integrity, retrieval utility and proposed field citations
date: 2026-12-26
status: Awaiting independent review and decisions
tags:
  - type: decision-record
  - domain: retrieval
---

# Is the finder useful for the next conversion?

**Use the trace results for independent inspection. Keep discovery experimental.**
Known citations led to all 17 requested contexts. Search found 7 of 10
positive targets in five results, below the provisional requirement of 9.
A correct page alone would have hidden several opportunities to choose
the wrong measurement.

| Decision | Question for Don | Suggested disposition |
|---|---|---|
| D1 | Which editions can be accepted as sealed? | Inspect all eight receipts, especially P2 and P8. Keep P2's disagreement visible. |
| D2a | Which discovery targets are valid references? | Check the eleven proposed locations independently of their ranks. |
| D2b | Which reading contexts are valid references? | Review each proposed field separately, including the limit on MR09. |
| D3 | Use the finder, fix one measured gap, or stop? | Consider one follow-up on table discovery, with fresh evaluation cases. |
| D4 | Close issues 12 through 18 as superseded? | Decide after reviewing the [prior design](legacy/spec-2026-05/README.md). Issues remain untouched. |
| D5 | Refer the missing PSR aliases to Magnetars? | Ask its curators to check B01 and B02 before any mapping. |

## 1. Edition identity and structure

The [manifest](../control/spec01/manifest.json) gives full SHA-256 digests,
canonical files, receipts, bibliography and per-member inventory. Each pin
was also the highest version listed at inspection. That observation does
not predict later revisions. We checked the served edition, title, author
surnames and PDF stamp. The original five PDF and source receipts matched.
The other three PDFs matched the prior inventory, with unknown original
download times. All eight archives supplied usable TeX. No duplicate
labels appeared in the reachable source files.

| Key | arXiv edition | PDF pages | Main member | TeX tables | PDF table numbers detected |
|---|---|---:|---|---:|---|
| P1 | [1309.4167v3](https://arxiv.org/abs/1309.4167v3) | 24 | ms.tex | 8 | 1–8 |
| P2 | [1401.6965v1](https://arxiv.org/abs/1401.6965v1) | 9 | 1822_timing.tex | 1 | 1 |
| P3 | [1201.4684v2](https://arxiv.org/abs/1201.4684v2) | 10 | manuscript.tex | 2 | 1–2 |
| P4 | [1305.3036v2](https://arxiv.org/abs/1305.3036v2) | 4 | gc_mag_rev5.tex | 0 | none |
| P5 | [2011.08653v2](https://arxiv.org/abs/2011.08653v2) | 10 | ms_final.tex | 2 | 1–2 |
| P6 | [2108.02939v1](https://arxiv.org/abs/2108.02939v1) | 26 | main.tex | 10 | 1 |
| P7 | [1607.04107v2](https://arxiv.org/abs/1607.04107v2) | 6 | ms_rev4.tex | 0 | none |
| P8 | [2505.04430v1](https://arxiv.org/abs/2505.04430v1) | 15 | main.tex | 5 | 1, 3, 5 |

**D1.** Treat PDF outline detection as uncertain on every edition.
Columns and heading case hide numbered sections, and affiliations can look
like headings. P6 includes nine reachable inputs and one unused TeX file.
P6 and P8 demonstrate why automated table numbers need visual checks.
P8's registry title abbreviates the period unit. Its DOI comes from the
reference registry and is absent from the arXiv citation metadata.
P2–P5 use the checked bibliographic titles in place of earlier seed guesses.

## 2. The P2 discrepancy survives both formats

**D1 and D2a.** The unchanged P2 PDF has 295642 bytes and digest
`217ca3e5a2c65080594f24fae18d683a75f380698803011bf85604c5c59952b8`.
The source digest is
`15f55fd5876e6c419b1cd1d034f96a08b2b2a42bd0c9958db4ecc9ab4eea19b6`.
The abstract and TeX line 46 give exponent −8 for the frequency derivative.
Table 1 and line 608 give −16. The abstract uses an explicit symmetric
error and the table uses final-digit notation. The recovery offset also
has exponent −8, with different units. The validator rejected substituting
that row. See [C06a and C06b](../control/spec01/bookmarks.json) for exact
source spans and display boxes. No exponent was corrected.

## 3. Discovery

**D2a and D3.** [Frozen queries](../control/spec01/checks.json) and
[bookmarks](../control/spec01/bookmarks.json) preceded ranking. Every
returned candidate (46 of 46) resolved to its page or exact source span.
Unbookmarked TeX results have no inferred PDF page. A resolved location
does not establish scientific relevance.

| ID | Intended evidence | Rank or outcome |
|---|---|---|
| C01 | P3 p. 1 astrometry | 5 |
| C02 | P4 p. 1 radio summary | 1 |
| C03 | P5 p. 1 outburst | Miss. Five other pages won the literal ID tie. |
| C04 | P4 p. 2 dispersion | 3 |
| C05 | P1 p. 18 Table 2 | Miss. The discussion on p. 2 ranked ahead of the table. |
| C06 | P2 pp. 1 and 7 frequency derivative | Miss. Neither required record reached the same five results. |
| C07 | P3 p. 5 Table 2 | 1 |
| C08 | P1 p. 7 displayed models | 1 |
| C09 | P4 p. 3 Equation 1 | 1 |
| C10 | P1 p. 2 inline relation | 1 |
| C11 | P2 unsealed version | Empty as required |
| C12 | P3 nonexistent label | Empty as required |

No tuning followed measurement. P1 line 622 opens a bracket display.
Adjacent inline delimiters yielded no dollar displays. P4 lines 9–10
define an unused wrapper. Lines 214–216 contain the actual equation.

## 4. Known citations

**D2b.** [Reading points and field bindings](../control/spec01/readings.json)
identify the first token of each cell or passage in the rendered PDF.
Independent local inspection recorded values, scaling, errors, units and
context separately from those pointers. The evaluator compares them with
the pinned proposals by object and field. All 17 were located. Sixteen
have exact support as proposed and one has exact support only as modulation.
No additional conflicting, insufficient or missing readings were found
within that scope. All still need scientific review.

| ID | Object and page | Field and discriminator | Support |
|---|---|---|---|
| MR01 | ms-0033 P6 p. 13 | Period, NICER timing | Exact |
| MR02 | ms-0033 P6 p. 13 | Period derivative, NICER | Exact |
| MR03 | ms-0033 P6 p. 13 | Surface field, derived | Exact |
| MR04 | ms-0033 P6 p. 13 | Spin-down luminosity, derived | Exact |
| MR05 | ms-0033 P6 p. 13 | Column density, joint Average | Exact |
| MR06 | ms-0033 P6 p. 13 | Temperature, Average error distinguishes observation 3 | Exact |
| MR07 | ms-0033 P6 p. 13 | Photon index, Average | Exact |
| MR08 | ms-0033 P6 p. 13 | Unabsorbed band flux, Average | Exact |
| MR09 | ms-0036 P7 p. 3 | NuSTAR fundamental, first fit | Modulation only, spin disputed |
| MR10 | ms-0036 P7 p. 4 | Joint absorption column | Exact |
| MR11 | ms-0036 P7 p. 4 | First blackbody | Exact |
| MR12 | ms-0036 P7 p. 4 | Second blackbody | Exact |
| MR13 | ms-0036 P7 p. 4 | Joint photon index | Exact |
| MR14 | ms-0040 P8 p. 4 | Current measured period | Exact |
| MR15 | ms-0040 P8 p. 4 | Current measured derivative | Exact |
| MR16 | ms-0040 P8 p. 4 | Inferred field | Exact, no reported error |
| MR17 | ms-0040 P8 p. 4 | Inferred luminosity | Exact, no reported error |

The P6 Table 1 note supplies the confidence convention. P7 specifies it in
section 3.1 and P8 in its Table 2 caption and timing discussion.
The evaluator rejected all five same-page substitutions in the
[design](design.md) and independent unit, exponent, qualifier and error
changes. Zero false confirmations in these tests.

## 5. Timing coverage and blocked references

**D3 and D5.** The read-only join retained all 31 names, including 26
period and 25 derivative lexemes. A separate Parquet reader and JSONL
scan agreed on all 538 candidate records across 23 names. Eight remained
unmatched, including seven names with trailing catalogue markers. The
join preserves those markers. SGR J1830-0645 has no timing row in this
snapshot. The 17 proposals come from separate overlays.

- B01 and B02 concern PSR J1550-5418 and PSR J1745-2900. The pinned registry
  has empty alias lists for ms-0007 and ms-0013. No equivalence was added.
- B03 covers competing interpretations of MR09 in external studies.
- B04 covers the earlier timing study discussed alongside MR14.

These gaps are outside both evaluations. Magnetars retains authority over
identity and interpretation.

## 6. Effort and reproducibility

**D3.** Four manual actions selected the field, checked the edition stamp,
opened the page and compared the context. Two assisted actions ran trace
and inspected its returned context. Wall time includes command and inspection
overhead. The operator already knew the map and review notes. Two manual
measurements include sandbox retries. These observations cannot establish
a general speedup.

| Case | Manual path, four actions | Trace path, two actions |
|---|---|---|
| MR06 | Table 1 Average, 4.01 s | ms-0033 blackbody_temperature, 3.69 s |
| MR09 | Section 3.2 instrument order, 11.65 s | ms-0036 period, 3.43 s |
| MR14 | Table 2 measured row, 15.01 s | ms-0040 period, 6.94 s |

Default FTS produced no digit-bearing terms on either the synthetic sample
or P8 p. 1. The configured rule produced 2 and 74 respectively. With an
attached database the qualified macro could not find its terms table until
an explicit `USE` selected the attached catalogue. Normal readers open the
snapshot directly. The read-only write probe failed as required.

Two offline builds agreed on 104 pages, 8 abstracts, 43 sections, 28
tables and 90 equation candidates including 76 inline assignments.
The evidence digest is
`fa2e7a5cc3ac659e6fac0d43db4538e77eec440b7db7986f4834028524ac9a1d`.
The first evaluation took 4.93 s at 138300 KiB peak RSS. The network-disabled
repeat took 4.84 s at 138872 KiB. Ordered results, traces, join and regenerated
reports matched byte for byte in the same checkout. Local links depend on
the checkout path. Metrics and the database file layout are volatile.
The ten synthetic tests passed. Legacy service, model and seed suites were
outside scope and were not run.

## Reproduction

Use the [pinned environment](../README.md#start-locally) with Poppler
26.01.0 and the signed FTS extension for DuckDB 1.5.6 (tested version
`6814ec9`) already available. Auto-install and autoload are disabled.
The reviewed local packet is required for complete reproduction.

1. Keep the exact raw files and role receipts in `data/raw/spec01/`.
   Acquisition can fetch missing roles from arXiv. Changed bytes, including
   regenerated HTML, require review. Keep prior receipts.
2. Under `data/raw/spec01/comparison/` use the basenames of the three
   object overlays in `curation/roster/objects/`, both identity and reference
   YAML registries, `docs/roster-conversion-review.md` and
   `data/normalized/timing.parquet` from Magnetars revision
   `b5600c20926e34127cb15d8440fa2f8986465573`.
3. Retain the independent local `data/raw/spec01/inspection.txt` with the
   sealed packet. Its digest and comparison hashes are in the
   [review module](../src/spec01/review.py). This private transcription
   cannot be recovered from Git. Do not derive it from the proposed readings.
4. Run the following from the root. Only acquisition may use the network.
   Choose a new report destination for each repeat.

```bash
.venv/bin/python -m src.spec01 acquire
.venv/bin/python -m src.spec01 rebuild
.venv/bin/python -m src.spec01 search J1550-5418 --paper P3
.venv/bin/python -m src.spec01 --format md search 'scale height isothermal exponential' --mode bm25 --paper P1
.venv/bin/python -m src.spec01 trace ms-0036 period
.venv/bin/python -m src.spec01 join
.venv/bin/python -m src.spec01 evaluate --out outputs/spec01/reproduction
.venv/bin/python -m src.spec01 report outputs/spec01/reproduction/report.json
```

The [command guide](../src/spec01/README.md) describes alternate output
paths. Compare the two report files and configuration separately from
metrics. Retain original files and preserve the branch for rollback.
