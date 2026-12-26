---
date: 2026-12-16
title: BLAST-for-Code, UBC pocket lattice, and Sprocket Map: six controls (exploratory)
type: exploratory
status: scored
verdict: n/a
theme: fingerprints
ids:
docs: docs/blast_ubc_controls_exploratory.md
links: gitgalaxy#11155; gitgalaxy#11147
takehome: Language- and length-matched controls falsify binary 12-bit pocket saturation (null also hits 96.7% Top-200), the 79% git-history ratchet (unconditioned random functions are 85% flat, p=0.47), unconstrained cos>=0.90 homology (null hits 98.5%), and general next-cure forecasting (language+LOC alone beats all neighbor models at 57.9% vs 55.8%); what survives is 61-signal log1p L1 true-twin/patch retrieval (84.5% R@1 in 250k; 94.0% R@10 on modified near-clones) and 2.2x-5.6x defensive co-clustering in the extreme high-rung tail (k=8..9).
---

## Question

Do the cross-language UBC pocket lattice, monotonic complexity climb, git-history upward ratchet, `cos >= 0.90` homolog coverage, and blind next-hardening forecasts reported in GitGalaxy Claim 14 (`gitgalaxy#11155`) survive language-matched, length-matched, and outcome-unconditioned controls?

## Why we asked

Claim 14 v1 reported striking large-scale numbers on `990,624` rich non-test functions (`96.7%` in 200 12-bit pockets, `49,807` of `$2^{35}$` 35-bit pockets, `97.6%` with a `cos >= 0.90` cross-repo homolog, `54.7%` vs `45.4%` next-cure forecast, and a `79.2%` upward git-history ratchet on `43` `k >= 6` functions). Before building product features or claiming a universal evolutionary law, we tested each claim against proper null models and an out-of-distribution 37-language check.

## What we did

Exploratory post-hoc control suite on `master_db_b4754035c3_unified_include_vendor.db` (`11.66M` raw functions, `927` repos) and its 5-language sidecar (`990,624` rich non-test functions):
- **OOD 37-Language Check:** Froze the 5-language pockets and scored `148,323` rich non-test functions across `37` unseen languages.
- **Control A (Null Model):** Stratified all `990,624` functions into `100` `(language × 20 LOC quantile)` bins and independently permuted each of the 35 universal signal columns (3 seeds).
- **Control B (Unbiased Git History):** Replayed `147` randomly sampled multi-commit functions in `gitgalaxy/` (`loc >= 15`, `>= 5` file commits) with **no** filter on final rung `k`.
- **Controls C & C2 (Forecast Baselines):** Evaluated `N = 1,200` blind mid-lattice evolved pairs against exact `(Language + LOC)` marginal rates (zero structural signals) vs. cross-language and same-language 26-signal / 52-signal Cosine, IDF, and L1 neighbors.
- **Control E (Cosine Density):** Compared best cross-repo cosine similarity (`100k` pool) between real vectors and `(Lang × LOC)`-shuffled null vectors.
- **Controls F & F2 (True-Twin Discriminability):** Embedded `1,000` verified cross-repo twins into a `250,000`-function pool across 5 distance metrics, then split by divergence (`raw L1 == 0` exact clones vs. `0 < log1p L1 <= 1.0` patched near-clones vs. moderate/heavy forks).

## What we found

Exploratory results (full tables in `docs/blast_ubc_controls_exploratory.md`):
- **Falsified (12-bit saturation & length climb):** The length-matched independent null gets the exact same **`96.7%` Top-200** (`86.6%` vs `87.1%` Top-50; only `0.20 bits` / `1.15×` coupling) and reproduces the monotonic `rung k -> median LOC` curve (`35 -> 112` vs real `39 -> 123`). On 35-bit pockets, true coupling is a modest **`0.87 bits` (`1.83×`)**, not `$2^{35}$`.
- **Falsified (upward git ratchet):** Removing the `k_final >= 6` filter yields **`85.0%` (`125/147`) completely flat** functions (`mean k: 3.01 -> 3.05`) and `18 up / 13 down` (`58.1%`, `p = 0.47`) — matching earlier `temporal-crucible` `LAT` (`71%` static) and `gitgalaxy` eras (`88%` static) findings.
- **Falsified (`cos >= 0.90` homology):** Scrambled null vectors hit `98.5%` at `cos >= 0.90` (`med_best1 = 0.9975`) on the 26-signal skeleton due to dense-space packing.
- **Falsified (general next-cure forecaster):** Exact **`(Language + LOC)` gets `57.9%` Top-1 (`MRR 0.7494`)**, beating cross-language Sprocket Map (`54.7%`) and every same-language neighbor variant (`53.1%–55.8%`) overall. Structural neighbors only beat `(Lang + LOC)` on rarer cures (`def_cleanup` `+10.9 pp`, `def_telemetry` `+8.2 pp`, `def_sync_locks` `+7.1 pp`).
- **Survived (high-precision twin/patch radar):** `61-signal log1p L1` ranks verified cross-repo twins **#1 `84.5%` of the time** out of `250,000` functions (`100%` at `nz >= 12`). Even for **modified near-clones (`0 < log1p L1 <= 1.0`)**, it achieves **`76.7%` R@1 and `94.0%` R@10 (median rank 1)**.
- **Survived (extreme-tail co-clustering):** Real code has **`1.5×` (`k=7`), `2.2×` (`k=8`), and `5.6×` (`k=9`)** more heavily hardened functions than the length-matched independent null predicts.

## Take-home

GitGalaxy's 61-signal `log1p L1` fingerprint is a high-precision **shared-lineage twin/patch radar** (`94%` Top-10 out of `250k` even after 1–2 patch diffs) and a fast **extreme-outlier audit flashlight** for human/agent inspection, not a universal binary lattice law, an evolutionary progression ladder, or a general next-cure oracle over `(Language + LOC)`.

## What it changed

Revises GitGalaxy Claim 14 (`docs/wiki/03-14-blast-for-code-ubc-lattice-evolution.md`) to retire the falsified binary-lattice, `cos >= 0.90`, upward-ratchet, and general-forecaster claims, and refocuses `gitgalaxy#11147` on `61-signal log1p L1` twin/patch detection plus extreme zero-defense outlier triage.
