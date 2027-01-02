---
date: 2027-01-01
title: Do security fixes land in files that hold a call hub? (HUBSEC)
type: confirmatory
status: scored
verdict: not-supported
theme: defect-prediction
ids: HUBSEC-H1
docs: docs/hubsec_hypotheses.md; docs/hubsec.md
links: temporal-crucible#205
takehome: In seven C and C++ projects not used before, files touched by CVE fixes did not host a heavily called function more often than files touched by other fixes (OR 0.83, 95% interval 0.61 to 1.14). Curl's twofold lead did not generalise.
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

- **Not detected:** odds ratio 0.83 [0.61, 1.14]. Every sensitivity is below 1.
- Four of 11 projects were dropped by the gates: three on label quality, PHP on scan completeness.
- With hubs as the top 0.5%, the sign is reversed and clear of 1: 0.59 [0.43, 0.81]. That is a sensitivity, not a finding.

## Take-home

Curl's "security fixes land in hub files" is not a general rule. Do not use hubs to point at likely security fixes.

## What it changed

- The curl lead is closed as a general claim.
- Two lessons: fuzzing markers and release commits pass for security fixes, and branch copies inflate fix counts.
