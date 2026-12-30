# Do keyword-rosetta language shifts find the same function in translated DOOM ports? (Exploratory)

**Date:** 2026-12-30
**Status:** Exploratory. The analysis plan was written before any matching was scored, but it was not registered here and had no outside design review.
**Pins:** gitgalaxy `cde4b8ce39` for both sides, keyword-rosetta `247a2a8`, DOOM port pins from `doom-dna` (`manifest/RUN_PINS.json`).

## Design

- **Query and pool:** each `linuxdoom` C function of at least 6 lines is ranked against every function of at least 6 lines in the port's main language.
- **Truth:** the DOOM-E22 `name_hyb` key, which the matcher never sees, kept only where exactly one port function carries the key. 2,809 pairs in 7 ports. `doomf77` (Fortran) has 5 name matches and is not scored.
- **Vector:** `log1p` of per-function signal counts, L1 distance. Identifier-case, name-length, tab/space and derived columns are dropped. Ties score their expected hit rate.
- **Corpus shift (primary):** query + mean(port-language probes) - mean(C probes), over the 13 keyword-rosetta probe functions.
- **Controls:** chance; function length; the shift of each other port language, averaged; the mean shift from the port's own true pairs, fitted on half of the C files and scored on the other half (an upper reference for one fixed shift per port).
- **Rule set beforehand:** supported if the corpus shift beats both no correction and the wrong-language shift on macro top-10, with 95% intervals (bootstrap by C file within port) above zero.

## Results (mean of the 7 ports)

| arm | top-1 | top-10 | top-1, with size | top-10, with size |
|---|---:|---:|---:|---:|
| chance | 0.1% | 1.2% | | |
| length only | 0.6% | 5.2% | | |
| no correction | 10.9% | 32.9% | 19.2% | 47.7% |
| **corpus shift** | **11.0%** | **34.6%** | **20.0%** | **50.0%** |
| wrong-language corpus shift | 10.4% | 32.1% | 19.0% | 47.7% |
| corpus ridge map from the 13 probe pairs | 11.7% | 34.0% | 20.5% | 49.7% |
| shift from the port's own pairs (held-out half) | 14.4% | 41.9% | 27.4% | 60.6% |

"With size" adds log length, argument count and complexity to the signals (secondary).

| contrast (signals only) | top-10, points | top-1, points |
|---|---:|---:|
| corpus shift - no correction | +1.7 [+0.9, +2.5] | +0.1 [-0.5, +0.7] |
| corpus shift - wrong-language shift | +2.5 [+1.5, +3.4] | +0.5 [-0.1, +1.2] |
| own-pairs shift - no correction | +9.1 [+7.1, +11.1] | +3.5 [+1.9, +5.0] |

Top-10 by port, signals only:

| port | language | pairs | pool | raw | corpus shift | wrong-language shift | own-pairs shift |
|---|---|---:|---:|---:|---:|---:|---:|
| `gore` | go | 505 | 803 | 37.5% | 39.4% | 37.4% | 56.8% |
| `doom-scheme` | scheme | 447 | 647 | 22.0% | 29.5% | 21.1% | 25.2% |
| `doo-cr` | crystal | 543 | 640 | 48.5% | 47.3% | 47.1% | 55.8% |
| `dartdoom` | dart | 316 | 575 | 41.8% | 41.6% | 38.0% | 45.7% |
| `mochadoom` | java | 396 | 1,715 | 32.9% | 34.9% | 33.7% | 42.0% |
| `kocoa-doom` | kotlin | 389 | 1,645 | 19.5% | 18.9% | 18.5% | 29.8% |
| `managed-doom` | csharp | 213 | 947 | 27.8% | 30.6% | 28.8% | 38.2% |

The rule set beforehand is met, by a small margin.

## Post hoc checks (not in the plan)

- **Fragile:** 4 of 7 ports improve. Without `doom-scheme` (+7.6 points) the gain is +0.8 [+0.1, +1.5]. Resampling ports instead of files gives [-0.1, +4.0].
- **Why the gain is small:** the corpus shifts have a total size of 0.5 to 3.1; the real C-to-port shifts have 4.7 to 7.8. The largest real shifts are mostly lost pointers and macros, where the corpus shows about zero. keyword-rosetta plants equal counts in every language on purpose, so most of the shift is absent by design.
- **Scoring check:** with the answer key shuffled, top-10 falls to 0.0% to 2.0%, about chance.

## Limits

- Only functions whose name survived translation are scored.
- The ports are not independent: `kocoa-doom` derives from `mochadoom`, and `gore` was converted from `doomgeneric` by a tool (ccgo) and then cleaned up by hand. All seven are one program.
- The own-pairs shift may be specific to a port rather than to its language.
- GitGalaxy Claim 14's "3.5x-5.0x MRR" for learned Rosetta transforms was not reproduced. No code or data behind it was found, so this is not a like-for-like refutation.

Scripts, scans, the plan and full output are on `melek`, outside git: `/srv/storage_16tb/projects/doom-rosetta-shift-work` (plan SHA-256 begins `6f5c92c10848`).
