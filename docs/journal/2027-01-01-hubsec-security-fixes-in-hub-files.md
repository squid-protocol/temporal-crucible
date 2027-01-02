---
date: 2027-01-01
title: Do security fixes land in files that hold a call hub? (HUBSEC)
type: confirmatory
status: registered
verdict: pending
theme: defect-prediction
ids: HUBSEC-H1
docs: docs/hubsec_hypotheses.md
links: temporal-crucible#205
takehome: Registered, not yet scored. On curl, CVE fixes landed in hub-hosting files about twice as often as other fixes; this tests it on 11 projects not used before.
---

## Question

Are files that hold a heavily called function touched by CVE fixes more often than by other fixes, for similar files?

## Why we asked

The re-measurement of curl with a better call graph raised this from 1.58 to 2.31. One repository can only suggest it.

## What we did

- Registered the claim, test and reading rule in `docs/hubsec_hypotheses.md` before building any call network.
- Two independent design reviews. They found that most of the first security labels were wrong, and the design was changed.
- Simulated the final test on the real fix histories with made-up hubs: 2.8% false alarms, 56% power at an odds ratio of 2.

## What we found

Nothing yet.

## Take-home

Pending.

## What it changed

Pending.
