---
date: 2027-01-01
title: Do the curl call-network results survive a much better call graph? (exploratory)
type: exploratory
status: scored
verdict: n/a
theme: natural-history
docs: docs/curl_recheck_calls.md; docs/cgt.md; docs/cgn.md; docs/cgk.md; docs/fix_radius_orchestrators.md
links: temporal-crucible#90; temporal-crucible#92
takehome: Re-measured on the same 105 curl snapshots with a much more complete call graph, the main call-network results hold (stable hubs, growing centralisation, more later fixes in cyclic and coupled files), also on the stricter v3c fix label; one fix-location cell was lost and one new lead appeared. Same repo and history, so this rules out an engine artefact and is not new evidence.
---

## Question

The engine's C call graph is far more complete than when CGT, CGN and CGK ran. Do their curl results still hold?

## Why we asked

The owner asked for it. Against GCC on curl, call recall rose from 87.6% to 98.8%, so the old results could have
reflected missing calls.

## What we did

Rescanned the same 105 quarterly curl snapshots with gitgalaxy `9c3dd92235` and ran the studies' own scorers on the old
and new networks. Three new networks separate better extraction, better resolution and newly scanned files. Every
fix-based number is given on the raw label (0.63 precise on curl, under the 0.70 gate) and on v3c (0.80). The curl part
of the orchestrator study was repeated too.

## What we found

- **Held:** hubs still central after five years (92%, now 96%), centralisation (tau 0.75, now 0.90), rare and bursty
  rewiring, and more later fixes in cyclic files (v3c OR 1.96, now 1.81) and coupled files (1.54, now 1.63).
- **Held:** functions that call many others change more than their size predicts (1.30x, now 1.29x, with no fix label).
- **Still failing:** every claim that failed on curl before.
- **Lost:** extrinsic fixes landing in peripheral files. **New lead:** CVE fixes landing in files that host a hub.
- **Keyword traits by position:** 9 of 16 held, 7 dropped out, none reversed.

## Take-home

The main curl call-network results were not artefacts of the old engine. This is a re-measurement on the same history,
not independent confirmation.

## What it changed

- No registered verdict moves.
- CVE fixes in hub-hosting files is a candidate to register on unseen repos.
- Cells near their bar should be re-measured when the engine changes; keyword-based traits need it most.
