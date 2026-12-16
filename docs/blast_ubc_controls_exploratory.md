# BLAST-for-Code, UBC Pocket Lattice, and Sprocket Map: Six Controls (Exploratory)

**Date:** 2026-12-16  
**Corpus:** `master_db_b4754035c3_unified_include_vendor.db` (`927` repos, `11,663,346` raw functions) and its 5-language rich non-test sidecar `sfs_index_unified_927.npz` (`699` repos, `990,624` functions; `loc >= 25`, non-test paths, `nz >= 5` of 61 signals, signal sum `>= 12`, across `C/C++`, `Python`, `Go`, `JS/TS`, `Rust`).  
**Status:** Exploratory post-hoc control suite testing the claims first published in GitGalaxy Claim 14 (`gitgalaxy#11155`).

---

## Summary Scorecard

| Initial Claim (Claim 14 v1) | Control | Result | Verdict |
|---|---|---|---|
| **12-bit Core Top-200 (`96.7%`) proves extreme saturation** | **Control A:** `(Lang × 20 LOC bins)` column-shuffled independent null | Real Top-200 = `96.7%` (`H=5.10b`); **Null Top-200 = `96.7%`** (`H=5.30b`; coupling = `0.20b` / `1.15×`) | **Falsified** (marginal base rates + length) |
| **35-bit `$2^{35} \to 49{,}807$` proves extreme compression** | **Control A:** `(Lang × LOC)` independent null | Real = `49,807` (`H=10.03b`, `2^H=1,043`); Null = `65,101` (`H=10.90b`, `2^H=1,911`); coupling = **`0.87b` (`1.83×`)** | **Reframed** (`1.83×` real coupling, not `$2^{35}$`) |
| **Monotonic `rung k -> median LOC` proves complexity climb** | **Control A:** Null `rung k -> median LOC` | Real `39 -> 123` LOC vs. **Null `35 -> 112` LOC** | **Falsified** (coupon-collector length effect) |
| **High-rung positive clustering (`k = 7..9`)** | **Control A:** Real vs. Null counts at `k=7, 8, 9` | Real exceeds null by **`1.5×` (`k=7`), `2.2×` (`k=8`), `5.6×` (`k=9`)** | **Survived** (real heavy-tail co-clustering) |
| **"`79.2%` upward directional ratchet" in git history** | **Control B:** Unconditioned random sample (`N=147` multi-commit funcs in `gitgalaxy/`, no `k_final >= 6` filter) | **`85%` (`125/147`) flat** (`mean k: 3.01 -> 3.05`); steps `18 up / 13 down` (`58.1%`, two-sided `p = 0.47`) | **Falsified** (outcome-conditioning artifact; matches prior `LAT` `71%` and `gitgalaxy` `88%` static findings) |
| **"`cos >= 0.90` = `97.6%` have a cross-repo homolog"** | **Control E:** Real vs. `(Lang × LOC)`-shuffled null best-1 cosine (`100k` pool) | 26-signal skeleton: Real `98.3%` (`med 0.9983`) vs. **Null `98.5%` (`med 0.9975`)** | **Falsified** (dense-space sphere packing) |
| **"Sprocket Map forecasts missing defenses (`54.7%` vs `45.4%`)"** | **Controls C & C2:** Compare against exact **`(Language + LOC)`** marginal rate (`N=1,200` blind evolved pairs) | **`(Lang + LOC)` gets `57.9%` Top-1 (`MRR 0.7494`)**, beating cross-lang (`54.7%`) and all same-lang neighbor variants (`53.1%–55.8%`) overall; neighbors beat `(Lang + LOC)` only on `def_cleanup` (`+10.9 pp`), `def_telemetry` (`+8.2 pp`), `def_sync_locks` (`+7.1 pp`) | **Falsified as general forecaster** (beat global baseline only because global ignored language + LOC) |
| **True-twin / fork / vendored-copy retrieval (`61-signal log1p L1`)** | **Controls F & F2:** `1,000` verified cross-repo twins embedded in a `250,000`-function pool (excl. query repo) | Overall **R@1 = `84.5%`**, **R@10 = `87.9%`** (`100%` at `nz >= 12`). Split by divergence: Exact clones `100%` R@1; **Near-clones / 1–2 patch diffs (`0 < log1p L1 <= 1.0`): `76.7%` R@1, `94.0%` R@10, medRank = 1** | **Survived** (high-precision twin/patch radar) |

---

## 1. Out-of-Distribution Cross-Language Check (5 Train → 37 Unseen Languages)

Before running the null controls, we froze the 5-language pocket dictionaries (`990,624` funcs) and scored **148,323 rich non-test functions** across **37 unseen languages** (`C#`, `Java`, `PHP`, `Dart`, `Zig`, `Fortran`, `Kotlin`, `MATLAB`, `Perl`, `Ruby`, `Swift`, `Objective-C`, `Shell`, `PL/I`, `Tcl`, `ABAP`, `Assembly`, `Crystal`, `Groovy`, `COBOL`, `Scheme`, `AGC Assembly`, `PowerShell`, `Solidity`, `Scala`, `Elixir`, `Haskell`, `Erlang`, `Ada`, `Julia`, `R`, `HLASM`, etc.) using the exact same `loc >= 25`, non-test, `nz >= 5`, `sum >= 12` filter:

| Paradigm (37 Unseen Langs) | Rich Funcs | 12-bit Top-50 *(train 87.1%)* | 12-bit Top-200 *(train 96.7%)* | 12-bit All-Seen *(1,631)* | 35-bit Top-915 *(train 78.6%)* | 35-bit All-Seen *(49.8k)* |
|---|---:|---:|---:|---:|---:|---:|
| Scripting/Dynamic | 30,842 | 80.7% | 93.3% | 99.49% | 40.8% | 78.0% |
| Scientific/Numeric | 14,473 | 69.4% | 92.3% | 99.96% | 34.8% | 78.8% |
| Mainframe/ERP | 2,999 | 67.1% | 90.6% | 98.37% | 18.1% | 62.8% |
| OOP/Managed | 86,118 | 70.7% | 87.7% | 99.68% | 47.8% | 82.9% |
| Systems/Low-Level | 12,232 | 62.2% | 79.0% | 99.52% | 41.9% | 82.0% |
| Functional/BEAM | 1,257 | 45.7% | 61.9% | 99.44% | 35.0% | 80.5% |
| Smart-Contract | 372 | 56.5% | 59.1% | 100.00% | 6.2% | 36.8% |
| **All 37 Unseen Languages** | **148,323** | **71.6%** | **88.4%** | **99.63%** | **43.8%** | **80.9%** |

The apparent `99.63%` 12-bit coverage motivated Control A: `1,631 / 4,096` already occupies `39.8%` of the entire 12-bit hypercube (including `100%` of `k=1`, `81.8%` of `k=2`, and `63.6%` of `k=3`), while the 35-bit Top-915 drop (`78.6% -> 43.8%`) reflected paradigm-specific secondary signals (`def_encapsulation`, `def_freeze_hits`, `arch_scientific`, `arch_ipc`).

---

## 2. Control A — Language- & Length-Matched Independent Null Model

All `990,624` training functions were stratified into `100` `(language_family × 20 LOC quantile)` bins. Within each stratum, each of the 35 universal signal columns was independently permuted across functions (averaged over 3 seeds), preserving exact per-language, per-LOC marginal firing rates while destroying all inter-signal coupling.

| Space | Metric | Real (`990k`) | Length-Matched Null (3-seed avg) | Coupling / Ratio |
|---|---|---:|---:|---|
| **35-bit UBC** | Unique pockets | `49,807` | `65,101` | — |
| **35-bit UBC** | Pockets `>= 100` funcs | `915` (`78.6%`) | `1,060` (`73.1%`) | — |
| **35-bit UBC** | Top-100 coverage | `53.0%` | `43.7%` | `+9.3 pp` |
| **35-bit UBC** | Entropy `H` (`2^H` effective pockets) | `10.03 bits` (`1,043`) | `10.90 bits` (`1,911`) | **`0.87 bits` (`1.83×`)** |
| **12-bit Core** | Unique pockets | `1,631` | `1,722` | — |
| **12-bit Core** | Top-50 / Top-200 coverage | `87.1%` / `96.7%` | `86.6%` / `96.7%` | `+0.5 pp` / `0.0 pp` |
| **12-bit Core** | Entropy `H` (`2^H` effective pockets) | `5.10 bits` (`34.2`) | `5.30 bits` (`39.3`) | **`0.20 bits` (`1.15×`)** |

**Rung `k` vs. Median LOC & High-Rung Tail (Real vs. Length-Matched Null):**

| Rung `k` | Real `N` | Null `N` | Real / Null Ratio | Real medLOC | Null medLOC |
|---:|---:|---:|---:|---:|---:|
| `k = 2` | 190,528 | 188,572 | `1.01×` | 41 | 41 |
| `k = 4` | 251,378 | 262,126 | `0.96×` | 53 | 54 |
| `k = 6` | 41,735 | 40,791 | `1.02×` | 62 | 63 |
| `k = 7` | 17,456 | 11,577 | **`1.51×`** | 80 | 72 |
| `k = 8` | 5,106 | 2,299 | **`2.22×`** | 85 | 87 |
| `k = 9` | 1,395 | 249 | **`5.60×`** | 123 | 112 |

---

## 3. Control B — Unbiased Random-Function Longitudinal Git History

Claim 14 v1 traced `43` functions in `gitgalaxy/` conditioned on `k_final >= 6`, finding a `79.2%` upward transition rate (`19 up / 5 down`). To remove outcome-conditioning bias, we drew a random sample of **`147` multi-commit non-test Python functions** (`loc >= 15`, `>= 5` commits touching the file, **no filter on final rung `k`**) and replayed their commit history (up to 30 evenly-spaced snapshots per file):

- **Mean rung `k`:** `3.01 -> 3.05` (while mean LOC grew `60.1 -> 95.6` and mean branches grew `15.5 -> 25.3`).
- **Net Birth → HEAD:** `125` flat (`85.0%`), `14` grew, `8` shrank (`63.6%` upward among changed; two-sided binomial `p = 0.29`).
- **Step transitions:** `18` up, `13` down, `1` sideways (`58.1%` upward; two-sided binomial `p = 0.47`).
- **Interpretation:** Consistent with earlier `temporal-crucible` findings (`LAT`: `71%` static; `gitgalaxy` eras: `88%` never change shape), typical functions grow in size and branch count while staying inside their birth binary pocket. The `79.2%` upward ratchet was an artifact of conditioning on `k_final >= 6`.

---

## 4. Controls C & C2 — Sprocket Map vs. `(Language + LOC)` Baselines

On `N = 1,200` blind mid-lattice evolved pairs (`A -> B`, `A` at `k = 3..6` with `>= 1` cure, `B` a same-name cross-repo sibling adding exactly 1 new cure from `{def_safety, def_cleanup, def_sync_locks, state_bailout_hits, def_telemetry, bitwise_ops}`, excluding both repos and function name):

| Predictor | Top-1 | Top-2 | MRR | `safety` | `bailout` | `cleanup` | `telemetry` | `locks` | `bitwise` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `M0`: Global Base Rate *(all langs pooled)* | `42.2%` | `74.8%` | `0.6586` | `50.1%` | `1.3%` | `4.8%` | `0.0%` | `0.0%` | `100.0%` |
| `M1`: 25 Random `(Lang + LOC)` Peers *(no vector)* | `53.8%` | `74.8%` | `0.7154` | `71.5%` | `68.6%` | `27.0%` | `3.1%` | `1.3%` | `69.2%` |
| **`M2`: Exact `(Lang + LOC)` Rate** *(no vector)* | **`57.9%`** | **`80.1%`** | **`0.7494`** | **`83.9%`** | **`70.2%`** | `20.7%` | `11.5%` | `0.0%` | `72.2%` |
| `M3`: Cross-Lang `skel26` Cosine *(Claim 14 v1)* | `54.7%` | `76.3%` | `0.7238` | `70.7%` | `57.2%` | `28.7%` | `21.5%` | `6.5%` | `73.0%` |
| `M3a`: Same-Lang `skel26` Cosine | `55.8%` | `77.8%` | `0.7323` | `72.6%` | `58.4%` | `29.5%` | `16.4%` | `4.3%` | **`74.1%`** |
| `M3b`: Same-Lang `mask52` Cosine | `53.1%` | `76.8%` | `0.7169` | `73.7%` | `55.3%` | `30.4%` | `13.1%` | `4.3%` | `64.4%` |
| `M3c`: Same-Lang `mask52` IDF Cosine | `53.8%` | `77.3%` | `0.7214` | `74.9%` | `55.3%` | **`31.6%`** | **`19.7%`** | `4.3%` | `63.7%` |
| `M3d`: Same-Lang `mask52` L1 Distance | `54.5%` | `77.8%` | `0.7252` | `70.1%` | `62.1%` | `27.0%` | `16.4%` | **`7.1%`** | `71.6%` |

Conditioning on `(Language + LOC)` alone beats every structural-neighborhood variant overall. Structural neighbors only add lift over `(Lang + LOC)` on rarer, domain-specific cures (`def_cleanup` `+10.9 pp`, `def_telemetry` `+8.2 pp`, `def_sync_locks` `+7.1 pp`).

---

## 5. Control E — Cross-Repo Cosine Density Calibration

Comparing `1,500` queries against a `100,000`-function cross-repo pool for both **Real** vectors and **`(Lang × LOC)`-shuffled Null** vectors:

| Representation | Real `med_best1` | Null `med_best1` | Real `>= 0.90` | Null `>= 0.90` | Real `>= 0.98` | Null `>= 0.98` |
|---|---:|---:|---:|---:|---:|---:|
| **35-signal UBC (Z-cos)** | `0.9900` | `0.9842` | `93.3%` | `92.7%` | `62.5%` | `54.3%` |
| **26-signal Skeleton (Z-cos)** | `0.9983` | `0.9975` | `98.3%` | `98.5%` | `83.2%` | `81.3%` |

Unconstrained `cos >= 0.90` (or even `0.98`) in a dense 100k–990k Z-scored space is matched by scrambled null vectors and therefore cannot be used as evidence of true structural homology.

---

## 6. Controls F & F2 — True-Twin Retrieval in a 250k Cross-Repo Pool

Embedding `1,000` verified cross-repo true twins (same non-generic name `len >= 10`, distinct repos, same language, `LOC` within `1.5×`) into a `250,000`-function reference pool (excluding the query's repo):

| Metric | R@1 | R@10 | MRR | Med Rank | R@1 (`nz 5–7`) | R@1 (`nz 8–11`) | R@1 (`nz 12+`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`61_full_log1p_L1`** *(winner)* | **`84.5%`** | **`87.9%`** | **`0.8564`** | **`1`** | `81.9%` | **`89.9%`** | **`100.0%`** |
| `61_full_z_cos` | `82.8%` | `85.5%` | `0.8372` | `1` | `80.6%` | `87.2%` | `100.0%` |
| `35_ubc_log1p_L1` | `81.7%` | `85.5%` | `0.8298` | `1` | `80.0%` | `84.9%` | `100.0%` |
| `35_ubc_z_cos` | `81.2%` | `84.2%` | `0.8228` | `1` | `79.7%` | `83.9%` | `100.0%` |
| `61_full_idf_cos` | `80.0%` | `83.3%` | `0.8125` | `1` | `77.1%` | `85.9%` | `100.0%` |

**Control F2 — Exact Clones vs. Diverged/Patched Forks (`61_full_log1p_L1`, `250k` pool):**

| Divergence Tier (`N = 1,000`) | Share | R@1 | R@10 | R@100 | Med Rank | MRR |
|---|---:|---:|---:|---:|---:|---:|
| **Exact clones** (`raw L1 == 0`) | `69.5%` | **`100.0%`** | **`100.0%`** | `100.0%` | `1` | `1.0000` |
| **Near-clones / 1–2 patch diffs** (`0 < log1p L1 <= 1.0`) | `11.6%` | **`76.7%`** | **`94.0%`** | `99.1%` | **`1`** | `0.8301` |
| **Moderate forks** (`1.0 < log1p L1 <= 3.0`) | `8.7%` | `29.9%` | `49.4%` | `73.6%` | `12` | `0.3747` |
| **Heavy forks** (`log1p L1 > 3.0`) | `10.2%` | `2.9%` | `7.8%` | `12.7%` | `6,983` | `0.0417` |

---

## 7. Reconciliation with Applied Audits (CardDemo & GitGalaxy)

These controls separate two genuinely distinct operating regimes:
1. **Shared-lineage twin/patch radar (`L1 <= 1.0`):** Statistically airtight at massive scale (`94.0%` R@10 out of `250,000` even for *modified* near-clones). This is the mechanism behind high-precision vendored-library and port-drift findings.
2. **Unrelated-codebase outlier triage (CardDemo `#156`, GitGalaxy `#11143–#11146`):** Not an automated statistical forecaster (Control C2) and not an evolutionary progression ladder (Control B), but a fast **human-in-the-loop outlier flashlight** — surfacing extreme high-complexity, zero-defense functions (where Control A confirms `2.2×–5.6×` defensive co-clustering and Control C2 confirms lift on `cleanup`/`telemetry`/`locks`) alongside concrete hardened peer examples for inspection.
