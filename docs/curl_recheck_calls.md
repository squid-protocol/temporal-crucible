# Curl re-check (calls): do the curl call-network results survive a much better call graph?

**Type:** exploratory (a re-measurement; no registered claim and no new verdict)
**Repeats:** the curl part of CGT (`docs/cgt.md`), CGN (`docs/cgn.md`) and CGK (`docs/cgk.md`), plus the curl row of
`docs/fix_radius_orchestrators.md`
**Tool:** `tools/curl_recheck_calls.py`   **Numbers:** `docs/curl_recheck_calls.json`
**Data:** the same 105 quarterly curl snapshots (`walks/curl_quarterly.json`, 1999-12 to 2025-12), the same fix events
**Engine:** gitgalaxy `9c3dd92235` (v2.14.3 plus two commits), against the studies' cached networks from the older engine

## Why

The engine's C call graph changed a lot between the studies and now. On curl's `lib` and `src`, checked against GCC's own
call graph, recall went from 87.6% (v2.11.0) to 98.8%, and precision from 98.4% to 97.3%. The studies could have been
reading the old engine's gaps. This asks one question: with the repo, dates, labels and statistics held fixed, does
changing the engine change the answer?

**What this is not.** Same repo, same history, same fix labels. A match means the result was not caused by the old
engine's mistakes. It is not independent evidence, and it says nothing about other repos. Registered verdicts do not move.

## What was compared

| arm | engine | how calls are resolved | files | calls in the last snapshot |
|---|---|---|---|---|
| A | old (cached networks) | the studies' name matching | the studies' files | 14,362 |
| B | new | the studies' name matching | same as A | 16,119 |
| **C** | new | the engine's resolved calls | same as A | 15,911 |
| D | new | the engine's resolved calls | plus files the old engine skipped | 17,128 |

The main comparison is A against C. B separates "better extraction" from "better resolution", and D shows what the extra
files do. C and D leave out macro calls, references, and calls the resolver only guessed at.

The registered verdicts pool five repos ("at least 4 of 5"), so they cannot be recomputed from curl alone. Arm A is
therefore the studies' own code on the studies' own curl networks, and its numbers differ from the pooled ones.

**Two fix labels.** The studies used the raw label, whose precision on curl was later measured at **0.63**, under the 0.70
gate in `docs/LABEL_CARD.md`. Every fix-based number is also given on **v3c** (0.80, clears the gate). Read v3c as the
main column and raw as descriptive.

## Results that do not use a fix label

| result | A (old) | C (new) | D (new, more files) | same answer? |
|---|---|---|---|---|
| CGT-1a median share of calls rewired per quarter | 1.4% | 1.3% | 1.2% | yes |
| CGT-1b share of rewiring in the busiest 10% of quarters | 51% | 55% | 57% | yes |
| CGT-1c rewiring burstier than churn (Gini difference, lower bound) | 0.19 (0.07) | 0.21 (0.03) | 0.22 (0.04) | yes |
| CGT-2a more rewiring in release quarters (p) | 0.033 | 0.036 | 0.043 | yes: weak, as before |
| CGT-2b more rewiring when files arrive (rho) | -0.05 | -0.09 | -0.12 | yes: no |
| CGN-A1 top-5% hubs still top-5% after 5 years | 92% | 96% | 96% | yes |
| CGN-A2 hubs that became hubs within 2 years | 49% | 48% | 46% | yes: just under half on curl |
| CGN-A3 popularity percentile of new call targets (chance 50) | 72 | 67 | 69 | yes, a little weaker |
| CGN-B1 directory modularity trend (tau) | 0.04 | -0.01 | -0.03 | yes: flat |
| CGN-B2 cross-file share of calls, first to last | 53% to 74% | 63% to 77% | 63% to 78% | yes, a smaller rise |
| CGN-B3 centralisation trend (tau) | 0.75 | 0.90 | 0.93 | yes, stronger |
| CGN-E1 uncalled private functions deleted sooner (OR) | 1.25 | 1.27 | 1.28 | yes |
| CGK-K1 hubs less decision-dense (OR, claim is below 1) | 1.15 | 1.17 | 1.18 | yes: not supported |
| CGK-K2 callers of many more decision-dense (OR, claim is above 1) | 0.33 | 0.54 | 0.62 | yes: opposite, but weaker |
| CGK-K3 hubs more often public (OR) | 12.1 | 13.7 | 13.7 | yes |

Not evaluable on curl in any arm: CGN-D1 and D2 (2 concurrency functions in A, 15 in C, 21 in D) and CGK-H1.

## Results that use a fix label

Odds ratios; `*` marks the studies' own significance bar for that cell.

| result | A raw | C raw | A v3c | C v3c | D v3c | same answer? |
|---|---|---|---|---|---|---|
| CGN-C1 files in call cycles get later fixes | 1.76* | 1.78* | 1.96* | 1.81* | 1.84* | yes |
| CGN-C3 highly coupled files get later fixes | 1.63* | 1.64* | 1.54* | 1.63* | 1.93* | yes |
| CGN-C2 duplicated wiring gets later fixes | 0.48 | 0.49 | 0.38 | 0.41 | 0.42 | yes: opposite |
| CGN-C4 coupled files' fixes are more often regressions | 0.96 | 1.04 | 0.92 | 0.99 | 1.01 | yes: no |
| CGT-4 rewired files get later fixes | 3.00 | 3.10 | 2.93 | 3.12 | 2.99 | yes |
| ... within file-size bands (post hoc) | 1.27 | 1.29 | 1.36 | 1.44 | 1.44 | yes, much smaller |
| ... and prior fixes (post hoc, new here) | 1.17 | 1.17 | 1.24 | 1.31 | 1.30 | yes, small |
| CGK-F7 regression fixes in cyclic files | 0.79* | 0.74* | 0.67* | 0.54* | 0.52* | yes: fewer |
| CGK-F8 extrinsic fixes in cyclic files | 0.61* | 0.64* | 0.50* | 0.45* | 0.42* | yes: fewer |
| CGK-F10 regression fixes in peripheral files | 1.24* | 1.37* | 1.24 | 1.50* | 1.46* | yes |
| **CGK-F11 extrinsic fixes in peripheral files** | 1.32* | 1.10 | 1.34* | 1.22 | 1.26 | **lost** |
| **CGK-F1 CVE fixes in files that host a hub** | 1.52 | 1.92* | 1.58 | 2.31* | 2.12* | **new** |

The other F cells (F2 to F6, F9) miss the bar in A. Under v3c, F6 passes in C and D, and F2 and F5 pass in D only.
F cells compare a fix class with `other-fix` at equal file size, so the label changes the comparison group.

- **F1 is a lead, not a finding.** It was found by looking, on one repo. On the raw label it misses the bar in D
  (1.66, z 2.8). It should be registered and tested on repos this has not seen.
- **CGT-3, which fixes rewire calls** (the same 597 sampled commits, rescanned). CVE fixes rewire more often than other
  fixes in both engines (37% vs 16% before, 39% vs 18% now; OR 4.0, 3.5), and extrinsic fixes least (8% in both). The
  registered directions (3a and 3b) still fail on curl. On v3c the answer is the same with half the `other-fix` sample (59).

## Functions that call many others

Same scripts (`tools/fixgraph/study2.py`), curl at pool head `a0c990c819`, commits since 2021, old engine `981e9ec`.

| measure | old | new |
|---|---|---|
| orchestrators (fan-in under 8, fan-out 8 or more): fixes against size and complexity | 1.21x (1.10-1.35) | 1.21x (1.10-1.34) |
| the same, any commit (no fix label) | 1.30x (1.19-1.42) | 1.29x (1.18-1.41) |
| fan-out, partial rho with fixes | +0.08 | +0.09 |
| fan-in, partial rho with fixes | 0.00 | +0.01 |
| fix radius within 2 calls, against the directory-matched null | 47% vs 31% | 48% vs 32% |

It replicates. The fix row uses that study's own subject-keyword label, whose precision is not published, so it is
descriptive. The label-free row carries the result: these functions change more, which does not show they are buggier.

## Keyword traits by network position (CGK-KS)

Of the 16 traits marked in A, 9 are marked the same way in C, 7 drop out and none reverse; 3 are new. This is the part
most exposed to the engine change, because the keyword rules were rewritten too. Arm C mixes both changes, so a lost
trait cannot be pinned on the call graph.

## Reading

- The main curl results were not artefacts of the old call graph: stable hubs, growing centralisation, bursty rewiring,
  and more later fixes in cyclic and coupled files.
- Arms B and C agree closely. For these statistics on C code, the studies' simple name matching was good enough.
- One fix-location result did not survive (F11) and one appeared (F1). Cells that close to the bar are sensitive to the
  engine version.

## Limits

- One repo, one language, and the data that suggested the results.
- Many cells were compared and nothing is corrected across the whole table; `*` is each study's own bar.
- The v3c label has 0.80 precision on 25 audited commits, and it only filters the `other-fix` class.
- Calls through function pointers are mostly unresolved in every arm.
- Not repeated: CGT-5 (identifying a project by its network, which needs other repos), REW and NM-G.
- The GCC comparison quoted under *Why* was a separate one-off check; its script is not in this repo.

## Reproducing

`python tools/curl_recheck_calls.py --help` lists the steps. The scans and merged database (about 0.9 GB) are kept beside the
original CGT caches in `cgt-study/cgr-curl/`, not in git.
