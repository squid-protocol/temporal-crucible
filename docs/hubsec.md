# HUBSEC: do security fixes land in files that hold a call hub?

**Verdict: HUBSEC-H1 not detected.** Odds ratio **0.83**, 95% interval **0.61 to 1.14**, seven C and C++ projects.
**Registration:** `docs/hubsec_hypotheses.md`   **Numbers:** `docs/hubsec_result.json`   **Scorer:** `tools/hubsec_eval.py`
**Scored once:** 2027-01-01, at commit `2a32e0e`

## Answer

On curl, CVE fixes landed in files that host a heavily called function about twice as often as other fixes (2.31). In
seven projects not used before, they did not. The interval leaves room for a small effect (up to 1.14) and excludes one the size
of curl's.

The test was more sensitive than the simulation suggested. Hubs were more common in the files being fixed, so 139 CVE fixes were
expected to touch a hub file, against about 48 in the simulation.

## Per project

| project | CVE fixes | other fixes | odds ratio | 95% interval |
|---|---|---|---|---|
| FFmpeg | 276 | 4,646 | 0.92 | 0.37 to 2.27 |
| Vim | 226 | 1,179 | 1.01 | 0.57 to 1.81 |
| GPAC | 199 | 3,630 | 0.82 | 0.48 to 1.40 |
| tcpdump | 137 | 91 | no estimate (an empty cell) | |
| radare2 | 121 | 6,772 | 0.70 | 0.28 to 1.70 |
| FreeRDP | 108 | 1,872 | 0.30 | 0.02 to 4.04 |
| libtiff | 58 | 350 | 0.15 | 0.03 to 0.68 |

Vim and GPAC carry most of the information (106 of the 139 expected). With any one project left out, the estimate stays
between 0.72 and 0.88.

Dropped by the gates: ImageMagick, libpng and Suricata (label precision), PHP (completeness, by a narrow margin). With PHP added back
the answer is the same: 0.83 [0.61, 1.14].

## Sensitivities

| change | odds ratio | 95% interval |
|---|---|---|
| S1 every unit weight 1 | 0.87 | 0.67 to 1.14 |
| S2 name-matched calls | 0.82 | 0.60 to 1.12 |
| S3 hubs as the top 2% | 0.91 | 0.71 to 1.17 |
| S3 hubs as the top 0.5% | **0.59** | **0.43 to 0.81** |
| S4 size deciles | 0.79 | 0.56 to 1.11 |
| S5 size in lines | 0.77 | 0.56 to 1.07 |
| S6 all fix classes as comparison | 0.81 | 0.59 to 1.12 |
| S7 equal recent activity | 0.84 | 0.60 to 1.18 |

All are below 1. The top-0.5% row suggests CVE fixes may *avoid* files with the most-called functions. It is one of eight
variants and was not the registered claim, so it is a lead at most.

## Limits

- **Labels** were judged by a language model, not a person. In libtiff and tcpdump, a third or more of the comparison fixes look like
  security fixes too, which pulls the estimate towards 1.
- **Dropped units:** 3% to 7% of CVE file touches had no function in the snapshot, against 8% to 18% of the others.
- **Not a like-for-like repeat of curl.** This design also holds kind of file, fix breadth and period equal. Curl was not rescored
  that way, so its 2.31 could be specific to curl, a product of the looser comparison, or chance.
- **Scope:** C and C++ projects with many CVEs, mostly parsers and media code. It says nothing about which files are vulnerable.
