---
date: 2027-01-01
title: Do the curl function-shape and keyword-grammar results survive the newer engine? (exploratory)
type: exploratory
status: scored
verdict: n/a
theme: natural-history
docs: docs/curl_recheck_shape.md; docs/curl_recheck_calls.md
links: temporal-crucible#205
takehome: On the same 105 curl snapshots, the newer engine gives only 9.8% of functions the same set of keyword signals as before, yet shape dynamics barely move (old functions change 0.70x as often as young ones under both; 55% and 57% never change shape). Claims that failed on curl still fail. Same repo and history, so this rules out an engine artefact and is not new evidence.
---

## Question

The engine reads keywords very differently now. Do curl's function-shape and keyword-grammar results still hold?

## Why we asked

The call-network re-check covered calls only. The shape studies depend on keywords, which changed more.

## What we did

Rebuilt the studies' curl database from the 105 new scans and ran the studies' own code on both versions: LIFE, SIG, SFS,
LAT-M, LAT-F, GR, FORT-V and FIXK.

## What we found

- **Held:** function life, older functions changing less, most functions never changing shape, drift in a few bursts.
- **Still failing:** shape or grammar as a predictor of regressions or CVE fixes.
- **Still passing, with a caveat:** CVE fixes have a keyword signature, but its signals vary with label and engine. Only the
  loss of `encapsulation` is in every version.

## Take-home

The shapes changed; how they behave over time did not.

## What it changed

- No registered verdict moves.
- The earlier call re-check was renamed from "CGR-curl", because CGR is already another study.
- Telling projects apart by shape (SFS-H1, SIG-H1) still needs the other repos rescanned.
