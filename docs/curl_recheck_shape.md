# Curl re-check (shape): do the function-shape and keyword-grammar results survive the newer engine?

**Type:** exploratory (a re-measurement; no registered claim and no new verdict)
**Repeats, on curl only:** LIFE, SIG, SFS, LAT-M, LAT-F, GR, FORT-V and FIXK
**Companion:** `docs/curl_recheck_calls.md` (the call-network half)
**Tool:** `tools/curl_recheck_shape.py`   **Numbers:** `docs/curl_recheck_shape.json`
**Engines:** the studies' own curl database (old) against gitgalaxy `9c3dd92235` (new), on the same 105 quarterly snapshots

## Why

A function's "shape" is the set of keyword signals found in it. The newer engine reads keywords very differently: in the last
curl snapshot, **only 9.8%** of 4,537 matched functions have the same set of signals present under both engines. If shapes
changed that much, results built on them might have changed too.

**What this is not.** Same repo, same history, same fix labels. A match rules out an engine artefact. It is not independent
evidence. Registered verdicts do not move.

Arms: **old**; **new** on the same files; **new, all files** adds the files the old engine skipped (LIFE, SIG, SFS only).
The old arm reproduces the published curl values.

## Results with no fix label

| measure | old | new | new, all files |
|---|---|---|---|
| median function life | 8.0 y | 8.0 y | 8.0 y |
| still present after 5 / 10 years | 65% / 44% | 65% / 44% | 65% / 44% |
| LIFE-H1: young / old death rate | 1.91 [1.40, 2.81] | 1.92 [1.40, 2.82] | 1.78 [1.33, 2.52] |
| LIFE-H2: old / young shape-change rate | 0.70 [0.61, 0.81] | 0.70 [0.61, 0.80] | 0.74 [0.64, 0.85] |
| LIFE-H3: archetype kept | 90% | 91% | 91% |
| function-quarters where the shape changed | 3.9% | 3.5% | 3.5% |
| functions whose shape never changed | 55% | 57% | 57% |
| distinct shapes in the last snapshot | 773 | 513 | 603 |
| shapes needed to cover half the functions | 35 | 27 | 29 |
| SIG-H2: share of all drift in the top 10% of steps | 75% | 72% | 71% |
| SIG-H3: median one-year similarity of a file to itself | 1.000 | 1.000 | 1.000 |
| SFS: median yearly shape retention | 0.72 | 0.73 | 0.73 |
| SFS-H2: retention against name survival (rho) | 0.65 | 0.78 | 0.72 |

LIFE-H1 depends on function names and dates, hardly at all on keywords, so its agreement is expected. The informative rows are
the shape-change, drift and retention ones.

## Results that use a fix label

Raw `other-fix` is 0.63 precise on curl (descriptive only); v3c is 0.80. GR and LAT-M do not use `other-fix` in the rows shown.

| claim | label | old | new | reading |
|---|---|---|---|---|
| LAT-M1: shape moves add to churn when predicting regressions | - | -3.4 pt (void, control failed) | +2.6 pt (lower bound -9.0) | still not supported |
| LAT-M2: half-step edits precede regressions | - | 1.24 [0.00, 4.87] | 1.11 [0.00, 4.27] | 2 events; says nothing |
| LAT-F1: CVE fixes in upper C rungs | raw | 1.08 [0.96, 1.18] | 1.06 [0.95, 1.16] | still not supported |
| | v3c | 1.10 [0.97, 1.23] | 1.08 [0.96, 1.20] | still not supported |
| LAT-F2: fix kinds differ by shape (Cramer's V) | raw | 0.025, p 0.24 | 0.025, p 0.30 | not supported |
| | v3c | 0.036, p 0.09 | 0.032, p 0.56 | not supported |
| GR-H1: crucible keyword grammar holds | - | 7 of 15 signs agree | 2 of 6 | not supported |
| GR-H2: odd grammar, later CVE fix | - | 0.62 | 0.60 | still not supported |
| GR-H3: odd grammar, later regression | - | 1.09 | 1.16 | still not supported |
| FORTV-H1: new guard checks a guarded variable | v3c | 0.92 [0.63, 1.20] | 0.92 [0.63, 1.20] | inconclusive (does not use the engine) |
| FIXK-H1: CVE fixes have their own keyword signature | raw | 3 signals beyond defensive code | the same 3 | passes, same signals |
| | v3c | 3 signals | 2 of those 3 | passes; `pointers` drops out |
| FIXK-H2: regression fixes have a signature | both | none | none | still not supported |

- **FIXK-H1 signals.** Raw, both engines: fewer `encapsulation`, more `pointers`, more `state_mutation`. v3c, old: fewer
  `encapsulation`, more `pointers`, more `structural_boundaries`. v3c, new: the first and last of those.
  So the list depends on the label as much as on the engine. Only the `encapsulation` loss is in all four.
- **Yearly turnover against fix mix** (26 years, no interval, descriptive). Regression share, v3c: rho -0.23, now -0.39.
  CVE share: -0.17, now -0.37. Extrinsic share: 0.20, now 0.28. Same signs, larger sizes.

## Limits

- **Curl alone.** SFS-H1 and SIG-H1 (telling projects apart) need other repos on the same engine and were not run. LAT-M's
  leave-one-repo-out half means nothing with one repo and is ignored; its JSON rows still show it as +0.0.
- **GR-H1 compares different pairs.** Each engine learns its grammar from its own scan of language-crucible, and only 6 of the
  new pairs could be checked on curl (15 before). Columns the old scan lacks were left out of both arms.
- **FIXK and LAT-F run the engine's keyword patterns on the diff**, without the newer engine's scope and line filters, so they
  test its patterns and not its full output. `struct_closures` (both arms) and `struct_generics` (new arm) were unavailable to
  LAT-F.

## Reading

**What a function's shape is changed a lot; how shapes behave over time did not.** On curl, old functions still change less
than young ones, most functions never change shape, and drift still comes in a few bursts. Claims that failed on curl still
fail. The one label-based pass, FIXK-H1, still passes, but its list of signals should not be quoted beyond the
`encapsulation` loss.
