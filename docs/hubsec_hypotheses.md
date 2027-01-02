# HUBSEC: do security fixes land in files that hold a call hub?

**Registered:** 2027-01-01, as amended by Amendment 1 below, before any call network of these repositories was built.
**Draft sent to review:** commit `1bf0fa5`, same file.
**Lead:** curl only. Re-measured with gitgalaxy `9c3dd92235`, CVE fixes land in hub-hosting files more than other fixes of the
same file size: OR 2.31 (v3c label, resolved calls). CGK-F1, pooled over curl, OpenSSL, libarchive, harfbuzz and nDPI
with the older engine, was 1.16, not significant.

## Claim

> **HUBSEC-H1.** In 11 C and C++ projects, a source file touched by a CVE fix hosts a call hub more often than a source file
> touched by another fix from the same project, period, kind of file, file size and fix breadth. Direction: odds ratio above 1.

It is a claim about these projects, not about all C code, and about where fixes land, not about what causes vulnerabilities.

## Prior work

Seen as abstracts and search extracts, not full texts.

- Zimmermann, Nagappan and Williams (ICST 2010, Windows Vista): classical metrics predict vulnerable binaries with high
  precision and low recall; actual dependencies give lower precision and substantially higher recall.
- Zimmermann and Nagappan (ICSE 2008, Windows Server 2003): network measures on dependency graphs predict defects.
- Shin, Meneely, Williams and Osborne (TSE 2011, Firefox and the RHEL kernel): complexity, churn and developer activity
  predict vulnerable files.
- Li and Paxson (CCS 2017): security patches are more localized than other bug fixes.

New here: fix against fix instead of vulnerable against clean, and hubs at function level.

## Data

> Counts below are as first registered. Amendment 3 corrects them, and gate 3 later dropped ImageMagick, libpng and Suricata.

| repository | CVE fixes | comparison fixes | half-years |
|---|---|---|---|
| FFmpeg | 263 | 5,049 | 22 |
| ImageMagick | 257 | 926 | 21 |
| Vim | 227 | 1,228 | 17 |
| GPAC | 206 | 3,987 | 18 |
| tcpdump | 139 | 96 | 6 |
| radare2 | 125 | 7,285 | 17 |
| FreeRDP | 106 | 2,033 | 9 |
| PHP | 89 | 10,709 | 20 |
| libtiff | 59 | 366 | 26 |
| Suricata | 33 | 298 | 8 |
| libpng | 23 | 44 | 7 |

- **Chosen for** many CVE-named fixing commits in OSV and C or C++ source, and because no call network of theirs has been studied
  here. curl, OpenSSL, nDPI, libxml2, libarchive, harfbuzz, PostgreSQL, redis and libgit2 are left out for that reason.
- **CVE fix:** a non-merge commit on the default branch that a non-withdrawn CVE advisory in the OSV dump `osv-20261110` names as
  fixed or links to, or whose subject names a CVE. Releases, version bumps, imports and merges do not count.
  OSS-Fuzz entries without a CVE do not count: they are bisection points.
- **Comparison fix:** class `other-fix` of `tools/xc_harvest.py` after `tools/fixlike_v2.py` (v3c), from a half-year that also has
  a CVE fix. Commits that any advisory names, or whose message mentions a CVE, GHSA, OSV, OSS-Fuzz, ClusterFuzz, security or a
  vulnerability, are in neither class.
- **Files:** `.c .h .cc .cpp .hh .hpp`, at most 50 per fix, without tests, examples, docs, bundled libraries, or Vim's
  `src/version.c` (stamped by every patch). `tools/hubsec_units.py` holds the exact rules.

## Measurement

- **Snapshot:** the last first-parent commit before the half-year of the fix. It is always earlier than the fix.
- **Engine:** gitgalaxy `9c3dd92235`, git history off. **Calls:** resolved `fcall_data` of kind `call`, without guessed steps.
- **Graph:** functions defined in files that pass the file rule above. Nodes and edges as in `tools/curl_recheck_calls.py`, arm D.
- **Hub:** in-degree (distinct callers) at or above the 99th percentile of functions that have at least one caller, ties included.
  This is `top_set` in `tools/cgk_eval.py`.
- **Exposed:** the file hosts at least one hub.
- **Unit:** fix x file with at least one function in the snapshot. Files without one are dropped, and the share dropped is
  reported per class. Renames are not followed.
- **Weight:** each fix has total weight 1, split over its units.

## Test

One Mantel-Haenszel odds ratio over all strata of all repositories (`tools/hubsec_power.py`, `decide`).

- **Strata:** repository x component x file size x breadth x period.
  - Component, from the path only: core, plugin (format, codec or protocol module), frontend (tool, port, binding), header.
  - File size: quintile of functions per file, cut on that repository's units.
  - Breadth: 1, 2-3, or 4 or more source files in the fix.
  - Period: before or after that repository's median CVE fix.
- **Interval:** 95%, from the larger of two bootstrap errors: by file, and by CVE set (by commit for comparison fixes).
- **Verdicts:**
  - *supported*: interval wholly above 1, and the estimate stays above 1 with any one repository left out;
  - *not robust*: interval above 1, but leaving one repository out takes it to 1 or below;
  - *contradicted*: interval wholly below 1;
  - *not detected*: interval includes 1;
  - *not evaluable*: fewer than 15 expected exposed CVE fixes, or fewer than 5 repositories with at least 1.

## Power and false alarms

Simulated on the real fix histories with made-up hub flags, drawn from file size and component only (curl's rates, and
assumed component multipliers). 150 runs per seed.

| true odds ratio | runs | called "supported" |
|---|---|---|
| 1.0 | 600 | 2.8% |
| 1.5 | 150 | 31% |
| 2.0 | 300 | 56% |
| 2.5 | 300 | 76% |

**The test can only be relied on for a strong effect.** "Not detected" will not rule out an odds ratio of 2. curl's 2.31 was
noticed because it was large, so the real value is probably smaller.

## Gates, in order, before the verdict is computed

1. **Scan completeness:** files in the scan / files in `git ls-tree` at least 0.90, or the repository is dropped by name.
2. **Instrument:** share of files with a function called from another file, per repository. Under 0.30 drops the repository.
3. **Label audit, blind to the network:** 25 CVE fixes and 25 comparison fixes per repository (all, if fewer), judged from message
   and diff. Precision under 0.70 on either class drops the repository. The judges are language models, and this is reported.
4. **Negative control:** comparison fixes split at random into a fake CVE class, matched to the real one on component, size and
   breadth, 200 times through the same code. More than 5% "supported" means the test is not valid and no verdict is given.

## Sensitivities (reported; they do not change the verdict)

S1 every unit weight 1. S2 name-matched calls. S3 hubs as the top 2% and top 0.5%. S4 size deciles. S5 size in lines.
S6 regression and extrinsic fixes added to the comparison class. S7 strata with the tercile of commits to the file in the
previous year in place of breadth. Per-repository odds ratios with intervals are shown in every case.

## Checklist (`docs/STUDY_CHECKLIST.md`)

| item | answer |
|---|---|
| 1 unit files | file rule above |
| 2 same label depth | CVE advisories only; PHP's and Vim's span differs, so comparison fixes are matched by half-year |
| 3 merges | excluded from both classes |
| 4, 5 completeness, instrument | gates 1 and 2 |
| 6 language | C and C++ together |
| 7 dating | committer date; the snapshot precedes the fix |
| 8 largest fix | weight 1 per fix; bootstrap by CVE set |
| 9 direction | verdict list |
| 10 power | table above |
| 11 fresh repositories | all 11 |
| 12 per repository | always shown |
| 13 size | stratum, S4, S5 |
| 14 sensitivities | fixed above |
| 15 reviews | two design reviews done; code review before the scorer runs |
| 16, 17 amendments, exclusions | below; each exclusion has its reason above |
| 18 switches | no shared tool is changed |

## Amendment 1 (2027-01-01, before any scan)

Two independent reviewers read the draft; neither saw the other's work. Neither computed a link between hubs and security fixes.

| problem found | change |
|---|---|
| Most harfbuzz and `file` "security fixes" were OSS-Fuzz bisection points; others were release commits (A and B; checked: 89 of 97 in harfbuzz) | CVE advisories only, releases out, new list of 11 repositories |
| Peripheral code has few hubs and maybe fewer CVEs; simulated false "supported" 52% (A) | component stratum |
| Broad commits reach hub files more easily (A and B) | weight 1 per fix, breadth stratum, bootstrap by CVE set |
| Size cut points were ambiguous, which alone changed false alarms from 3% to 19% (A) | cut on the repository's units |
| The shuffle placebo cannot see confounding (A and B) | replaced by gate 4 |
| The power section described another design (A and B) | final design simulated, script committed |
| Small repositories rest on about 3 hub files (A and B) | one pooled estimate with a leave-one-out rule |
| Hub rule and dropped files were not stated (A and B) | stated under Measurement |

- **Found while simulating:** with these strata, pooling per-repository estimates left no run evaluable, so the
  estimate is pooled over strata instead. H2 (equal recent activity) became sensitivity S7.
- **Not adopted:** hand-judging every CVE fix (B); gate 3 samples 25 per repository. Permutation p-value and Hartung-Knapp intervals
  (B): reviewer A's simulation and ours show acceptable false alarms without them.
- **Correction:** the draft listed libxml2 among the CGK-F1 repositories. They were the five named at the top of this file.

## Amendment 2 (2027-01-01, while scans ran; no network built, no label judged)

Details the text left open, fixed here:

- **Gate 3 rule.** Judges see the message and the start of the diff, not the class. They answer: security (fixes a flaw hostile input or
  a hostile user could exploit), bug (fixes any other defect), or neither. A CVE fix is correct if "security". A comparison fix
  is correct if "bug" or "security". The share of comparison fixes judged "security" is reported: they blur the contrast and pull
  the odds ratio towards 1. "Unclear" counts as incorrect.
- **Scan input.** Only C and C++ sources are extracted from each snapshot.
- **Gate 4.** At most half of each matching cell of comparison fixes goes to the fake class, so a comparison remains. The fake class
  can therefore be smaller than the real one, most of all in tcpdump, which has more CVE fixes than comparison fixes.
- **S4** uses deciles of functions per file. **S7** uses terciles of commits in the 365 days before the fix.

## Gate 3 result (2027-01-01, before any network was built)

548 fixes judged by four runs of one language model (Claude Sonnet), which saw message and diff but not the class. Every answer is in
`docs/hubsec_label_audit.json`.

| repository | CVE fixes correct | comparison fixes correct | comparison judged "security" | gate (0.70) |
|---|---|---|---|---|
| radare2 | 1.00 | 1.00 | 0.16 | pass |
| tcpdump | 1.00 | 0.84 | 0.32 | pass |
| PHP | 0.96 | 0.88 | 0.12 | pass |
| FFmpeg | 0.92 | 0.88 | 0.08 | pass |
| GPAC | 0.84 | 0.92 | 0.12 | pass |
| FreeRDP | 0.84 | 0.88 | 0.04 | pass |
| Vim | 0.80 | 0.96 | 0.08 | pass |
| libtiff | 0.80 | 0.84 | 0.40 | pass |
| ImageMagick | **0.64** | 0.96 | 0.28 | **dropped** |
| libpng | **0.61** | **0.68** | 0.16 | **dropped** |
| Suricata | **0.52** | 0.72 | 0.04 | **dropped** |

- **Eight repositories go forward.** In libtiff and tcpdump, a third or more of the comparison fixes look like security fixes too,
  which pulls their odds ratios towards 1.
- **Power with eight** (same simulation, 150 runs per seed): 15% at an odds ratio of 1.5, 50% at 2.0, 70% at 2.5. False "supported": 2.7%.
- With 25 fixes per class, a measured 0.80 has a 95% interval of about 0.61 to 0.91, so a pass is not proof of 0.70.

## Amendment 3 (2027-01-01, after the code review, before any network was built)

A third reviewer read the code against this text without running it on real networks. The statistic was right. The fix lists were not.

| problem | change |
|---|---|
| CVE links in gitweb, pull-request and short-id form were missed, which left 39 CVE-linked fixes in the comparison class | these links are read; short ids are resolved inside the project's own clone |
| A few release and import commits still counted as CVE fixes (7 in GPAC) | their wording is added to the release rule |
| PHP carries one patch to several branches: about 1,700 copies, some in both classes | one commit per patch, the earliest; a comparison fix that matches a CVE fix by patch, or by subject and files, is dropped |
| Breadth was counted after files were dropped | counted from the fix itself, as the text says |
| 5 radare2 fixes were already in their own snapshot (wrong commit dates) | any fix that is an ancestor of its snapshot is dropped |
| Some bundled libraries were still counted (PHP `ext/date/lib`, `ext/zip/lib`; GPAC quickjs) | excluded |
| Gate 4 could pass if nothing was evaluable | at most 10% of its runs may be "not evaluable" |

| repository | CVE fixes | comparison fixes | half-years |
|---|---|---|---|
| FFmpeg | 285 | 5,348 | 23 |
| Vim | 227 | 1,228 | 17 |
| GPAC | 199 | 3,763 | 17 |
| tcpdump | 139 | 96 | 6 |
| radare2 | 125 | 7,280 | 17 |
| FreeRDP | 108 | 2,029 | 9 |
| PHP | 99 | 9,353 | 21 |
| libtiff | 59 | 366 | 26 |

- **Gate 1** uses each repository's lowest snapshot. **Gate 2** uses the median over snapshots of files with a function called from
  another file / files with a function.
- **Gate 4 has limits.** It matches on component, size and breadth, so it cannot show confounding by anything else.
- **Gate 3 stands** for the three dropped repositories. The CVE fixes added here are judged blind in the same way, and the
  result is added before scoring.

**Added labels, judged blind (2027-01-01, before any network was built).** 45 of the 51 CVE fixes added by Amendment 3 were judged
together with 32 comparison fixes: 38 of 45 correct (0.84): PHP 22 of 22, FFmpeg 15 of 21, FreeRDP 0 of 1, GPAC 1 of 1. With
the first sample, FFmpeg is 38 of 46 (0.83). No repository changes gate. Simulated again on the final lists: false "supported" 1.7%
(300 runs), and 53% power at an odds ratio of 2.0 (150 runs).

## Gates 1, 2 and 4 (2027-01-01, before scoring)

| repository | completeness, lowest snapshot (0.90) | files with an inbound call, median (0.30) | gate |
|---|---|---|---|
| FFmpeg | 0.977 | 0.41 | pass |
| FreeRDP | 0.991 | 0.74 | pass |
| GPAC | 0.991 | 0.83 | pass |
| libtiff | 0.967 | 0.37 | pass |
| PHP | **0.891** | 0.58 | **dropped** |
| radare2 | 0.901 | 0.55 | pass |
| tcpdump | 0.940 | 0.86 | pass |
| Vim | 0.995 | 0.83 | pass |

- **PHP is dropped by the rule as written.** Only its 2024 snapshot fails; the other 20 are at 0.967 or more. 139 of the 147 missing files
  there are headers, mostly generated ones that the engine skips. The score with PHP is reported as an extra, not as the verdict.
- **Gate 4 passes:** with the seven remaining repositories, the fake class is "supported" in 1.5% of 200 runs (2.0% with PHP).
  tcpdump's fake class is small (41 against 137).
- **Power with seven** (150 runs each): 53% at an odds ratio of 2.0, 72% at 2.5. False "supported": 5.3%, noisier than the
  earlier runs (8 of 150).
- **Verdict command:** `hubsec_eval.py score --drop imagemagick,libpng,suricata,php-src`.
