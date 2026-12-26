---
title: Pilot regressions
date: 2026-12-26
tags: [type/reference, domain/validation]
---
# Pilot regressions

Run `python -m unittest discover -s tests/spec01 -v` from the root in the
pilot environment. These invented cases need no literature or service.

The trace tests perturb one attribute at a time. The pilot also compares
the first measured run with a second build in an empty directory. Use
`cmp` on both evidence files and on configuration.json, report.json and
report.md. Only metrics.json and the physical database layout are volatile
in the same checkout and pinned environment.
